# Harness facts

The Claude Code behaviours the standard rests on, each with its source. Re-verify after a Claude Code upgrade before
relying on one.

- **"live test" rows** were verified on Windows 11 with Claude Code 2.1.340 to 2.1.341 (December 2026), unless the
  row names another version. The installed version was 2.1.345 on 2026-12-11, and the older rows have not been re-run
  on it.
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
| Every hook's input carries `session_id`, the current session's id | docs (hooks reference, "Common input fields"), read 2026-12-11; live test on 2.1.345 for UserPromptSubmit (the raw input logged) |
| When a skill or custom command is typed, UserPromptSubmit's `prompt` holds the line as typed, not the expanded skill | docs (hooks reference, "UserPromptSubmit input"), read 2026-12-11; live test on 2.1.345 |
| A headless `claude -p` run whose prompt is a skill command fires UserPromptSubmit like a typed one, and each such run is a new session id | live test on 2.1.345 |
| The Write tool turns a Git Bash path (`/d/...`) into a drive path (`D:\...`) before it writes | seen once in a sub-agent on 2.1.345 by a reviewer; not a designed test |
| UserPromptSubmit also fires on turns the harness starts by itself, such as a scheduled loop's iteration | docs (hooks reference, the lifecycle table), read 2026-12-11 |
| `CLAUDE_CODE_SESSION_ID` is set in Bash, PowerShell and hook subprocesses; it equals the hook input's `session_id` and changes on `/clear` | docs (environment variables), read 2026-12-11 |
| A PreToolUse hook that exits with code 2 blocks the tool call, and its stderr is the message | docs (hooks reference, "Exit code 2"), read 2026-12-11 |
| A hook that exits with another non-zero code, fails to start or prints invalid JSON does not block: the call proceeds, unless the hook sets `onFailure` to `block` | docs (hooks reference, "Exit code output"), read 2026-12-11 |
| A hook's `shell` is `bash` (Git Bash on Windows, `sh` elsewhere) or `powershell`; the default is `bash`, or `powershell` on Windows without Git Bash | docs (hooks reference, "Command hook fields"), read 2026-12-11 |
| A hook command's process gets `CLAUDE_PROJECT_DIR` as an environment variable | docs (hooks reference, "Exec form and shell form"), read 2026-12-11 |
| Entries in a settings file's `env` block are set for the session and its subprocesses | docs (settings reference, `env`; environment variables), read 2026-12-11 |
| `--autocompact <tokens>` sets how full the context may get before Claude Code compacts; the `autoCompactWindow` setting and the `CLAUDE_CODE_AUTO_COMPACT_WINDOW` variable set the same thing, and the variable takes precedence | docs (model configuration, "Set the auto-compact window"), read 2026-12-11 |
| Without such a setting, a model with a native 1M window compacts near 400K tokens | docs (model configuration, "Default auto-compact thresholds"), read 2026-12-11 |
| Fable models, Sonnet 5 and later, Haiku 5.5 and Opus 4.7 and later run with the 1M window by default | docs (model configuration, "Extended context"), read 2026-12-11 |
| The harness's `total_input_tokens` is input plus cache-creation plus cache-read tokens of the latest response; output is not counted | docs (status line, "Context window fields"), read 2026-12-11 |
| The status line's `used_percentage` is `total_input_tokens` as a percentage of the auto-compact window, since 2.1.336; usage against the full window is `total_input_tokens * 100 / context_window_size` | docs (status line, "Context window fields"), read 2026-12-11 |
| A hook's common input carries no context size or usage; a status-line command receives both on stdin | docs (hooks reference, "Common input fields"; status line), read 2026-12-11 |
| Background sub-agents keep running when their parent's context is compacted, automatically or by `/compact` | docs (context window, "What survives compaction"), read 2026-12-11; not tested live |
| When a hook fails without blocking, the user sees a "hook failed" notice in the terminal; the model sees a hook's stderr only on exit 2 | docs (hooks reference, "Exit code output"), read 2026-12-11 |
| Exit code 2 from a UserPromptSubmit hook rejects the prompt, and from a PreCompact hook blocks the compaction | docs (hooks reference, "Exit code 2", "PreCompact output"), read 2026-12-11 |
| A command hook may run 600 seconds by default, 30 for UserPromptSubmit; at its timeout it is cancelled and its output discarded | docs (hooks reference, "Timeouts"), read 2026-12-11 |
| `disable-model-invocation: true` in a skill's frontmatter: the model cannot invoke the skill, and its description is not in context. `user-invocable: false` is the reverse: only the model invokes it | docs (skills, "Control who invokes a skill"), read 2026-12-11 |
| A message reaches a busy session between tool calls and wakes an idle one; nothing confirms that it was read | docs (cross-session messaging) |
| A message to a session that ends unread is lost, and the sender is told | docs (changelog 2.1.339) |
| Identical repeated messages are dropped | docs |
| `notify_when_idle` wakes the sender once, when the receiver next goes idle or exits | the SendMessage tool's description |
| A session in a different permission mode holds incoming messages for its user's approval | the SendMessage tool's description |
| `claude --agent <name>` runs the main window as that agent definition (its tools and model) | docs (sub-agents); not tested |
| A fork runs on its parent's model, and a `model` override on it is ignored | the Agent tool's description |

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
| Does a session continue its turn by itself after an automatic compaction? A live test on 2.1.340 says yes; the docs are silent. | the hand-over in place |
| Can a sub-agent invoke a skill that sets `disable-model-invocation`? The docs say only that such a skill is not preloaded into sub-agents. | the authority of `/trio` |
| When `CLAUDE_CONFIG_DIR` is set, are user skills and settings loaded from that folder? The docs read name the variable and no more. | the installer; an isolated adoption run |
| Which form of `file_path` does a PreToolUse hook receive: the path as the model wrote it, or the path the tool will write? | the guards' path handling |

## Claimed by a live test, under review

Lane A2 of brief `ceo-trio-20261211-1` (the guards) reports these from its live tests: Claude Code 2.1.345, Windows,
headless runs in `bypassPermissions`, in a fixture outside the repository. Its branch is not reviewed or merged
yet, so nothing may rely on them. When the lane merges, each moves into the table of facts, and the open questions
it answers are closed.

| Claim | Open question it would answer |
|---|---|
| A PreToolUse hook that exits 2 blocks the call | exit code 2 in `bypassPermissions` |
| A hook command sees a variable set in a settings file's `env` block | settings `env` and hook commands |
| For a sub-agent working in a worktree, `CLAUDE_PROJECT_DIR` is the main checkout | `CLAUDE_PROJECT_DIR` in a worktree |
| Inside a sub-agent, the hook input's `session_id` is its parent's | a sub-agent's `session_id` |
| `onFailure: block` blocks the call when the hook fails to start and when it times out; without it the call proceeds | `onFailure: block` |
| PreToolUse's `file_path` is an absolute drive path with backslashes, whatever form the model wrote | the form of `file_path` |
| A skill's frontmatter hooks do not apply inside a sub-agent | already a fact above, from an earlier live test |
| A worktree the harness makes for `isolation: worktree` lives under `.claude/worktrees/` | none; new |

## A trap when testing on Windows

This one is Git Bash, not Claude Code. Git Bash rewrites an argument that starts with `/`, such as a typed
`/<role key>`, into a Windows path under its own install folder. A test that passes a slash command to `claude -p`
from Git Bash sets `MSYS_NO_PATHCONV=1` first (seen in a live test, 2026-12-11).
