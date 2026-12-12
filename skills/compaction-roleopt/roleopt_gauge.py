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

    <python> roleopt_gauge.py status [<first 8 of the session id>]   (the role's shell; exit 1 = unhealthy)

Capacity: the denominator of the percentage is the context window of the window's seat, read from the
installation profile (docs/gauge-failures.md). When the profile gives no value, the project's own
`usable_tokens` and `compacts_at` apply, as before.

A hook run never gets in the way (monitoring fails open) and never goes quiet about it: a fault the
gauge catches adds one line of context to the window and is kept in the session's state, and a gauge
that cannot run exits 1 so that the harness shows its own notice. It never exits 2, which would reject
the prompt. Monitoring only: an authority guard fails closed, this does not.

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
PROFILE_HEADING = 'Values the tools read'
LEGACY_USABLE = 967_000
LEGACY_COMPACTS_AT = 65
WHY_MAX = 200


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


def state_dir() -> str:
    """ROLEOPT_STATE_DIR if set, else roleopt-state under the config folder (CLAUDE_CONFIG_DIR or ~/.claude)."""
    return os.environ.get('ROLEOPT_STATE_DIR') or os.path.join(config_dir(), 'roleopt-state')


def state_path(sid: str) -> str:
    d = state_dir()
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, f'{sid}.json')


def config_dir() -> str:
    """The Claude Code config folder: the one place that honours CLAUDE_CONFIG_DIR."""
    return os.environ.get('CLAUDE_CONFIG_DIR') or os.path.expanduser('~/.claude')


def profile_path() -> str:
    return os.path.join(config_dir(), 'ceo-trio', 'LOCAL.md')


def profile_block(text: str) -> tuple[Json | None, str]:
    """The values block of LOCAL.md: the first json fence under the fixed heading.

    Returns (values, '') or (None, why); why is 'no block' when the heading is absent.
    """
    lines = text.splitlines()
    start = next((i for i, ln in enumerate(lines)
                  if ln.lstrip().startswith('#') and ln.strip().lstrip('#').strip() == PROFILE_HEADING), None)
    if start is None:
        return None, 'no block'
    level = len(lines[start].strip()) - len(lines[start].strip().lstrip('#'))
    body: list[str] = []
    state = 'seek'  # seek -> in -> done
    for ln in lines[start + 1:]:
        t = ln.strip()
        if state == 'seek' and t.startswith('#') and len(t) - len(t.lstrip('#')) <= level:
            break  # the next heading of this level or above ends the section
        if state == 'seek' and t.lower() == '```json':
            state = 'in'
        elif state == 'in' and t == '```':
            state = 'done'
            break
        elif state == 'in':
            body.append(ln)
    if state != 'done' or not any(x.strip() for x in body):
        return None, f'the "{PROFILE_HEADING}" section has no complete json block'
    try:
        o: Any = json.loads('\n'.join(body))
    except ValueError as e:
        return None, f'the json block of the installation profile does not parse ({e})'
    if not isinstance(o, dict):
        return None, 'the json block of the installation profile is not an object'
    return cast(Json, o), ''


def _posint(v: Any) -> bool:
    return isinstance(v, int) and not isinstance(v, bool) and v > 0


def _unset(v: Any) -> bool:
    """A missing key, or a placeholder such as "<tokens, set after a live run>": not set, not wrong."""
    return v is None or (isinstance(v, str) and v.startswith('<') and v.endswith('>'))


def capacity(cfg: Json, role: str) -> tuple[int, int, str, str | None, str | None]:
    """(window tokens, compaction point in %, source, fault, note) for a role's window.

    The profile wins when it gives the seat's values; otherwise the project's own numbers apply
    (source 'legacy'). A fault is set when the profile was expected and could not be used: the
    numbers returned are then the legacy ones, and the caller says so.
    """
    window = int(cfg.get('usable_tokens') or LEGACY_USABLE)
    at = int(cfg.get('compacts_at') or LEGACY_COMPACTS_AT)
    legacy = (window, at, 'legacy')
    seat = seat_of(role)
    if seat is None:
        return (*legacy, None, None)
    path = profile_path()
    try:
        with open(path, 'rb') as f:
            text = f.read().decode('utf-8')
    except FileNotFoundError:
        text = None
    except (OSError, ValueError) as e:
        return (*legacy, f'the installation profile cannot be read ({type(e).__name__})', None)
    expected = not cfg.get('usable_tokens')  # a project with no number of its own relies on the profile
    if text is None:
        why = 'the installation profile is missing'
        return (*legacy, why if expected else None, None)
    values, why = profile_block(text)
    if values is None:
        if why == 'no block':
            return (*legacy, 'the installation profile has no values block' if expected else None, None)
        return (*legacy, why, None)
    seats: Any = values.get('seats')
    entry: Any = cast(Json, seats).get(seat) if isinstance(seats, dict) else None
    if not isinstance(entry, dict):
        return (*legacy, f'the installation profile has no values for the {seat} seat', None)
    entry = cast(Json, entry)
    win: Any = entry.get('context_window')
    if _unset(win):
        return (*legacy, None, 'profile value not set')
    if not _posint(win):
        return (*legacy, f'the {seat} seat has no valid context_window in the installation profile', None)
    ac: Any = entry.get('autocompact')
    if _unset(ac):
        return win, at, 'profile', None, None
    if not _posint(ac) or ac > win:
        return (*legacy, f'the {seat} seat has an invalid autocompact in the installation profile', None)
    return win, ac * 100 // win, 'profile', None, None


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


def fault_line(role: str, why: str, going_on: str) -> str:
    return (f'[roleopt {role}] context monitoring failed: {why}. {going_on} Work continues. '
            'This is the gauge, which only watches; it is not an authority guard. Tell the owner.')


def note_fault(st: Json, role: str, sig: str, why: str, going_on: str, say: bool = True) -> str | None:
    """Keep a fault in the state; return its context line once per fault per session."""
    st['last_fault'] = {'at': time.time(), 'why': why[:WHY_MAX]}
    if st.get('fault_sig') == sig or not say:
        return None
    st['fault_sig'] = sig
    return fault_line(role, why[:WHY_MAX], going_on)


def seen_now(st: Json, mode: str) -> None:
    """Note that this hook ran. A `seen` of the wrong type (a damaged state file) is replaced, not trusted."""
    if not isinstance(st.get('seen'), dict):
        st['seen'] = {}
    st['seen'][mode] = time.time()


def report_fault(mode: str, hook: Json, exc: Exception) -> str | None:
    """A fault the gauge caught: record it, and say it once, in a window that is a role. Never raises."""
    try:
        sid = str(hook.get('session_id') or '')
        if not sid or hook.get('agent_id') or not isinstance(project_config(hook).get('roles'), dict):
            return None
        why = f'{type(exc).__name__}: {exc}'
        words = str(hook.get('prompt') or '').split() if mode == 'prompt' else []
        from_prompt = words[0][1:] if words and words[0].startswith('/') else ''
        try:
            path = state_path(sid)
            role = str(read_json(path).get('role') or from_prompt)
        except Exception:  # the state folder cannot be made: the role can still be known from the prompt
            path, role = '', from_prompt
        if not role or not isinstance(cast(Json, project_config(hook).get('roles')).get(role), dict):
            return None
        line = fault_line(role, why[:WHY_MAX], 'Context is not being watched in this window.')
        try:
            if not path:
                raise OSError('no state folder')
            with Lock(path + '.lock') as held:
                if not held:
                    raise OSError('state busy')  # never write through a lock that was not taken: say it only
                st = read_json(path)
                st['role'] = st.get('role') or role
                seen_now(st, mode)  # so `status` shows the fault, not "no hook ran"
                said = note_fault(st, role, f'exc:{type(exc).__name__}', why,
                                  'Context is not being watched in this window.', say=mode != 'pre-compact')
                write_json(path, st)
                return said
        except Exception:
            pass
        # the state is unusable: say it, since it cannot be remembered (never in pre-compact)
        return line if mode != 'pre-compact' else None
    except Exception:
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
    seen_now(st, mode)
    line = int(spec.get('hand_off_at') or 60)
    oldtonew = str(spec.get('oldtonew') or f'{role}-oldtonew')
    head = f'[roleopt {role}]'

    if mode == 'pre-compact':  # plain stdout: the summary's brief
        write_json(path, st)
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
        write_json(path, st)  # keeps the note that this hook ran
        return None
    window, compacts_at, source, why, note = capacity(cfg, role)
    pct = min(100, used * 100 // max(1, window))
    st['pct'] = pct
    st['reading'] = {'used': used, 'at': time.time()}
    st['capacity'] = {'window': window, 'compacts_at': compacts_at, 'source': source}
    if note:
        st['capacity']['note'] = note  # not a fault: `status` shows it
    text = None
    ftext = None
    if why:
        ftext = note_fault(st, role, f'cap:{why}', why,
                          f'It is using the legacy numbers (window {window} tokens) meanwhile.')
    else:
        st.pop('fault_sig', None)
    fired = [str(x) for x in cast(list[Any], st.get('fired') or [])]
    if st.get('handed_off'):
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
    return '\n'.join(t for t in (ftext, text) if t) or None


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
        retire = '--retire' in args
        if retire:  # handed to a new window: this one never boots the role again
            st['role'] = None
        write_json(path, st)
    msg = f'roleopt: session {sid[:8]} marked handed off' + (' and retired' if retire else '')
    if not st.get('role') and not retire:  # seen live: this shell's ROLEOPT_STATE_DIR was not the hooks'
        msg += (f' in {path}, but that state holds no role for the session: is this the folder the hooks '
                'use (ROLEOPT_STATE_DIR, CLAUDE_CONFIG_DIR)? The window will not boot again after its compaction.')
    print(msg)
    return 0


def status(args: list[str]) -> int:
    """One line about this session's gauge; exit 1 when it is unhealthy (or has nothing to show)."""
    sid = os.environ.get('CLAUDE_CODE_SESSION_ID') or ''
    given = next((a for a in args if not a.startswith('--')), '')
    if not sid and given:
        d = state_dir()
        hits = sorted(n for n in (os.listdir(d) if os.path.isdir(d) else []) if n.startswith(given)
                      and n.endswith('.json') and len(n) > len(given) + 5)
        sid = hits[0][:-5] if hits else ''
    if not sid:
        print('roleopt status: UNHEALTHY no session id (run it from the role window\'s own shell)')
        return 1
    st = read_json(state_path(sid))
    seen: Any = st.get('seen')
    now = time.time()

    def ago(t: Any) -> str:
        return f'{max(0, int(now - float(t)))}s ago' if isinstance(t, (int, float)) else 'never'

    if not isinstance(seen, dict) or not seen:
        print(f'roleopt status: UNHEALTHY session {sid[:8]}: no hook has run for this session; '
              'the hooks are not installed or this window is no role')
        return 1
    seen = cast(Json, seen)
    modes = ', '.join(f'{m} {ago(t)}' for m, t in sorted(seen.items()))
    rd: Any = st.get('reading')
    cap: Any = st.get('capacity')
    ft: Any = st.get('last_fault')
    reading = (f'last reading {cast(Json, rd).get("used")} tokens {ago(cast(Json, rd).get("at"))}'
               if isinstance(rd, dict) else 'no reading yet')
    capacity_s = (f'capacity {cast(Json, cap).get("window")} tokens from {cast(Json, cap).get("source")}'
                  + (f' ({cast(Json, cap).get("note")})' if isinstance(cap, dict) and cast(Json, cap).get('note') else '')
                  if isinstance(cap, dict) else 'capacity not yet known')
    bad: list[str] = []
    if 'prompt' not in seen:
        bad.append('no prompt hook seen: the hooks are not installed')
    fault_s = 'no fault'
    if isinstance(ft, dict):
        f = cast(Json, ft)
        fault_s = f'last fault {ago(f.get("at"))}: {f.get("why")}'
        newer = isinstance(rd, dict) and float(cast(Json, rd).get('at') or 0) > float(f.get('at') or 0)
        if not newer or st.get('fault_sig'):
            bad.append('a fault is unresolved')
    print(f'roleopt status: {"UNHEALTHY " + "; ".join(bad) if bad else "OK"} | session {sid[:8]} '
          f'role {st.get("role")} | hooks {modes} | {reading} | {capacity_s} | {fault_s}')
    return 1 if bad else 0


def main(argv: list[str]) -> int:
    mode = argv[1] if len(argv) > 1 else ''
    try:
        return _main(mode, argv)
    except Exception as e:  # cannot even report: exit 1 (never 2, which would reject the prompt)
        print(f'roleopt gauge failed: {type(e).__name__}: {e}', file=sys.stderr)
        return 1


def _main(mode: str, argv: list[str]) -> int:
    if mode == 'handed-off':
        return handed_off(argv[2:])
    if mode == 'status':
        return status(argv[2:])
    if mode not in EVENT and mode != 'pre-compact':
        return 0
    try:
        hook: Any = json.loads(sys.stdin.buffer.read().decode('utf-8') or '{}')
    except ValueError:
        return 0  # input that is not JSON is not the gauge's fault
    try:
        text = run(mode, cast(Json, hook)) if isinstance(hook, dict) else None
    except Exception as e:  # never fail a prompt, a tool call or a compaction: say so once, go on
        text = report_fault(mode, cast(Json, hook), e) if isinstance(hook, dict) else None
        if mode == 'pre-compact':
            text = None  # its stdout would become the summary's instructions
    if text and mode == 'pre-compact':
        sys.stdout.write(text)
    elif text:
        out = {'hookSpecificOutput': {'hookEventName': EVENT[mode], 'additionalContext': text}}
        sys.stdout.write(json.dumps(out))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
