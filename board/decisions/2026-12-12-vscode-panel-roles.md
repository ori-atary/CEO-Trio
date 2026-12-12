---
date: 2026-12-12
kind: direction
item: 12
---
# Role windows in the VS Code extension's panel

**The CEO's words:** "as i personally love working with vscode panel, find how i can make that work, such that i open
claude code in vscode panel, and i always start with choosing the model, then maybe the window instantiating should
be - for the terminal lovers, as it is offered now with claude command and specific autocompact number and then the
slash command, but for me, vscode panel fan, it is "/model" to the window corresponding, and then the "/autocompact"
or even settings.json locally to save the extra command. plan the right path for that."

**What it means.** The panel becomes a supported way to open a role window, beside the terminal's launch line. Backlog
item 12 rises from P2 to P1 and carries the plan.

**What the docs say** (read 2026-12-12 through the docs search; the pages are on code.claude.com/docs/en/; nothing
below is tested yet):
- `/model` works in the panel ("vs-code-guide", "Change the model and effort level"). It also saves the choice as the
  default for new sessions in the user settings ("model-config", "Setting your model").
- A skill's `model:` frontmatter holds only for the turn the skill runs; the session keeps its own model ("skills",
  "Frontmatter reference"). So the role command cannot choose the window's model.
- `/autocompact <size>` runs in a VS Code session and saves for the current model; the `autoCompactWindow` key in a
  settings file sets it for every model ("model-config", "Set the auto-compact window"). A settings file's `env` block
  reaches the extension ("vs-code", "Use third-party providers").
- Running without permission prompts needs the VS Code setting `allowDangerouslySkipPermissions`, and the panel's
  first mode comes from `claudeCode.initialPermissionMode` ("vs-code-settings"; "permission-modes"). The docs mean it
  for sandboxes; the role windows run that way in the terminal today.
- Hooks run in "IDE extensions" ("hooks"), but the panel is not named. Cross-session messages and idle notices are not
  documented for the panel ("cross-session-messaging"). "Some commands" work only in the terminal
  ("vs-code-settings", "VS Code extension vs. Claude Code CLI").

**The plan** (backlog item 12):
1. One-time machine settings, written by a window the CEO opens for governance (user and VS Code settings are machine
   configuration, outside this repository): `autoCompactWindow` at the profile's value, and the two permission
   settings. The terminal's launch line keeps working unchanged.
2. The panel recipe per window: open the panel, `/model <the seat's model>`, then the role command. Two commands.
3. Proof by use: the first role window opened in the panel is checked by its own boot, plus three checks the boot
   does not make: messages both ways with another role, an idle notice, and the compaction point the gauge reads.
   A failed check sends that window back to the terminal line. It runs in a fresh window, not in a live seat.
4. The results become rows in `docs/harness-facts.md` (the Architect), and the panel recipe is added to the private
   installation profile's launch table and to the public adoption docs.
