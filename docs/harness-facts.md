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
| A skill's frontmatter `hooks` apply to the main window from its invocation on, and not to the sub-agents it spawns | live test; again on 2.1.345 (`docs/trio-guard.md`) |
| Skill hooks end at `/clear` or `/resume`; survival across `/compact` is not documented | docs (hooks) |
| A skill's frontmatter `hooks` use the same format as hooks in a settings file | docs (hooks reference, "Hooks in skills and agents"), read 2026-12-11 |
| `disallowedTools: Bash(<pattern>)` in an agent definition removes the whole Bash tool | live test, docs |
| `allowed-tools` pre-approves and never restricts | docs (skills) |
| Bash permission patterns are not a security boundary; native Windows has no sandbox | docs (permissions, sandboxing) |
| Interactive sessions and sub-agents have no spend ceiling; `--max-budget-usd` works only with `-p` | docs (costs, CLI) |
| PreCompact's plain stdout becomes the compaction summary's instructions | live test |
| SessionStart with matcher `compact` fires after an automatic compaction, and the session continues on its own. This is a compaction during a turn; a window compacted while idle behaves differently (the idle-compaction rows below) | live test |
| Automatic compaction fires 15k to 20k tokens below the `--autocompact` value. The docs' own examples imply a larger gap, about 33k (about 367K for a 400K window, about 967K for 1M), and do not say whether it is fixed. Not yet measured on 2.1.345 | live test on 2.1.340; docs (model configuration, "Default auto-compact thresholds"), read 2026-12-11 |
| Each compaction writes a transcript record of type `system`, subtype `compact_boundary`, whose `compactMetadata` holds `trigger`, `preTokens` (the harness's own count before it), `postTokens` and `durationMs` | seen on 2.1.345 in three role windows' transcripts, 2026-12-11; docs (Agent SDK reference, the compact-boundary message) name `trigger` and the count |
| The sum of input, cache-read and cache-creation tokens of the last main-thread reply before a compaction is within 0.1 % of that record's `preTokens` (500,378 against 500,535; 478,238 against 478,646; 409,864 against 409,901) | seen on 2.1.345 in three role windows' transcripts, 2026-12-11 |
| An idle compaction is recorded with `trigger` `auto`, like any automatic one. It left a summary of 22,500 to 24,400 tokens, the next request carried 66,000 to 70,000 (system prompt, tools, skills and summary), and it took 57 to 85 seconds at 410,000 to 500,000 tokens | seen on 2.1.345 in three role windows' transcripts, 2026-12-11 |
| The auto-compact window has a floor of 100,000 tokens: the flag accepts 100K or more, and a lower value in the environment variable is raised to it with a warning. It is capped at the model's context window | docs (model configuration, "Set the auto-compact window"), read 2026-12-11 |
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
| A hook's `matcher` for a tool event is read in one of two ways. Made only of letters, digits, `_`, `-`, spaces, commas and `|`, it is one exact tool name or a list of exact names, so `Write\|Edit` matches `Write` and `Edit` and not `NotebookEdit`. Any other string is a JavaScript regular expression that may match anywhere in the name | docs (hooks reference, "Matcher patterns"), read 2026-12-11 |
| `"*"`, an empty string and an omitted matcher each match every tool | docs (hooks reference, "Matcher patterns"), read 2026-12-11 |
| The tool names the docs give for a PreToolUse matcher include `Bash`, `PowerShell`, `Edit`, `Write`, `Read` and `Agent`; the list is introduced with "such as" and is not complete. The sub-agent tool was renamed from Task to Agent in 2.1.63, and `Task(...)` in settings and agent definitions still works as an alias | docs (hooks reference, PreToolUse; sub-agents page, the tool naming note), read 2026-12-11 |
| Hooks in a skill's or a sub-agent's frontmatter use the same configuration format as hooks in a settings file. A skill's hooks do not run before the skill is invoked, and are removed when the session is exited or left with `/clear` or `/resume` | docs (hooks reference, "Hooks in skills and agents"), read 2026-12-11 |
| `onFailure: block` is a field of command and http hooks from 2.1.295 (of `mcp_tool` hooks from 2.1.328). It has no effect on Stop, SubagentStop, TaskCompleted and TeammateIdle hooks, or on async hooks | docs (hooks reference, the `onFailure` field, "Block the action when a hook fails"), read 2026-12-11 |
| A running session applies new and changed values of a settings file's `env` block when the file is saved. A variable that is removed stays set until the next launch, and a variable that a feature reads only at start keeps its start value | docs (environment variables, "Set variables in settings files"), read 2026-12-11 |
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
| A PreToolUse hook that exits with code 2 blocks the call in `bypassPermissions` too, and the model sees its stderr | live test on 2.1.345 (`docs/trio-guard.md`, "Live test record") |
| A hook command sees a variable set in a settings file's `env` block | live test on 2.1.345 (`docs/trio-guard.md`, "Live test record") |
| For a sub-agent working in a worktree, `CLAUDE_PROJECT_DIR` is the main checkout, and the hook input's `cwd` is the worktree | live test on 2.1.345 (`docs/trio-guard.md`, "Live test record") |
| Inside a sub-agent, the hook input's `session_id` is its parent's | live test on 2.1.345 (`docs/trio-guard.md`, "Live test record") |
| A hook with `onFailure` set to `block` blocks the call when its command cannot start and when it times out; without it the call proceeds | live test on 2.1.345 (`docs/trio-guard.md`, "Live test record") |
| PreToolUse's `file_path` is an absolute drive path with backslashes, whatever form the model wrote: relative, forward slashes or a Git Bash path | live test on 2.1.345 (`docs/trio-guard.md`, "Live test record") |
| A worktree the harness makes for `isolation: worktree` lives under `.claude/worktrees/` | live test on 2.1.345 (`docs/trio-guard.md`, "Live test record") |
| Idle compaction: an interactive session with auto-compact on, on the one-hour prompt-cache lifetime, whose context has passed a threshold (200,000 tokens by default), is compacted about an hour after its last request, and the terminal shows a notice. The next message then sends the summary, not the history | docs (settings reference, `idleCompaction`; prompt caching, "Compacting the conversation"), read 2026-12-11 through the docs search, not the whole page |
| `"idleCompaction": false` in any settings file turns idle compaction off, from 2.1.290; turning auto-compact off (`autoCompactEnabled`, or `DISABLE_AUTO_COMPACT` for one session) turns it off too. `CLAUDE_CODE_IDLE_COMPACT_MIN_TOKENS` sets the threshold. No CLI flag was found | docs (settings reference, `idleCompaction` and `autoCompactEnabled`; environment variables), read 2026-12-11 through the docs search; not tested |
| A role window compacted while idle runs no turn by itself. The gauge's SessionStart line reaches the model with the next turn, and a peer session's message starts that turn | seen on 2026-12-11 with 2.1.345 installed: three role windows sat compacted for about two hours (backlog item 16), and two of them were then woken by a peer's message. Not a designed test |
| An `asyncRewake` hook that exits with code 2 wakes Claude at once, even when idle; other asynchronous hook output waits for the next turn | docs (hooks, "Run hooks in the background", "Limitations"), read 2026-12-11; which events accept it was not read; not tested |
| `CLAUDE.local.md` is read as project instructions. One in the working directory or above it loads at launch; one in a subfolder loads when Claude reads or writes a file in that subfolder | docs (memory, "How CLAUDE.md files load"), read 2026-12-11 |
| `AGENTS.md` is read as instructions, from 2.1.277, where no `CLAUDE.md`, `.claude/CLAUDE.md` or `CLAUDE.local.md` sits in the working directory or above it; in a subfolder, when a file there is read and that subfolder has none of the three. A setting can make both kinds load | docs (memory, "AGENTS.md"), read 2026-12-11 |
| An `@path` line in a `CLAUDE.md` pulls the named file into context with it, and imports can nest. One inside a code span or a fenced block is ignored. Only an import that resolves outside the working directory asks for approval, once per project | docs (memory, "Import additional files"), read 2026-12-11 |
| An interactive session asks before it uses a project's `.mcp.json` servers. A `claude -p` run cannot ask, so it connects them without approval, even in a folder never trusted | docs (MCP, "Project server approvals and workspace trust"; headless, "Basic usage"), read 2026-12-11 |
| `.worktreeinclude` at the project root lists, in `.gitignore` syntax, the ignored files Claude Code copies into a worktree it creates with git (`--worktree`, `isolation: worktree`, the desktop app's parallel sessions). A worktree made by hand with `git worktree add` is not covered, and a `WorktreeCreate` hook replaces the copying | docs (worktrees, "Copy gitignored files into worktrees"), read 2026-12-11 |
| A headless `claude -p` run loads hooks as a window does, unless `--bare` is given; automatic compaction happens in it too. Whether its turn goes on after the compaction is not documented | docs (headless, "Hooks", "Change when a session compacts"), read 2026-12-11 |
| `claude -p` waits for its background sub-agents before it exits, up to ten minutes by default (`CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS`; 0 means no limit) | docs (headless, "Background tasks at exit"), read 2026-12-11; not tested |
| `claude -p --resume <session id>` continues the same session under the same id | docs (sessions), read 2026-12-11 |
| A `claude -p` session can receive another session's message, but it cannot show the approval question: unless it is started with `crossSessionInbound` set to `accept`, a held message is dropped after five minutes | docs (cross-session messaging), read 2026-12-11; not tested |
| A message reaches a busy session between tool calls and wakes an idle one; nothing confirms that it was read | docs (cross-session messaging) |
| A message to a session that ends unread is lost, and the sender is told | docs (changelog 2.1.339) |
| Identical repeated messages are dropped | docs |
| `notify_when_idle` wakes the sender once, when the receiver next goes idle or exits | the SendMessage tool's description |
| A session in a different permission mode holds incoming messages for its user's approval | the SendMessage tool's description |
| `claude --agent <name>` runs the main window as that agent definition (its tools and model) | docs (sub-agents); not tested |
| A fork runs on its parent's model, and a `model` override on it is ignored | the Agent tool's description |
| A project's settings files (`.claude/settings.json` and `.claude/settings.local.json`) are read from the session's primary working folder. A session that moves with `/cd` reads both from the new folder, from 2.1.246. The docs do not say what a session started one folder above a project does with that project's settings | docs (settings, "Settings files and who they affect"), read 2026-12-11 through the docs agent, so paraphrased |
| `"disableAllHooks": true` turns hooks off. It may sit in any settings file and the ordinary precedence decides, so the local file's value beats the committed project file's. User, project and local settings cannot turn off managed hooks | docs (hooks reference; settings reference, "Settings index"; settings, "Settings precedence"), read 2026-12-11 through the docs agent, so paraphrased. The local file beating the project file was then seen live (the row on `.claude/settings.local.json` below) |
| An edit to a settings file, hooks included, takes effect in a running session with no restart | docs (settings, "When edits take effect"), read 2026-12-11 through the docs agent, so paraphrased |
| `--setting-sources` takes a list of `user`, `project` and `local`. The docs do not say whether leaving a source out also leaves out its hooks | docs (CLI reference, "CLI flags"), read 2026-12-11 through the docs agent, so paraphrased |
| `--bare` skips the discovery of hooks, skills, commands, sub-agents, MCP servers, auto memory and `CLAUDE.md`, and still reads settings files and permission rules. It needs an API key, since the subscription login is not used. Without it, a `claude -p` run runs the project's hooks even in a folder that was never trusted | docs (headless, "Start faster with bare mode"), read 2026-12-11 through the docs agent, so paraphrased |
| In a `claude -p` run a tool call that needs approval is denied, unless a rule, a flag or a permission mode approves it. The run waits only where something can answer (an SDK callback or `--permission-prompt-tool`). From 2.1.302 a `-p` run starts in the manual permission mode when nothing sets one | docs (headless, "Auto-approve tools" and "Turn off permission prompts in unattended runs"), read 2026-12-11 through the docs agent, so paraphrased |
| Claude Code watches the skill folders, except with `--bare`: a skill added, edited or removed in the personal skills folder, in the project's `.claude/skills/`, or in an added folder's, takes effect in the running session with no restart | docs (skills page), read 2026-12-11 through the docs agent, so paraphrased. No version is named |
| `/reload-skills` scans the skill and command folders again, so skills added or changed on disk during the session become available; it reports how many were added or removed | docs (commands, the built-in commands table), read 2026-12-11 through the docs agent, so paraphrased. No version is named |
| A skill folder may be a symbolic link to a folder elsewhere; the skill is read from the target and loaded once | docs (skills page), read 2026-12-11 through the docs agent, so paraphrased. Windows directory junctions are not mentioned; that they load at a session's start is seen daily on the reference machine |
| When a personal skill and a project skill share a name, the personal one runs | docs (skills page), read 2026-12-11 through the docs agent, so paraphrased |
| A session started one folder above a project does not run the hooks in that project's `.claude/settings.json`, for a Bash command, a Read of a project file by its path or a Write of one, and does not load the project's `CLAUDE.md` or `.claude/` | live test on 2.1.345, headless (`docs/trio-guard.md`, "Locked out") |
| A guard script with a syntax error, run as the hook on every tool call, refuses a main-window Write inside the project, and the refusal quotes the syntax error. A shell copy by full path from a session one folder up repairs the script with no hook running, and the next sessions inside the project are guarded as before | live test on 2.1.345, headless (`docs/trio-guard.md`, "Locked out", steps D1 to D4) |
| With `"disableAllHooks": true` in a project's `.claude/settings.local.json`, a session inside the project runs none of the hooks in the committed `.claude/settings.json`, and still loads `CLAUDE.md` | live test on 2.1.345, headless (`docs/trio-guard.md`, "Locked out") |

## Not documented, so not relied on until tested

The documentation read on 2026-12-11 is silent on each of these. A design that needs one names the live test that
settles it.

| Open question | Who needs it |
|---|---|
| Do a skill's frontmatter hooks survive a compaction? | the role guard's re-arm |
| Does a session continue its turn by itself after an automatic compaction? A live test on 2.1.340 says yes for a compaction during a turn; the docs are silent. After an idle compaction it does not (the facts table). | the hand-over in place |
| After an idle compaction, does a finished sub-agent's notice start the turn, as a peer's message does? And do PreCompact and SessionStart (`compact`) fire for it as for any automatic compaction? The docs list idle compaction under PreCompact's `auto` matcher and say nothing of SessionStart; the gauge's SessionStart line did arrive in the case seen. | the hand-over in place (backlog item 16) |
| Can a sub-agent invoke a skill that sets `disable-model-invocation`? The docs say only that such a skill is not preloaded into sub-agents. | the authority of `/trio` |
| From a session started one folder above a project: does a shell `cd` into the project run the project's hooks? A Bash command, a Read and a Write by path do not (the facts table) | the road back from a broken guard (`docs/trio-guard.md`, "Locked out") |
| Does a running session pick up a skill that is newly linked into the personal skills folder, by a junction or a symbolic link, without `/reload-skills`? The docs say a watcher sees a skill that is added, and do not say whether it sees a new link | the rename's cut-over: running the new skill in the window that installed it (lane N5 rehearses it) |
| When `CLAUDE_CONFIG_DIR` is set, are user skills and settings loaded from that folder? The docs read name the variable and no more. | the installer; an isolated adoption run |
| Does a matcher list still match its other names when it holds a name the docs do not list as a tool? `MultiEdit`, `NotebookEdit`, `Task` and `SendMessage` are not in the docs' list, and the docs do not say what an unknown name does. Under both documented readings (a list of exact names, or a regular expression) the other names still match. The guard's live test saw a role skill's hook refuse a Write and an Agent spawn (`docs/trio-guard.md`, "Live test record", 6 and 11), but the fixture's matcher string was not recorded | the role guard's hook in each role skill: a list of nine names |
| Are tool names in a matcher case-sensitive? Not documented | the same hook |
| Do `onFailure`, `shell` and `timeout` work in a skill's frontmatter hooks? The docs say the format is the same as in a settings file and name no field as ignored there, and say nothing of these three. The guard's command ends in `\|\| exit 2`, so a command that fails blocks by its exit code without `onFailure` (tested with a settings hook: "Live test record", 2); `onFailure` matters only when the shell cannot start or the hook times out | the role guard's hook in each role skill |
| Does a hook command started after a mid-session edit of a settings `env` block see the new value? The docs say the session applies it on save and do not name hooks. Tested only for a variable present at the session's start ("Live test record", 2) | the cut-over to ATRIO: the interpreter variable is written shortly before the guards are armed |

## A trap when testing on Windows

This one is Git Bash, not Claude Code. Git Bash rewrites an argument that starts with `/`, such as a typed
`/<role key>`, into a Windows path under its own install folder. A test that passes a slash command to `claude -p`
from Git Bash sets `MSYS_NO_PATHCONV=1` first (seen in a live test, 2026-12-11).
