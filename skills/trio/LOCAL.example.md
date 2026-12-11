# CEO Trio installation profile (example)

This is the public example of the installation profile. `install.py` copies it to `ceo-trio/LOCAL.md` in your Claude
Code config folder (`~/.claude`, or the folder `CLAUDE_CONFIG_DIR` names) when you have none, and fills in the
interpreter you ran it with. It never edits a profile that exists. The real profile is private: keep it out of every
repository.

Everything marked `<...>` is a placeholder for you to replace. The skills (`/trio`, `/compaction-roleopt`) read the
prose of this file before they act. The `json` block under "Values the tools read" is the form the context gauge will
read once the gauge change that adopts it has landed; until then it is a record that nothing yet reads.

## Owner

Who you are and how you want to be told things: your name, your language, how short or plain the reports should be.
The roles read this to write for you.

## Machine rules

Rules every command and every sub-agent on this machine must obey. Examples of what belongs here:
- which Python interpreter to use, and which never to use (for example a launcher that hangs on this machine);
- an environment variable every test run needs;
- resources that parallel work must not share.

The roles copy these rules into every sub-agent brief.

## Values the tools read

The tools that use values (the context gauge, once it adopts this block) read the one `json` block under this
heading, and nothing else in this file. Keep the heading as it is.
Keep the block valid JSON: no comments, no trailing commas.

- `python`: the full path of the interpreter every hook command uses. The installer fills it in with the interpreter
  that ran it, as a native path: on Windows a drive path with its backslashes escaped in the JSON, as the installer writes
  it. Commands that run it quote the path, so spaces in it are fine.
- `seats`: one entry per seat of the trio.
  - `model` is the model id for that seat. It must be a model with a 1,000,000-token context window, run on Claude
    Code 2.1.340 or later (the lowest version the harness facts were verified on). Nothing else is claimed.
  - `context_window` is that model's context window in tokens, and `autocompact` is the token count at which Claude
    Code compacts the window; it goes into the launch line as `--autocompact`. **Both are left as placeholders here
    on purpose.** Their reference values are set only after a live run confirms them. A placeholder is a string, not a
    number, so a tool that reads this block sees no value and falls back to the project's own numbers. Replace both
    with whole numbers, for each seat, only when you have confirmed them in a run of your own.

```json
{
  "python": "<full path of the interpreter>",
  "seats": {
    "cto":       {"model": "<model id>", "context_window": "<tokens, set after a live run>", "autocompact": "<tokens, set after a live run>"},
    "architect": {"model": "<model id>", "context_window": "<tokens, set after a live run>", "autocompact": "<tokens, set after a live run>"},
    "tl":        {"model": "<model id>", "context_window": "<tokens, set after a live run>", "autocompact": "<tokens, set after a live run>"}
  }
}
```

## Launch lines

Each seat's window is launched with its model and compaction value from the block above, then the role's command:

```text
claude --model <model id> --autocompact <autocompact>
```

then `/<project>-cto`, `/<project>-architect` or `/<project>-tl`. Launch the three windows in the same permission
mode.

## Measured prices and verified behaviour

Notes from your own runs: what a run cost, which harness behaviours you have checked on this machine and when. Leave
this empty until you have measured something.
