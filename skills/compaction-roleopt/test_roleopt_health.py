"""The gauge's capacity from the installation profile and its failure channels.

    <full-path python> -m pytest test_roleopt_health.py -q
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest

SCRIPT = str(Path(__file__).resolve().parent / 'roleopt_gauge.py')
HEADING = '## Values the tools read'


def asst(used: int) -> str:
    usage = {'input_tokens': 3, 'cache_read_input_tokens': used - 3}
    return json.dumps({'type': 'assistant', 'isSidechain': False, 'message': {'usage': usage}})


def values(window: int = 1_000_000, autocompact: int | None = 650_000, seat: str = 'tl') -> str:
    entry: dict[str, Any] = {'model': 'm', 'context_window': window}
    if autocompact is not None:
        entry['autocompact'] = autocompact
    return json.dumps({'python': 'p', 'seats': {seat: entry}}, indent=1)


def profile(block: str) -> str:
    return f'# Local profile\n\nProse about the machine.\n\n{HEADING}\n\nExplained.\n\n```json\n{block}\n```\n\nMore prose.\n'


class H:
    def __init__(self, tmp: Path, usable: int | None = 967_000) -> None:
        (tmp / 'proj' / '.claude').mkdir(parents=True)
        cfg: dict[str, Any] = {'roles': {'demo-tl': {'hand_off_at': 60, 'oldtonew': 'demo-tl-oldtonew'},
                                         'other': {'hand_off_at': 60}}}
        if usable:
            cfg['usable_tokens'] = usable
        (tmp / 'proj' / '.claude' / 'roleopt.json').write_text(json.dumps(cfg), 'utf-8')
        self.tmp, self.transcript = tmp, tmp / 't.jsonl'
        self.cfgdir = tmp / 'cfg'
        self.env = dict(os.environ, CLAUDE_PROJECT_DIR=str(tmp / 'proj'), ROLEOPT_STATE_DIR=str(tmp / 'state'),
                        CLAUDE_CONFIG_DIR=str(self.cfgdir), PYTHONIOENCODING='utf-8')
        self.env.pop('CLAUDE_CODE_SESSION_ID', None)

    def set_profile(self, text: str) -> None:
        (self.cfgdir / 'ceo-trio').mkdir(parents=True, exist_ok=True)
        (self.cfgdir / 'ceo-trio' / 'LOCAL.md').write_text(text, 'utf-8')

    def raw(self, mode: str, sid: str, used: int | None = None, **more: Any) -> subprocess.CompletedProcess[bytes]:
        if used is not None:
            self.transcript.write_text(asst(used) + '\n', 'utf-8')
        hook = {'session_id': sid, 'transcript_path': str(self.transcript), **more}
        return subprocess.run([sys.executable, SCRIPT, mode], input=json.dumps(hook).encode(),
                              capture_output=True, env=self.env, timeout=60, check=False)

    def said(self, mode: str, sid: str, used: int | None = None, **more: Any) -> str:
        r = self.raw(mode, sid, used, **more)
        assert r.returncode == 0, r.stderr
        out = r.stdout.decode('utf-8')
        return json.loads(out)['hookSpecificOutput']['additionalContext'] if out.startswith('{') else out

    def state(self, sid: str) -> dict[str, Any]:
        p = self.tmp / 'state' / f'{sid}.json'
        return json.loads(p.read_text('utf-8')) if p.exists() else {}

    def status(self, sid: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run([sys.executable, SCRIPT, 'status'], capture_output=True, text=True, check=False,
                              env=dict(self.env, CLAUDE_CODE_SESSION_ID=sid))


@pytest.fixture
def h(tmp_path: Path) -> H:
    return H(tmp_path)


def boot(h: H, sid: str = 'S') -> None:
    h.transcript.unlink(missing_ok=True)
    assert h.said('prompt', sid, None, prompt='/demo-tl') == ''  # no transcript: no reading yet


# ---- capacity ----

def test_the_profile_window_is_the_denominator(h: H) -> None:
    h.set_profile(profile(values(window=1_000_000)))
    boot(h)
    assert h.said('post-tool', 'S', 545_000) == ''  # 54.5 % of 1M; 56 % of the legacy 967000
    assert 'Start no long step' in h.said('post-tool', 'S', 551_000)
    st = h.state('S')
    assert st['capacity'] == {'window': 1_000_000, 'compacts_at': 65, 'source': 'profile'}
    assert 'hand-over line' in h.said('post-tool', 'S', 601_000)


def test_a_smaller_window_moves_every_line(h: H) -> None:
    h.set_profile(profile(values(window=500_000, autocompact=250_000)))
    boot(h)
    assert 'hand-over line' in h.said('post-tool', 'S', 301_000)
    assert h.state('S')['capacity']['compacts_at'] == 50


def test_the_compaction_point_comes_from_the_profile(h: H) -> None:
    h.set_profile(profile(values(autocompact=700_000)))
    boot(h)
    h.said('post-tool', 'S', 601_000)
    subprocess.run([sys.executable, SCRIPT, 'handed-off', 'S'], env=dict(h.env, CLAUDE_CODE_SESSION_ID='S'),
                   capture_output=True, check=False)
    assert h.said('post-tool', 'S', 710_000) == ''  # 71 %: under 70 + 3
    assert 'no compaction came' in h.said('post-tool', 'S', 731_000)


def test_no_autocompact_in_the_profile_keeps_the_project_point(h: H) -> None:
    h.set_profile(profile(values(autocompact=None)))
    boot(h)
    h.said('post-tool', 'S', 10)
    assert h.state('S')['capacity'] == {'window': 1_000_000, 'compacts_at': 65, 'source': 'profile'}


@pytest.mark.parametrize('prose', [None, '# Local\n\nOnly prose, no values block.\n'])
def test_legacy_numbers_run_unchanged_without_a_profile_value(h: H, prose: str | None) -> None:
    if prose:
        h.set_profile(prose)
    boot(h)
    assert 'Start no long step' in h.said('post-tool', 'S', 545_000)  # 56 % of 967000
    assert h.state('S')['pct'] == 56
    assert h.state('S')['capacity']['source'] == 'legacy'
    assert 'last_fault' not in h.state('S')


def test_a_role_key_without_a_seat_stays_legacy_even_with_a_profile(h: H) -> None:
    h.set_profile(profile(values(window=100_000)))
    assert h.said('prompt', 'O', 10, prompt='/other') == ''
    h.said('post-tool', 'O', 500_000)
    assert h.state('O')['capacity']['source'] == 'legacy'
    assert 'last_fault' not in h.state('O')


# ---- the block: found, missing, broken ----

@pytest.mark.parametrize('text, why', [
    (profile('{not json'), 'does not parse'),
    (profile('[1, 2]'), 'not an object'),
    (f'{HEADING}\n\nno fence here\n', 'no complete json block'),
    (f'{HEADING}\n\n```json\n{{"seats": {{}}}}\n', 'no complete json block'),
    (profile(json.dumps({'seats': {'cto': {'context_window': 5}}})), 'no values for the tl seat'),
    (profile(values(window=0)), 'no valid context_window'),
    (profile(values(window=True)), 'no valid context_window'),  # type: ignore[arg-type]
    (profile(values(autocompact=2_000_000)), 'invalid autocompact'),
])
def test_a_broken_block_is_a_visible_fault_and_work_goes_on_legacy(h: H, text: str, why: str) -> None:
    h.set_profile(text)
    boot(h)
    line = h.said('post-tool', 'S', 540_000)
    assert 'context monitoring failed' in line and why in line
    assert 'not an authority guard' in line and 'Work continues' in line
    assert h.state('S')['capacity']['source'] == 'legacy'
    assert why in h.state('S')['last_fault']['why']
    assert 'Start no long step' in line  # the legacy lines still work meanwhile


def test_a_fault_is_said_once_per_session_and_again_after_it_clears(h: H) -> None:
    h.set_profile(profile('{bad'))
    boot(h)
    assert 'monitoring failed' in h.said('post-tool', 'S', 100_000)
    assert h.said('post-tool', 'S', 100_000) == ''
    assert h.said('post-tool', 'S', 100_000) == ''
    h.set_profile(profile(values()))
    assert h.said('post-tool', 'S', 100_000) == ''
    assert 'fault_sig' not in h.state('S')
    h.set_profile(profile('{bad'))
    assert 'monitoring failed' in h.said('post-tool', 'S', 100_000)


def test_a_missing_profile_is_a_fault_only_for_a_project_without_a_number_of_its_own(tmp_path: Path) -> None:
    h = H(tmp_path, usable=None)
    boot(h)
    assert 'the installation profile is missing' in h.said('post-tool', 'S', 100_000)
    assert h.state('S')['capacity']['window'] == 967_000
    h.set_profile('# prose only\n')
    boot(h, 'S2')
    assert 'no values block' in h.said('post-tool', 'S2', 100_000)


def test_the_heading_level_and_a_later_heading_end_the_section(h: H) -> None:
    h.set_profile(f'{HEADING}\n\n## Other\n\n```json\n{values()}\n```\n')
    boot(h)
    assert 'no complete json block' in h.said('post-tool', 'S', 100_000)
    h.set_profile(f'### Values the tools read\r\n\r\n```json\r\n{values()}\r\n```\r\n')
    boot(h, 'T')
    assert h.said('post-tool', 'T', 100_000) == ''
    assert h.state('T')['capacity']['source'] == 'profile'


def test_config_dir_follows_the_environment_variable(h: H) -> None:
    other = h.tmp / 'other-cfg'
    (other / 'ceo-trio').mkdir(parents=True)
    (other / 'ceo-trio' / 'LOCAL.md').write_text(profile(values(window=2_000_000, autocompact=1_300_000)), 'utf-8')
    h.set_profile(profile(values(window=1_000_000)))
    h.env['CLAUDE_CONFIG_DIR'] = str(other)
    boot(h)
    h.said('post-tool', 'S', 10)
    assert h.state('S')['capacity']['window'] == 2_000_000


# ---- channel 1: a caught fault ----

def test_a_caught_fault_adds_one_line_once_and_exits_zero(h: H) -> None:
    boot(h)
    # break the reading: a config whose number cannot be parsed raises inside the gauge
    (h.tmp / 'proj' / '.claude' / 'roleopt.json').write_text(
        json.dumps({'usable_tokens': 'many', 'roles': {'demo-tl': {}}}), 'utf-8')
    r = h.raw('post-tool', 'S', 100_000)
    assert r.returncode == 0
    line = json.loads(r.stdout)['hookSpecificOutput']['additionalContext']
    assert 'context monitoring failed' in line and 'ValueError' in line
    assert 'Work continues' in line and 'not an authority guard' in line
    assert h.raw('post-tool', 'S', 100_000).stdout == b''  # once per fault per session
    assert 'ValueError' in h.state('S')['last_fault']['why']


def test_a_caught_fault_never_speaks_in_pre_compact_but_is_kept(h: H) -> None:
    boot(h)
    (h.tmp / 'proj' / '.claude' / 'roleopt.json').write_text(
        json.dumps({'roles': {'demo-tl': {'hand_off_at': 'sixty'}}}), 'utf-8')
    r = h.raw('pre-compact', 'S')
    assert (r.returncode, r.stdout) == (0, b'')
    assert 'ValueError' in h.state('S')['last_fault']['why']


def test_status_names_the_fault_not_missing_hooks(h: H) -> None:
    boot(h)
    (h.tmp / 'proj' / '.claude' / 'roleopt.json').write_text(
        json.dumps({'roles': {'demo-tl': {'hand_off_at': 'sixty'}}}), 'utf-8')
    assert h.raw('prompt', 'S', 100_000, prompt='hello').returncode == 0
    r = h.status('S')
    assert r.returncode == 1 and 'ValueError' in r.stdout and 'no hook has run' not in r.stdout


def test_state_lives_under_claude_config_dir_when_no_state_dir_is_set(h: H) -> None:
    del h.env['ROLEOPT_STATE_DIR']
    assert h.said('prompt', 'S', None, prompt='/demo-tl') == ''
    assert (h.cfgdir / 'roleopt-state' / 'S.json').exists()
    assert h.status('S').returncode in (0, 1)
    h.env['ROLEOPT_STATE_DIR'] = str(h.tmp / 'state')  # the explicit folder still wins
    assert h.said('prompt', 'T', None, prompt='/demo-tl') == ''
    assert (h.tmp / 'state' / 'T.json').exists()


def test_a_window_that_is_no_role_never_hears_a_fault(h: H) -> None:
    (h.tmp / 'proj' / '.claude' / 'roleopt.json').write_text(json.dumps({'usable_tokens': 'x', 'roles': {'demo-tl': {}}}), 'utf-8')
    assert h.raw('post-tool', 'N', 100_000).stdout == b''
    assert h.raw('prompt', 'N', 100_000, prompt='hello').stdout == b''


def test_bad_json_on_stdin_stays_silent(h: H) -> None:
    r = subprocess.run([sys.executable, SCRIPT, 'prompt'], input=b'{oops', capture_output=True, env=h.env, check=False)
    assert (r.returncode, r.stdout) == (0, b'')


# ---- channel 2: exit codes ----

def test_a_gauge_that_cannot_run_exits_one_never_two(h: H) -> None:
    # an unwritable state folder is a fault inside a role window: reported in context, exit 0
    (h.tmp / 'blocker').write_text('file, not a folder')
    h.env['ROLEOPT_STATE_DIR'] = str(h.tmp / 'blocker' / 'sub')
    r = h.raw('prompt', 'S', 600_000, prompt='/demo-tl go')
    assert r.returncode == 0
    out = r.stdout.decode('utf-8')
    line = json.loads(out)['hookSpecificOutput']['additionalContext'] if out.startswith('{') else out
    assert '[roleopt demo-tl] context monitoring failed' in line and 'Work continues' in line
    # the script file missing is Python's own exit 2: the hook command turns it into 1
    r2 = subprocess.run([sys.executable, str(h.tmp / 'nowhere.py')], capture_output=True, check=False)
    assert r2.returncode == 2
    cmd = f'"{sys.executable}" "{h.tmp / "nowhere.py"}" prompt || exit 1'
    assert subprocess.run(cmd, shell=True, capture_output=True, check=False).returncode == 1


def test_main_exits_one_when_it_cannot_even_report(tmp_path: Path) -> None:
    import importlib.util
    spec = importlib.util.spec_from_file_location('gauge_exit', SCRIPT)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    def boom(*_: object) -> int:
        raise RuntimeError('x')
    mod._main = boom
    assert mod.main(['g', 'prompt']) == 1


def test_no_mode_exits_zero_and_handed_off_misuse_keeps_its_own_code(h: H) -> None:
    assert subprocess.run([sys.executable, SCRIPT], capture_output=True, check=False).returncode == 0
    assert subprocess.run([sys.executable, SCRIPT, 'bogus'], capture_output=True, check=False).returncode == 0
    assert subprocess.run([sys.executable, SCRIPT, 'handed-off', 'zz'], capture_output=True, env=h.env,
                          check=False).returncode == 2


# ---- channel 3: status ----

def test_status_is_one_line_with_the_facts_and_exits_zero_when_healthy(h: H) -> None:
    h.set_profile(profile(values()))
    boot(h, 'SESSION01')
    h.said('post-tool', 'SESSION01', 10)
    h.said('prompt', 'SESSION01', 123_456, prompt='/demo-tl')
    r = h.status('SESSION01')
    assert r.returncode == 0 and len(r.stdout.strip().splitlines()) == 1
    for need in ('OK', 'prompt', 'post-tool', '123456 tokens', 'capacity 1000000 tokens from profile',
                 'no fault', 'role demo-tl'):
        assert need in r.stdout


def test_status_says_legacy_when_it_runs_on_the_project_numbers(h: H) -> None:
    boot(h)
    h.said('post-tool', 'S', 10)
    assert 'capacity 967000 tokens from legacy' in h.status('S').stdout


def test_status_is_unhealthy_when_no_hook_has_run(h: H) -> None:
    r = h.status('NEVER')
    assert r.returncode == 1 and 'UNHEALTHY' in r.stdout and 'no hook has run' in r.stdout
    assert subprocess.run([sys.executable, SCRIPT, 'status'], capture_output=True, text=True, env=h.env,
                          check=False).returncode == 1


def test_status_is_unhealthy_with_an_open_fault_and_shows_it(h: H) -> None:
    h.set_profile(profile('{bad'))
    boot(h)
    h.said('post-tool', 'S', 100_000)
    r = h.status('S')
    assert r.returncode == 1 and 'UNHEALTHY' in r.stdout and 'does not parse' in r.stdout
    h.set_profile(profile(values()))
    h.said('post-tool', 'S', 100_000)
    r = h.status('S')
    assert r.returncode == 0, r.stdout
    assert 'last fault' in r.stdout  # remembered, though resolved


def test_status_finds_a_session_by_its_first_characters(h: H) -> None:
    boot(h, 'abcdef123456')
    r = subprocess.run([sys.executable, SCRIPT, 'status', 'abcdef12'], capture_output=True, text=True, env=h.env,
                       check=False)
    assert r.returncode in (0, 1) and 'session abcdef12' in r.stdout


def test_status_without_the_prompt_hook_means_the_hooks_are_not_installed(h: H) -> None:
    boot(h)
    st = h.state('S')
    st['seen'] = {'post-tool': 1.0}
    (h.tmp / 'state' / 'S.json').write_text(json.dumps(st), 'utf-8')
    r = h.status('S')
    assert r.returncode == 1 and 'no prompt hook seen' in r.stdout


EXAMPLE_SECTION = '''## Values the tools read

The tools read the one `json` block under this heading, and nothing else in this file. Keep the heading as it is.
Keep the block valid JSON: no comments, no trailing commas.

- `python`: the full path of the interpreter every hook command uses.
- `seats`: one entry per seat of the trio. `autocompact` goes into the launch line as `--autocompact`.

```json
{
  "python": "<full path of the interpreter>",
  "seats": {
    "cto":       {"model": "<model id>", "context_window": 1000000, "autocompact": 650000},
    "architect": {"model": "<model id>", "context_window": 1000000, "autocompact": 650000},
    "tl":        {"model": "<model id>", "context_window": 1000000, "autocompact": 650000}
  }
}
```

## Launch lines

Each seat's window is launched with its model and compaction value from the block above.
'''


def test_the_public_example_profile_section_is_read(h: H) -> None:
    """The values section of skills/trio/LOCAL.example.md in the shape a user gives it after a live run.

    EXAMPLE_SECTION keeps the example's heading, prose and block layout, but with whole numbers where the example
    holds placeholders; the placeholders themselves are tested below. It is a copy, so this test does not read the
    example file.
    """
    h.set_profile('# Local profile\n\nOwner and rules.\n\n' + EXAMPLE_SECTION)
    boot(h)
    assert h.said('post-tool', 'S', 10) == ''
    assert h.state('S')['capacity'] == {'window': 1_000_000, 'compacts_at': 65, 'source': 'profile'}


def _string_values(window: str, autocompact: str) -> str:
    return json.dumps({'python': 'p', 'seats': {'tl': {'model': 'm', 'context_window': window,
                                                       'autocompact': autocompact}}})


def test_placeholders_in_the_profile_are_not_a_fault_and_use_the_legacy_numbers(h: H) -> None:
    ph = '<tokens, set after a live run>'
    h.set_profile(profile(_string_values(ph, ph)))
    boot(h)
    assert 'Start no long step' in h.said('post-tool', 'S', 545_000)  # 56 % of the legacy 967000
    st = h.state('S')
    assert st['capacity']['source'] == 'legacy' and st['capacity']['note'] == 'profile value not set'
    assert 'last_fault' not in st
    r = h.status('S')
    assert 'profile value not set' in r.stdout and 'last fault' not in r.stdout.split('no fault')[0]


def test_a_bad_profile_value_is_still_a_fault(h: H) -> None:
    h.set_profile(profile(_string_values('sixty', '<tokens>')))
    boot(h)
    line = h.said('post-tool', 'S', 545_000)
    assert 'context monitoring failed' in line and 'context_window' in line
    assert 'last_fault' in h.state('S')
