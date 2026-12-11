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
    for name in install.skills_of(REPO):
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
    for name in install.skills_of(REPO):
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
    assert 'while removing: ' + link_of(cfg, install.COMPACTION) in out
    assert 'Removed before the failure:' in out and link_of(cfg, install.skills_of(REPO)[0]) in out
    assert not os.path.lexists(link_of(cfg, install.skills_of(REPO)[0]))
    assert os.path.lexists(link_of(cfg, install.COMPACTION))  # the failed one is still there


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


# ---- two generations of names: the installer converges on the checkout it is run from ----------------------------

# The old generation's names are data here, as in install.GENERATIONS: the rename map and the name check leave both
# alone, or the installer cannot recognise an old install.
OLD, NEW = ('trio', 'ceo-trio'), ('atrio', 'atrio')


@pytest.fixture
def checkout(tmp_path):
    """A fixture checkout (never the real one) that can be put in either generation, in place, as a pull would."""
    import shutil
    src_skill = install.skills_of(REPO)[0]
    root = tmp_path / 'checkout'
    shutil.copytree(os.path.join(REPO, 'skills', src_skill), str(root / 'skills' / OLD[0]),
                    ignore=shutil.ignore_patterns('__pycache__'))
    shutil.copytree(os.path.join(REPO, 'skills', install.COMPACTION), str(root / 'skills' / install.COMPACTION),
                    ignore=shutil.ignore_patterns('__pycache__'))

    class Checkout:
        path = str(root)
        gen = OLD

        def put(self, gen):
            if gen != self.gen:
                os.rename(os.path.join(self.path, 'skills', self.gen[0]), os.path.join(self.path, 'skills', gen[0]))
                self.gen = gen

        def run(self, cfg, *args, old=None):
            lines = []
            code = install.install(self.path, cfg, replace='--replace' in args, dry_run='--dry-run' in args,
                                   out=lines.append, old_checkout=old)
            return code, '\n'.join(lines)
    return Checkout()


def profile_of(cfg, gen):
    return os.path.join(cfg, gen[1], 'LOCAL.md')


def test_fresh_install_in_each_generation(checkout, cfg):
    for gen in (OLD, NEW):
        c = cfg + '-' + gen[0]
        checkout.put(gen)
        code, out = checkout.run(c)
        assert code == 0, out
        assert os.path.isfile(os.path.join(link_of(c, gen[0]), 'SKILL.md'))
        assert os.path.isfile(os.path.join(link_of(c, install.COMPACTION), 'SKILL.md'))
        assert install.profile_values(open(profile_of(c, gen), encoding='utf-8').read())['python'] == sys.executable
        other = OLD if gen == NEW else NEW
        assert not os.path.lexists(link_of(c, other[0]))
        assert other[1] == gen[1] or not os.path.lexists(os.path.join(c, other[1]))


def test_old_install_new_checkout_migrates(checkout, cfg):
    assert checkout.run(cfg)[0] == 0
    prof = profile_of(cfg, OLD)
    open(prof, 'a').write('\nmy private notes\n')
    os.makedirs(os.path.join(cfg, 'ceo-trio', 'backup-20260101-000000'))
    open(os.path.join(cfg, 'ceo-trio', 'backup-20260101-000000', 'b.txt'), 'w').write('b')
    os.makedirs(os.path.join(cfg, 'ceo-trio', 'private'))
    text = open(prof, encoding='utf-8').read()
    checkout.put(NEW)  # the pull: the old link now dangles
    assert not os.path.exists(link_of(cfg, 'trio')) and os.path.lexists(link_of(cfg, 'trio'))
    code, out = checkout.run(cfg)
    assert code == 0, out
    assert not os.path.lexists(link_of(cfg, 'trio'))
    assert install.classify(link_of(cfg, 'atrio'), os.path.join(checkout.path, 'skills', 'atrio')) == 'ours'
    assert install.classify(link_of(cfg, install.COMPACTION),
                            os.path.join(checkout.path, 'skills', install.COMPACTION)) == 'ours'
    assert not os.path.lexists(os.path.join(cfg, 'ceo-trio'))
    assert open(profile_of(cfg, NEW), encoding='utf-8').read() == text  # moved, not copied or edited
    assert os.path.isfile(os.path.join(cfg, 'atrio', 'backup-20260101-000000', 'b.txt'))
    assert os.path.isdir(os.path.join(cfg, 'atrio', 'private'))
    assert 'removed link' in out and 'renamed' in out
    assert checkout.run(cfg)[1].count('Nothing changed') == 1  # a second run changes nothing


def test_new_install_checkout_put_back_migrates_back(checkout, cfg):
    checkout.put(NEW)
    assert checkout.run(cfg)[0] == 0
    open(profile_of(cfg, NEW), 'a').write('\nnotes\n')
    text = open(profile_of(cfg, NEW), encoding='utf-8').read()
    checkout.put(OLD)  # the undo: the checkout goes back
    code, out = checkout.run(cfg)
    assert code == 0, out
    assert not os.path.lexists(link_of(cfg, 'atrio')) and not os.path.lexists(os.path.join(cfg, 'atrio'))
    assert install.classify(link_of(cfg, 'trio'), os.path.join(checkout.path, 'skills', 'trio')) == 'ours'
    assert open(profile_of(cfg, OLD), encoding='utf-8').read() == text
    assert 'Nothing changed' in checkout.run(cfg)[1]


@pytest.mark.parametrize('gen', [OLD, NEW])
def test_already_right_changes_nothing(checkout, cfg, gen):
    checkout.put(gen)
    checkout.run(cfg)
    before = snapshot(cfg)
    code, out = checkout.run(cfg)
    assert code == 0 and 'Nothing changed' in out and snapshot(cfg) == before


def test_both_profile_folders_refuse_and_change_nothing(checkout, cfg):
    assert checkout.run(cfg)[0] == 0
    checkout.put(NEW)
    os.makedirs(os.path.join(cfg, 'atrio'))
    open(os.path.join(cfg, 'atrio', 'LOCAL.md'), 'w').write('already here')
    before = snapshot(cfg)
    code, out = checkout.run(cfg)
    assert code == 1 and 'Both profile folders exist' in out and 'Nothing was changed' in out
    assert snapshot(cfg) == before  # the old link stays, no new link, no rename
    assert os.path.lexists(link_of(cfg, 'trio')) and not os.path.lexists(link_of(cfg, 'atrio'))


def test_foreign_link_of_the_other_generation_is_reported_and_left(checkout, cfg, tmp_path):
    checkout.put(NEW)
    other = tmp_path / 'other'
    other.mkdir()
    os.makedirs(os.path.join(cfg, 'skills'))
    install.make_link(link_of(cfg, 'trio'), str(other))
    code, out = checkout.run(cfg)
    assert code == 0, out
    assert 'not ours' in out and link_of(cfg, 'trio') in out
    assert os.path.realpath(link_of(cfg, 'trio')) == os.path.realpath(str(other))
    assert os.path.isdir(str(other)) and os.path.lexists(link_of(cfg, 'atrio'))


def test_real_folder_of_the_other_generation_is_reported_and_left(checkout, cfg):
    checkout.put(NEW)
    os.makedirs(link_of(cfg, 'trio'))
    open(os.path.join(link_of(cfg, 'trio'), 'mine.txt'), 'w').write('keep me')
    code, out = checkout.run(cfg)
    assert code == 0 and 'not ours' in out
    assert open(os.path.join(link_of(cfg, 'trio'), 'mine.txt')).read() == 'keep me'


def test_a_link_to_another_checkout_is_not_ours(checkout, cfg, tmp_path):
    """A dangling link whose stored target is some other path is foreign too: the stored target decides."""
    import shutil
    checkout.put(NEW)
    gone = tmp_path / 'elsewhere'
    (gone / 'skills' / 'trio').mkdir(parents=True)
    os.makedirs(os.path.join(cfg, 'skills'))
    install.make_link(link_of(cfg, 'trio'), str(gone / 'skills' / 'trio'))
    shutil.rmtree(str(gone))
    assert os.path.lexists(link_of(cfg, 'trio')) and not os.path.exists(link_of(cfg, 'trio'))
    code, out = checkout.run(cfg)
    assert code == 0 and 'not ours' in out and os.path.lexists(link_of(cfg, 'trio'))


def test_failed_check_in_a_migration_changes_nothing(checkout, cfg, monkeypatch, tmp_path):
    checkout.run(cfg)
    checkout.put(NEW)
    before = snapshot(cfg)
    monkeypatch.setattr(install.shutil, 'which', lambda n: None if n == 'git' else str(tmp_path / n))
    code, out = checkout.run(cfg)
    assert code == 1 and 'Nothing was changed' in out and snapshot(cfg) == before


def test_checkout_with_both_or_neither_entry_skill_is_refused(checkout, cfg):
    os.makedirs(os.path.join(checkout.path, 'skills', 'atrio'))
    open(os.path.join(checkout.path, 'skills', 'atrio', 'SKILL.md'), 'w').write('x')
    code, out = checkout.run(cfg)
    assert code == 1 and 'both' in out and not os.path.exists(cfg)
    import shutil
    shutil.rmtree(os.path.join(checkout.path, 'skills', 'atrio'))
    shutil.rmtree(os.path.join(checkout.path, 'skills', 'trio'))
    code, out = checkout.run(cfg)
    assert code == 1 and 'neither' in out and not os.path.exists(cfg)


def test_migration_dry_run_prints_the_plan_and_changes_nothing(checkout, cfg):
    checkout.run(cfg)
    checkout.put(NEW)
    before = snapshot(cfg)
    code, out = checkout.run(cfg, '--dry-run')
    assert code == 0 and 'remove the old-generation link' in out and 'rename the profile folder' in out
    assert snapshot(cfg) == before


def test_old_checkout_option_remakes_links_into_the_renamed_folder(checkout, cfg, tmp_path):
    assert checkout.run(cfg)[0] == 0
    text = open(profile_of(cfg, OLD), encoding='utf-8').read()
    old_path = checkout.path
    new_path = str(tmp_path / 'checkout-renamed')
    os.rename(old_path, new_path)  # stage 2: the folder follows the new name; both links dangle
    checkout.path = new_path
    checkout.put(NEW)
    # without the option the links are someone else's
    before = snapshot(cfg)
    code, out = checkout.run(cfg)
    assert code == 1 and 'somewhere else' in out and snapshot(cfg) == before
    # with it, they are ours: the old-generation link goes, the others are remade
    code, out = checkout.run(cfg, old=old_path)
    assert code == 0, out
    assert not os.path.lexists(link_of(cfg, 'trio'))
    for name in ('atrio', install.COMPACTION):
        assert install.classify(link_of(cfg, name), os.path.join(new_path, 'skills', name)) == 'ours'
    assert open(profile_of(cfg, NEW), encoding='utf-8').read() == text
    assert 'Nothing changed' in checkout.run(cfg, old=old_path)[1]


def test_old_checkout_option_same_generation(checkout, cfg, tmp_path):
    assert checkout.run(cfg)[0] == 0
    new_path = str(tmp_path / 'moved')
    old_path = checkout.path
    os.rename(old_path, new_path)
    checkout.path = new_path
    code, out = checkout.run(cfg, old=old_path)
    assert code == 0 and out.count('remake') == 2, out
    assert install.classify(link_of(cfg, 'trio'), os.path.join(new_path, 'skills', 'trio')) == 'ours'


def test_old_checkout_option_leaves_a_link_into_a_third_place(checkout, cfg, tmp_path):
    os.makedirs(os.path.join(cfg, 'skills'))
    third = tmp_path / 'third'
    third.mkdir()
    install.make_link(link_of(cfg, 'trio'), str(third))
    code, out = checkout.run(cfg, old=str(tmp_path / 'nowhere'))
    assert code == 1 and 'somewhere else' in out
    assert os.path.realpath(link_of(cfg, 'trio')) == os.path.realpath(str(third))


def test_uninstall_of_the_new_generation_keeps_its_meaning(checkout, cfg):
    checkout.put(NEW)
    checkout.run(cfg)
    lines = []
    assert install.uninstall(checkout.path, cfg, out=lines.append) == 0
    assert not os.path.lexists(link_of(cfg, 'atrio')) and not os.path.lexists(link_of(cfg, install.COMPACTION))
    assert os.path.isfile(profile_of(cfg, NEW))
    assert os.path.join(cfg, 'atrio') in '\n'.join(lines)


def test_cli_old_checkout_flag(checkout, cfg, tmp_path, capsys):
    assert install.main(['--config-dir', cfg, '--dry-run', '--old-checkout', str(tmp_path / 'x')]) == 0
    assert 'Dry run' in capsys.readouterr().out


@pytest.mark.parametrize('flag', [(), ('--replace',)])
def test_foreign_old_link_blocks_the_profile_rename(checkout, cfg, tmp_path, flag):
    checkout.run(cfg)
    checkout.put(NEW)
    install.remove_link(link_of(cfg, 'trio'))
    other = tmp_path / 'other'
    other.mkdir()
    install.make_link(link_of(cfg, 'trio'), str(other))
    before = snapshot(cfg)
    code, out = checkout.run(cfg, *flag)
    assert code == 1 and 'changes nothing, --replace or not' in out and 'Nothing was changed' in out
    assert '--uninstall' in out and '--old-checkout' in out  # how to get past it
    assert snapshot(cfg) == before and os.path.isfile(profile_of(cfg, OLD))
    # the whole run: no new link, no new profile folder, no rename
    assert not os.path.lexists(link_of(cfg, 'atrio')) and not os.path.lexists(os.path.join(cfg, 'atrio'))
    assert not os.path.lexists(link_of(cfg, install.COMPACTION)) or install.classify(
        link_of(cfg, install.COMPACTION), os.path.join(checkout.path, 'skills', install.COMPACTION)) == 'ours'


def test_old_folder_with_only_backups_gets_a_profile_and_then_settles(checkout, cfg):
    os.makedirs(os.path.join(cfg, 'ceo-trio', 'backup-20260101-000000'))
    checkout.put(NEW)
    code, out = checkout.run(cfg)
    assert code == 0 and 'create profile' in out, out
    assert os.path.isdir(os.path.join(cfg, 'atrio', 'backup-20260101-000000')) and os.path.isfile(profile_of(cfg, NEW))
    assert not os.path.lexists(os.path.join(cfg, 'ceo-trio'))
    code, out = checkout.run(cfg)
    assert code == 0 and 'Nothing changed' in out


def test_failed_link_after_the_old_link_was_removed_reports_the_removal(checkout, cfg, monkeypatch):
    checkout.run(cfg)
    checkout.put(NEW)

    def boom(link, target):
        raise OSError('injected link failure')
    monkeypatch.setattr(install, 'make_link', boom)
    code, out = checkout.run(cfg)
    assert code == 1 and 'FAILED' in out
    assert 'removed link ' + link_of(cfg, 'trio') in out and 'renamed' in out
    assert 'Nothing had been changed' not in out


def test_broken_link_conflict_names_the_old_checkout_option(checkout, cfg, tmp_path):
    os.makedirs(os.path.join(cfg, 'skills'))
    install.make_link(link_of(cfg, 'trio'), str(tmp_path))
    code, out = checkout.run(cfg)
    assert code == 1 and '--old-checkout' in out


def test_no_values_block_check_reads_the_profile_before_the_rename(checkout, cfg):
    os.makedirs(os.path.join(cfg, 'ceo-trio'))
    open(os.path.join(cfg, 'ceo-trio', 'LOCAL.md'), 'w').write('my private notes\n')
    checkout.put(NEW)
    code, out = checkout.run(cfg)
    assert code == 0 and 'no "Values the tools read" block' in out


def test_uninstall_mentions_a_leftover_old_generation_link_of_ours(checkout, cfg):
    checkout.run(cfg)
    checkout.put(NEW)  # the old link now dangles; it is ours and uninstall of this generation leaves it, saying so
    lines = []
    assert install.uninstall(checkout.path, cfg, out=lines.append) == 0
    assert 'other generation' in '\n'.join(lines) and os.path.lexists(link_of(cfg, 'trio'))


# ---- N1-tail: the review's follow-ups --------------------------------------------------------------------------

def test_next_line_names_the_new_profile_path_after_a_migration(checkout, cfg):
    checkout.run(cfg)
    checkout.put(NEW)
    code, out = checkout.run(cfg)
    assert code == 0
    nxt = [l for l in out.splitlines() if l.startswith('Next:')][0]
    assert profile_of(cfg, NEW) in nxt and profile_of(cfg, OLD) not in nxt


def test_rename_failure_keeps_the_old_link_and_a_rerun_finishes(checkout, cfg, monkeypatch):
    checkout.run(cfg)
    checkout.put(NEW)
    real = os.rename

    def boom(a, b):
        raise PermissionError('injected: a handle is open in the folder')
    monkeypatch.setattr(install.os, 'rename', boom)
    code, out = checkout.run(cfg)
    assert code == 1 and 'FAILED' in out and 'Run the installer again to finish' in out
    assert os.path.lexists(link_of(cfg, 'trio'))  # the old link was not removed first
    assert os.path.isfile(profile_of(cfg, OLD))
    monkeypatch.setattr(install.os, 'rename', real)
    code, out = checkout.run(cfg)
    assert code == 0, out
    assert not os.path.lexists(link_of(cfg, 'trio')) and os.path.isfile(profile_of(cfg, NEW))
    assert 'Nothing changed' in checkout.run(cfg)[1]


@pytest.mark.parametrize('flag', [(), ('--replace',)])
def test_real_folder_as_the_other_link_has_its_own_message(checkout, cfg, flag):
    checkout.run(cfg)
    checkout.put(NEW)
    install.remove_link(link_of(cfg, 'trio'))
    os.makedirs(link_of(cfg, 'trio'))
    open(os.path.join(link_of(cfg, 'trio'), 'mine.txt'), 'w').write('keep me')
    before = snapshot(cfg)
    code, out = checkout.run(cfg, *flag)
    assert code == 1 and 'move it away by hand' in out.lower() and 'Nothing was changed' in out
    assert '--uninstall' not in out
    assert snapshot(cfg) == before


def test_entry_skill_is_detected_by_its_skill_md(checkout, cfg):
    stray = os.path.join(checkout.path, 'skills', 'atrio')
    os.makedirs(stray)
    open(os.path.join(stray, 'stray.txt'), 'w').write('x')  # a folder without SKILL.md is not a generation
    assert install.detect_generation(checkout.path)[0] == OLD
    code, out = checkout.run(cfg)
    assert code == 0, out


def test_both_profile_folders_and_a_foreign_old_link_name_the_way_past(checkout, cfg, tmp_path):
    checkout.run(cfg)
    checkout.put(NEW)
    install.remove_link(link_of(cfg, 'trio'))
    other = tmp_path / 'other'
    other.mkdir()
    install.make_link(link_of(cfg, 'trio'), str(other))
    os.makedirs(os.path.join(cfg, 'atrio'))
    before = snapshot(cfg)
    code, out = checkout.run(cfg)
    assert code == 1 and 'Both profile folders exist' in out
    assert '--uninstall' in out and '--old-checkout' in out
    assert snapshot(cfg) == before
