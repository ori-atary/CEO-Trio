"""Differential test: the gauge before the profile and failure work against the gauge now.

The base is the gauge as of commit BASE, read with `git show`. Both run the same hook inputs, in
their own state folders, with no profile value for the window: every output byte, every exit code
and every key the base gauge kept in its state must be the same. Only the new keys may differ.

    <full-path python> -m pytest test_roleopt_differential.py -q
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest

HERE = Path(__file__).resolve().parent
HEAD = HERE / 'roleopt_gauge.py'
BASE = '7fae2b2'
BASE_PATH = 'skills/compaction-roleopt/roleopt_gauge.py'
USABLE = 967_000
NEW_KEYS = {'seen', 'reading', 'capacity', 'last_fault', 'fault_sig'}
VOLATILE = {'handed_off_at'}


def base_script(tmp: Path) -> Path:
    r = subprocess.run(['git', '-C', str(HERE), 'show', f'{BASE}:{BASE_PATH}'], capture_output=True, check=False)
    if r.returncode:
        pytest.skip(f'differential test skipped: base commit {BASE} is not in this clone (no git history); fetch it to run')
    p = tmp / 'base' / 'roleopt_gauge.py'
    p.parent.mkdir()
    p.write_bytes(r.stdout)
    return p


def tokens(pct: float) -> int:
    return int(pct * USABLE / 100) + 1


def asst(used: int, side: bool = False) -> str:
    usage = {'input_tokens': 3, 'cache_read_input_tokens': used - 3}
    return json.dumps({'type': 'assistant', 'isSidechain': side, 'message': {'usage': usage}})


BOUNDARY = json.dumps({'type': 'system', 'subtype': 'compact_boundary'})


class Side:
    def __init__(self, tmp: Path, name: str, script: Path, cfg: dict[str, Any], prose: bool) -> None:
        self.root = tmp / name
        (self.root / 'proj' / '.claude').mkdir(parents=True)
        (self.root / 'proj' / '.claude' / 'roleopt.json').write_text(json.dumps(cfg), 'utf-8')
        cfgdir = self.root / 'cfg'
        if prose:  # the machine today: prose notes with no values block
            (cfgdir / 'ceo-trio').mkdir(parents=True)
            (cfgdir / 'ceo-trio' / 'LOCAL.md').write_text('# Local\n\nPrivate notes. No block.\n', 'utf-8')
        self.script = script
        self.transcript = self.root / 't.jsonl'
        self.env = dict(os.environ, CLAUDE_PROJECT_DIR=str(self.root / 'proj'),
                        ROLEOPT_STATE_DIR=str(self.root / 'state'), CLAUDE_CONFIG_DIR=str(cfgdir),
                        PYTHONIOENCODING='utf-8')
        self.env.pop('CLAUDE_CODE_SESSION_ID', None)

    def run(self, step: dict[str, Any]) -> tuple[int, str]:
        if 'transcript' in step:
            self.transcript.write_text('\n'.join(step['transcript']) + '\n', 'utf-8')
        if step.get('no_transcript'):
            self.transcript.unlink(missing_ok=True)
        hook = {'session_id': step.get('sid', 'S'), 'transcript_path': str(self.transcript), **step.get('hook', {})}
        if step['mode'] == 'handed-off':
            r = subprocess.run([sys.executable, str(self.script), 'handed-off', *step['args']],
                               capture_output=True, env=dict(self.env, CLAUDE_CODE_SESSION_ID=step['sid']),
                               check=False)
        else:
            raw = step.get('stdin', json.dumps(hook).encode())
            r = subprocess.run([sys.executable, str(self.script), step['mode']], input=raw,
                               capture_output=True, env=self.env, check=False, timeout=60)
        shown = r.stdout.decode('utf-8') + '|' + r.stderr.decode('utf-8')
        return r.returncode, shown.replace(str(self.script).replace(os.sep, '/'), '<GAUGE>')

    def seats(self) -> dict[str, Any]:
        # the base gauge (BASE) keeps its seats in the old folder, the gauge now in the one named for the project;
        # both are read, so the test holds on either side of the ATRIO rename
        out: dict[str, Any] = {}
        for d in (self.root / 'proj' / '.claude' / 'trio' / 'seats',  # rename:keep
                  self.root / 'proj' / '.claude' / 'atrio' / 'seats'):
            for p in sorted(d.iterdir()) if d.exists() else []:
                out[p.name] = {k: v for k, v in json.loads(p.read_text('utf-8')).items() if k != 'claimed_at'} \
                    if p.suffix == '.json' else p.read_text('utf-8')
        return out

    def states(self) -> dict[str, Any]:
        d = self.root / 'state'
        out: dict[str, Any] = {}
        for p in sorted(d.glob('*.json')) if d.exists() else []:
            out[p.name] = json.loads(p.read_text('utf-8'))
        return out


def s(mode: str, used: int | None = None, **kw: Any) -> dict[str, Any]:
    step: dict[str, Any] = {'mode': mode, **kw}
    if used is not None:
        step['transcript'] = [asst(used)]
    return step


ROLE = {'prompt': '/demo-tl'}
CFG = {'usable_tokens': USABLE, 'compacts_at': 65,
       'roles': {'demo-tl': {'hand_off_at': 60, 'oldtonew': 'demo-tl-oldtonew'},
                 'demo-cto': {'hand_off_at': 50}, 'other': {'hand_off_at': 60}}}

SCRIPTS: dict[str, list[dict[str, Any]]] = {
    'the full cycle': [
        s('prompt', tokens(5), hook=ROLE), s('post-tool', tokens(40)), s('post-tool', tokens(56)),
        s('post-tool', tokens(56)), s('post-tool', tokens(61)), s('prompt', tokens(61), hook=ROLE),
        s('post-tool', tokens(64)), s('post-tool', tokens(66)),
        s('pre-compact'), {'mode': 'handed-off', 'sid': 'S', 'args': ['S']},
        s('pre-compact'), s('post-tool', tokens(66)), s('post-tool', tokens(69)),
        s('session-start', hook={'source': 'compact'}), s('post-tool', tokens(10)),
        s('session-start', hook={'source': 'startup'})],
    'a jump past the line, then a compaction before any hand-over': [
        s('prompt', tokens(1), hook=ROLE), s('post-tool', tokens(75)), s('pre-compact'),
        s('session-start', hook={'source': 'compact'}),
        s('post-tool', None, transcript=[asst(tokens(70)), BOUNDARY])],
    'not a role window, a sub-agent, a sidechain and bad input': [
        s('prompt', tokens(90), hook={'prompt': 'hello /demo-tl'}), s('post-tool', tokens(90)),
        s('pre-compact'), s('session-start', hook={'source': 'compact'}),
        s('prompt', tokens(1), hook=ROLE),
        s('post-tool', tokens(90), hook={'agent_id': 'a1'}),
        s('post-tool', None, transcript=[asst(tokens(10)), asst(tokens(95), True)]),
        s('post-tool', None, stdin=b'not json'), s('post-tool', None, stdin=b'[1]'),
        s('post-tool', None, stdin=b''), s('bogus'), {'mode': 'handed-off', 'sid': 'S', 'args': ['wrong']},
        s('post-tool', None, no_transcript=True)],
    'a seat role, a non-seat role and a retire': [
        s('prompt', tokens(61), hook={'prompt': '/demo-cto now'}, sid='C'), s('post-tool', tokens(52), sid='C'),
        s('prompt', tokens(58), hook={'prompt': '/other'}, sid='O'), s('post-tool', tokens(61), sid='O'),
        s('prompt', tokens(1), hook=ROLE, sid='R'), s('post-tool', tokens(61), sid='R'),
        {'mode': 'handed-off', 'sid': 'R', 'args': ['R', '--retire']},
        s('session-start', hook={'source': 'compact'}, sid='R')],
    'the config is missing or has no roles': [
        s('prompt', tokens(90), hook=ROLE, sid='X')],
}


@pytest.mark.parametrize('prose', [False, True], ids=['no-profile', 'prose-only-profile'])
@pytest.mark.parametrize('name', list(SCRIPTS))
def test_old_behaviour_is_unchanged_where_the_spec_does_not_change_it(tmp_path: Path, name: str, prose: bool) -> None:
    base = base_script(tmp_path)
    cfg = {'roles': {}} if name.startswith('the config') else CFG
    a = Side(tmp_path, 'a', base, cfg, prose)
    b = Side(tmp_path, 'b', HEAD, cfg, prose)
    for step in SCRIPTS[name]:
        ra, rb = a.run(step), b.run(step)
        assert ra == rb, f'{step["mode"]}: base {ra} != head {rb}'
    assert a.seats() == b.seats()
    sa, sb = a.states(), b.states()
    assert set(sa) == set(sb)
    for f, old in sa.items():
        new = {k: v for k, v in sb[f].items() if k not in NEW_KEYS}
        assert {k: v for k, v in old.items() if k not in VOLATILE} == \
               {k: v for k, v in new.items() if k not in VOLATILE}, f
    shutil.rmtree(tmp_path / 'a', ignore_errors=True)
