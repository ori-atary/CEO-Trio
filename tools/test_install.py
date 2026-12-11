"""Tests of install.py, each against a temporary config folder. The real Claude Code folder is never touched.

Lives in tools/ so that `pytest skills tools` collects it; install.py sits at the repository root and is imported
from there.
"""
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import install  # noqa: E402

REPO = install.repo_root()


@pytest.fixture(autouse=True)
def ok_environment(monkeypatch, tmp_path):
    """Prerequisites pass by default; a test breaks one on purpose. Never let a test see the real config folder."""
    monkeypatch.setattr(install.shutil, 'which', lambda n: str(tmp_path / n))
    monkeypatch.setattr(install, 'claude_version', lambda p: (2, 1, 345))
    monkeypatch.setattr(install, 'find_git_bash', lambda p: str(tmp_path / 'bash'))
    monkeypatch.delenv('CLAUDE_CONFIG_DIR', raising=False)
    monkeypatch.setenv('HOME', str(tmp_path / 'home'))
    monkeypatch.setenv('USERPROFILE', str(tmp_path / 'home'))


@pytest.fixture
def cfg(tmp_path):
    return str(tmp_path / 'cfg')


def run(cfg, *args):
    lines = []
    code = install.install(REPO, cfg, replace='--replace' in args, dry_run='--dry-run' in args, out=lines.append)
    return code, '\n'.join(lines)


def snapshot(root):
    out = {}
    for d, dirs, files in os.walk(root):
        for n in dirs + files:
            p = os.path.join(d, n)
            out[os.path.relpath(p, root)] = (os.path.islink(p) or install.is_link(p), os.path.getsize(p) if os.path.isfile(p) else -1)
    return out


def link_of(cfg, name):
    return os.path.join(cfg, 'skills', name)


def test_config_dir_honours_env_and_override(monkeypatch, tmp_path):
    monkeypatch.setenv('CLAUDE_CONFIG_DIR', str(tmp_path / 'x'))
    assert install.config_dir() == str(tmp_path / 'x')
    assert install.config_dir(str(tmp_path / 'y')) == str(tmp_path / 'y')
    monkeypatch.delenv('CLAUDE_CONFIG_DIR')
    assert install.config_dir().endswith('.claude')


def test_fresh_install_links_and_creates_profile(cfg):
    code, out = run(cfg)
    assert code == 0, out
    for name in install.SKILLS:
        assert install.classify(link_of(cfg, name), os.path.join(REPO, 'skills', name)) == 'ours'
        assert os.path.isfile(os.path.join(link_of(cfg, name), 'SKILL.md'))
    prof = os.path.join(cfg, 'ceo-trio', 'LOCAL.md')
    values = install.profile_values(open(prof, encoding='utf-8').read())
    assert values['python'] == sys.executable
    assert set(values['seats']) == {'cto', 'architect', 'tl'}


def test_second_run_changes_nothing(cfg):
    run(cfg)
    before = snapshot(cfg)
    code, out = run(cfg)
    assert code == 0 and 'Nothing changed' in out
    assert snapshot(cfg) == before


def test_dry_run_changes_nothing(cfg):
    code, out = run(cfg, '--dry-run')
    assert code == 0 and not os.path.exists(cfg)


def test_real_folder_in_the_way_is_refused_and_untouched(cfg):
    os.makedirs(link_of(cfg, 'trio'))
    mine = os.path.join(link_of(cfg, 'trio'), 'mine.txt')
    open(mine, 'w').write('keep me')
    before = snapshot(cfg)
    code, out = run(cfg)
    assert code == 1 and 'CONFLICT' in out
    assert snapshot(cfg) == before  # also: the other skill was not linked, the profile not created


def test_replace_backs_up_then_links(cfg):
    os.makedirs(link_of(cfg, 'trio'))
    open(os.path.join(link_of(cfg, 'trio'), 'mine.txt'), 'w').write('keep me')
    code, out = run(cfg, '--replace')
    assert code == 0, out
    assert install.classify(link_of(cfg, 'trio'), os.path.join(REPO, 'skills', 'trio')) == 'ours'
    found = [os.path.join(d, 'mine.txt') for d, _, fs in os.walk(os.path.join(cfg, 'ceo-trio')) if 'mine.txt' in fs]
    assert len(found) == 1 and open(found[0]).read() == 'keep me'


def test_link_elsewhere_is_refused(cfg, tmp_path):
    other = tmp_path / 'other'
    other.mkdir()
    os.makedirs(os.path.join(cfg, 'skills'))
    install.make_link(link_of(cfg, 'trio'), str(other))
    code, out = run(cfg)
    assert code == 1 and 'somewhere else' in out
    assert os.path.realpath(link_of(cfg, 'trio')) == os.path.realpath(str(other))
    assert not os.path.lexists(link_of(cfg, 'compaction-roleopt'))


def test_replace_of_link_elsewhere_leaves_its_target(cfg, tmp_path):
    other = tmp_path / 'other'
    other.mkdir()
    (other / 'f.txt').write_text('x')
    os.makedirs(os.path.join(cfg, 'skills'))
    install.make_link(link_of(cfg, 'trio'), str(other))
    assert run(cfg, '--replace')[0] == 0
    assert (other / 'f.txt').read_text() == 'x'


def test_uninstall_removes_only_our_links(cfg, tmp_path):
    run(cfg)
    foreign = link_of(cfg, 'something-else')
    os.makedirs(foreign)
    open(os.path.join(foreign, 'f'), 'w').write('x')
    lines = []
    assert install.uninstall(REPO, cfg, out=lines.append) == 0
    for name in install.SKILLS:
        assert not os.path.lexists(link_of(cfg, name))
        assert os.path.isfile(os.path.join(REPO, 'skills', name, 'SKILL.md'))  # targets intact
    assert os.path.isfile(os.path.join(foreign, 'f'))
    assert os.path.isfile(os.path.join(cfg, 'ceo-trio', 'LOCAL.md'))  # profile stays
    assert 'Stays' in '\n'.join(lines)


def test_uninstall_leaves_a_real_folder_and_a_foreign_link(cfg, tmp_path):
    os.makedirs(link_of(cfg, 'trio'))
    open(os.path.join(link_of(cfg, 'trio'), 'f'), 'w').write('x')
    other = tmp_path / 'other'
    other.mkdir()
    install.make_link(link_of(cfg, 'compaction-roleopt'), str(other))
    lines = []
    install.uninstall(REPO, cfg, out=lines.append)
    assert os.path.isfile(os.path.join(link_of(cfg, 'trio'), 'f'))
    assert os.path.lexists(link_of(cfg, 'compaction-roleopt'))
    assert 'Left' in '\n'.join(lines)


def test_remove_link_refuses_a_real_folder(tmp_path):
    d = tmp_path / 'real'
    d.mkdir()
    with pytest.raises(OSError):
        install.remove_link(str(d))
    assert d.exists()


def test_existing_profile_is_never_changed(cfg):
    os.makedirs(os.path.join(cfg, 'ceo-trio'))
    prof = os.path.join(cfg, 'ceo-trio', 'LOCAL.md')
    open(prof, 'w').write('my private notes\n')
    code, out = run(cfg)
    assert code == 0 and 'no "Values the tools read" block' in out
    assert open(prof).read() == 'my private notes\n'
    run(cfg, '--replace')
    assert open(prof).read() == 'my private notes\n'


@pytest.mark.parametrize('missing', ['git', 'claude'])
def test_failing_check_changes_nothing(cfg, monkeypatch, tmp_path, missing):
    monkeypatch.setattr(install.shutil, 'which', lambda n: None if n == missing else str(tmp_path / n))
    code, out = run(cfg)
    assert code == 1 and 'FAIL' in out and 'Nothing was changed' in out
    assert not os.path.exists(cfg)


def test_old_python_changes_nothing(cfg, monkeypatch):
    monkeypatch.setattr(install, 'MIN_PYTHON', (99, 0))
    code, out = run(cfg)
    assert code == 1 and not os.path.exists(cfg)


def test_old_claude_only_warns(cfg, monkeypatch):
    monkeypatch.setattr(install, 'claude_version', lambda p: (2, 0, 1))
    code, out = run(cfg)
    assert code == 0 and 'warn' in out


def test_example_profile_is_public_safe_and_parses():
    text = open(os.path.join(REPO, 'skills', 'trio', 'LOCAL.example.md'), encoding='utf-8').read()
    v = install.profile_values(text)
    assert v['python'] == install.PLACEHOLDER
    assert all(s['model'].startswith('<') for s in v['seats'].values())
    for s in v['seats'].values():  # no number a reader of the block could take as confirmed
        assert isinstance(s['context_window'], str) and isinstance(s['autocompact'], str)
    assert '1,000,000-token' in text and '2.1.340' in text
    assert 'C:\\' not in text and '/home/' not in text and '/Users/' not in text


def test_profile_path_with_backslashes_survives(monkeypatch):
    text = open(os.path.join(REPO, 'skills', 'trio', 'LOCAL.example.md'), encoding='utf-8').read()
    p = 'C:\\Some Dir\\python.exe'
    assert install.profile_values(install.render_profile(text, p))['python'] == p


def test_cli_main_with_config_dir(cfg, capsys):
    assert install.main(['--config-dir', cfg, '--dry-run']) == 0
    assert 'Dry run' in capsys.readouterr().out


@pytest.fixture
def fake_repo(tmp_path):
    """A disposable copy of the skills, so a regression in a data-loss test cannot damage the real checkout."""
    import shutil
    r = tmp_path / 'repo'
    shutil.copytree(os.path.join(REPO, 'skills'), str(r / 'skills'), ignore=shutil.ignore_patterns('__pycache__'))
    return str(r)


def run_in(repo, cfg, *args):
    lines = []
    code = install.install(repo, cfg, replace='--replace' in args, out=lines.append)
    return code, '\n'.join(lines)


def tree(root):
    return sorted(os.path.relpath(os.path.join(d, f), root) for d, _, fs in os.walk(root) for f in fs)


@pytest.mark.parametrize('flag', [(), ('--replace',)])
def test_skills_folder_linked_to_checkout_is_never_moved(fake_repo, cfg, flag):
    os.makedirs(cfg)
    install.make_link(os.path.join(cfg, 'skills'), os.path.join(fake_repo, 'skills'))  # parent link into the checkout
    before = tree(fake_repo)
    code, out = run_in(fake_repo, cfg, *flag)
    assert code == 1 and 'inside this checkout' in out and 'never moved' in out
    assert tree(fake_repo) == before
    assert not os.path.exists(os.path.join(cfg, 'ceo-trio'))  # nothing else was done either


def test_plan_names_the_backup_path(cfg):
    os.makedirs(link_of(cfg, 'trio'))
    code, out = run(cfg, '--replace')
    assert code == 0 and os.path.join(cfg, 'ceo-trio', 'backup-') in out


def test_failure_after_the_move_reports_changes_and_backup(fake_repo, cfg, monkeypatch):
    os.makedirs(link_of(cfg, 'trio'))
    open(os.path.join(link_of(cfg, 'trio'), 'mine.txt'), 'w').write('keep me')

    def boom(link, target):
        raise OSError('injected link failure')
    monkeypatch.setattr(install, 'make_link', boom)
    code, out = run_in(fake_repo, cfg, '--replace')
    assert code == 1
    assert 'FAILED' in out and 'injected link failure' in out
    assert 'while doing: move' in out
    assert 'moved ' in out and 'Backup folder:' in out
    found = [os.path.join(d, 'mine.txt') for d, _, fs in os.walk(os.path.join(cfg, 'ceo-trio')) if 'mine.txt' in fs]
    assert len(found) == 1 and open(found[0]).read() == 'keep me'
    assert found[0].startswith(out.split('Backup folder: ')[1].splitlines()[0])


def test_example_profile_gives_no_confirmed_numbers(cfg):
    run(cfg)
    v = install.profile_values(open(os.path.join(cfg, 'ceo-trio', 'LOCAL.md'), encoding='utf-8').read())
    assert v['python'] == sys.executable
    for s in v['seats'].values():
        assert not any(isinstance(x, (int, float)) for x in s.values())


def test_uninstall_reports_a_partial_failure(cfg, monkeypatch):
    run(cfg)
    real, calls = install.remove_link, []

    def second_fails(link):
        calls.append(link)
        if len(calls) == 2:
            raise OSError('injected removal failure')
        real(link)
    monkeypatch.setattr(install, 'remove_link', second_fails)
    lines = []
    assert install.uninstall(REPO, cfg, out=lines.append) == 1
    out = '\n'.join(lines)
    assert 'FAILED: OSError: injected removal failure' in out
    assert 'while removing: ' + link_of(cfg, install.SKILLS[1]) in out
    assert 'Removed before the failure:' in out and link_of(cfg, install.SKILLS[0]) in out
    assert not os.path.lexists(link_of(cfg, install.SKILLS[0]))
    assert os.path.lexists(link_of(cfg, install.SKILLS[1]))  # the failed one is still there


def test_uninstall_names_the_link_whose_classification_failed(cfg, monkeypatch):
    run(cfg)
    real, calls = install.classify, []

    def second_fails(link, target, repo=None):
        calls.append(link)
        if len(calls) == 2:
            raise OSError('injected classify failure')
        return real(link, target, repo)
    monkeypatch.setattr(install, 'classify', second_fails)
    lines = []
    assert install.uninstall(REPO, cfg, out=lines.append) == 1
    assert 'while removing: ' + link_of(cfg, install.SKILLS[1]) in '\n'.join(lines)


def test_uninstall_refusal_inside_the_checkout_says_to_remove_the_links_by_hand(fake_repo):
    lines = []
    assert install.uninstall(fake_repo, os.path.join(fake_repo, 'cfg'), out=lines.append) == 1
    assert 'remove the links by hand' in '\n'.join(lines)


@pytest.mark.parametrize('what', ['install', 'uninstall'])
def test_config_folder_inside_the_checkout_is_refused(fake_repo, what):
    inside = os.path.join(fake_repo, 'cfg')
    before = tree(fake_repo)
    lines = []
    f = install.install if what == 'install' else install.uninstall
    assert f(fake_repo, inside, out=lines.append) == 1
    assert 'inside this checkout' in '\n'.join(lines)
    assert tree(fake_repo) == before and not os.path.exists(inside)


def test_fresh_install_lists_the_folders_it_created(cfg):
    code, out = run(cfg)
    assert code == 0
    assert 'created folder ' + os.path.join(cfg, 'skills') in out
    assert 'created folder ' + os.path.join(cfg, 'ceo-trio') in out


def test_replace_plan_shows_where_a_link_points(cfg, tmp_path):
    other = tmp_path / 'other'
    other.mkdir()
    os.makedirs(os.path.join(cfg, 'skills'))
    install.make_link(link_of(cfg, 'trio'), str(other))
    code, out = run(cfg, '--dry-run', '--replace')
    assert code == 0 and 'only the link moves' in out and os.path.realpath(str(other)) in out
