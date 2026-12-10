# Harness facts

The Claude Code behaviours the standard rests on, each with its source. Re-verify after a Claude Code upgrade before
relying on one.

- **"live test" rows** were verified on Windows 11 with Claude Code 2.1.340 to 2.1.341 (December 2026). The installed
  version was 2.1.345 on 2026-12-11, and those rows have not been re-run on it.
- **"docs" rows** name the page and section of the Claude Code documentation. Rows marked "read 2026-12-11" were read
  that day through a fetch that extracts page text, so their wording here is a paraphrase, not a quotation.

| Fact | Source |
|---|---|
| A PreToolUse hook's `deny` blocks the call, even in `bypassPermissions` mode | live test |
| Inside a sub-agent, PreToolUse input carries `agent_type` (the definition's name) and `agent_id`; in the main window both are absent | live test |
| A skill's frontmatter `hooks` apply to the main window from its invocation on, and not to the sub-agents it spawns | live test |
| Skill hooks end at `/clear` or `/resume`; survival across `/compact` is not documented | docs (hooks) |
| A skill's frontmatter `hooks` use the same format as hooks in a settings file | docs (hooks reference, "Hooks in skills and agents"), read 2026-12-11 |
| `disallowedTools: Bash(<pattern>)` in an agent definition removes the whole Bash tool | live test, docs |
| `allowed-tools` pre-approves and never restricts | docs (skills) |
| Bash permission patterns are not a security boundary; native Windows has no sandbox | docs (permissions, sandboxing) |
| Interactive sessions and sub-agents have no spend ceiling; `--max-budget-usd` works only with `-p` | docs (costs, CLI) |
| PreCompact's plain stdout becomes the compaction summary's instructions | live test |
| SessionStart with matcher `compact` fires after an automatic compaction, and the session continues on its own | live test |
| Automatic compaction fires 15k to 20k tokens below the `--autocompact` value | live test |
| An asynchronous PostToolUse hook's output can arrive a turn late, even after a compaction; the gauge's hook must be synchronous | live test |
| Every hook's input carries `session_id`, the current session's id | docs (hooks reference, "Common input fields"), read 2026-12-11 |
| When a skill or custom command is typed, UserPromptSubmit's `prompt` holds the line as typed, not the expanded skill | docs (hooks reference, "UserPromptSubmit input"), read 2026-12-11 |
| UserPromptSubmit also fires on turns the harness starts by itself, such as a scheduled loop's iteration | docs (hooks reference, the lifecycle table), read 2026-12-11 |
| `CLAUDE_CODE_SESSION_ID` is set in Bash, PowerShell and hook subprocesses; it equals the hook input's `session_id` and changes on `/clear` | docs (environment variables), read 2026-12-11 |
| A PreToolUse hook that exits with code 2 blocks the tool call, and its stderr is the message | docs (hooks reference, "Exit code 2"), read 2026-12-11 |
| A hook that exits with another non-zero code, fails to start or prints invalid JSON does not block: the call proceeds, unless the hook sets `onFailure` to `block` | docs (hooks reference, "Exit code output"), read 2026-12-11 |
| A hook's `shell` is `bash` (Git Bash on Windows, `sh` elsewhere) or `powershell`; the default is `bash`, or `powershell` on Windows without Git Bash | docs (hooks reference, "Command hook fields"), read 2026-12-11 |
| A hook command's process gets `CLAUDE_PROJECT_DIR` as an environment variable | docs (hooks reference, "Exec form and shell form"), read 2026-12-11 |
| Entries in a settings file's `env` block are set for the session and its subprocesses | docs (settings reference, `env`; environment variables), read 2026-12-11 |
| A message reaches a busy session between tool calls and wakes an idle one; nothing confirms that it was read | docs (cross-session messaging) |
| A message to a session that ends unread is lost, and the sender is told | docs (changelog 2.1.339) |
| Identical repeated messages are dropped | docs |
| `notify_when_idle` wakes the sender once, when the receiver next goes idle or exits | the SendMessage tool's description |
| A session in a different permission mode holds incoming messages for its user's approval | the SendMessage tool's description |
| `claude --agent <name>` runs the main window as that agent definition (its tools and model) | docs (sub-agents); not tested |

## Not documented, so not relied on until tested

The documentation read on 2026-12-11 is silent on each of these. A design that needs one names the live test that
settles it.

| Open question | Who needs it |
|---|---|
| Does exit code 2 from a PreToolUse hook block in `bypassPermissions`? Only the `deny` decision is tested there. | the guard's command |
| Inside a sub-agent, is the hook input's `session_id` the parent session's? | the guards |
| Do hook commands see a variable set in a settings file's `env` block? The docs imply it and do not say it. | the guard's command |
| For a sub-agent working in a git worktree, does `CLAUDE_PROJECT_DIR` name the session's project root or the worktree? | the sub-agent guard |
| Does `onFailure: block` block the call when a hook cannot start or times out? | the guard's command |
| Do a skill's frontmatter hooks survive a compaction? | the role guard's re-arm |
