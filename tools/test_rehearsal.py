"""Tests of tools/rehearsal.py against a tiny throwaway repository, a stub installer and a stub rename script.
No test touches the real Claude Code folder, the real checkout or origin, and none starts claude."""
import os
import subprocess
import sys
import textwrap

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rehearsal  # noqa: E402

PY = sys.executable

# A converging installer in miniature: it links skills/<name> of its own generation and renames the profile folder.
INSTALLER = textwrap.dedent('''
    import os, sys
    repo = os.path.dirname(os.path.abspath(__file__))
    args = sys.argv[1:]
    cfg = args[args.index('--config-dir') + 1]
    dry = '--dry-run' in args
    new = os.path.isdir(os.path.join(repo, 'skills', 'atrio'))
    SKILL, OTHER = ('atrio', 'trio') if new else ('trio', 'atrio')
    PROF, OTHERPROF = ('atrio', 'ceo-trio') if new else ('ceo-trio', 'atrio')
    FLAT = %s

    def link(l, t):
        if os.name == 'nt':
            import _winapi
            _winapi.CreateJunction(t, l)
        else:
            os.symlink(t, l, target_is_directory=True)

    def unlink(l):
        os.unlink(l) if os.path.islink(l) else os.rmdir(l)

    def present(p):
        return os.path.lexists(p)

    def act(msg, fn):
        print(msg)
        if not dry:
            fn()

    print('Plan:')
    os.makedirs(os.path.join(cfg, 'skills'), exist_ok=True)
    old = args[args.index('--old-checkout') + 1] if '--old-checkout' in args else None
    for name in ('compaction-roleopt', SKILL):
        l, t = os.path.join(cfg, 'skills', name), os.path.join(repo, 'skills', name)
        if present(l) and old and not os.path.exists(l):
            act('  relink %%s (it pointed into %%s)' %% (l, old), lambda l=l, t=t: (unlink(l), link(l, t)))
        elif present(l):
            print('  %%s already linked, no change' %% name)
        else:
            act('  link %%s -> %%s' %% (l, t), lambda l=l, t=t: link(l, t))
    stale = os.path.join(cfg, 'skills', OTHER)
    if not FLAT and present(stale):
        act('  remove %%s' %% stale, lambda: unlink(stale))
    old, prof = os.path.join(cfg, OTHERPROF), os.path.join(cfg, PROF)
    if not FLAT and present(old) and not present(prof):
        act('  rename %%s' %% old, lambda: os.rename(old, prof))
    if not present(prof) and not present(old):
        def mk():
            os.makedirs(prof)
            open(os.path.join(prof, 'LOCAL.md'), 'w').write('profile\\n')
        act('  create profile %%s' %% prof, mk)
    else:
        print('  profile %%s exists, never edited' %% prof)
    print('Dry run: nothing was changed.' if dry else 'done')
''')

PATCH = ('diff --git a/NEWFILE.txt b/NEWFILE.txt\nnew file mode 100644\n--- /dev/null\n+++ b/NEWFILE.txt\n'
         '@@ -0,0 +1 @@\n+x\n')

RENAME = textwrap.dedent('''
    import subprocess, sys
    r = subprocess.run(['git', 'mv', 'skills/trio', 'skills/atrio'])
    import os
    f = 'skills/atrio/STANDARD.md'
    if os.path.isfile(f):
        text = open(f).read().replace('(v2.2,', '(v2.3,')
        open(f, 'w').write(text)
    t = open('.gitignore').read().replace('.claude/trio/seats/', '.claude/atrio/seats/')
    open('.gitignore', 'w').write(t)
    sys.exit(r.returncode)
''')


def git(cwd, *a):
    subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@example.invalid', '-c', 'commit.gpgsign=false'] + list(a),
                   cwd=cwd, check=True, capture_output=True)


@pytest.fixture
def src(tmp_path):
    d = tmp_path / 'src'
    for n in ('trio', 'compaction-roleopt'):
        (d / 'skills' / n).mkdir(parents=True)
        (d / 'skills' / n / 'SKILL.md').write_text('x\n')
    (d / 'install.py').write_text(INSTALLER % 'False')
    (d / 'skills' / 'trio' / 'STANDARD.md').write_text('# The standard (v2.2, in force since 2026-12-11)\n')
    (d / '.gitignore').write_text('.claude/settings.local.json\n.claude/trio/seats/\n')
    d.mkdir(exist_ok=True)
    git(d, 'init', '-q', '-b', 'main')
    git(d, 'add', '-A')
    git(d, 'commit', '-q', '-m', 'init')
    return d


@pytest.fixture
def files(tmp_path):
    (tmp_path / 'rename.py').write_text(RENAME)
    (tmp_path / 'ok.patch').write_text(PATCH)
    (tmp_path / 'bad.patch').write_text(PATCH.replace('/dev/null', 'a/missing.txt').replace('new file mode 100644\n', ''))
    return tmp_path


def go(tmp_path, src, files, *extra, patch='ok.patch', work='work'):
    argv = ['run', '--work', str(tmp_path / work), '--checkout', str(src), '--commit', 'main', '--py', PY,
            '--rename-script', str(files / 'rename.py'), '--patch', str(files / patch),
            '--suite-cmd', '{py} -c "pass"'] + list(extra)
    code = rehearsal.main(argv)
    log = (tmp_path / work / 'rehearsal.log').read_text() if (tmp_path / work / 'rehearsal.log').exists() else ''
    return code, log


def test_full_rehearsal_passes_and_undo_restores_baseline(tmp_path, src, files):
    code, log = go(tmp_path, src, files)
    assert code == 0, log
    for step in ('fixture', 'baseline-install', 'rename', 'patch', 'install', 'check-suite', 'check-links',
                 'check-dry-run', 'undo-revert', 'undo-install', 'undo-check-baseline', 'undo-check-links',
                 'undo-check-dry-run'):
        assert 'PASS local:%s' % step in log, (step, log)
    assert 'SKIP local:check-names' in log
    assert 'RESULT: PASS' in log


def test_fixture_has_no_origin_and_source_is_untouched(tmp_path, src, files):
    before = subprocess.run(['git', 'status', '--porcelain'], cwd=src, capture_output=True, text=True).stdout
    head = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=src, capture_output=True, text=True).stdout
    code, log = go(tmp_path, src, files)
    repo = tmp_path / 'work' / 'local' / 'repo'
    assert subprocess.run(['git', 'remote'], cwd=repo, capture_output=True, text=True).stdout.strip() == ''
    assert subprocess.run(['git', 'status', '--porcelain'], cwd=src, capture_output=True, text=True).stdout == before
    assert subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=src, capture_output=True, text=True).stdout == head
    assert (tmp_path / 'work' / 'local' / 'config' / 'skills' / 'trio').exists()  # back to the old state


def test_an_installer_that_cannot_migrate_back_fails_the_undo_check(tmp_path, src, files):
    flat = files / 'flat_install.py'
    flat.write_text(INSTALLER % 'True')  # never removes the other generation's link or renames the profile
    code, log = go(tmp_path, src, files, '--installer', str(flat))
    assert code == 1
    assert 'FAIL local:window-ready' in log  # the other generation's link is left dangling, so the window is not ready
    assert 'RESULT: FAIL' in log


def test_a_bad_patch_stops_the_run(tmp_path, src, files):
    code, log = go(tmp_path, src, files, patch='bad.patch')
    assert code == 1
    assert 'FAIL local:patch' in log
    assert 'check-suite' not in log and 'undo-revert' not in log


def test_a_failing_rename_script_stops_the_run(tmp_path, src, files):
    (files / 'rename.py').write_text('import sys; sys.exit(3)\n')
    code, log = go(tmp_path, src, files)
    assert code == 1 and 'FAIL local:rename' in log and 'local:patch' not in log


@pytest.mark.parametrize('verb', ['link x -> y', 'remake x -> y', 'rename a to b', 'something new'])
def test_a_dry_run_plan_line_other_than_the_quiet_ones_fails_its_check(tmp_path, src, files, verb):
    noisy = files / 'noisy_install.py'
    noisy.write_text((INSTALLER % 'False').replace("print('Plan:')\n", "print('Plan:')\nif dry:\n    print('  %s')\n" % verb, 1))
    code, log = go(tmp_path, src, files, '--installer', str(noisy))
    assert 'FAIL local:check-dry-run' in log


def test_an_installer_with_no_plan_section_fails_its_dry_run_check_loudly(tmp_path, src, files):
    bare = files / 'bare_install.py'
    bare.write_text((INSTALLER % 'False').replace("print('Plan:')\n", '', 1))
    code, log = go(tmp_path, src, files, '--installer', str(bare))
    assert 'FAIL local:check-dry-run' in log and 'no "Plan:" section' in log


def test_name_check_script_exit_code_is_reported(tmp_path, src, files):
    (files / 'names.py').write_text('import sys; print("old name left"); sys.exit(1)\n')
    code, log = go(tmp_path, src, files, '--name-check', str(files / 'names.py'))
    assert code == 1 and 'FAIL local:check-names' in log


def test_refuses_a_work_folder_in_the_checkout_or_not_empty(tmp_path, src, files):
    assert go(tmp_path, src, files, work='src/inner')[0] == 2
    (tmp_path / 'full').mkdir()
    (tmp_path / 'full' / 'f').write_text('x')
    assert go(tmp_path, src, files, work='full')[0] == 2


def test_refuses_the_real_config_folder(tmp_path, monkeypatch):
    monkeypatch.setenv('HOME', str(tmp_path / 'h'))
    monkeypatch.setenv('USERPROFILE', str(tmp_path / 'h'))
    with pytest.raises(ValueError):
        rehearsal.check_work_is_safe(str(tmp_path / 'h' / '.claude' / 'w'), str(tmp_path / 'c'))
    monkeypatch.setenv('CLAUDE_CONFIG_DIR', str(tmp_path / 'cc'))
    with pytest.raises(ValueError):
        rehearsal.check_work_is_safe(str(tmp_path / 'cc'), str(tmp_path / 'c'))


def test_only_the_test_distribution_is_allowed(tmp_path, src, files):
    assert go(tmp_path, src, files, '--wsl-distro', 'docker-desktop')[0] == 2


def test_wsl_target_builds_an_exec_line_with_mapped_paths(monkeypatch):
    t = rehearsal.Target('wsl', 'python3', '/tmp/atrio-rehearsal/w', 'logs', 'ceo-trio-test')
    seen = {}

    def fake(argv, **kw):
        seen['argv'] = argv
        return subprocess.CompletedProcess(argv, 0, b'ok', b'')
    monkeypatch.setattr(rehearsal.subprocess, 'run', fake)
    assert t.run(['git', 'status'], cwd='/tmp/x') == (0, 'ok')
    a = seen['argv']
    assert a[:6] == ['wsl', '-d', 'ceo-trio-test', '--cd', '/tmp/x', '-e'] and a[6] == 'env'
    assert 'CLAUDE_CONFIG_DIR=/tmp/atrio-rehearsal/w/config' in a and a[-2:] == ['git', 'status']
    assert t.to_target('D:\\a\\b') == '/mnt/d/a/b'


def test_a_timeout_is_a_failure_not_a_hang():
    t = rehearsal.Target('local', PY, os.getcwd(), 'logs')
    rc, out = t.run([PY, '-c', 'import time; time.sleep(30)'], timeout=1)
    assert rc == 124 and 'TIMEOUT' in out


def test_boot_hook_requires_a_budget_and_a_timeout(monkeypatch):
    with pytest.raises(ValueError):
        rehearsal.boot_command('claude', '/r', None)
    with pytest.raises(ValueError):
        rehearsal.boot_command('claude', '/r', 0)
    cmd = rehearsal.boot_command('claude', '/r', 0.5, 'm')
    assert cmd[:2] == ['claude', '-p'] and '--max-budget-usd' in cmd and cmd[cmd.index('--model') + 1] == 'm'
    t = rehearsal.Target('local', PY, os.getcwd(), 'logs')
    with pytest.raises(ValueError):
        rehearsal.boot_roles(t, 'claude', [('/r', None)], 0.5, None)
    calls = []
    monkeypatch.setattr(t, 'run', lambda argv, cwd=None, timeout=None, **k: calls.append((argv, timeout)) or (0, 'booted ok'))
    res = rehearsal.boot_roles(t, 'claude', [('/r1', None), ('/r2', 'm')], 0.5, 60, expect='booted')
    assert [r[1] for r in res] == [True, True] and calls[0][1] == 60
    res = rehearsal.boot_roles(t, 'claude', [('/r1', None)], 0.5, 60, expect='nothing like it')
    assert res[0][1] is False


def test_boot_role_without_budget_is_refused_by_the_cli(tmp_path, src, files):
    code, _ = go(tmp_path, src, files, '--boot-role', '/r')
    assert code == 2


def test_snapshot_marks_dangling_links_and_diffs(tmp_path):
    root, cfg = tmp_path / 'root', tmp_path / 'cfg'
    (root / 'skills' / 'a').mkdir(parents=True)
    (root / 'skills' / 'a' / 'SKILL.md').write_text('x')
    (cfg / 'skills').mkdir(parents=True)
    t = rehearsal.Target('local', PY, str(tmp_path), 'logs')
    gone = tmp_path / 'gone'
    gone.mkdir()
    if os.name == 'nt':
        import _winapi
        _winapi.CreateJunction(str(root / 'skills' / 'a'), str(cfg / 'skills' / 'a'))
        _winapi.CreateJunction(str(gone), str(cfg / 'skills' / 'b'))
    else:
        os.symlink(root / 'skills' / 'a', cfg / 'skills' / 'a')
        os.symlink(gone, cfg / 'skills' / 'b')
    gone.rmdir()
    s = rehearsal.snapshot(str(cfg), str(root))
    assert s['entries']['skills/a'] == {'type': 'link', 'target': 'ROOT/skills/a', 'dangling': False}
    assert s['entries']['skills/b']['dangling'] is True
    probs = rehearsal.links_problems(s)
    assert len(probs) == 1 and 'skills/b' in probs[0]
    s2 = rehearsal.snapshot(str(cfg), str(root))
    assert rehearsal.diff_snapshots(s, s2) == []
    del s2['entries']['skills/b']
    assert rehearsal.diff_snapshots(s, s2) == ['missing now: skills/b']


def test_installer_and_window_check_come_before_the_patch(tmp_path, src, files):
    code, log = go(tmp_path, src, files)
    order = [l.split()[2].split(':', 1)[1].rstrip(':') for l in log.splitlines() if l.startswith('[')]
    assert order.index('rename') < order.index('install') < order.index('window-ready') < order.index('patch')
    assert order.index('patch') < order.index('check-suite')


def test_a_missing_window_skill_stops_before_the_patch(tmp_path, src, files):
    code, log = go(tmp_path, src, files, '--window-skill', 'nonesuch')
    assert code == 1 and 'FAIL local:window-ready' in log and 'local:patch' not in log


def test_seeded_untracked_state_is_synthetic_and_survives_the_undo(tmp_path, src, files):
    code, log = go(tmp_path, src, files, '--seed-untracked')
    assert code == 0, log
    assert 'PASS local:seed-untracked' in log and 'PASS local:undo-check-untracked' in log
    repo = tmp_path / 'work' / 'local' / 'repo'
    assert (repo / '.claude' / 'trio' / 'seats' / 'synthetic-seat').read_text().startswith('synthetic')
    assert 'synthetic' in (repo / '.claude' / 'settings.local.json').read_text()


def test_a_seat_folder_with_its_own_ignore_file_stays_ignored_and_is_not_warned_about(tmp_path, src, files):
    code, log = go(tmp_path, src, files, '--seed-untracked')
    assert code == 0, log
    assert 'WARN' not in log
    repo = tmp_path / 'work' / 'local' / 'repo'
    assert (repo / '.claude' / 'trio' / 'seats' / '.gitignore').read_text() == '*\n'
    tracked = subprocess.run(['git', 'ls-files'], cwd=repo, capture_output=True, text=True).stdout
    assert 'synthetic-seat' not in tracked and 'PASS local:undo-check-untracked' in log


def test_a_seat_folder_without_an_ignore_file_is_warned_about_and_never_committed(tmp_path, src, files, monkeypatch):
    seed = dict(rehearsal.SEED)
    del seed['.claude/trio/seats/.gitignore']
    monkeypatch.setattr(rehearsal, 'SEED', seed)
    code, log = go(tmp_path, src, files, '--seed-untracked')
    assert code == 0, log
    assert 'WARN local:untracked-after-rename' in log and 'synthetic-seat' in log
    repo = tmp_path / 'work' / 'local' / 'repo'
    tracked = subprocess.run(['git', 'ls-files'], cwd=repo, capture_output=True, text=True).stdout
    assert 'synthetic-seat' not in tracked and 'PASS local:undo-check-untracked' in log


ARMING_PATCH = ('diff --git a/.claude/settings.json b/.claude/settings.json\nnew file mode 100644\n--- /dev/null\n'
                '+++ b/.claude/settings.json\n@@ -0,0 +1 @@\n+{}\n')


def test_the_interpreter_variable_is_set_and_checked_before_the_patch(tmp_path, src, files):
    code, log = go(tmp_path, src, files)
    order = [l.split()[2].split(':', 1)[1].rstrip(':') for l in log.splitlines() if l.startswith('[')]
    assert order.index('window-ready') < order.index('arming-variable') < order.index('patch')
    import json
    cfg = json.loads((tmp_path / 'work' / 'local' / 'repo' / '.claude' / 'settings.local.json').read_text())
    assert cfg['env']['ATRIO_PY'] == PY


def test_an_arming_patch_without_the_variable_is_refused_before_it_is_applied(tmp_path, src, files):
    (files / 'arm.patch').write_text(ARMING_PATCH)
    code, log = go(tmp_path, src, files, '--arming-var', '', patch='arm.patch')
    assert code == 1 and 'FAIL local:arming-variable' in log and 'local:patch' not in log
    code, log = go(tmp_path, src, files, patch='arm.patch', work='work2')
    assert code == 0 and 'PASS local:patch' in log


def test_the_readme_temporary_line_is_deleted_alone_and_skipped_when_absent(tmp_path, src, files):
    code, log = go(tmp_path, src, files)
    assert 'SKIP local:readme-temp-line' in log
    (src / 'README.md').write_text('ATRIO is mid-rename: some commands still use the old name.\n\nline one\nline two\nline three\n')
    git(src, 'add', 'README.md')
    git(src, 'commit', '-q', '-m', 'readme')
    code, log = go(tmp_path, src, files, work='work2')
    assert code == 0 and 'PASS local:readme-temp-line' in log, log
    order = [l.split()[2].split(':', 1)[1].rstrip(':') for l in log.splitlines() if l.startswith('[')]
    assert order.index('rename') < order.index('readme-temp-line') < order.index('install')
    # the undo reverts it, so the fixture ends on the baseline README
    assert (tmp_path / 'work2' / 'local' / 'repo' / 'README.md').read_text().startswith('ATRIO is mid-rename')


README_V = ('<img src="https://img.shields.io/badge/Standard-v2.2-blue">\n\nline\n\n## Project status\n\n'
            'Version 2.2 of the operating standard is the current baseline.\n')


def test_the_readme_version_follows_the_standard_and_skips_when_absent(tmp_path, src, files):
    code, log = go(tmp_path, src, files)
    assert 'SKIP local:readme-version' in log
    (src / 'README.md').write_text(README_V)
    git(src, 'add', 'README.md')
    git(src, 'commit', '-q', '-m', 'readme')
    code, log = go(tmp_path, src, files, work='work2')
    assert code == 0 and 'PASS local:readme-version' in log and 'at 2 place' in log, log


def test_project_key_follows_the_documented_example_and_the_windows_shapes():
    assert rehearsal.project_key('/home/user/work/my-repo') == '-home-user-work-my-repo'  # Claude Code's docs, `claude purge`
    assert rehearsal.project_key('C:\\Users\\alice\\proj') == 'C--Users-alice-proj'
    assert rehearsal.project_key('C:\\Users\\alice\\.claude\\x') == 'C--Users-alice--claude-x'
    assert rehearsal.project_key('D:\\tmp\\w\\atrio') != rehearsal.project_key('D:\\tmp\\w\\repo')


def test_stage2_renames_repairs_the_worktree_remakes_links_copies_the_project_folder_and_undoes(tmp_path, src, files):
    code, log = go(tmp_path, src, files)
    assert code == 0, log
    for step in ('stage2-setup', 'stage2-rename', 'stage2-worktree', 'stage2-install', 'stage2-dry-run',
                 'stage2-project-folder', 'stage2-undo'):
        assert 'PASS local:%s' % step in log, (step, log)
    order = [l.split()[2].split(':', 1)[1].rstrip(':') for l in log.splitlines() if l.startswith('[')]
    assert order.index('check-dry-run') < order.index('stage2-setup') < order.index('stage2-undo') < order.index('undo-revert')
    local = tmp_path / 'work' / 'local'
    assert (local / 'repo').is_dir() and not (local / 'atrio').exists()   # renamed back
    assert not (local / 'config' / 'projects').exists()  # the synthetic folders and the copy are gone
    assert 'PASS local:undo-check-baseline' in log


def test_stage2_can_be_skipped(tmp_path, src, files):
    code, log = go(tmp_path, src, files, '--no-stage2')
    assert code == 0 and 'local:stage2-' not in log


def test_a_pre_rename_patch_is_applied_before_the_script_and_a_bad_one_stops_the_run(tmp_path, src, files):
    (files / 'pre.patch').write_text('diff --git a/PRE.txt b/PRE.txt\nnew file mode 100644\n--- /dev/null\n+++ b/PRE.txt\n@@ -0,0 +1 @@\n+p\n')
    code, log = go(tmp_path, src, files, '--pre-rename-patch', str(files / 'pre.patch'))
    order = [l.split()[2].split(':', 1)[1].rstrip(':') for l in log.splitlines() if l.startswith('[')]
    assert code == 0 and order.index('pre-rename-patch') < order.index('rename'), log
    (files / 'pre2.patch').write_text('not a patch\n')
    code, log = go(tmp_path, src, files, '--pre-rename-patch', str(files / 'pre2.patch'), work='work2')
    assert code == 1 and 'FAIL local:pre-rename-patch' in log and 'local:rename' not in log


def test_a_test_that_must_be_live_fails_when_it_skips(tmp_path, src, files):
    (src / 'tools').mkdir(exist_ok=True)
    (src / 'tools' / 'test_live.py').write_text('def test_a():\n    assert True\n')
    (src / 'tools' / 'test_dormant.py').write_text('import pytest\n\n@pytest.mark.skip(reason="x")\ndef test_b():\n    pass\n')
    git(src, 'add', 'tools')
    git(src, 'commit', '-q', '-m', 'tests')
    code, log = go(tmp_path, src, files, '--no-skip-test', 'tools/test_live.py', '--no-skip-test', 'tools/test_dormant.py')
    assert 'PASS local:live-test_live-py' in log and 'FAIL local:live-test_dormant-py' in log and code == 1


def test_boot_role_needs_boot_expect_too(tmp_path, src, files):
    # the program path points at a missing file, so a regression can never start a real session
    code, _ = go(tmp_path, src, files, '--boot-role', '/r', '--max-budget-usd', '0.2', '--boot-timeout', '60',
                 '--claude', str(tmp_path / 'no-such-program'))
    assert code == 2


def test_the_undo_stops_when_the_tree_differs_from_the_base(tmp_path, src, files, monkeypatch):
    real = rehearsal.Target.git

    def git(self, *args, **kw):
        if args[:2] == ('diff', '--quiet'):
            return 1, 'differs'
        return real(self, *args, **kw)

    monkeypatch.setattr(rehearsal.Target, 'git', git)
    code, log = go(tmp_path, src, files)
    assert code == 1 and 'FAIL local:undo-revert' in log and 'undo-install' not in log


def test_the_undo_asserts_the_tree_equals_the_base(tmp_path, src, files):
    code, log = go(tmp_path, src, files)
    assert 'the tree equals the base' in log
