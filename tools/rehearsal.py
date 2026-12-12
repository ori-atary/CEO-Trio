#!/usr/bin/env python3
"""Rehearse the ATRIO cut-over's mechanical steps in a fixture, and undo them. Standard library only.

It never touches the real Claude Code config folder, the main checkout or origin. Everything happens in a work
folder you name, which must be outside the source checkout and outside any real config folder:

    <work>/local/repo     a clone of the source checkout at the given commit (its origin removed)
    <work>/local/config   the scratch config folder, passed to the installer as --config-dir
    <work>/local/home     HOME and USERPROFILE for every command, so no default path can reach the real home
    <work>/rehearsal.log  one line per step; <work>/logs/ holds each step's full output

With --wsl-distro ceo-trio-test the same sequence also runs inside that distribution (the only one allowed), in
/tmp/atrio-rehearsal/<work name>.

The sequence (a failed mechanical step stops the run; a failed check does not):
  fixture, baseline-install, rename, install, window-ready (the new skill is linked: the CEO's window can open),
  arming-variable (the interpreter variable is set and runs, before any arming), patch, checks (suite, name check, skills links match the checkout,
  installer dry run reports no change), optional headless boots, undo (revert, install again), undo checks (the
  config folder equals the baseline, links match, dry run reports no change).

Usage:
    <python> tools/rehearsal.py run --work DIR --checkout DIR --commit REV --rename-script FILE --patch FILE ...
    <python> tools/rehearsal.py snapshot CONFIG ROOT        (used by `run`, also inside WSL)
"""
import argparse
import hashlib
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import time

ALLOWED_DISTRO = 'ceo-trio-test'
# The only lines the installer's plan may hold when nothing is to change; any other plan line (link, move, create,
# remove, rename, remake, ...) announces a change. A plan that cannot be found fails loudly.
QUIET_PLAN_LINE = r'already linked, no change|exists, never edited|^note\b'
DEFAULT_SUITE = '{py} -m pytest skills tools -q -p no:cacheprovider'
PREFIX = '\\\\?\\'
# Synthetic stand-ins for a project's untracked state (the seat folder, laid out as the gauge makes it, and the settings
# variable). Made up here,
# never copied from a real project; the patch's hand steps for them are rehearsed against these.
SEED = {
    '.claude/trio/seats/synthetic-seat': 'synthetic seat file\n',
    '.claude/trio/seats/.gitignore': '*\n',  # the gauge writes this when it makes the folder, so the folder ignores itself
    '.claude/settings.local.json': '{"env": {"TRIO_PY": "/synthetic/interpreter"}}\n',
}


# ---- snapshot of a config folder -------------------------------------------------------------------------------

def _is_link(path):
    return os.path.islink(path) or bool(getattr(os.path, 'isjunction', lambda p: False)(path))


def _norm(p):
    if p.startswith(PREFIX):
        p = p[len(PREFIX):]
    return os.path.normcase(os.path.normpath(p))


def _rel_to(path, root):
    p, r = _norm(path), _norm(root)
    if p == r:
        return 'ROOT'
    if p.startswith(r + os.sep):
        return 'ROOT/' + p[len(r) + 1:].replace(os.sep, '/')
    return p.replace(os.sep, '/')


def snapshot(config, root):
    """The config folder as data: every path, a link's target (relative to `root` when inside it) and whether it
    dangles, a file's hash. Never follows a link. Also lists the checkout's own skills folders."""
    entries = {}

    def walk(d, rel):
        try:
            names = sorted(os.listdir(d))
        except OSError:
            return
        for n in names:
            p, r = os.path.join(d, n), (rel + '/' + n if rel else n)
            if _is_link(p):
                entries[r] = {'type': 'link', 'target': _rel_to(os.readlink(p), root), 'dangling': not os.path.exists(p)}
            elif os.path.isdir(p):
                entries[r] = {'type': 'dir'}
                walk(p, r)
            else:
                with open(p, 'rb') as f:
                    entries[r] = {'type': 'file', 'sha256': hashlib.sha256(f.read()).hexdigest()}

    walk(config, '')
    sk = os.path.join(root, 'skills')
    skills = sorted(n for n in os.listdir(sk) if os.path.isfile(os.path.join(sk, n, 'SKILL.md'))) if os.path.isdir(sk) else []
    return {'entries': entries, 'skills': skills}


def links_problems(snap):
    """Problems with the skill links: each must point at an existing skills/<name> of the checkout, and every skill
    of the checkout must be linked. A link to a skill the checkout no longer has (the other generation) is a problem."""
    probs, linked = [], set()
    for path, e in snap['entries'].items():
        if e['type'] == 'link' and path.startswith('skills/') and path.count('/') == 1:
            name = path.split('/')[1]
            linked.add(name)
            if e['dangling']:
                probs.append('%s is a dangling link to %s' % (path, e['target']))
            elif e['target'] != 'ROOT/skills/' + name:
                probs.append('%s points to %s, not to the checkout\'s skills/%s' % (path, e['target'], name))
            elif name not in snap['skills']:
                probs.append('%s links a skill the checkout does not have' % path)
    for name in snap['skills']:
        if name not in linked:
            probs.append('the checkout\'s skills/%s is not linked' % name)
    return probs


def diff_snapshots(a, b):
    out = []
    ea, eb = a['entries'], b['entries']
    for k in sorted(set(ea) | set(eb)):
        if k not in eb:
            out.append('missing now: %s' % k)
        elif k not in ea:
            out.append('new now: %s' % k)
        elif ea[k] != eb[k]:
            out.append('changed: %s %s -> %s' % (k, ea[k], eb[k]))
    return out


# ---- where commands run: this host, or the WSL distribution -----------------------------------------------------

class Target:
    def __init__(self, kind, py, work, host_log, distro=None, timeout=900):
        self.kind, self.py, self.work, self.host_log, self.distro, self.timeout = kind, py, work, host_log, distro, timeout
        self.sep = '/' if kind == 'wsl' else os.sep
        self.repo = self.join(work, 'repo')
        self.config = self.join(work, 'config')
        self.home = self.join(work, 'home')

    def join(self, *parts):
        return '/'.join(p.rstrip('/') for p in parts) if self.kind == 'wsl' else os.path.join(*parts)

    def to_target(self, host_path):
        """A host path as this target sees it."""
        if self.kind != 'wsl':
            return host_path
        m = re.match(r'^([A-Za-z]):[\\/](.*)$', host_path)
        if not m:
            return host_path.replace('\\', '/')
        return '/mnt/%s/%s' % (m.group(1).lower(), m.group(2).replace('\\', '/'))

    def env(self, extra=None):
        e = {'PYTEST_DISABLE_PLUGIN_AUTOLOAD': '1', 'CLAUDE_CONFIG_DIR': self.config, 'HOME': self.home,
             'USERPROFILE': self.home, 'GIT_TERMINAL_PROMPT': '0'}
        e.update(extra or {})
        return e

    def run(self, argv, cwd=None, extra_env=None, timeout=None):
        """Returns (returncode, combined output). 124 on timeout. stdin is always closed."""
        timeout = timeout or self.timeout
        env = self.env(extra_env)
        if self.kind == 'wsl':
            full = ['wsl', '-d', self.distro]
            if cwd:
                full += ['--cd', cwd]
            full += ['-e', 'env'] + ['%s=%s' % kv for kv in env.items()] + list(argv)
            kw = {}
        else:
            full, kw = list(argv), {'cwd': cwd, 'env': dict(os.environ, **env)}
        try:
            r = subprocess.run(full, stdin=subprocess.DEVNULL, capture_output=True, timeout=timeout, **kw)
        except subprocess.TimeoutExpired:
            return 124, 'TIMEOUT after %s s: %s' % (timeout, ' '.join(map(str, argv)))
        except OSError as e:
            return 127, 'could not start %s: %s' % (argv[0], e)
        text = (r.stdout + r.stderr).decode('utf-8', 'replace').replace('\x00', '')
        return r.returncode, text

    def git(self, *args, cwd=None, timeout=None):
        return self.run(['git', '-c', 'safe.directory=*'] + list(args), cwd=cwd or self.repo, timeout=timeout)

    def mkdirs(self, path):
        if self.kind == 'wsl':
            return self.run(['mkdir', '-p', path])[0] == 0
        os.makedirs(path, exist_ok=True)
        return True

    def rename(self, src, dst):
        if self.kind == 'wsl':
            rc, out = self.run(['mv', src, dst])
            return rc == 0, out
        try:
            os.rename(src, dst)
            return True, ''
        except OSError as e:
            return False, str(e)

    def copy_tree(self, src, dst):
        """A copy, never a move: the source stays."""
        if self.kind == 'wsl':
            rc, out = self.run(['cp', '-a', src, dst])
            return rc == 0, out
        try:
            shutil.copytree(src, dst)
            return True, ''
        except OSError as e:
            return False, str(e)

    def copy_file(self, host_src, dest):
        if self.kind == 'wsl':
            return self.run(['cp', self.to_target(host_src), dest])[0] == 0
        shutil.copyfile(host_src, dest)
        return True


def _samepath(a, b):
    n = lambda p: os.path.normcase(os.path.normpath(p.replace('\\', '/')))  # noqa: E731
    return n(a) == n(b)


def project_key(path):
    """The folder name Claude Code keeps a project's transcripts and memory under, inside <config>/projects.

    Rule: every character that is not an ASCII letter or digit becomes '-'. Evidence, not a guess: (1) Claude Code's
    own documentation ("Explore the .claude directory", `claude purge ... --dry-run` example) shows the project
    /home/user/work/my-repo kept in projects/-home-user-work-my-repo; (2) the project folders seen on a Windows
    machine fit it, for example a path under the user's folder with a dot-folder in it becoming '--' (the colon, the
    backslash and the dot each one '-'), and the drive letter keeping its case. Not covered by that evidence: non-ASCII
    characters and underscores, which a fixture path avoids. The rule is pinned by test examples, not by the program.
    """
    return re.sub(r'[^A-Za-z0-9]', '-', path)


# ---- the guards that keep a rehearsal away from real state -----------------------------------------------------

def _inside(path, root):
    p, r = _norm(os.path.realpath(path)), _norm(os.path.realpath(root))
    return p == r or p.startswith(r + os.sep)


def check_work_is_safe(work, checkout):
    """Raises ValueError when the work folder could reach the source checkout or a real config folder."""
    home = os.path.expanduser('~')
    reals = [os.path.join(home, '.claude')]
    if os.environ.get('CLAUDE_CONFIG_DIR'):
        reals.append(os.environ['CLAUDE_CONFIG_DIR'])
    if _inside(work, checkout) or _inside(checkout, work):
        raise ValueError('the work folder and the source checkout must not contain one another')
    for r in reals:
        if _inside(work, r) or _inside(r, work):
            raise ValueError('the work folder and the real config folder %s must not contain one another' % r)
    if os.path.isdir(work) and os.listdir(work):
        raise ValueError('the work folder %s is not empty; a rehearsal starts from nothing' % work)


# ---- the hook for the headless boots (phase 2 runs it) -----------------------------------------------------------

def boot_command(claude, role_command, max_budget_usd, model=None):
    """The headless boot of one role command. A budget is required; the caller's timeout is checked in boot_roles."""
    if not max_budget_usd or float(max_budget_usd) <= 0:
        raise ValueError('a headless boot needs --max-budget-usd above zero')
    cmd = [claude, '-p', role_command, '--max-budget-usd', str(max_budget_usd), '--permission-mode', 'bypassPermissions']
    if model:
        cmd += ['--model', model]
    return cmd


def boot_roles(target, claude, roles, max_budget_usd, timeout, expect=None):
    """Runs one headless boot per role in the fixture. `roles` is a list of (command, model or None).
    Returns a list of (command, ok, detail). Requires a budget and a timeout; the caller runs it only on purpose."""
    if not timeout or timeout <= 0:
        raise ValueError('a headless boot needs a timeout')
    results = []
    for command, model in roles:
        rc, text = target.run(boot_command(claude, command, max_budget_usd, model), cwd=target.repo, timeout=timeout)
        ok = rc == 0 and bool(text.strip()) and (re.search(expect, text) is not None if expect else True)
        results.append((command, ok, 'rc=%s%s' % (rc, '' if ok else ': ' + text.strip()[-300:]), text))
    return results


# ---- the run ----------------------------------------------------------------------------------------------------

class Log:
    def __init__(self, path, logs_dir, prefix):
        self.path, self.logs_dir, self.prefix, self.n, self.failed = path, logs_dir, prefix, 0, 0
        os.makedirs(logs_dir, exist_ok=True)

    def write(self, status, name, detail='', output=None):
        self.n += 1
        if status == 'FAIL':
            self.failed += 1
        line = '[%s] %s %s%s%s' % (time.strftime('%H:%M:%S'), status, self.prefix, name, (': ' + detail) if detail else '')
        if output is not None:
            fn = os.path.join(self.logs_dir, '%s%02d-%s.txt' % (self.prefix.replace(':', '-'), self.n, name))
            with open(fn, 'w', encoding='utf-8') as f:
                f.write(output)
        with open(self.path, 'a', encoding='utf-8') as f:
            f.write(line + '\n')
        print(line)
        return status == 'PASS'


def _last(text, n=300):
    t = text.strip()
    return t[-n:] if len(t) > n else t


def rehearse(t, a, log):
    """One full sequence on one target. Returns True when no step failed."""
    w = log.write
    root = t.work
    if not t.mkdirs(root) or not t.mkdirs(t.home) or not t.mkdirs(t.config):
        return w('FAIL', 'fixture', 'could not create the work folders') and False
    # 1. the fixture
    rc, out = t.git('clone', '--no-hardlinks', t.to_target(a.checkout), t.repo, cwd=root)
    if rc == 0:
        rc, out2 = t.git('checkout', '--detach', a.commit)
        out += out2
    if rc == 0:
        for cmd in (['remote', 'remove', 'origin'], ['config', 'user.name', 'rehearsal'],
                    ['config', 'user.email', 'rehearsal@example.invalid'], ['config', 'commit.gpgsign', 'false'],
                    ['switch', '-c', 'rehearsal']):
            r, o = t.git(*cmd)
            out += o
            rc = rc or r
    if rc != 0:
        return w('FAIL', 'fixture', 'clone or checkout of %s failed: %s' % (a.commit, _last(out)), out) and False
    _, head = t.git('rev-parse', 'HEAD')
    w('PASS', 'fixture', 'clone at %s, origin removed, config %s' % (head.strip()[:12], t.config), out)

    py, installer = t.py, a.installer
    if installer and os.path.isabs(installer):
        if not t.copy_file(installer, t.join(t.repo, 'install.py')):
            return w('FAIL', 'installer-copy', 'could not copy %s into the fixture' % installer) and False
        installer = 'install.py'
        t.git('add', 'install.py')
        t.git('commit', '-q', '-m', 'rehearsal: installer under test')
    installer = installer or 'install.py'

    inst_extra = []

    def run_installer(extra=()):
        return t.run([py, installer, '--config-dir', t.config] + inst_extra + list(extra), cwd=t.repo)

    def seed_hashes():
        code = ('import hashlib,json,os,sys\nr={}\nfor k in json.loads(sys.argv[1]):\n p=os.path.join(sys.argv[2],k)\n'
                ' r[k]=hashlib.sha256(open(p,"rb").read()).hexdigest() if os.path.isfile(p) else None\nprint(json.dumps(r))')
        rc, o = t.run([py, '-c', code, json.dumps(sorted(k for k in SEED if k != '.claude/settings.local.json')), t.repo])  # the harness itself edits that file
        return o.strip() if rc == 0 else None

    def snap():
        rc, out = t.run([py, t.to_target(os.path.abspath(__file__)), 'snapshot', t.config, t.repo])
        if rc != 0:
            return None, out
        try:
            return json.loads(out[out.index('{'):]), out
        except ValueError:
            return None, out

    seeded = None
    if a.seed_untracked:
        code = ('import json,os,sys\nfor k,v in json.loads(sys.argv[1]).items():\n p=os.path.join(sys.argv[2],k)\n'
                ' os.makedirs(os.path.dirname(p),exist_ok=True)\n open(p,"w",newline="\\n").write(v)')
        rc, out = t.run([py, '-c', code, json.dumps(SEED), t.repo])
        seeded = seed_hashes() if rc == 0 else None
        if seeded is None:
            return w('FAIL', 'seed-untracked', _last(out), out) and False
        w('PASS', 'seed-untracked', 'synthetic seat folder and settings.local.json written (%d files)' % len(SEED))

    # 2. baseline: the machine as it is before the cut-over
    rc, out = run_installer()
    if rc != 0:
        return w('FAIL', 'baseline-install', 'rc=%s: %s' % (rc, _last(out)), out) and False
    base_snap, o = snap()
    if base_snap is None:
        return w('FAIL', 'baseline-snapshot', _last(o), o) and False
    w('PASS', 'baseline-install', '%d entries in the config folder' % len(base_snap['entries']), out)
    _, base = t.git('rev-parse', 'HEAD')
    base = base.strip()

    def commit_if_dirty(message):
        _, st = t.git('status', '--porcelain')
        if st.strip():
            # `add -u`, never `add -A`: an untracked file (a private seat file) must not be swept into the commit
            t.git('add', '-u')
            return t.git('commit', '-q', '-m', message)
        return 0, ''

    # 2b. patches the rename branch carries besides the script's output, applied first (the script then converts them)
    for pp in a.pre_rename_patch:
        rc, out = t.git('apply', '--index', t.to_target(pp))
        if rc == 0:
            rc, o = commit_if_dirty('rehearsal: pre-rename patch %s' % os.path.basename(pp))
            out += o
        if rc != 0:
            return w('FAIL', 'pre-rename-patch', '%s: rc=%s: %s' % (os.path.basename(pp), rc, _last(out)), out) and False
        w('PASS', 'pre-rename-patch', '%s applied and committed' % os.path.basename(pp), out)

    # 3. the rename script
    rc, out = t.run([py, t.to_target(a.rename_script)] + list(a.rename_arg), cwd=t.repo)
    if rc == 0:
        commit_if_dirty('rehearsal: rename script output')
        _, st = t.git('status', '--porcelain', '--untracked-files=all')
        stray = [l[3:] for l in st.splitlines() if l.startswith('?? ')]
    if rc != 0:
        return w('FAIL', 'rename', 'rc=%s: %s' % (rc, _last(out)), out) and False
    w('PASS', 'rename', 'script ran, rc=0', out)
    if stray:
        # Found by the first rehearsal: the rename changes .gitignore, so an old ignored path (the seat folder) stops
        # being ignored and shows as untracked in the main checkout, one `git add -A` from a public commit.
        w('WARN', 'untracked-after-rename', '%d untracked path(s) no longer ignored: %s' % (len(stray), ', '.join(stray[:4])))

    # 3b. the fourth piece of the rename branch: the temporary README line goes, and nothing else in the README moves
    readme = t.join(t.repo, 'README.md')
    code = ('import re,sys\np=sys.argv[1]\ntry:\n t=open(p,encoding="utf-8",newline="").read()\nexcept OSError:\n sys.exit(4)\n'
            'n=re.subn(sys.argv[2]+"\\r?\\n?","",t,flags=re.M)\nif n[1]==0:\n sys.exit(4)\n'
            'open(p,"w",encoding="utf-8",newline="").write(n[0])\nprint(n[1])')
    rc, out = t.run([py, '-c', code, readme, a.readme_line_regex])
    if rc == 4:
        w('SKIP', 'readme-temp-line', 'no README.md line matches %s' % a.readme_line_regex)
    elif rc != 0:
        return w('FAIL', 'readme-temp-line', _last(out), out) and False
    else:
        _, num = t.git('diff', '--numstat', '--', 'README.md')
        added, deleted = (num.split() + ['?', '?'])[:2]
        if (added, deleted) != ('0', '1'):
            return w('FAIL', 'readme-temp-line', 'expected exactly one README line removed and none added, got +%s -%s' % (added, deleted), num) and False
        commit_if_dirty('rehearsal: delete the README temporary line')
        w('PASS', 'readme-temp-line', 'one line removed, the rest of README.md is unchanged by this piece')

    # 3c. the fifth piece: the README's version (its badge and its status line) follows the converted standard's
    code = ('import json,os,re,sys\nroot=sys.argv[1]\nstd=None\n'
            'for d in ("atrio","trio"):\n f=os.path.join(root,"skills",d,"STANDARD.md")\n'
            ' if os.path.isfile(f):\n  m=re.search(r"\\(v(\\d+\\.\\d+), in force since",open(f,encoding="utf-8").read())\n'
            '  if m:\n   std=m.group(1)\n   break\n'
            'p=os.path.join(root,"README.md")\nif std is None or not os.path.isfile(p):\n print(json.dumps({"skip":True}))\n sys.exit(0)\n'
            't=open(p,encoding="utf-8",newline="").read()\n'
            'pats=[r"(Standard-v)(\\d+\\.\\d+)(-)",r"(Version )(\\d+\\.\\d+)( of the operating standard)"]\n'
            'found=[bool(re.search(x,t)) for x in pats]\n'
            'if not any(found):\n print(json.dumps({"skip":True}))\n sys.exit(0)\n'
            'for x in pats:\n t=re.sub(x,lambda m:m.group(1)+std+m.group(3),t)\n'
            'open(p,"w",encoding="utf-8",newline="").write(t)\n'
            'after=[m.group(2) for x in pats for m in re.finditer(x,t)]\n'
            'print(json.dumps({"std":std,"readme":after,"found":found}))')
    rc, out = t.run([py, '-c', code, t.repo])
    try:
        res = json.loads(out[out.index('{'):])
    except ValueError:
        res = None
    if rc != 0 or res is None:
        return w('FAIL', 'readme-version', _last(out), out) and False
    if res.get('skip'):
        w('SKIP', 'readme-version', 'the standard has no "(vX.Y, in force since" heading or the README has no version badge or status line')
    elif any(v != res['std'] for v in res['readme']):
        return w('FAIL', 'readme-version', "the README's version %s disagrees with the standard's v%s" % (res['readme'], res['std'])) and False
    else:
        commit_if_dirty("rehearsal: the README's version follows the standard")
        w('PASS', 'readme-version', 'README.md says v%s at %d place(s), as the standard does' % (res['std'], len(res['readme'])))

    # 4. the installer migrates, right after the rename merge and before the CEO's window opens: the new role
    # skill exists in the config folder only once the installer has made its link, so the window needs it first
    rc, out = run_installer()
    if rc != 0:
        return w('FAIL', 'install', 'rc=%s: %s' % (rc, _last(out)), out) and False
    w('PASS', 'install', 'rc=0', out)
    s, o = snap()
    probs = links_problems(s) if s else ['snapshot failed: ' + _last(o)]
    link = (s or {'entries': {}})['entries'].get('skills/' + a.window_skill)
    if link is None or link.get('dangling'):
        probs.append('skills/%s is not linked: /%s would not exist in the CEO\'s window' % (a.window_skill, a.window_skill))
    if probs:
        return w('FAIL', 'window-ready', '; '.join(probs), o) and False
    w('PASS', 'window-ready', '/%s is available, so the governance window can open' % a.window_skill)

    # 5. the governing patch, applied in that window. A patch that writes .claude/settings.json ARMS the guards, and
    # with the interpreter variable unset every hook exits 2, so the variable is set and checked first.
    with open(a.patch, encoding='utf-8', errors='replace') as f:
        arms = bool(re.search(r'^diff --git a/\S+ b/\.claude/settings\.json$', f.read(), re.M))
    if a.arming_var:
        code = ('import json,os,subprocess,sys\np=os.path.join(sys.argv[1],".claude","settings.local.json")\n'
                'd=json.load(open(p)) if os.path.isfile(p) else {}\nd.setdefault("env",{})[sys.argv[2]]=sys.argv[3]\n'
                'os.makedirs(os.path.dirname(p),exist_ok=True)\njson.dump(d,open(p,"w"))\n'
                'v=json.load(open(p))["env"][sys.argv[2]]\nr=subprocess.run([v,"-c","print(1)"],capture_output=True,text=True)\n'
                'sys.exit(0 if r.stdout.strip()=="1" else 3)')
        rc, out = t.run([py, '-c', code, t.repo, a.arming_var, py])
        if rc != 0:
            return w('FAIL', 'arming-variable', 'could not set and run %s: %s' % (a.arming_var, _last(out)), out) and False
        w('PASS', 'arming-variable', '%s set in the untracked local settings and runs' % a.arming_var)
    elif arms:
        return w('FAIL', 'arming-variable', 'the patch writes .claude/settings.json (it arms the guards) and no variable was set first') and False
    patch = t.to_target(a.patch)
    with open(a.patch, 'rb') as f:
        mailbox = f.read(5) == b'From '
    rc, out = t.git(*(['am', '--3way', patch] if mailbox else ['apply', '--index', patch]))
    if rc == 0 and not mailbox:
        rc, o = commit_if_dirty('rehearsal: governing patch')
        out += o
    if rc != 0:
        t.git('am', '--abort')
        return w('FAIL', 'patch', 'rc=%s: %s' % (rc, _last(out)), out) and False
    w('PASS', 'patch', 'applied with git %s' % ('am' if mailbox else 'apply'), out)


    ok = True

    def dry_run_no_change(name):
        before, _ = snap()
        rc, out = run_installer(['--dry-run'])
        after, _ = snap()
        raw = out.splitlines()
        if 'Plan:' not in raw:
            return w('FAIL', name, 'the installer printed no "Plan:" section, so no change can be ruled out', out)
        plan = []
        for l in raw[raw.index('Plan:') + 1:]:
            if not l.startswith(' '):
                break
            plan.append(l.strip())
        lines = [l for l in plan if not re.search(a.quiet_plan_regex, l)]
        good = rc == 0 and before is not None and before == after and not lines
        return w('PASS' if good else 'FAIL', name,
                 'dry run rc=%s, %s, %d change line(s) of %d plan line(s)%s' % (
                     rc, 'config unchanged' if before == after else 'CONFIG CHANGED', len(lines), len(plan),
                     (': ' + lines[0]) if lines else ''), out)

    # 6. the checks after the cut-over
    suite = [x.replace('{py}', py) for x in shlex.split(a.suite_cmd)]
    rc, out = t.run(suite, cwd=t.repo)
    ok &= w('PASS' if rc == 0 else 'FAIL', 'check-suite', 'rc=%s: %s' % (rc, _last(out, 200)), out)
    if a.name_check:
        rc, out = t.run([py, t.to_target(a.name_check)] + list(a.name_check_arg), cwd=t.repo)
        ok &= w('PASS' if rc == 0 else 'FAIL', 'check-names', 'rc=%s: %s' % (rc, _last(out, 200)), out)
    else:
        w('SKIP', 'check-names', 'no --name-check given; only the suite may hold the name check')
    s, o = snap()
    probs = links_problems(s) if s else ['snapshot failed: ' + _last(o)]
    ok &= w('PASS' if not probs else 'FAIL', 'check-links', '; '.join(probs) or 'every skill link matches the checkout', o)
    ok &= dry_run_no_change('check-dry-run')

    # 6b. tests that must be live after the cut-over (a skip is a failure), and the merge tool's guard-start check
    for tp in a.no_skip_test:
        rc, out = t.run([py, '-m', 'pytest', tp, '-q', '-rs', '-p', 'no:cacheprovider'], cwd=t.repo)
        m = re.search(r'(\d+) passed', out)
        skipped = re.search(r'(\d+) skipped', out)
        good = rc == 0 and m is not None and skipped is None
        ok &= w('PASS' if good else 'FAIL', 'live-' + re.sub(r'\W+', '-', os.path.basename(tp)).strip('-'),
                ('%s passed, none skipped' % m.group(1)) if good else 'rc=%s, %s' % (rc, _last(out, 300)), out)
    code = ('import json,os,sys,tempfile,types\nrepo=sys.argv[1]\nsys.path.insert(0,os.path.join(repo,"tools"))\nimport merge\n'
            'cfg=None\nfor n in ("atrio.json","trio.json"):\n f=os.path.join(repo,".claude",n)\n if os.path.isfile(f):\n  cfg=json.load(open(f))\n  break\n'
            'if cfg is None:\n print("no config"); sys.exit(4)\n'
            'root=tempfile.mkdtemp()\ntry:\n merge.check_guard_starts(types.SimpleNamespace(root=root,path=repo),cfg)\n'
            'except merge.Refusal as e:\n print("REFUSED: %s"%e); sys.exit(2)\nprint("guard starts on the result")')
    if os.path.isfile(os.path.join(a.checkout, 'tools', 'merge.py')) or a.guard_start_check:
        rc, out = t.run([py, '-c', code, t.repo])
        ok &= w('PASS' if rc == 0 else 'FAIL', 'check-guard-start', _last(out, 300), out)

    # 7. the headless boots (phase 2; only when asked)
    if a.boot_role:
        roles = [(r.partition('=')[0], r.partition('=')[2] or None) for r in a.boot_role]
        for command, good, detail, text in boot_roles(t, a.claude, roles, a.max_budget_usd, a.boot_timeout, a.boot_expect):
            ok &= w('PASS' if good else 'FAIL', 'boot-' + re.sub(r'\W+', '-', command).strip('-'), detail, text)

    # 7b. stage 2: the folder (step 12), then its own undo, before the undo of the cut-over
    if a.stage2:
        ok &= rehearse_stage2(t, a, w, snap, run_installer, inst_extra, dry_run_no_change)

    # 8. the undo
    rc, out = t.git('revert', '--no-edit', '%s..HEAD' % base)
    if rc != 0:
        t.git('revert', '--abort')
        return w('FAIL', 'undo-revert', 'rc=%s: %s' % (rc, _last(out)), out) and False
    rc, o = t.git('diff', '--quiet', base, 'HEAD')
    if rc != 0:
        return w('FAIL', 'undo-revert', 'the revert ran, but the checkout\'s tree differs from the base %s' % base[:12], out + o) and False
    w('PASS', 'undo-revert', 'reverted %s..HEAD one commit at a time; the tree equals the base' % base[:12], out)
    rc, out = run_installer()
    if rc != 0:
        return w('FAIL', 'undo-install', 'rc=%s: %s' % (rc, _last(out)), out) and False
    w('PASS', 'undo-install', 'rc=0', out)
    now, o = snap()
    d = diff_snapshots(base_snap, now) if now else ['snapshot failed: ' + _last(o)]
    ok &= w('PASS' if not d else 'FAIL', 'undo-check-baseline',
            '; '.join(d[:5]) or 'the config folder equals the baseline', json.dumps(now, indent=1, sort_keys=True))
    probs = links_problems(now) if now else ['no snapshot']
    ok &= w('PASS' if not probs else 'FAIL', 'undo-check-links', '; '.join(probs) or 'every skill link matches the checkout')
    ok &= dry_run_no_change('undo-check-dry-run')
    if a.seed_untracked:
        again = seed_hashes()
        ok &= w('PASS' if again == seeded else 'FAIL', 'undo-check-untracked',
                'the synthetic untracked files are as seeded (git does not own them)' if again == seeded
                else 'the synthetic untracked files changed or vanished')
    if a.suite_after_undo:
        rc, out = t.run(suite, cwd=t.repo)
        ok &= w('PASS' if rc == 0 else 'FAIL', 'undo-check-suite', 'rc=%s: %s' % (rc, _last(out, 200)), out)
    return ok


def rehearse_stage2(t, a, w, snap, run_installer, inst_extra, dry_run_no_change):
    """Step 12 of the runbook in the fixture: rename the checkout's folder from outside it, repair its worktree,
    run the installer with --old-checkout, copy the per-project folder, then undo all of it. Returns True when
    every check passed."""
    ok = True
    py = t.py
    old = t.repo
    new = t.join(os.path.dirname(old) if t.kind != 'wsl' else old.rsplit('/', 1)[0], 'atrio')  # the new lower-case name
    wt = t.join(t.work, 'wt')
    proj = t.join(t.config, 'projects')
    old_key, new_key = project_key(old), project_key(new)

    # setup: one worktree (so the repair is really exercised) and a synthetic per-project folder
    rc, out = t.git('worktree', 'add', '-q', wt, '-b', 'rehearsal-wt')
    code = ('import os,sys\nd=os.path.join(sys.argv[1],"memory")\nos.makedirs(d)\n'
            'open(os.path.join(d,"MEMORY.md"),"w").write("synthetic memory\\n")\n'
            'open(os.path.join(sys.argv[1],"session.jsonl"),"w").write("{}\\n")')
    rc2, out2 = t.run([py, '-c', code, t.join(proj, old_key)])
    before, o = snap()
    if rc != 0 or rc2 != 0 or before is None:
        return w('FAIL', 'stage2-setup', _last(out + out2 + o), out + out2 + o) and False
    w('PASS', 'stage2-setup', 'one worktree and a synthetic per-project folder (key %s)' % old_key)

    # 1. rename, from outside the folder
    good, err = t.rename(old, new)
    if not good:
        return w('FAIL', 'stage2-rename', err) and False
    t.repo = new
    s1, o = snap()
    dangling = sorted(k for k, e in (s1 or {'entries': {}})['entries'].items() if e['type'] == 'link' and e['dangling'])
    ok &= w('PASS' if dangling else 'FAIL', 'stage2-rename', 'renamed to .../%s; %d skill link(s) now dangle: %s' % (
        os.path.basename(new), len(dangling), ', '.join(dangling)) if dangling else 'renamed, but no link dangles: nothing to remake')

    # 2. the worktree: broken until repaired, then it resolves from both sides
    rc_b, _ = t.git('status', cwd=wt)
    rc, out = t.git('worktree', 'repair', wt, cwd=new)
    rc_l, lst = t.git('worktree', 'list', '--porcelain', cwd=new)
    rc_w, st = t.git('status', '--short', cwd=wt)
    rc_c, common = t.git('rev-parse', '--git-common-dir', cwd=wt)
    fixed = (rc == 0 and rc_l == 0 and rc_w == 0 and rc_c == 0 and 'prunable' not in lst
             and _samepath(common.strip(), new + '/.git'))
    ok &= w('PASS' if fixed else 'FAIL', 'stage2-worktree',
            ('repaired; it resolves from the main side and from the worktree side%s'
             % ('' if rc_b != 0 else ' (note: it was not broken before the repair)')) if fixed
            else 'the worktree does not resolve after repair: %s' % _last(out + lst + st + common), out + lst + st + common)

    # 3. the installer, told the old path
    inst_extra[:] = ['--old-checkout', old]
    rc, out = run_installer()
    s2, o = snap()
    probs = links_problems(s2) if s2 else ['snapshot failed']
    still = [k for k, e in (s2 or {'entries': {}})['entries'].items() if e['type'] == 'link' and e['dangling']]
    ok &= w('PASS' if rc == 0 and not probs and not still else 'FAIL', 'stage2-install',
            'rc=%s; %s' % (rc, '; '.join(probs + still) or 'links resolve into the new path, no dangling link left'), out)
    ok &= dry_run_no_change('stage2-dry-run')

    # 4. the per-project folder: a copy under the new key, the old key untouched, memory found under the new key
    good, err = t.copy_tree(t.join(proj, old_key), t.join(proj, new_key))
    s3, o = snap()
    e3 = (s3 or {'entries': {}})['entries']
    e0 = before['entries']
    old_intact = all(e3.get(k) == v for k, v in e0.items() if k.startswith('projects/' + old_key))
    mem_old = e3.get('projects/%s/memory/MEMORY.md' % old_key)
    mem_new = e3.get('projects/%s/memory/MEMORY.md' % new_key)
    found = bool(good and mem_new and mem_old and mem_new['sha256'] == mem_old['sha256'])
    ok &= w('PASS' if found and old_intact else 'FAIL', 'stage2-project-folder',
            ('copied to key %s, memory found under it, the old key intact' % new_key) if found and old_intact
            else 'copy failed (%s) or old key changed' % (err or 'no memory under the new key'))

    # 5. the undo: rename back, repair, installer, drop the copy, and the config equals its state before step 12
    inst_extra[:] = []
    good, err = t.rename(new, old)
    t.repo = old
    if not good:
        return w('FAIL', 'stage2-undo', 'could not rename back: %s' % err) and False
    t.git('worktree', 'repair', wt, cwd=old)
    rc_l, lst = t.git('worktree', 'list', '--porcelain', cwd=old)
    rc_w, st = t.git('status', '--short', cwd=wt)
    inst_extra[:] = ['--old-checkout', new]
    rc, out = run_installer()
    inst_extra[:] = []
    t.run([py, '-c', 'import shutil,sys; shutil.rmtree(sys.argv[1])', t.join(proj, new_key)])
    after, o = snap()
    d = diff_snapshots(before, after) if after else ['snapshot failed']
    probs = links_problems(after) if after else ['no snapshot']
    ok &= w('PASS' if rc == 0 and rc_l == 0 and rc_w == 0 and 'prunable' not in lst and not d and not probs else 'FAIL',
            'stage2-undo', ('renamed back, worktree repaired, installer rc=%s: ' % rc) +
            ('the config equals its state before step 12' if not d and not probs else '; '.join((d + probs)[:5])), out)
    t.git('worktree', 'remove', '--force', wt)
    # the synthetic per-project folder was made by this step; take it away so the cut-over's own undo compares clean
    t.run([py, '-c', 'import shutil,sys; shutil.rmtree(sys.argv[1], ignore_errors=True)', proj])
    return ok


def cmd_run(a):
    a.work, a.checkout = os.path.abspath(a.work), os.path.abspath(a.checkout)
    if a.wsl_distro and a.wsl_distro != ALLOWED_DISTRO:
        print('only the WSL distribution %s may be used' % ALLOWED_DISTRO, file=sys.stderr)
        return 2
    if a.boot_role and (not a.max_budget_usd or not a.boot_timeout or not a.boot_expect):
        print('--boot-role needs --max-budget-usd, --boot-timeout and --boot-expect (a non-empty reply proves nothing)', file=sys.stderr)
        return 2
    try:
        check_work_is_safe(a.work, a.checkout)
    except ValueError as e:
        print('refused: %s' % e, file=sys.stderr)
        return 2
    os.makedirs(a.work, exist_ok=True)
    logpath, logs = os.path.join(a.work, 'rehearsal.log'), os.path.join(a.work, 'logs')
    results = {}
    if not a.skip_local:
        t = Target('local', a.py, os.path.join(a.work, 'local'), logs, timeout=a.timeout)
        results['local'] = rehearse(t, a, Log(logpath, logs, 'local:'))
    if a.wsl_distro:
        t = Target('wsl', a.wsl_py, '/tmp/atrio-rehearsal/' + os.path.basename(a.work), logs, a.wsl_distro, a.timeout)
        results['wsl'] = rehearse(t, a, Log(logpath, logs, 'wsl:'))
    good = bool(results) and all(results.values())
    line = 'RESULT: %s (%s)' % ('PASS' if good else 'FAIL', ', '.join('%s %s' % (k, 'ok' if v else 'failed') for k, v in results.items()))
    with open(logpath, 'a', encoding='utf-8') as f:
        f.write(line + '\n')
    print(line)
    return 0 if good else 1


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = p.add_subparsers(dest='cmd', required=True)
    r = sub.add_parser('run', help='build a fixture and rehearse the cut-over and its undo')
    r.add_argument('--work', required=True, help='new or empty folder for the fixture, outside the checkout and any real config')
    r.add_argument('--checkout', required=True, help='the source checkout (cloned, never changed)')
    r.add_argument('--commit', required=True, help='the commit or branch of the source to start from')
    r.add_argument('--py', default=sys.executable, help='the interpreter for the local run (default: this one)')
    r.add_argument('--rename-script', required=True, help='lane N2a\'s script; run as <py> SCRIPT [--rename-arg ...] in the fixture')
    r.add_argument('--rename-arg', action='append', default=[])
    r.add_argument('--patch', required=True, help='lane N3\'s governing patch (a diff for git apply, or a git am mailbox)')
    r.add_argument('--window-skill', default='atrio', help='the skill the CEO\'s governance window needs; it must be linked before the patch step')
    r.add_argument('--seed-untracked', action='store_true', help='write synthetic (made-up) untracked project state: a seat folder and a settings.local.json with the interpreter variable')
    r.add_argument('--arming-var', default='ATRIO_PY', help='the interpreter variable set in the untracked local settings and checked before the patch (the patch\'s settings write arms the guards); empty to skip, which a patch that arms refuses')
    r.add_argument('--readme-line-regex', default=r'^ATRIO is mid-rename:.*$', help='the README\'s temporary first line, deleted as the rename branch\'s fourth piece; skipped when absent')
    r.add_argument('--no-stage2', dest='stage2', action='store_false', help='skip the rehearsal of step 12 (the folder rename, with its own undo)')
    r.add_argument('--pre-rename-patch', action='append', default=[], metavar='FILE', help='a git diff applied to the fixture before the rename script runs (lane E\'s CLAUDE.md change, for one); repeatable')
    r.add_argument('--no-skip-test', action='append', default=[], metavar='PATH', help='a test file that must run with no skip after the cut-over (the name check, the governing tests); repeatable')
    r.add_argument('--guard-start-check', action='store_true', help='run the merge tool\'s guard-start check on the result even when the source checkout has no tools/merge.py')
    r.add_argument('--installer', help='lane N1\'s install.py: a file path outside the fixture is copied over the fixture\'s install.py '
                                       '(default: the fixture\'s own, relative path accepted)')
    r.add_argument('--name-check', help='a script that exits non-zero when an old identifier remains; run as <py> SCRIPT in the fixture')
    r.add_argument('--name-check-arg', action='append', default=[])
    r.add_argument('--suite-cmd', default=DEFAULT_SUITE, help='the suite; {py} is replaced (default: %(default)s)')
    r.add_argument('--suite-after-undo', action='store_true', help='also run the suite after the undo')
    r.add_argument('--quiet-plan-regex', default=QUIET_PLAN_LINE, help='a plan line matching this announces no change; every other line of the installer\'s Plan: section does (default: %(default)s)')
    r.add_argument('--timeout', type=int, default=900, help='seconds allowed per command')
    r.add_argument('--wsl-distro', help='also run in this WSL distribution (only %s)' % ALLOWED_DISTRO)
    r.add_argument('--wsl-py', default='python3', help='the interpreter inside WSL')
    r.add_argument('--skip-local', action='store_true', help='run only in WSL')
    r.add_argument('--boot-role', action='append', default=[], metavar='COMMAND[=MODEL]',
                   help='phase 2: headless-boot this role command (repeatable). Needs --claude, --max-budget-usd, --boot-timeout')
    r.add_argument('--claude', default='claude')
    r.add_argument('--max-budget-usd', type=float)
    r.add_argument('--boot-timeout', type=int)
    r.add_argument('--boot-expect', help='a regex the boot\'s output must match; required with --boot-role')
    s = sub.add_parser('snapshot', help='print a config folder as JSON')
    s.add_argument('config')
    s.add_argument('root')
    a = p.parse_args(argv)
    if a.cmd == 'snapshot':
        print(json.dumps(snapshot(os.path.abspath(a.config), os.path.abspath(a.root)), sort_keys=True))
        return 0
    return cmd_run(a)


if __name__ == '__main__':
    sys.exit(main())
