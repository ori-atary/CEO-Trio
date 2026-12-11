# The gauge: capacity and failures

`skills/compaction-roleopt/roleopt_gauge.py` watches the context of a role window. The design record is
`docs/consults/ceo-trio-20261211-2-2.md` §1 to §3. This page says what the code does.

## Capacity: the denominator

The gauge's percentage is `used tokens * 100 / context window`.

- **Used tokens:** input, cache-read and cache-creation tokens of the newest main-thread reply, the three counts the
  harness sums as `total_input_tokens`.
- **Context window:** the `context_window` of the window's seat in the installation profile. It is the model's own
  window, `context_window_size` in the harness. `--autocompact 650000` is 65 % of a 1,000,000 window.
- **It is not the status line's `used_percentage`.** Since Claude Code 2.1.336 that number is a percentage of the
  auto-compact window, so it reads higher than the gauge at the same moment. Neither is wrong.
- A hook's input carries no context size, so the gauge cannot read the window itself. The profile is the only source.

### The profile block

The profile is `ceo-trio/LOCAL.md` under the Claude Code config folder: `CLAUDE_CONFIG_DIR` when set, else
`~/.claude`. One function in the gauge resolves it. The gauge takes the first fenced `json` block under the heading
`Values the tools read` (any heading level; the next heading of that level or above ends the section):

```json
{"seats": {"tl": {"context_window": 1000000, "autocompact": 650000}}}
```

The seat is the part of the role key after its last `-` (`cto`, `architect`, `tl`; `docs/seat-files.md`).

- `context_window`: a positive integer. A missing key, or a placeholder string such as `<tokens, set after a live run>` (starts with `<`, ends with `>`), means not set: the project's own numbers apply, silently, and `status` shows "profile value not set". Any other value is a fault.
- `autocompact` (optional): a positive integer not above the window. The compaction point is
  `autocompact * 100 / context_window` percent. Without it the project's `compacts_at` (default 65) applies.
- The 55 and 60 % lines are not in the profile. They stay the standard's.

### The legacy road

When the profile gives no value for the window, the gauge uses the project's `roleopt.json` as before:
`usable_tokens` (default 967000) and `compacts_at` (default 65). This holds when the profile file is missing, has no
values block, or the role key names no seat. Status calls this source `legacy`. The reference numbers and the
thresholds are unchanged: they change only after a live run validates a different set.

A missing profile, a missing block or a broken block is a fault (below) when one is expected:

- the heading is present but the block is unreadable, or the block has no valid values for the seat: always a fault;
- the profile or its block is absent: a fault only when the project has no `usable_tokens` of its own, because such a
  project relies on the profile.

In every fault the gauge goes on with the legacy numbers and says so.

## Failure channels

The gauge only watches. It fails open and says so. An authority guard fails closed; the gauge is not one, and every
line it writes says that.

1. **A fault the gauge catches: one line in the window.** The line says context monitoring failed, why, that work
   continues, and that this is the gauge and not an authority guard. It comes once per fault per session (the state
   remembers it; a fault that clears and returns is said again). It never comes in `pre-compact` mode, whose stdout
   becomes the summary's instructions: there the fault goes to the state only. A window that is not a role hears
   nothing. Input that is not JSON stays silent.
2. **A gauge that cannot run: the harness's notice.** The hook command ends in `|| exit 1`, and a missing interpreter
   exits 1 with a line on stderr. A hook that fails with a code other than 2 does not block; the harness shows the
   user its hook-failed notice (Claude Code docs, hooks reference, "Exit code output"; `docs/harness-facts.md`). The gauge never exits 2: an exit 2 from `UserPromptSubmit` rejects the prompt, and
   Python itself exits 2 when the script file is missing, hence the `|| exit 1`. The model does not see this notice.
3. **`status`: the health line.** Run from the role's own shell:

   ```
   <python> roleopt_gauge.py status [<first 8 of the session id>]
   ```

   It reads `CLAUDE_CODE_SESSION_ID`, prints one line and exits 1 when unhealthy: the hook modes that have run and
   when, the last reading and its age, the capacity and its source (`profile` or `legacy`), the last fault. It is
   unhealthy when no hook has run for the session, when no prompt hook has run (the hooks are not installed), or when
   a fault is unresolved. It reads the per-session state in `roleopt-state` under the config folder (`ROLEOPT_STATE_DIR` when set, else `CLAUDE_CONFIG_DIR`, else `~/.claude`), not a file in the repository.

**A limit:** a state folder the gauge cannot make or write is said in the window only on the prompt that types the
role's command, because only that prompt names the role without the state. Later hooks of that session stay silent,
and `status` then prints the gauge's own error line on stderr, not its one-line form.

Projects keep their old hook command (`2>/dev/null || true`) until `/compaction-roleopt` runs there again; it still
works, but channel 2 is silent under it.
