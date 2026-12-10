"""Path classes for the CEO trio: the one home of "which class is this path".

Callers: the role guard (lane A2, `tools/trio_guard.py`) and the merge tool (lane C, `tools/merge.py`).

Contract
  parse_config(text)         -> dict   validate `.claude/trio.json` text; raise ConfigError, never a default
  load_config(path)          -> dict   read a file, then parse_config; a missing file raises ConfigError
  to_repo_relative(p, root)  -> str | None
                                       the repo-relative POSIX path of a tool call's path, or None when the
                                       path lies outside the repository ("." is the root itself). Raises
                                       PathError for a path it cannot place: not a string, not absolute,
                                       starting with "~", or still UNC or device form after resolution.
                                       Callers treat PathError as "refuse".
  classify(rel, config)      -> str    "governing", "ceo_gated", "code" or "docs"; raises PathError for a
                                       non-string or a name with a ".." segment

The guard calls to_repo_relative first and then classify. The merge tool calls classify directly on raw git
names; classify takes every name literally, so `.worktrees/x/docs/a.md` in a git tree is a path in no list,
which is "code".

Both errors subclass ValueError, so a caller may catch that one type and fail closed.

Rules
  - Classes are checked in that order, most protective first; a path in no list is "code".
  - Patterns use PurePosixPath.full_match(..., case_sensitive=False): `**` spans any number of segments
    (none included in the middle of a pattern, so `skills/**/*.py` matches `skills/x.py`); a trailing `/**`
    needs at least one name below its folder, so `.claude/**` does not match `.claude` itself. `*` stays
    inside one segment. Python 3.13 or later.
  - to_repo_relative strips `.worktrees/<slug>/` (repeatedly) when a path remains after the slug, so a disk
    path inside a worktree gets its name within that worktree and `.worktrees/x/.claude/trio.json` is
    governing. `.worktrees` and `.worktrees/<slug>` alone stay literal. classify never strips.
  - to_repo_relative resolves both sides with os.path.realpath, so a symlink or junction cannot disguise the
    target, and compares case-insensitively on Windows. Either separator is accepted; `..` is resolved.
    On Windows the forms `\\\\?\\X:\\...`, `//?/X:/...` and the Git Bash `/x/...` (one letter) are first
    rewritten to `X:\\...`, because writes through them land inside the repository.
    On Windows, trailing dots and spaces in a segment are dropped, as the file system drops them.

Merge tool: classify takes raw names, not git's quoted output, and `git diff --name-only` hides the source
side of a rename. List files with `git diff --no-renames -z --name-only` (NUL-separated, nothing quoted), so
both the old and the new path of a rename are classed.

Importing from a hook: a hook runs `python -I`, which does not put the script's folder on sys.path. A caller
that lives in `tools/` adds its own folder first:

    import os, sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import trio_paths
"""
import json
import os
import re
from pathlib import PurePosixPath

CLASSES = ("governing", "ceo_gated", "code", "docs")  # check order; "code" is also the fallback
_WORKTREES = ".worktrees"


class ConfigError(ValueError):
    """The config is missing, not JSON, or its `paths` section is absent or malformed. Callers fail closed."""


class PathError(ValueError):
    """A path that cannot be placed safely in the repository. Callers refuse the call."""


def parse_config(text):
    try:
        config = json.loads(text)
    except (TypeError, ValueError) as exc:
        raise ConfigError("trio.json is not valid JSON: %s" % exc) from None
    paths = config.get("paths") if isinstance(config, dict) else None
    if not isinstance(paths, dict):
        raise ConfigError("trio.json has no `paths` object")
    for name in CLASSES:
        patterns = paths.get(name)
        if not isinstance(patterns, list) or not all(isinstance(p, str) and p for p in patterns):
            raise ConfigError("trio.json paths.%s must be a list of non-empty strings" % name)
        for pattern in patterns:
            # a pattern like these never matches, so one typo would empty a class silently
            if "\\" in pattern or any(seg in ("", ".", "..") for seg in pattern.split("/")):
                raise ConfigError("trio.json paths.%s: bad pattern %r (no backslash, leading or trailing "
                                  "slash, or . and .. segments)" % (name, pattern))
    return config


def load_config(path):
    try:
        with open(path, encoding="utf-8-sig") as handle:
            text = handle.read()
    except OSError as exc:
        raise ConfigError("cannot read trio.json: %s" % exc) from None
    return parse_config(text)


def _absolute(path):
    if not isinstance(path, str):
        raise PathError("path is not a string")
    text = path.replace("\\", "/")
    if os.name == "nt":
        if text[:4] == "//?/":
            text = text[4:]  # `\\?\X:\...` is `X:\...`; `\\?\UNC\...` is left non-absolute and refused below
        match = re.match(r"/([A-Za-z])(?:/|$)", text)
        if match:  # Git Bash `/d/...`
            text = match.group(1) + ":" + text[2:]
    if text.startswith("~") or not os.path.isabs(text) or (os.name == "nt" and text.startswith("//")):
        raise PathError("path is not an absolute path inside a drive: %r" % path)
    return text


def to_repo_relative(path, root):
    root_real = os.path.realpath(root)
    target = os.path.realpath(_absolute(path))
    if target.replace("\\", "/").startswith("//"):
        raise PathError("path resolves to a UNC or device form: %r" % path)
    root_n, target_n = os.path.normcase(root_real), os.path.normcase(target)
    if target_n != root_n and not target_n.startswith(root_n.rstrip(os.sep) + os.sep):
        return None
    parts = [p for p in target[len(root_real):].replace("\\", "/").split("/") if p]
    if os.name == "nt":
        parts = [p.rstrip(" .") or p for p in parts]
    while len(parts) >= 3 and parts[0].lower() == _WORKTREES:
        parts = parts[2:]
    return "/".join(parts) or "."


def classify(rel, config):
    if not isinstance(rel, str):
        raise PathError("path is not a string")
    parts = [p for p in rel.replace("\\", "/").split("/") if p and p != "."]
    if ".." in parts:
        raise PathError("name has a .. segment: %r" % rel)
    posix = PurePosixPath(*parts) if parts else PurePosixPath(".")
    for name in CLASSES:
        if any(posix.full_match(p, case_sensitive=False) for p in config["paths"][name]):
            return name
    return "code"
