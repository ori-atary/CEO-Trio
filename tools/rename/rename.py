#!/usr/bin/env python3
"""Rename a checkout to ATRIO from the name map (brief ceo-trio-20261211-4, lane N2a).

    rename.py [--repo DIR] [--map FILE] [--patch-out FILE] [--dry-run]

Renames tracked paths with `git mv` and rewrites identifiers in tracked text, as name_map.json says. It is
deterministic and idempotent: a second run changes nothing. History paths and the rename tools are never touched.
Governing files (.claude/**) are never written into the checkout: their changes go to the patch file for lane N3.
"""
import argparse
import datetime
import difflib
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rename_lib as lib  # noqa: E402


DEFAULT_PATCH = os.path.join(tempfile.gettempdir(), "atrio-governing.patch")


def plan(repo, nm):
    """Return the list of changes: dicts with old, new, old_text, new_text (None for a non-text file)."""
    changes = []
    for path in lib.tracked_files(repo):
        if lib.is_history(path, nm) or lib.is_tool(path, nm):
            continue
        full = Path(repo) / path
        if not full.exists():
            continue
        if lib.file_kind(full, path, nm) == "bad":
            raise UnreadableFile("%s is tracked, is not strict UTF-8 text (or holds a NUL byte) and is not on the map's binary list: "
                                 "the script cannot convert it. Convert it to UTF-8 or list it in binary_paths, then run again." % path)
        text = lib.read_text(full, path, nm)
        new_text = lib.transform_text(text, nm, path) if text is not None else None
        new_path = lib.transform_path(path, nm)
        if new_path != path or (new_text is not None and new_text != text):
            changes.append({"old": path, "new": new_path, "old_text": text, "new_text": new_text,
                            "governing": lib.is_governing(path, nm) or lib.is_governing(new_path, nm),
                            "review": review_lines(text, new_text)})
    check_destinations(repo, changes)
    return changes


def check_anchors(repo, nm):
    """Refuse to run when a keep anchor of the map matches nothing in its listed paths (before any write)."""
    bad = lib.unmatched_anchors(repo, lib.tracked_files(repo), nm)
    if bad:
        raise lib.KeepRegionError("; ".join(bad))


class UnreadableFile(Exception):
    pass


ON_PURPOSE = re.compile(r"\bold\b|\bformerly\b|generation|migrat", re.I)


def review_lines(old_text, new_text):
    """Changed lines whose original may name an old generation on purpose: (line number, old, new)."""
    if old_text is None or new_text is None:
        return []
    out = []
    for n, (a, b) in enumerate(zip([b for b, _ in lib.split_lines(old_text)], [b for b, _ in lib.split_lines(new_text)]), 1):
        if a != b and ON_PURPOSE.search(a):
            out.append((n, a.strip(), b.strip()))
    return out


def check_destinations(repo, changes):
    """Refuse before any write when two paths would meet, or a destination already exists and is not itself moving
    away."""
    moving = {c["old"] for c in changes if c["new"] != c["old"]}
    seen = {}
    for c in changes:
        if c["new"] == c["old"]:
            continue
        if c["new"] in seen:
            raise SystemExit("refusing: %s and %s would both become %s" % (seen[c["new"]], c["old"], c["new"]))
        seen[c["new"]] = c["old"]
        if (Path(repo) / c["new"]).exists() and c["new"] not in moving:
            raise SystemExit("refusing: %s already exists (renaming %s)" % (c["new"], c["old"]))


def _lf(s):
    return s.replace("\r\n", "\n")


def make_patch(changes):
    """A git-format patch for the governing files, from LF text (the index form), for `git apply`."""
    out = []
    for c in changes:
        a, b = c["old"], c["new"]
        old, new = _lf(c["old_text"] or ""), _lf(c["new_text"] if c["new_text"] is not None else c["old_text"] or "")
        out.append("diff --git a/%s b/%s\n" % (a, b))
        if a != b:
            sim = int(100 * difflib.SequenceMatcher(None, old, new).quick_ratio())
            out.append("similarity index %d%%\nrename from %s\nrename to %s\n" % (sim, a, b))
        if old != new:
            al = [b + e for b, e in lib.split_lines(old)]
            bl = [b + e for b, e in lib.split_lines(new)]
            body = []
            for line in difflib.unified_diff(al, bl, "a/" + a, "b/" + b, n=3):
                body.append(line if line.endswith("\n") else line + "\n\\ No newline at end of file\n")
            out.extend(body)
    return "".join(out)


def _git(repo, *args):
    subprocess.run(["git"] + list(args), cwd=str(repo), check=True, capture_output=True)


def apply_changes(repo, changes):
    repo = Path(repo)
    for c in changes:
        if c["new"] != c["old"]:
            dest = repo / c["new"]
            dest.parent.mkdir(parents=True, exist_ok=True)
            _git(repo, "mv", c["old"], c["new"])
            d = (repo / c["old"]).parent
            while d != repo and d.is_dir() and not any(d.iterdir()):
                d.rmdir()
                d = d.parent
        if c["new_text"] is not None and c["new_text"] != c["old_text"]:
            with open(repo / c["new"], "wb") as f:
                f.write(c["new_text"].encode("utf-8"))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo", default=".")
    ap.add_argument("--map", default=None)
    ap.add_argument("--patch-out", default=None,
                    help="where the .claude/** changes go, as a git patch (default: %s, outside the repository)" % DEFAULT_PATCH)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--in-force", metavar="YYYY-MM-DD", default=None,
                    help="the date the renamed standard is in force since; required when the version rule fires")
    args = ap.parse_args(argv)
    nm = lib.NameMap.load(args.map)
    if args.in_force is not None:
        try:
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", args.in_force):
                raise ValueError(args.in_force)
            datetime.date.fromisoformat(args.in_force)
        except ValueError:
            print("error: --in-force wants a real date as yyyy-mm-dd, not %r" % args.in_force, file=sys.stderr)
            return 2
        nm.params["in_force"] = args.in_force
    repo = Path(args.repo).resolve()
    if args.patch_out and Path(args.patch_out).resolve().is_relative_to(repo):
        print("error: --patch-out %s is inside the repository: the patch holds the governing changes and must not be "
              "tracked or committed by accident; give a path outside it" % args.patch_out, file=sys.stderr)
        return 2
    try:
        check_anchors(repo, nm)
        changes = plan(repo, nm)
    except (lib.KeepRegionError, UnreadableFile) as e:
        print("error: %s" % e, file=sys.stderr)
        return 2
    except lib.MissingParam as e:
        print("error: the map's version rule fires here and needs --%s <yyyy-mm-dd>" % str(e).replace("_", "-"),
              file=sys.stderr)
        return 2
    own = [c for c in changes if not c["governing"]]
    gov = [c for c in changes if c["governing"]]
    patch_out = args.patch_out or DEFAULT_PATCH
    if not args.dry_run:
        apply_changes(repo, own)
        if gov:
            with open(patch_out, "w", encoding="utf-8", newline="\n") as f:
                f.write(make_patch(gov))
    moved = sum(1 for c in own if c["new"] != c["old"])
    edited = sum(1 for c in own if c["new_text"] is not None and c["new_text"] != c["old_text"])
    print("%s: %d path(s) renamed, %d file(s) edited, %d governing file(s) %s"
          % ("dry run" if args.dry_run else "done", moved, edited, len(gov),
             "in the patch %s" % patch_out if gov and not args.dry_run else "left alone (no patch written)"))
    for c in changes:
        tag = "gov " if c["governing"] else ""
        print("  %s%s%s" % (tag, c["old"], "" if c["old"] == c["new"] else " -> " + c["new"]))
    notes = [(c["old"], n, a, b) for c in changes for n, a, b in c["review"]]
    if notes:
        print("old generation on purpose? %d changed line(s) whose original mentions old, formerly, generation or"
              " migrat (for the Architect to read):" % len(notes))
        for path, n, a, b in notes:
            print("  REVIEW %s:%d: %s\n      => %s" % (path, n, a[:160], b[:160]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
