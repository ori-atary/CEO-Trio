# The setup check: `tools/atrio_check.py`

`/atrio` runs this check where the project holds the guard beside it: `"$ATRIO_PY" -I tools/atrio_check.py`. It
prints one line per check, then one "Not checked" line, and exits 1 when any check fails. It reads the project and
writes nothing into it; its probe seat lives in a scratch folder. It never starts Claude Code and never uses the
network.

## What a line shows

Each line ends in one of five words. The merge tool's probe (`merge.guard_probe_calls`, `merge.run_guard_call`) makes
the calls, and the check adds the refusals the standard counts on.

| Word | It means |
|---|---|
| present, absent | the file, the hook entry, the config entry or the ignore rule is there, or is not |
| starts | the guard script, run in a scratch folder as a hook runs it, answered a harmless call |
| answers as configured | the guard let through the calls the config allows |
| refused the probe | the guard refused a call the config forbids: a worker's governing write, a reviewer's write inside the repository, an unnamed type's CEO-gated write, a role's governing write, a call from a session that does not hold the seat |

The failing forms are "does not start", "did not answer as configured" and "did not refuse the probe".

## What no line claims

- That a hook fires. The check reads the settings file and runs the script itself; the harness is not in the loop.
- That any window is guarded, or that a role skill's hook fires. That takes a typed role command and belongs to the
  role's first boot.
- That `ATRIO_PY` reaches a hook. The line shows the variable in the check's own environment, and whether it names
  the interpreter running the check.
- Anything about branch protection, or about a platform it did not run on.

It never prints "verified", "enforced", "active", "protected" or "secure". A pass means "installed". `/atrio` adds
"verified" only beside a live observation it names (`skills/atrio/SKILL.md`, section 4).

## Where it lives

Beside the guard, as one unit with it: whatever road carries the guard into another project (backlog item 24) carries
the check. Where the project has no guard, the lines read "absent" and `/atrio` reports the guards, the merge tool and
seat fencing as unavailable. Tests: `tools/test_atrio_check.py`.
