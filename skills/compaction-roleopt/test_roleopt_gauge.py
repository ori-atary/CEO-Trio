"""roleopt_gauge's tests: each run is a subprocess fed the hook's JSON, as Claude Code runs it.

    <full-path python> -m pytest test_roleopt_gauge.py -q
"""
from __future__ import annotations

import json
import os
import subprocess
import time
import sys
from pathlib import Path
from typing import Any

import pytest

SCRIPT = str(Path(__file__).resolve().parent / 'roleopt_gauge.py')
USABLE = 967_000


def tokens(pct: float) -> int:
    return int(pct * USABLE / 100) + 1


def asst(used: int, sidechain: bool = False) -> str:
    usage = {'input_tokens': 3, 'cache_read_input_tokens': used - 3}
    return json.dumps({'type': 'assistant', 'isSidechain': sidechain, 'message': {'usage': usage}})


BOUNDARY = json.dumps({'type': 'system', 'subtype': 'compact_boundary'})


class G:
    def __init__(self, tmp: Path) -> None:
        (tmp / 'proj' / '.claude').mkdir(parents=True)
        cfg = {'usable_tokens': USABLE,
               'roles': {'demo-tl': {'hand_off_at': 60, 'oldtonew': 'demo-tl-oldtonew'}}}
        (tmp / 'proj' / '.claude' / 'roleopt.json').write_text(json.dumps(cfg), 'utf-8')
        self.tmp, self.transcript = tmp, tmp / 't.jsonl'
        self.env = dict(os.environ, CLAUDE_PROJECT_DIR=str(tmp / 'proj'),
                        ROLEOPT_STATE_DIR=str(tmp / 'state'), PYTHONIOENCODING='utf-8',
                        CLAUDE_CONFIG_DIR=str(tmp / 'no-profile'))  # never the machine's own profile
        self.env.pop('CLAUDE_CODE_SESSION_ID', None)

    def call(self, mode: str, sid: str, used: int | None = None, **more: Any) -> tuple[int, str]:
        if used is not None:
            self.transcript.write_text(asst(used) + '\n', 'utf-8')
        hook = {'session_id': sid, 'transcript_path': str(self.transcript), **more}
        r = subprocess.run([sys.executable, SCRIPT, mode], input=json.dumps(hook).encode(),
                           capture_output=True, env=self.env, timeout=60, check=False)
        out = r.stdout.decode('utf-8')
        if out.startswith('{'):
            out = json.loads(out)['hookSpecificOutput']['additionalContext']
        return r.returncode, out

    def said(self, mode: str, sid: str, used: int | None = None, **more: Any) -> str:
        code, out = self.call(mode, sid, used, **more)
        assert code == 0
        return out

    def cli(self, *args: str, sid: str) -> int:
        return subprocess.run([sys.executable, SCRIPT, *args], capture_output=True,
                              env=dict(self.env, CLAUDE_CODE_SESSION_ID=sid), check=False).returncode

    def state(self, sid: str) -> dict[str, Any]:
        p = self.tmp / 'state' / f'{sid}.json'
        return json.loads(p.read_text('utf-8')) if p.exists() else {}


@pytest.fixture
def g(tmp_path: Path) -> G:
    return G(tmp_path)


def test_only_a_role_window_hears_anything(g: G) -> None:
    assert g.said('prompt', 'N', tokens(70), prompt='hello /demo-tl') == ''
    assert g.said('post-tool', 'N', tokens(90)) == ''
    assert g.said('pre-compact', 'N') == ''
    assert g.said('session-start', 'N', source='compact') == ''


def test_the_role_comes_from_the_first_typed_word(g: G) -> None:
    g.said('prompt', 'R', tokens(5), prompt='/demo-tlx')
    assert 'role' not in g.state('R')
    g.said('prompt', 'R', tokens(5), prompt='/demo-tl resume')
    assert g.state('R')['role'] == 'demo-tl'


def test_the_lines_then_the_hand_over_command(g: G) -> None:
    g.said('prompt', 'L', tokens(5), prompt='/demo-tl')
    assert g.said('post-tool', 'L', tokens(54)) == ''
    assert 'Start no long step' in g.said('post-tool', 'L', tokens(56))
    assert g.said('post-tool', 'L', tokens(57)) == '', 'said once'
    line = g.said('post-tool', 'L', tokens(60))
    assert 'run /demo-tl-oldtonew in place' in line
    assert f'{sys.executable.replace(os.sep, "/")} ' in line, 'full-path interpreter, unquoted'
    assert g.said('post-tool', 'L', tokens(61)) == '', 'repeats every 2 points'
    assert 'hand-over line' in g.said('post-tool', 'L', tokens(62))
    assert 'hand-over line' in g.said('prompt', 'L', tokens(62), prompt='go on'), 'every prompt'


def test_a_sidechain_reply_and_a_sub_agent_call_are_not_the_window(g: G) -> None:
    g.said('prompt', 'S', tokens(5), prompt='/demo-tl')
    g.transcript.write_text(asst(tokens(10)) + '\n' + asst(tokens(90), sidechain=True) + '\n')
    assert g.said('post-tool', 'S') == ''
    assert g.said('post-tool', 'S', tokens(90), agent_id='a1') == ''


def test_the_full_cycle_hand_over_pointer_summary_re_boot(g: G) -> None:
    g.said('prompt', 'C', tokens(5), prompt='/demo-tl')
    assert g.said('pre-compact', 'C', tokens(61)) == '', 'no hand-over yet: full summary'
    assert g.cli('handed-off', 'C', sid='C') == 0
    assert g.said('post-tool', 'C', tokens(63)) == '', 'handed off: quiet'
    brief = g.said('pre-compact', 'C')
    assert 'under 25 lines' in brief and not brief.startswith('{'), 'plain stdout'
    g.transcript.write_text(asst(tokens(64)) + '\n' + BOUNDARY + '\n')
    text = g.said('session-start', 'C', source='compact')
    assert 'Invoke the demo-tl skill' in text
    assert 'newest hand-over is the record' in text
    assert g.state('C')['handed_off'] is False
    assert g.said('post-tool', 'C') == '', 'the figure before the boundary is stale'
    assert 'hand-over line' in g.said('post-tool', 'C', tokens(60)), 'a new cycle'


def test_a_compaction_before_the_hand_over_reconciles(g: G) -> None:
    g.said('prompt', 'E', tokens(5), prompt='/demo-tl')
    assert 'reconcile with reality' in g.said('session-start', 'E', source='compact')


def test_no_compaction_after_the_hand_over_is_said_once(g: G) -> None:
    g.said('prompt', 'A', tokens(5), prompt='/demo-tl')
    assert g.cli('handed-off', 'A', sid='A') == 0
    assert g.said('post-tool', 'A', tokens(67)) == ''
    assert '--autocompact' in g.said('post-tool', 'A', tokens(68))
    assert g.said('post-tool', 'A', tokens(75)) == ''


def test_handed_off_refuses_another_sessions_id_and_retire_clears_the_role(g: G) -> None:
    g.said('prompt', 'T', tokens(5), prompt='/demo-tl')
    assert g.cli('handed-off', 'X', sid='T') == 2
    assert g.cli('handed-off', 'T', '--retire', sid='T') == 0
    assert g.state('T')['role'] is None
    assert g.said('session-start', 'T', source='compact') == ''


def test_bad_input_and_a_missing_config_are_silent(g: G) -> None:
    r = subprocess.run([sys.executable, SCRIPT, 'post-tool'], input=b'not json',
                       capture_output=True, env=g.env, check=False)
    assert (r.returncode, r.stdout) == (0, b'')
    g.env['CLAUDE_PROJECT_DIR'] = str(g.tmp / 'nowhere')
    assert g.call('prompt', 'M', tokens(90), prompt='/demo-tl') == (0, '')


def test_a_held_state_lock_skips_one_reading_and_a_dead_one_is_taken_over(g: G) -> None:
    g.said('prompt', 'K', tokens(5), prompt='/demo-tl')
    lock = g.tmp / 'state' / 'K.json.lock'
    lock.write_text('1')
    assert g.said('post-tool', 'K', tokens(61)) == '', 'another run holds the state: never race it'
    old = time.time() - 120
    os.utime(lock, (old, old))
    assert 'hand-over line' in g.said('post-tool', 'K', tokens(61))
    assert not lock.exists()
