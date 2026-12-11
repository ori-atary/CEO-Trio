"""Seat files written by roleopt_gauge: mapping, claim, lock and a two-process race.

    <full-path python> -m pytest test_roleopt_seats.py -q
"""
from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

import pytest

HERE = Path(__file__).resolve().parent
SCRIPT = str(HERE / 'roleopt_gauge.py')
KEYS = {'demo-tl': {}, 'demo-tl-oldtonew': {}, 'demo-cto': {}, 'demo-architect': {}, 'x-lead': {}}


def load() -> Any:
    spec = importlib.util.spec_from_file_location('roleopt_gauge_under_test', SCRIPT)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.mark.parametrize('key, seat', [
    ('ceo-trio-tl', 'tl'), ('ceo-trio-cto', 'cto'), ('ceo-trio-architect', 'architect'),
    ('ceo-trio-tl-oldtonew', None), ('x-lead', None), ('tl', None), ('', None), ('a-b-TL', None)])
def test_mapping(key: str, seat: str | None) -> None:
    assert load().seat_of(key) == seat


class P:
    def __init__(self, tmp: Path) -> None:
        self.root = tmp / 'proj'
        (self.root / '.claude').mkdir(parents=True)
        (self.root / '.claude' / 'roleopt.json').write_text(json.dumps({'roles': KEYS}), 'utf-8')
        self.seats = self.root / '.claude' / 'trio' / 'seats'
        self.env = dict(os.environ, CLAUDE_PROJECT_DIR=str(self.root),
                        ROLEOPT_STATE_DIR=str(tmp / 'state'), PYTHONIOENCODING='utf-8',
                        CLAUDE_CONFIG_DIR=str(tmp / 'no-profile'))  # never the machine's own profile

    def hook(self, sid: str, prompt: str) -> dict[str, Any]:
        return {'session_id': sid, 'prompt': prompt, 'transcript_path': str(self.root / 'none')}

    def call(self, sid: str, prompt: str, mode: str = 'prompt') -> tuple[int, str]:
        r = subprocess.run([sys.executable, SCRIPT, mode], input=json.dumps(self.hook(sid, prompt)).encode(),
                           capture_output=True, env=self.env, timeout=60, check=False)
        out = r.stdout.decode('utf-8')
        if out.startswith('{'):
            out = json.loads(out)['hookSpecificOutput']['additionalContext']
        return r.returncode, out

    def seat(self, name: str = 'tl') -> dict[str, Any]:
        return json.loads((self.seats / f'{name}.json').read_text('utf-8'))


@pytest.fixture
def p(tmp_path: Path) -> P:
    return P(tmp_path)


def test_first_claim(p: P) -> None:
    assert p.call('s1', '/demo-tl go') == (0, '')
    s = p.seat()
    assert (s['role'], s['skill'], s['session_id'], s['generation']) == ('tl', 'demo-tl', 's1', 1)
    assert s['claimed_at'].endswith('Z')
    assert (p.seats / '.gitignore').read_text('utf-8') == '*\n'


def test_other_prompts_claim_nothing(p: P) -> None:
    for prompt in ('/demo-tl-oldtonew', '/x-lead', 'hello /demo-tl', '/unknown-tl', ''):
        assert p.call('s1', prompt) == (0, '')
    assert not p.seats.exists()
    p.call('s1', '/demo-tl', mode='post-tool')
    assert not p.seats.exists()


def test_same_session_writes_nothing(p: P) -> None:
    p.call('s1', '/demo-tl')
    f = p.seats / 'tl.json'
    before, mtime = f.read_bytes(), f.stat().st_mtime_ns
    time.sleep(0.05)
    p.call('s1', '/demo-tl again')
    assert f.read_bytes() == before and f.stat().st_mtime_ns == mtime


def test_new_session_raises_generation(p: P) -> None:
    p.call('s1', '/demo-tl')
    p.call('s2', '/demo-tl')
    assert (p.seat()['session_id'], p.seat()['generation']) == ('s2', 2)
    p.call('s1', '/demo-tl')
    assert (p.seat()['session_id'], p.seat()['generation']) == ('s1', 3)
    p.call('s9', '/demo-cto')
    assert p.seat('cto')['generation'] == 1  # seats are independent


@pytest.mark.parametrize('junk', [b'', b'{not json', b'[1]', b'{"session_id": 3, "generation": "x"}',
                                  b'{"session_id": "a", "generation": 0}'])
def test_corrupt_file_repaired(p: P, junk: bytes) -> None:
    p.seats.mkdir(parents=True)
    (p.seats / 'tl.json').write_bytes(junk)
    assert p.call('s1', '/demo-tl') == (0, '')
    assert (p.seat()['session_id'], p.seat()['generation']) == ('s1', 1)


def test_gitignore_written_once(p: P) -> None:
    p.seats.mkdir(parents=True)
    (p.seats / '.gitignore').write_text('custom\n', 'utf-8')
    p.call('s1', '/demo-tl')
    assert (p.seats / '.gitignore').read_text('utf-8') == 'custom\n'


def hold(path: Path) -> Any:
    """Hold the seat lock in this process on its own handle, as another holder would."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(str(path), os.O_CREAT | os.O_RDWR)
    if sys.platform == 'win32':
        import msvcrt
        msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
    else:
        import fcntl
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    return fd


def test_lock_busy_fails_the_claim_not_the_prompt(p: P) -> None:
    fd = hold(p.seats / 'tl.lock')
    try:
        t = time.monotonic()
        code, out = p.call('s1', '/demo-tl')
        assert time.monotonic() - t < 20
    finally:
        os.close(fd)
    assert code == 0
    assert 'claim failed' in out and 'Type /demo-tl again' in out
    assert not (p.seats / 'tl.json').exists()
    assert p.call('s1', '/demo-tl') == (0, '')  # lock released: the retry claims
    assert p.seat()['generation'] == 1


def test_lock_busy_leaves_other_modes_alone(p: P) -> None:
    fd = hold(p.seats / 'tl.lock')
    try:
        for mode in ('post-tool', 'pre-compact', 'session-start'):
            assert p.call('s1', '/demo-tl', mode=mode) == (0, '')
    finally:
        os.close(fd)
    assert not (p.seats / 'tl.json').exists()


def test_claim_does_not_wait_behind_state_lock(p: P) -> None:
    state = Path(p.env['ROLEOPT_STATE_DIR'])
    state.mkdir(parents=True)
    (state / 's1.json.lock').write_text('', 'utf-8')  # the gauge's per-session lock is held
    assert p.call('s1', '/demo-tl') == (0, '')
    assert p.seat()['generation'] == 1


RACER = '''
import importlib.util, json, os, sys, time
spec = importlib.util.spec_from_file_location("g", sys.argv[1]); g = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g)
go = float(sys.argv[2])
while time.time() < go:
    pass
g.run("prompt", {"session_id": sys.argv[3], "prompt": "/demo-tl", "transcript_path": ""})
'''


def test_two_processes_claim_at_once(p: P, tmp_path: Path) -> None:
    racer = tmp_path / 'racer.py'
    racer.write_text(RACER, 'utf-8')
    rounds = 12
    for r in range(1, rounds + 1):
        go = time.time() + 1.0
        procs = [subprocess.Popen([sys.executable, str(racer), SCRIPT, str(go), f'r{r}-{n}'], env=p.env,
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE) for n in 'ab']
        for pr in procs:
            _, err = pr.communicate(timeout=60)
            assert pr.returncode == 0, err
        seat = p.seat()  # always one valid file
        assert seat['session_id'] in (f'r{r}-a', f'r{r}-b')
        assert seat['generation'] == 2 * r  # two distinct claims per round, none lost
    assert [f.name for f in p.seats.iterdir() if f.name.endswith('.tmp')] == []
