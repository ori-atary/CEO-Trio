"""PreToolUse hook: no shell command writes a `settings.local.json`, at any depth.

Why it exists. `.claude/settings.local.json` outranks the committed settings, and one line in it
(`{"disableAllHooks": true}`) switches every guard off (docs/atrio-guard.md, "Locked out"). The role and sub-agent
guards in tools/atrio_guard.py refuse the file tools' writes to it (it is a governing path), but they read file tools,
not shell text. This hook closes the plain shell forms: a redirect, `tee`, `cp`, `mv` and their kin.

Like the guards it stops drift and accidents, not a determined agent: it reads the command's text, so a script, an
interpreter one-liner or a variable that builds the name passes it (a named limit in docs/atrio-guard.md).

Usage: `local_settings_guard.py` with the hook's JSON on stdin. A refusal prints a PreToolUse `deny` decision and
exits 0; a crash or bad input exits 2, which blocks the call. Standard library only.
"""
import json
import os
import shlex
import sys

PROTECTED = "settings.local.json"
COMMAND_TOOLS = ("Bash", "PowerShell")
SHELLS = ("bash", "sh", "zsh", "dash", "pwsh", "powershell", "cmd", "eval")
WRAPPERS = ("command", "env", "sudo", "nohup", "time", "exec", "if", "then", "do", "else", "elif", "while", "until",
            "{", "!")
# Programs for which the last argument is the file written (the destination).
DESTINATION_LAST = ("cp", "install", "copy", "copy-item", "xcopy", "ln", "rsync")
# Programs that change or remove every file they are given.
ANY_ARGUMENT = ("tee", "mv", "move", "move-item", "rename-item", "ren", "rm", "del", "erase", "unlink", "truncate",
                "shred", "remove-item", "set-content", "add-content", "out-file", "clear-content", "new-item",
                "ni", "sc", "ac")


class Refuse(Exception):
    """The call is refused; the message is the reason the model sees."""


def names_protected(token):
    """True when a command word names a file called settings.local.json, in any folder."""
    word = token.replace("\\", "/")
    if "=" in word and not word.startswith("="):
        word = word.split("=", 1)[1]  # `of=file`, `-Path=file`
    last = word.rstrip("/").split("/")[-1].strip().rstrip(". ").lower()
    return last == PROTECTED


def _split_lines(command):
    out, quote = [], None
    for ch in command:
        if quote:
            if ch == quote:
                quote = None
        elif ch in "'\"":
            quote = ch
        elif ch == "\n":
            ch = " ; "
        out.append(ch)
    return "".join(out)


def written_names(command, depth=0):
    """Every word in `command` that a write form aims at, as the text the command gave it."""
    lex = shlex.shlex(_split_lines(command), posix=True, punctuation_chars=True)
    lex.whitespace_split = True
    lex.commenters = ""
    lex.escape = ""  # a Windows path keeps its backslashes
    try:
        tokens = list(lex)
    except ValueError:
        tokens = command.split()
    hits, commands, current, redirect = [], [], [], False
    for token in tokens + [";"]:
        separator = bool(token) and all(c in ";&|()" for c in token)
        if redirect and not separator:
            if redirect == "write":
                hits.append(token)  # `> file`, `>> file`, `&> file`, `2> file`: the file is written
            redirect = False  # a `< file` or heredoc word is read, never written
            continue
        redirect = False
        if separator:
            if current:
                commands.append(current)
            current = []
        elif token and all(c in "<>&" for c in token) and ">" in token:
            if current and current[-1].isdigit():
                current.pop()
            redirect = "write"
        elif token and all(c in "<>&" for c in token):
            redirect = "read"
        else:
            current.append(token)
    for words in commands:
        while words and ("=" in words[0] and words[0].split("=", 1)[0].replace("_", "a").isalnum()
                         or words[0].lower() in WRAPPERS):
            words = words[1:]
        if not words:
            continue
        program = os.path.basename(words[0].replace("\\", "/")).lower()
        if program.endswith(".exe"):
            program = program[:-4]
        args = [a for a in words[1:]]
        if program in ANY_ARGUMENT:
            hits.extend(args)
        elif program in DESTINATION_LAST and args:
            hits.append(args[-1])
            for i, arg in enumerate(args[:-1]):
                if arg in ("-t", "--target-directory") or arg.startswith("--target-directory="):
                    hits.extend(args[i + 1:i + 2])
        elif program == "sed" and any(a == "-i" or a.startswith("-i") or a.startswith("--in-place") for a in args
                                      if a.startswith("-")):
            hits.extend(a for a in args if not a.startswith("-"))
        elif program == "dd":
            hits.extend(a for a in args if a.startswith("of="))
        if program in SHELLS and depth < 3:
            for arg in args:
                if " " in arg:
                    hits.extend(written_names(arg, depth + 1))
    return hits


def decide(hook):
    """Raise Refuse when a shell command in the hook input writes a settings.local.json."""
    if hook.get("tool_name") not in COMMAND_TOOLS:
        return
    tool_input = hook.get("tool_input")
    command = tool_input.get("command") if isinstance(tool_input, dict) else None
    if not isinstance(command, str):
        raise Refuse("the call has no command text; the guard refuses")
    for name in written_names(command):
        if names_protected(name):
            raise Refuse("a shell command may not write %s: it can switch every guard off, and it changes only in a "
                         "/atrio window the CEO opens (I6)" % PROTECTED)


def deny(reason):
    return json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                              "permissionDecisionReason": "atrio guard: " + reason}})


def main(stdin_text, out, err):
    """Run one hook call; return the exit code (0 allows or denies, 2 blocks)."""
    try:
        hook = json.loads(stdin_text)
        if not isinstance(hook, dict):
            raise ValueError("hook input is not a JSON object")
        decide(hook)
    except Refuse as refusal:
        out.write(deny(str(refusal)) + "\n")
        return 0
    except Exception as exc:  # a crash must block, not pass
        err.write("atrio guard failed closed: %s: %s\n" % (type(exc).__name__, exc))
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.stdin.buffer.read().decode("utf-8", "replace"), sys.stdout, sys.stderr))
