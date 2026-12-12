# Seat files

The context gauge (`skills/compaction-roleopt/roleopt_gauge.py`) writes one seat file per role seat. A seat file
names the session that holds the seat. The design record is `docs/consults/ceo-trio-20261211-1-3.md` §1 to §4.

## Format

`.claude/atrio/seats/<seat>.json`, with `<seat>` one of `cto`, `architect`, `tl`:

```json
{"role": "tl", "skill": "atrio-tl", "session_id": "<id>", "generation": 1, "claimed_at": "2026-12-11T09:30:00Z"}
```

`skill` is the role key from `roleopt.json`. `claimed_at` is when this holder took the seat.

## When the gauge writes it

In `prompt` mode, when the first word of the typed prompt is exactly `/<role key>` of the project's `roleopt.json`
and the part of the key after its last `-` is `cto`, `architect` or `tl`. Examples: `atrio-tl` gives `tl`;
`atrio-tl-oldtonew` gives no seat; `x-lead` gives no seat. Sub-agent hooks never claim.

- Same session again: nothing is written; the file stays byte for byte.
- A different session: the generation goes up by one.
- A missing or unreadable file (or one without a valid `session_id` and `generation`): replaced, generation 1.

`/clear` gives a window a new session id, so its next role command raises the generation. Seat files are per
checkout. A role command typed anywhere (a headless run too) takes the seat there.

Only a prompt claims. When the model invokes the role skill itself, as in the re-boot after a compaction, no prompt
is submitted and nothing is written: the seat file must already name that session. So a window gets its seat from
the role command being typed in it at least once after the gauge with this feature is installed.

## Lock

The claim runs before, and independently of, the gauge's per-session state lock, so a busy reading never skips it.
It holds an OS lock on the persistent `<seat>.lock` (`msvcrt.locking` with `LK_NBLCK` on Windows, `fcntl.flock`
elsewhere), asking without waiting in a loop of about 2 seconds. The read of the current file and the `os.replace`
of a temp file both happen inside the lock. A replace refused with `PermissionError` (a reader has the file open)
is retried 20 times at 50 ms, then the claim fails. The lock file is never deleted.

A failed claim never blocks the prompt: the hook exits 0 and adds one line of context saying the claim failed, why,
and to type the role command again.

## Other projects

When the seats folder is made, the gauge writes `.claude/atrio/seats/.gitignore` holding `*` unless one exists, so
the folder ignores itself (seat files, lock files, leftover temp files) in any project.

## Retire

`handed-off --retire` leaves the seat file. The retired session stays the named holder until the next claim raises
the generation. There is no vacant state.

## Limits

- The `fcntl.flock` branch has run only inside the seat tests, in WSL on 2026-12-11 (`docs/adopting.md`, "What ran
  in WSL"): the tree tested there held the seat tests, they carry no platform skip, and every test passed with none
  skipped. No window has claimed a seat on Linux, and the branch has never run on macOS.
- After a corrupted file is repaired, a `seat/<role>/<generation>` id can repeat.
- The gauge's own per-session `Lock` is unchanged; it still has its dead-lock takeover.
- A fault at import makes the gauge exit 1, and with a hook command that ends in `|| exit 1` the harness shows its
  hook-failed notice; with the older `2>/dev/null || true` command it is silent. A fault the gauge catches is said
  in the window once. See `docs/gauge-failures.md`.
