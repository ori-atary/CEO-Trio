"""Compaction role optimisation: the in-place hand-over cycle for a project's role windows.

One Claude Code hook script for UserPromptSubmit, PostToolUse, PreCompact and SessionStart, shared
by every project on the machine. A project opts in with .claude/roleopt.json:

    {"usable_tokens": 967000, "compacts_at": 65,
     "roles": {"<project>-tl": {"hand_off_at": 60, "oldtonew": "<project>-tl-oldtonew"}, ...}}

A window whose first typed word is /<role> is that role. At hand_off_at - 5 it is told to start
no long step. At hand_off_at it is told to run /<oldtonew> in place, which ends with this script's
`handed-off` command. The window was launched as `claude --autocompact 650000`, so Claude Code
compacts it soon after (measured: 15k-20k tokens below the given window). PreCompact then asks
for a pointer-only summary, and SessionStart(compact) tells it to boot again as /<role> from its
newest hand-over. Windows that are not a role hear nothing.

    <python> roleopt_gauge.py prompt | post-tool | pre-compact | session-start   (hook; stdin JSON)
A typed seat role command (key ending in -cto, -architect or -tl) also claims the seat file; see
docs/seat-files.md.

    <python> roleopt_gauge.py handed-off <first 8 of the session id> [--retire]  (the role's shell)

A hook run never gets in the way: any error is swallowed and it exits 0 with no output.

PostToolUse must run synchronously (no "async"): an async line reaches the session a turn late, so a
line read just before a compaction would land just after it and start a needless hand-over
(seen in the 2026-12-10 end-to-end run).
"""
from __future__ import annotations

import contextlib
import datetime
import json
import os
import sys
import time
from typing import Any, cast

Json = dict[str, Any]
SELF = os.path.abspath(__file__).replace(os.sep, '/')
EXE = sys.executable.replace(os.sep, '/')
USAGE_KEYS = ('input_tokens', 'cache_read_input_tokens', 'cache_creation_input_tokens')
EVENT = {'prompt': 'UserPromptSubmit', 'post-tool': 'PostToolUse', 'session-start': 'SessionStart'}
TAILS = (256 * 1024, 4 * 1024 * 1024)  # most readings sit near the end: keep the sync hook fast
STALE_LOCK_S = 30.0
SEATS = ('cto', 'architect', 'tl')
CLAIM_WAIT_S = 2.0  # bounded wait for a seat lock; the hook's own timeout is far longer
REPLACE_TRIES = 20


def read_json(path: str) -> Json:
    try:
        with open(path, 'rb') as f:
            o: Any = json.loads(f.read().decode('utf-8'))
    except (OSError, ValueError):
        return {}
    return cast(Json, o) if isinstance(o, dict) else {}


def write_json(path: str, obj: Json) -> None:
    tmp = f'{path}.{os.getpid()}.tmp'
    with open(tmp, 'wb') as f:
        f.write(json.dumps(obj, indent=1, sort_keys=True).encode('utf-8'))
    for _ in range(10):  # on Windows a reader holding the file makes os.replace fail briefly
        try:
            os.replace(tmp, path)
            return
        except PermissionError:
            time.sleep(0.05)
    with contextlib.suppress(OSError):
        os.remove(tmp)


def state_path(sid: str) -> str:
    d = os.environ.get('ROLEOPT_STATE_DIR') or os.path.expanduser('~/.claude/roleopt-state')
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, f'{sid}.json')


def project_config(hook: Json) -> Json:
    root = os.environ.get('CLAUDE_PROJECT_DIR') or str(hook.get('cwd') or '')
    return read_json(os.path.join(root, '.claude', 'roleopt.json')) if root else {}


def used_tokens(transcript: str) -> int | None:
    """Tokens at the last main-thread reply; None when a compaction came after it (stale)."""
    size = os.path.getsize(transcript)
    for tail in TAILS:
        got = _reading(transcript, size, tail)
        if got != 'none' or tail >= size:
            return got if isinstance(got, int) else None
    return None


def _reading(transcript: str, size: int, tail: int) -> int | str:
    with open(transcript, 'rb') as f:
        f.seek(max(0, size - tail))
        lines = f.read().split(b'\n')
    for raw in reversed(lines):
        if b'compact_boundary' not in raw and b'"usage"' not in raw:
            continue
        try:
            o: Any = json.loads(raw)
        except ValueError:
            continue
        if not isinstance(o, dict):
            continue
        e = cast(Json, o)
        if e.get('type') == 'system' and e.get('subtype') == 'compact_boundary':
            return 'compacted'
        if e.get('type') != 'assistant' or e.get('isSidechain'):
            continue
        usage: Any = cast(Json, e.get('message') or {}).get('usage')
        n = sum(int(cast(Json, usage).get(k) or 0) for k in USAGE_KEYS) if isinstance(usage, dict) else 0
        if n:
            return n
    return 'none'


class Lock:
    """One writer per session's state: parallel tool calls run their hooks at once."""

    def __init__(self, path: str) -> None:
        self.path = path
        self.held = False

    def __enter__(self) -> bool:
        for _ in range(50):
            try:
                os.close(os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
                self.held = True
                return True
            except FileExistsError:
                with contextlib.suppress(OSError):
                    if time.time() - os.path.getmtime(self.path) > STALE_LOCK_S:
                        os.remove(self.path)  # left by a run that died
                        continue
                time.sleep(0.05)
        return False

    def __exit__(self, *_: object) -> None:
        if self.held:  # never remove another run's lock
            with contextlib.suppress(OSError):
                os.remove(self.path)


def seat_of(key: str) -> str | None:
    """The seat a role key holds: the part after its last '-', when that is one of SEATS."""
    seat = key.rsplit('-', 1)[-1] if '-' in key else ''
    return seat if seat in SEATS else None


class SeatLock:
    """An OS-held lock on a persistent file, released by the OS when the holder dies.

    The file is never deleted: deleting it would bring back the two-step race of a create/remove lock.
    """

    def __init__(self, path: str) -> None:
        self.path = path
        self.fd = -1

    def _try(self) -> None:
        if sys.platform == 'win32':
            import msvcrt
            os.lseek(self.fd, 0, os.SEEK_SET)
            msvcrt.locking(self.fd, msvcrt.LK_NBLCK, 1)
        else:  # untested on the reference machine (Windows)
            import fcntl
            fcntl.flock(self.fd, fcntl.LOCK_EX | fcntl.LOCK_NB)

    def __enter__(self) -> SeatLock:
        self.fd = os.open(self.path, os.O_CREAT | os.O_RDWR)
        deadline = time.monotonic() + CLAIM_WAIT_S
        while True:
            try:
                self._try()
                return self
            except OSError:
                if time.monotonic() >= deadline:
                    os.close(self.fd)
                    raise TimeoutError('the seat lock is busy') from None
                time.sleep(0.03)

    def __exit__(self, *_: object) -> None:
        with contextlib.suppress(OSError):
            if sys.platform == 'win32':
                import msvcrt
                os.lseek(self.fd, 0, os.SEEK_SET)
                msvcrt.locking(self.fd, msvcrt.LK_UNLCK, 1)
        os.close(self.fd)


def _replace_seat(tmp: str, path: str) -> None:
    for i in range(REPLACE_TRIES):  # a reader holding the file makes os.replace fail on Windows
        try:
            os.replace(tmp, path)
            return
        except PermissionError:
            if i == REPLACE_TRIES - 1:
                raise
            time.sleep(0.05)


def claim_seat(root: str, key: str, seat: str, sid: str) -> None:
    """Make `sid` the holder of `seat`: same session writes nothing, a new one raises the generation."""
    d = os.path.join(root, '.claude', 'trio', 'seats')
    os.makedirs(d, exist_ok=True)
    with contextlib.suppress(FileExistsError):
        with open(os.path.join(d, '.gitignore'), 'x', encoding='utf-8') as f:
            f.write('*\n')
    path = os.path.join(d, f'{seat}.json')
    with SeatLock(os.path.join(d, f'{seat}.lock')):
        cur = read_json(path)
        gen = cur.get('generation')
        valid = isinstance(cur.get('session_id'), str) and isinstance(gen, int) \
            and not isinstance(gen, bool) and gen >= 1
        if valid and cur['session_id'] == sid:
            return
        rec = {'role': seat, 'skill': key, 'session_id': sid,
               'generation': gen + 1 if valid else 1,
               'claimed_at': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}
        tmp = f'{path}.{os.getpid()}.tmp'
        try:
            with open(tmp, 'wb') as f:
                f.write(json.dumps(rec, indent=1, sort_keys=True).encode('utf-8'))
            _replace_seat(tmp, path)
        except BaseException:
            with contextlib.suppress(OSError):
                os.remove(tmp)
            raise


def claim(hook: Json) -> str | None:
    """On a typed seat role command, claim the seat. Returns a context line only when it fails."""
    words = str(hook.get('prompt') or '').split()
    if not words or not words[0].startswith('/'):
        return None
    key = words[0][1:]
    try:
        roles: Any = project_config(hook).get('roles')
        seat = seat_of(key) if isinstance(roles, dict) and isinstance(cast(Json, roles).get(key), dict) else None
        if seat is None:
            return None
        root = os.environ.get('CLAUDE_PROJECT_DIR') or str(hook.get('cwd') or '')
        claim_seat(root, key, seat, str(hook.get('session_id')))
    except Exception as e:
        return (f'[roleopt {key}] the {seat_of(key)} seat claim failed ({type(e).__name__}: {e}). '
                f'Type /{key} again.')
    return None


def handed_off_cmd(sid: str) -> str:
    cmd = f'{EXE} {SELF}' if ' ' not in EXE + SELF else f'(in Bash) "{EXE}" "{SELF}"'
    return f'{cmd} handed-off {sid[:8]}'


def run(mode: str, hook: Json) -> str | None:
    sid = str(hook.get('session_id') or '')
    if not sid or hook.get('agent_id'):
        return None
    note = claim(hook) if mode == 'prompt' else None  # before, and apart from, the state lock
    with Lock(state_path(sid) + '.lock') as held:
        text = _run(mode, hook, sid) if held else None  # held elsewhere: skip one reading
    return '\n'.join(t for t in (text, note) if t) or None


def _run(mode: str, hook: Json, sid: str) -> str | None:
    cfg = project_config(hook)
    roles: Any = cfg.get('roles')
    if not isinstance(roles, dict):
        return None
    roles = cast(Json, roles)
    path = state_path(sid)
    st = read_json(path)
    words = str(hook.get('prompt') or '').split() if mode == 'prompt' else []
    if words and words[0].startswith('/') and isinstance(roles.get(words[0][1:]), dict):
        st['role'] = words[0][1:]
        write_json(path, st)
    role = str(st.get('role') or '')
    spec: Any = roles.get(role)
    if not role or not isinstance(spec, dict):
        return None
    spec = cast(Json, spec)
    line = int(spec.get('hand_off_at') or 60)
    oldtonew = str(spec.get('oldtonew') or f'{role}-oldtonew')
    head = f'[roleopt {role}]'

    if mode == 'pre-compact':  # plain stdout: the summary's brief
        if not st.get('handed_off'):
            return None  # nothing else holds this work: the default, full summary
        return (f'This window is /{role}. It handed over at its {line}% line and boots again from '
                'its newest hand-over right after this compaction. Keep the summary under 25 lines: '
                'the role, where the hand-over is, the step in flight, the task ids of agents still '
                'running, and only what was done or decided after the hand-over.')

    if mode == 'session-start':
        if hook.get('source') != 'compact':
            return None
        text = (f'{head} this window was just compacted: boot again in place now. Invoke the '
                f'{role} skill and follow its boot as an in-place re-boot; this window and its '
                'running agents are its own.')
        text += (' The newest hand-over is the record, the summary only a pointer.'
                 if st.get('handed_off') else
                 ' No hand-over was written before this compaction: reconcile with reality first.')
        st.update(handed_off=False, fired=[], alarm=False, pct=None)
        write_json(path, st)
        return text

    transcript = str(hook.get('transcript_path') or '')
    used = used_tokens(transcript) if transcript and os.path.isfile(transcript) else None
    if used is None:
        return None
    pct = min(100, used * 100 // max(1, int(cfg.get('usable_tokens') or 967_000)))
    st['pct'] = pct
    text = None
    fired = [str(x) for x in cast(list[Any], st.get('fired') or [])]
    if st.get('handed_off'):
        compacts_at = int(cfg.get('compacts_at') or 65)  # where --autocompact 650000 fires
        if pct >= compacts_at + 3 and not st.get('alarm'):
            st['alarm'] = True
            text = (f'{head} handed over in place, but no compaction came by {pct}%: this window '
                    'was likely launched without `claude --autocompact 650000`. Tell the owner.')
    elif pct >= line and ('line' not in fired or pct >= int(st.get('nag') or 0) + 2
                          or mode == 'prompt'):
        st['fired'], st['nag'] = ['soon', 'line'], pct
        text = (f'{head} context {pct}% used, the hand-over line: at the next safe step run '
                f'/{oldtonew} in place. It ends by running: {handed_off_cmd(sid)}. The compaction '
                f'follows, and this window boots again as /{role}.')
    elif pct >= line - 5 and 'soon' not in fired:
        st['fired'] = ['soon']
        text = (f'{head} context {pct}% used: the hand-over is at {line}%. Start no long step and '
                'no big parallel reads, which can jump past the line before it is read.')
    write_json(path, st)
    return text


def handed_off(args: list[str]) -> int:
    sid = os.environ.get('CLAUDE_CODE_SESSION_ID') or ''
    given = next((a for a in args if not a.startswith('--')), '')
    if not sid or given != sid[:8]:
        print("roleopt: run this from the session's own shell with its first 8 id characters",
              file=sys.stderr)
        return 2
    path = state_path(sid)
    with Lock(path + '.lock') as held:
        if not held:
            print('roleopt: the state is busy; run it again', file=sys.stderr)
            return 1
        st = read_json(path)
        st.update(handed_off=True, handed_off_at=time.time())
        if '--retire' in args:  # handed to a new window: this one never boots the role again
            st['role'] = None
        write_json(path, st)
    print(f'roleopt: session {sid[:8]} marked handed off' + (' and retired' if st['role'] is None
                                                            else ''))
    return 0


def main(argv: list[str]) -> int:
    mode = argv[1] if len(argv) > 1 else ''
    if mode == 'handed-off':
        return handed_off(argv[2:])
    if mode not in EVENT and mode != 'pre-compact':
        return 0
    try:
        hook: Any = json.loads(sys.stdin.buffer.read().decode('utf-8') or '{}')
        text = run(mode, cast(Json, hook)) if isinstance(hook, dict) else None
    except Exception:  # never fail a prompt, a tool call or a compaction
        return 0
    if text and mode == 'pre-compact':
        sys.stdout.write(text)
    elif text:
        out = {'hookSpecificOutput': {'hookEventName': EVENT[mode], 'additionalContext': text}}
        sys.stdout.write(json.dumps(out))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
