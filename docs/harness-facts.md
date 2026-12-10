# Harness facts

The Claude Code behaviours the standard rests on, each with its source. Re-verify after a Claude Code upgrade before
relying on one. Verified on Windows 11 with Claude Code 2.1.340 to 2.1.341 (December 2026) unless marked "docs".

| Fact | Source |
|---|---|
| A PreToolUse hook's `deny` blocks the call, even in `bypassPermissions` mode | live test |
| Inside a sub-agent, PreToolUse input carries `agent_type` (the definition's name) and `agent_id`; in the main window both are absent | live test |
| A skill's frontmatter `hooks` apply to the main window from its invocation on, and not to the sub-agents it spawns | live test |
| Skill hooks end at `/clear` or `/resume`; survival across `/compact` is not documented | docs (hooks) |
| `disallowedTools: Bash(<pattern>)` in an agent definition removes the whole Bash tool | live test, docs |
| `allowed-tools` pre-approves and never restricts | docs (skills) |
| Bash permission patterns are not a security boundary; native Windows has no sandbox | docs (permissions, sandboxing) |
| Interactive sessions and sub-agents have no spend ceiling; `--max-budget-usd` works only with `-p` | docs (costs, CLI) |
| PreCompact's plain stdout becomes the compaction summary's instructions | live test |
| SessionStart with matcher `compact` fires after an automatic compaction, and the session continues on its own | live test |
| Automatic compaction fires 15k to 20k tokens below the `--autocompact` value | live test |
| An asynchronous PostToolUse hook's output can arrive a turn late, even after a compaction; the gauge's hook must be synchronous | live test |
| A message reaches a busy session between tool calls and wakes an idle one; nothing confirms that it was read | docs (cross-session messaging) |
| A message to a session that ends unread is lost, and the sender is told | docs (changelog 2.1.339) |
| Identical repeated messages are dropped | docs |
| `notify_when_idle` wakes the sender once, when the receiver next goes idle or exits | the SendMessage tool's description |
| A session in a different permission mode holds incoming messages for its user's approval | the SendMessage tool's description |
| `claude --agent <name>` runs the main window as that agent definition (its tools and model) | docs (sub-agents); not tested |
