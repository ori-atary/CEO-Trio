#!/usr/bin/env python3
"""Install, update-check or remove CEO Trio's two entry-point skills in a Claude Code config folder.

Usage:  <python> install.py [--replace] [--dry-run] [--config-dir DIR] [--old-checkout PATH]
        <python> install.py --uninstall [--config-dir DIR]

It links the checkout's entry skill (skills/trio or skills/atrio, see GENERATIONS) and skills/compaction-roleopt
into <config>/skills (a directory junction on Windows, a symbolic link elsewhere), and creates the profile
<config>/<profile folder>/LOCAL.md from the skill's LOCAL.example.md when no profile exists.

It knows two generations of names and converges the machine on the generation of the checkout it is run from:
the other generation's skill link is removed when it is ours, and the other generation's profile folder is
renamed to this generation's name as one rename. Run in the old checkout again, it migrates back.
--old-checkout PATH names a checkout folder that was renamed: links that point into it count as ours and are remade.
If the other generation's skill path holds something that is not ours (another install's link, or a real folder)
and its profile folder exists, the whole run changes nothing, with or without --replace: a link, a profile or a
rename made now would leave two profile folders for the next run. The message says how to get past it.

It checks everything and prints the plan before it changes anything; a failed check changes nothing. It never
edits an existing profile, settings or hooks, and it never deletes what it did not make. Standard library only.
"""
import argparse
import datetime
import json
import os
import re
import shutil
import subprocess
import sys

# The two generations of names: (entry skill, profile folder in the config folder). The old row goes when the
# first release after the rename is out.
# The rename map and the name check must leave this table, old row included, alone: without the old row the
# installer cannot recognise an old install and refuses at the cut-over.
GENERATIONS = (('trio', 'ceo-trio'), ('atrio', 'atrio'))
COMPACTION = 'compaction-roleopt'
MIN_PYTHON = (3, 13)
MIN_CLAUDE = (2, 1, 340)  # the lowest version the harness facts were verified on
PROFILE_HEADING = '## Values the tools read'
PLACEHOLDER = '<full path of the interpreter>'
IS_WINDOWS = os.name == 'nt'


def repo_root():
    return os.path.dirname(os.path.abspath(__file__))


def config_dir(override=None):
    """The one place that resolves the Claude Code config folder."""
    d = override or os.environ.get('CLAUDE_CONFIG_DIR') or os.path.join(os.path.expanduser('~'), '.claude')
    return os.path.abspath(d)


def _same(a, b):
    return os.path.normcase(os.path.realpath(a)) == os.path.normcase(os.path.realpath(b))


def is_link(path):
    if os.path.islink(path):
        return True
    return bool(getattr(os.path, 'isjunction', lambda p: False)(path))


def _inside(path, root):
    p, r = os.path.normcase(os.path.realpath(path)), os.path.normcase(os.path.realpath(root))
    try:
        return os.path.commonpath([p, r]) == r
    except ValueError:  # different drives
        return False


def detect_generation(repo):
    """(this, other): the generation whose entry skill this checkout holds, and the other one.

    Raises ValueError when the checkout holds both entry skills or neither: it cannot say which to converge on."""
    have = [g for g in GENERATIONS if os.path.isfile(os.path.join(repo, 'skills', g[0], 'SKILL.md'))]
    if len(have) != 1:
        raise ValueError('this checkout holds %s of skills/%s/SKILL.md: cannot tell which generation of names it is'
                         % ('both' if have else 'neither', ' and skills/'.join(g[0] for g in GENERATIONS)))
    this = have[0]
    return this, [g for g in GENERATIONS if g is not this][0]


def skills_of(repo):
    """The names of the skills this checkout installs: its entry skill, then compaction-roleopt."""
    return (detect_generation(repo)[0][0], COMPACTION)


def _norm(p):
    return os.path.normcase(os.path.abspath(p))


def link_target(link):
    """The target stored in a link or junction, readable even when it dangles; None if it cannot be read."""
    try:
        t = os.readlink(link)
    except OSError:
        return None
    if t.startswith('\\\\?\\'):
        t = t[4:]
    return os.path.join(os.path.dirname(link), t)  # join keeps an absolute `t` as it is


def points_to(link, target):
    """True when `link` is a link whose stored target is `target` (a path, which need not exist)."""
    if not is_link(link):
        return False
    t = link_target(link)
    return (t is not None and _norm(t) == _norm(target)) or _same(link, target)


def classify(link, target, repo=None):
    """What stands at `link`: 'absent', 'ours' (a link to `target`), 'other-link', 'in-checkout' or 'folder'.

    'in-checkout' is a real path that resolves into this checkout, for example when the config folder's `skills`
    is itself a link to the checkout's `skills`: the thing there is the checkout's own folder, never to be moved.
    """
    if not os.path.lexists(link):
        return 'absent'
    if is_link(link):
        return 'ours' if _same(link, target) else 'other-link'
    if _same(link, target) or (repo and _inside(link, repo)):
        return 'in-checkout'
    return 'folder'


def make_link(link, target):
    if IS_WINDOWS:
        try:
            import _winapi
            _winapi.CreateJunction(target, link)
            return
        except (ImportError, AttributeError):
            pass
        r = subprocess.run(['cmd', '/c', 'mklink', '/J', link, target], capture_output=True, text=True)
        if r.returncode != 0:
            raise OSError('mklink /J failed: ' + (r.stderr or r.stdout).strip())
    else:
        os.symlink(target, link, target_is_directory=True)


def remove_link(link):
    """Remove a link or junction itself, never what it points to."""
    if not is_link(link):
        raise OSError('refusing to remove %s: it is not a link' % link)
    if os.path.islink(link) and not IS_WINDOWS:
        os.unlink(link)
    else:
        os.rmdir(link)  # on a junction this removes the junction only; on a real non-empty folder it fails


def profile_values(text):
    """The parsed json block under PROFILE_HEADING, or None."""
    i = text.find(PROFILE_HEADING)
    if i < 0:
        return None
    m = re.search(r'^```json[ \t]*\r?\n(.*?)^```', text[i:], re.S | re.M)
    if not m:
        return None
    try:
        v = json.loads(m.group(1))
    except ValueError:
        return None
    return v if isinstance(v, dict) else None


def render_profile(example_text, python_path):
    """The example with the interpreter filled in; ValueError if the example cannot take it."""
    if example_text.count(PLACEHOLDER) != 1:
        raise ValueError('the example profile must hold the interpreter placeholder exactly once')
    out = example_text.replace(PLACEHOLDER, json.dumps(python_path)[1:-1])
    v = profile_values(out)
    if v is None or v.get('python') != python_path:
        raise ValueError('the example profile has no valid values block')
    return out


def _parse_version(s):
    m = re.search(r'(\d+)\.(\d+)\.(\d+)', s or '')
    return tuple(int(x) for x in m.groups()) if m else None


def claude_version(claude_path):
    try:
        r = subprocess.run([claude_path, '--version'], capture_output=True, text=True, timeout=30)
        return _parse_version(r.stdout)
    except (OSError, subprocess.SubprocessError):
        return None


def find_git_bash(git_path):
    """Git for Windows' own bash, found from git's location; a bash on PATH may be WSL's."""
    d = os.path.dirname(os.path.realpath(git_path))
    for _ in range(4):
        for rel in (('bin', 'bash.exe'), ('usr', 'bin', 'bash.exe')):
            p = os.path.join(d, *rel)
            if os.path.isfile(p):
                return p
        d = os.path.dirname(d)
    return None


def check_prerequisites(repo):
    """Returns (failures, warnings, notes). Changes nothing."""
    fails, warns, notes = [], [], []
    v = sys.version_info
    if (v.major, v.minor) < MIN_PYTHON:
        fails.append('Python %d.%d or later is required; this is %d.%d (%s).'
                     % (MIN_PYTHON + (v.major, v.minor, sys.executable)))
    else:
        notes.append('Python %d.%d.%d at %s' % (v.major, v.minor, v.micro, sys.executable))
        if (v.major, v.minor) != (3, 14):
            warns.append('The tests run on Python 3.14 only; this is %d.%d.' % (v.major, v.minor))
    git = shutil.which('git')
    if not git:
        fails.append('git was not found on PATH.')
    else:
        notes.append('git at ' + git)
        if IS_WINDOWS:
            bash = find_git_bash(git)
            if bash:
                notes.append('Git Bash at ' + bash)
            else:
                fails.append("Git Bash was not found next to git: the hooks are registered to run in `bash`.")
    claude = shutil.which('claude')
    if not claude:
        fails.append('claude (Claude Code) was not found on PATH.')
    else:
        ver = claude_version(claude)
        if ver is None:
            warns.append('Could not read the version of claude at %s.' % claude)
        elif ver < MIN_CLAUDE:
            warns.append('claude %s is older than %s, the lowest version the harness facts were verified on.'
                         % ('.'.join(map(str, ver)), '.'.join(map(str, MIN_CLAUDE))))
            notes.append('claude at %s' % claude)
        else:
            notes.append('claude %s at %s' % ('.'.join(map(str, ver)), claude))
    try:
        names = skills_of(repo)
    except ValueError as e:
        fails.append(str(e))
        return fails, warns, notes
    for name in names:
        if not os.path.isfile(os.path.join(repo, 'skills', name, 'SKILL.md')):
            fails.append('This checkout has no skills/%s/SKILL.md.' % name)
    ex = os.path.join(repo, 'skills', names[0], 'LOCAL.example.md')
    try:
        with open(ex, encoding='utf-8') as f:
            render_profile(f.read(), sys.executable)
    except (OSError, ValueError) as e:
        fails.append('The example profile %s is unusable: %s' % (ex, e))
    return fails, warns, notes


def plan_install(repo, cfg, replace, old_checkout=None):
    """Returns (actions, conflicts, notes). An action is (kind, name, detail). Reads only.

    Order matters: the other generation's link goes first, then the profile folder's rename, so that a backup
    made by --replace lands in the renamed folder, then this generation's links."""
    (this_skill, this_prof), (other_skill, other_prof) = detect_generation(repo)
    actions, conflicts, notes = [], [], []
    old_roots = [old_checkout] if old_checkout else []

    # 2. the other generation's skill link: removed when it is ours, otherwise reported and left
    olink = os.path.join(cfg, 'skills', other_skill)
    foreign_olink, unlink_old = False, None
    if os.path.lexists(olink):
        ours = [os.path.join(r, 'skills', other_skill) for r in [repo] + old_roots]
        if is_link(olink) and any(points_to(olink, t) for t in ours):
            unlink_old = ('unlink-old', other_skill, olink)  # added after the profile rename: see below
        else:
            foreign_olink = True
            notes.append('%s is not a link to this checkout, so it is not ours. Reported and left.' % olink)

    # 3. the other generation's profile folder: one rename; both present changes nothing
    oprof, nprof = os.path.join(cfg, other_prof), os.path.join(cfg, this_prof)
    way_past = ('to get past a link that is not ours, run --uninstall from the other checkout, or, if that checkout '
                'was only renamed, name its old path with --old-checkout <path>.')
    if os.path.lexists(oprof) and other_prof != this_prof:
        if os.path.lexists(nprof):
            conflicts.append('Both profile folders exist (%s and %s). Nothing is renamed or merged; move or remove '
                             'one by hand, then run again.%s'
                             % (oprof, nprof, (' Also, ' + way_past) if foreign_olink else ''))
        elif foreign_olink and not is_link(olink):
            conflicts.append('%s is a real folder or file, not ours, and the profile folder %s goes with the other '
                             'generation. This run changes nothing, --replace or not: a link, a profile or a rename '
                             'made now would leave two profile folders for the next run. Move it away by hand, then '
                             'run again.' % (olink, oprof))
        elif foreign_olink:
            conflicts.append('%s is another install\'s link, not ours, and the profile folder %s goes with the '
                             'other generation. This run changes nothing, --replace or not: a link, a profile or a '
                             'rename made now would leave two profile folders for the next run. %s'
                             % (olink, oprof, way_past[0].upper() + way_past[1:]))
        elif is_link(oprof) or not os.path.isdir(oprof):
            conflicts.append('%s is not a plain folder. Left untouched; it cannot be renamed safely.' % oprof)
        else:
            actions.append(('profile-rename', oprof, nprof))
    if unlink_old:  # after the rename: if the rename fails, the old link is still there and a rerun finishes
        actions.append(unlink_old)

    # 4. this generation's links
    for name in (this_skill, COMPACTION):
        link = os.path.join(cfg, 'skills', name)
        target = os.path.join(repo, 'skills', name)
        state = classify(link, target, repo)
        if state == 'other-link' and any(points_to(link, os.path.join(r, 'skills', name)) for r in old_roots):
            state = 'old-path'
        if state == 'in-checkout':
            conflicts.append('%s resolves to %s, inside this checkout (a linked parent folder?). It is the checkout\'s '
                             'own folder: never moved, not even with --replace. Point --config-dir or CLAUDE_CONFIG_DIR '
                             'at a folder whose skills/ is not a link into this checkout.'
                             % (link, os.path.realpath(link)))
        elif state == 'absent':
            actions.append(('link', name, link))
        elif state == 'ours':
            actions.append(('keep', name, link))
        elif state == 'old-path':
            actions.append(('relink', name, link))
        elif replace:
            actions.append(('backup+link', name, link))
        else:
            what = 'a link to somewhere else' if state == 'other-link' else 'a real folder or file'
            more = (' If it points into a checkout folder that was renamed, name that folder\'s old path with '
                    '--old-checkout.') if state == 'other-link' else ''
            conflicts.append('%s is %s. Left untouched. Run with --replace to move it to a dated backup first.%s'
                             % (link, what, more))
    prof = os.path.join(nprof, 'LOCAL.md')
    renamed = any(a[0] == 'profile-rename' for a in actions)
    if os.path.lexists(os.path.join(oprof, 'LOCAL.md') if renamed else prof):
        actions.append(('profile-keep', 'LOCAL.md', prof))
    else:
        actions.append(('profile-create', 'LOCAL.md', prof))
    return actions, conflicts, notes


def describe(action, repo, backup_root):
    kind, name, detail = action
    return {
        'unlink-old': 'remove the old-generation link %s (it points to this checkout\'s skills/%s; only the link goes)'
                      % (detail, name),
        'profile-rename': 'rename the profile folder %s to %s (one rename; its files are not copied or edited)'
                          % (name, detail),
        'link': 'link %s -> %s' % (detail, os.path.join(repo, 'skills', name)),
        'relink': 'remake %s -> %s (it pointed into the renamed checkout)'
                  % (detail, os.path.join(repo, 'skills', name)),
        'keep': '%s already linked, no change' % detail,
        'backup+link': 'move %s%s to %s, then link it to %s'
                       % (detail, (' (a link to %s; only the link moves)' % os.path.realpath(detail))
                          if is_link(detail) else '',
                          os.path.join(backup_root, name), os.path.join(repo, 'skills', name)),
        'profile-keep': 'profile %s exists, never edited' % detail,
        'profile-create': 'create profile %s from the example, python = %s' % (detail, sys.executable),
    }[kind]


def backup_root_for(cfg, profile_dir, now=None):
    stamp = (now or datetime.datetime.now()).strftime('%Y%m%d-%H%M%S')
    return os.path.join(cfg, profile_dir, 'backup-' + stamp)


def _makedirs(path, changed):
    """os.makedirs that records each folder it really creates, outermost first."""
    missing, p = [], os.path.abspath(path)
    while not os.path.lexists(p):
        missing.append(p)
        parent = os.path.dirname(p)
        if parent == p:
            break
        p = parent
    os.makedirs(path, exist_ok=True)
    for m in reversed(missing):
        changed.append('created folder %s' % m)


def apply_install(repo, cfg, actions, backup_root, changed, current):
    """Performs the plan. Appends each completed change to `changed`; `current` (a list) always holds the action
    in progress, so a caller that catches an exception knows what failed."""
    for kind, name, detail in actions:
        current[:] = [describe((kind, name, detail), repo, backup_root)]
        target = os.path.join(repo, 'skills', name)
        if kind == 'unlink-old':
            remove_link(detail)
            changed.append('removed link %s' % detail)  # recorded at once: a later failure must report it
        elif kind == 'profile-rename':
            os.rename(name, detail)
            changed.append('renamed %s to %s' % (name, detail))
        elif kind == 'relink':
            remove_link(detail)
            changed.append('removed link %s' % detail)
            make_link(detail, target)
            changed.append('relinked %s -> %s' % (detail, target))
        elif kind in ('link', 'backup+link'):
            _makedirs(os.path.dirname(detail), changed)
            if kind == 'backup+link':
                _makedirs(backup_root, changed)
                dest = os.path.join(backup_root, name)
                n = 1
                while os.path.lexists(dest):
                    n += 1
                    dest = os.path.join(backup_root, '%s-%d' % (name, n))
                os.rename(detail, dest)
                changed.append('moved %s to %s' % (detail, dest))
            make_link(detail, target)
            changed.append('linked %s -> %s' % (detail, target))
        elif kind == 'profile-create':
            with open(os.path.join(repo, 'skills', skills_of(repo)[0], 'LOCAL.example.md'), encoding='utf-8') as f:
                text = render_profile(f.read(), sys.executable)
            _makedirs(os.path.dirname(detail), changed)
            with open(detail, 'x', encoding='utf-8', newline='\n') as f:  # 'x': never overwrite
                f.write(text)
            changed.append('created %s' % detail)


def install(repo, cfg, replace=False, dry_run=False, out=print, old_checkout=None):
    if _inside(cfg, repo):
        out('The config folder %s is inside this checkout (%s). Nothing was changed. Choose a config folder outside it.'
            % (cfg, repo))
        return 1
    fails, warns, notes = check_prerequisites(repo)
    out('Prerequisites:')
    for n in notes:
        out('  ok    ' + n)
    for w in warns:
        out('  warn  ' + w)
    for f in fails:
        out('  FAIL  ' + f)
    if fails:
        out('A check failed. Nothing was changed.')
        return 1
    (this_skill, this_prof), _ = detect_generation(repo)
    backup_root = backup_root_for(cfg, this_prof)
    actions, conflicts, notes = plan_install(repo, cfg, replace, old_checkout)
    out('Config folder: %s' % cfg)
    out('Plan:')
    for a in actions:
        out('  ' + describe(a, repo, backup_root))
    for n in notes:
        out('  note  ' + n)
    for c in conflicts:
        out('  CONFLICT  ' + c)
    if conflicts:
        out('Nothing was changed.')
        return 1
    prof = os.path.join(cfg, this_prof, 'LOCAL.md')
    values_prof = prof  # where the profile is now: still in the old folder until the rename
    if any(a[0] == 'profile-rename' for a in actions):
        values_prof = os.path.join(cfg, detect_generation(repo)[1][1], 'LOCAL.md')
    if os.path.isfile(values_prof):
        try:
            with open(values_prof, encoding='utf-8') as f:
                has_values = profile_values(f.read()) is not None
        except (OSError, ValueError):
            has_values = False
        if not has_values:
            out('  note  your profile has no "%s" block; see %s for its form. It was not touched.'
                % (PROFILE_HEADING[3:], os.path.join(repo, 'skills', this_skill, 'LOCAL.example.md')))
    if dry_run:
        out('Dry run: nothing was changed.')
        return 0
    changed, current = [], []
    try:
        apply_install(repo, cfg, actions, backup_root, changed, current)
    except Exception as e:  # report exactly what happened, whatever failed
        out('FAILED: %s: %s' % (type(e).__name__, e))
        out('  while doing: %s' % (current[0] if current else '(nothing yet)'))
        out('Changed before the failure:' if changed else 'Nothing had been changed before the failure.')
        for c in changed:
            out('  ' + c)
        out('Run the installer again to finish: it converges from wherever it stopped.')
        moved = [c for c in changed if c.startswith('moved ')]
        if moved or os.path.isdir(backup_root):
            out('Backup folder: %s' % backup_root)
            out('To restore a moved folder, move it back to its old path (the "moved ... to ..." lines above).')
        return 1
    out('Changed:' if changed else 'Nothing changed: everything was already in place.')
    for c in changed:
        out('  ' + c)
    out('Next: edit the profile (%s): model ids, owner, machine rules. Then run /%s in your project.' % (prof, this_skill))
    out('Update: git pull in this checkout, which stays on main. Remove: install.py --uninstall.')
    return 0


def uninstall(repo, cfg, out=print):
    if _inside(cfg, repo):
        out('The config folder %s is inside this checkout (%s). Nothing was changed. Choose a config folder outside it.'
            % (cfg, repo))
        return 1
    removed, left = [], []
    current = []
    try:
        (_, this_prof), _o = detect_generation(repo)
        for name in skills_of(repo):
            link = os.path.join(cfg, 'skills', name)
            state = classify(link, os.path.join(repo, 'skills', name), repo)
            if state == 'ours':
                current[:] = [link]
                remove_link(link)
                removed.append(link)
            elif state == 'absent':
                out('  %s: not installed' % link)
            else:
                left.append(link)
    except Exception as e:  # report exactly what happened, whatever failed
        out('FAILED: %s: %s' % (type(e).__name__, e))
        out('  while removing: %s' % (current[0] if current else '(nothing yet)'))
        out('Removed before the failure:' if removed else 'Nothing had been removed before the failure.')
        for r in removed:
            out('  ' + r)
        return 1
    out('Removed:' if removed else 'Removed nothing.')
    for r in removed:
        out('  ' + r)
    for l in left:
        out('  Left %s: it is not a link to this checkout.' % l)
    (_, _), (other_skill, _op) = detect_generation(repo)
    olink = os.path.join(cfg, 'skills', other_skill)
    if is_link(olink) and points_to(olink, os.path.join(repo, 'skills', other_skill)):
        out('  Left %s: a link of ours from the other generation of names. Run the installer in a checkout of that '
            'generation, or remove the link by hand.' % olink)
    out('Stays, remove by hand if you want it gone:')
    out('  the profile and any backups: %s' % os.path.join(cfg, this_prof))
    out("  the gauge's state folder: ROLEOPT_STATE_DIR, else ~/.claude/roleopt-state")
    out('  in each project that uses CEO Trio: the four hook entries in .claude/settings.local.json,')
    out('  .claude/roleopt.json, the role skills in .claude/skills and the board.')
    out('Until those hook entries are removed, those projects show a failed-hook notice on every prompt.')
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(description="Install CEO Trio's two entry-point skills into Claude Code.")
    p.add_argument('--uninstall', action='store_true', help='remove our links only, and say what stays')
    p.add_argument('--replace', action='store_true', help='move a conflicting folder or link to a dated backup')
    p.add_argument('--dry-run', action='store_true', help='check and print the plan, change nothing')
    p.add_argument('--config-dir', help='the Claude Code config folder (default: CLAUDE_CONFIG_DIR, else ~/.claude)')
    p.add_argument('--old-checkout', help='the path this checkout had before it was renamed: links into it count '
                   'as ours and are remade')
    a = p.parse_args(argv)
    repo, cfg = repo_root(), config_dir(a.config_dir)
    if a.uninstall:
        return uninstall(repo, cfg)
    return install(repo, cfg, replace=a.replace, dry_run=a.dry_run,
                   old_checkout=os.path.abspath(a.old_checkout) if a.old_checkout else None)


if __name__ == '__main__':
    sys.exit(main())
