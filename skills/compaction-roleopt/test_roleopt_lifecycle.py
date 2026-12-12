"""Simulated lifecycle tests: the real gauge script, driven through whole cycles by a test that plays the harness.

No Claude Code process runs. The test writes the transcript, sends each hook its JSON in the order the harness
would, and applies the compaction itself. That makes these *simulated* tests in the sense of
`docs/persistence-verification.md`; what the harness really does is only in its observed-live rows.

    <full-path python> -m pytest test_roleopt_lifecycle.py -q
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

from test_roleopt_gauge import BOUNDARY, SCRIPT, G, asst, tokens


@pytest.fixture
def g(tmp_path: Path) -> G:
    return G(tmp_path)


def seat_file(g: G) -> dict[str, object]:
    return json.loads((g.tmp / 'proj' / '.claude' / 'trio' / 'seats' / 'tl.json').read_text('utf-8'))


def compact(g: G, sid: str, after: int) -> str:
    """The harness's compaction: PreCompact, then the transcript ends in a boundary, then SessionStart(compact)."""
    g.said('pre-compact', sid)
    g.transcript.write_text(asst(after) + '\n' + BOUNDARY + '\n')
    return g.said('session-start', sid, source='compact')


def test_two_cycles_in_one_window_each_with_its_own_hand_over(g: G) -> None:
    g.said('prompt', 'W', tokens(5), prompt='/demo-tl')
    for _ in range(2):
        assert 'Start no long step' in g.said('post-tool', 'W', tokens(56))
        assert 'hand-over line' in g.said('post-tool', 'W', tokens(60))
        assert g.cli('handed-off', 'W', sid='W') == 0
        assert 'under 25 lines' in g.said('pre-compact', 'W')
        assert 'newest hand-over is the record' in compact(g, 'W', tokens(8))
        assert g.said('post-tool', 'W', tokens(20)) == ''
        st = g.state('W')
        assert (st['role'], st['handed_off'], st['fired']) == ('demo-tl', False, [])


def test_a_compaction_before_the_planned_hand_over_gets_the_default_summary_and_a_reconcile_line(g: G) -> None:
    g.said('prompt', 'U', tokens(5), prompt='/demo-tl')
    assert 'hand-over line' in g.said('post-tool', 'U', tokens(61))  # the line was said, the role did not run it
    assert g.said('pre-compact', 'U') == '', 'no hand-over: Claude Code writes its default, full summary'
    line = compact(g, 'U', tokens(9))
    assert 'No hand-over was written before this compaction: reconcile with reality first.' in line
    assert 'Invoke the demo-tl skill' in line
    st = g.state('U')
    assert (st['handed_off'], st['fired'], st['pct']) == (False, [], None), 'the old cycle is closed'
    assert 'Start no long step' in g.said('post-tool', 'U', tokens(56)), 'and a new one can begin'


def test_the_re_boot_line_comes_only_after_a_compaction_never_after_a_resume_or_a_start(g: G) -> None:
    g.said('prompt', 'B', tokens(5), prompt='/demo-tl')
    for source in ('startup', 'resume', 'clear'):
        assert g.said('session-start', 'B', source=source) == ''
    assert 'boot again in place now' in g.said('session-start', 'B', source='compact')


def test_a_re_boot_after_a_retire_says_nothing(g: G) -> None:
    g.said('prompt', 'Q', tokens(5), prompt='/demo-tl')
    assert g.cli('handed-off', 'Q', '--retire', sid='Q') == 0
    assert compact(g, 'Q', tokens(8)) == '', 'handed to a new window: this one never boots the role again'


def test_what_the_role_keeps_in_its_state_file_survives_a_whole_cycle(g: G) -> None:
    """The gauge owns a few keys and must not drop the others (pending messages, a step in flight)."""
    g.said('prompt', 'P', tokens(5), prompt='/demo-tl')
    st = g.state('P')
    st['pending'] = [{'id': 'm1', 'to': 'cto', 'text': 'merge done', 'acked': False}]
    st['step'] = 'review of lane X'
    (g.tmp / 'state' / 'P.json').write_text(json.dumps(st), 'utf-8')
    g.said('post-tool', 'P', tokens(61))
    assert g.cli('handed-off', 'P', sid='P') == 0
    compact(g, 'P', tokens(8))
    g.said('prompt', 'P', tokens(8), prompt='go on')
    after = g.state('P')
    assert after['pending'] == st['pending'] and after['step'] == st['step']


def test_a_state_file_that_is_not_json_is_a_window_that_is_no_role_until_the_next_role_prompt(g: G) -> None:
    g.said('prompt', 'X', tokens(5), prompt='/demo-tl')
    (g.tmp / 'state' / 'X.json').write_text('{"role": "demo-tl", "fired": [', 'utf-8')  # cut off mid-write
    assert g.call('post-tool', 'X', tokens(61)) == (0, ''), 'never fails the tool call; the window is not watched'
    assert g.said('session-start', 'X', source='compact') == '', 'and gets no re-boot line (a known limit)'
    assert 'hand-over line' in g.said('prompt', 'X', tokens(61), prompt='/demo-tl'), 'the role prompt heals it'


def test_a_deleted_state_file_is_the_same_as_a_corrupt_one(g: G) -> None:
    g.said('prompt', 'D', tokens(5), prompt='/demo-tl')
    (g.tmp / 'state' / 'D.json').unlink()
    assert g.call('post-tool', 'D', tokens(61)) == (0, '')
    assert g.said('prompt', 'D', tokens(61), prompt='/demo-tl').count('hand-over line') == 1


@pytest.mark.parametrize('field, value', [('nag', 'x'), ('seen', 'x'), ('fired', 7), ('reading', 'x')])
def test_a_state_file_with_a_wrong_type_never_fails_the_hook_and_says_so_at_most_once(
        g: G, field: str, value: object) -> None:
    g.said('prompt', 'Y', tokens(5), prompt='/demo-tl')
    st = g.state('Y')
    st[field] = value
    st['handed_off'] = False
    (g.tmp / 'state' / 'Y.json').write_text(json.dumps(st), 'utf-8')
    outs = [g.call('post-tool', 'Y', tokens(61)) for _ in range(3)]
    assert all(code == 0 for code, _ in outs), 'exit 0 always: a failure here must not reject anything'
    said = [text for _, text in outs if 'context monitoring failed' in text]
    assert len(said) <= 1, 'one line per fault per session'
    assert all('not an authority guard' in t for t in said)


def test_a_state_from_an_older_session_does_not_leak_into_a_new_one(g: G) -> None:
    g.said('prompt', 'OLD', tokens(5), prompt='/demo-tl')
    assert g.cli('handed-off', 'OLD', sid='OLD') == 0
    assert g.said('post-tool', 'NEW', tokens(61)) == '', 'a new session id is no role until it types the command'
    assert g.state('NEW') == {}
    assert 'hand-over line' in g.said('prompt', 'NEW', tokens(61), prompt='/demo-tl')


def test_the_seat_generation_is_unchanged_by_an_in_place_re_boot_and_raised_by_a_new_window(g: G) -> None:
    g.said('prompt', 'G1', tokens(5), prompt='/demo-tl')
    assert seat_file(g)['generation'] == 1
    g.said('post-tool', 'G1', tokens(61))
    assert g.cli('handed-off', 'G1', sid='G1') == 0
    compact(g, 'G1', tokens(8))
    g.said('prompt', 'G1', tokens(8), prompt='/demo-tl')  # the boot, typed again in the same window
    assert (seat_file(g)['session_id'], seat_file(g)['generation']) == ('G1', 1)
    g.said('prompt', 'G2', tokens(5), prompt='/demo-tl')  # a new window
    assert (seat_file(g)['session_id'], seat_file(g)['generation']) == ('G2', 2)


def test_a_sub_agent_inside_the_cycle_changes_nothing(g: G) -> None:
    g.said('prompt', 'Z', tokens(5), prompt='/demo-tl')
    assert g.said('post-tool', 'Z', tokens(61), agent_id='a1') == ''
    assert g.said('session-start', 'Z', source='compact', agent_id='a1') == ''
    assert g.state('Z').get('fired') in (None, []) and not g.state('Z').get('handed_off')


def test_handed_off_in_another_state_folder_than_the_hooks_says_so_and_does_not_crash(g: G) -> None:
    """Seen live (2026-12-11): the hooks had ROLEOPT_STATE_DIR, the role's shell did not, and the command died."""
    g.said('prompt', 'V', tokens(5), prompt='/demo-tl')
    env = dict(g.env, CLAUDE_CODE_SESSION_ID='V')
    env['ROLEOPT_STATE_DIR'] = str(g.tmp / 'elsewhere')
    r = subprocess.run([sys.executable, SCRIPT, 'handed-off', 'V'], capture_output=True, env=env, check=False)
    out = r.stdout.decode('utf-8')
    assert r.returncode == 0 and 'holds no role' in out and 'KeyError' not in r.stderr.decode('utf-8')
    assert not g.state('V').get('handed_off'), 'the hooks\' own state was not touched'


def test_the_hand_over_command_names_this_interpreter_and_the_session(g: G) -> None:
    g.said('prompt', 'H', tokens(5), prompt='/demo-tl')
    line = g.said('post-tool', 'H', tokens(61))
    assert f'handed-off H' in line and sys.executable.replace('\\', '/') in line
