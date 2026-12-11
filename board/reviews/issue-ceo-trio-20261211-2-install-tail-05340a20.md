---
brief: ceo-trio-20261211-2
branch: issue/ceo-trio-20261211-2-install-tail
head: 05340a201be0689328a75cd6d945d4e861e2cdc8
class: high-assurance
stage: 2
verdict: PASS-WITH-MINORS
must_fix: []
ceo_only: []
---
# Review of lane I-tail at 05340a20: PASS-WITH-MINORS

Recorded by the TL from the reviewer's own result. Suite at the head, run on an export: `782 passed, 1 skipped`.
The asked items, with the reviewer's own runs against a temporary config folder:
- the example gives no window or autocompact number, and a test checks that;
- `--uninstall` reports a partial failure, exits 1 and has no traceback;
- the model requirement is named, claiming nothing more;
- a config folder inside the checkout, or reached through a linked parent, is refused;
- the `--replace` plan shows a link's target.

Lane I's confirmed behaviour still holds: the linked-parent refusal, the link-only backup, a safe re-run, and the
profile kept on uninstall.

## Should fix
- **S1.** `skills/trio/LOCAL.example.md:40-41` says a tool "sees no value and falls back to the project's own numbers".
  No tool reads the block on main yet. The fall-back arrives with lane G's fold (f22998bb, under review), and with no
  project numbers it falls back to the gauge's defaults.
  - **TL:** this becomes true when G merges. The wording ("or else the gauge's defaults") is carried to G's merge
    record.
- **S2.** `docs/adopting.md:78,86`: the original WSL run (51 passed) names no head. Commit 1e3ed8c recorded it;
  the head it ran at is not stated. This goes to the Architect's docs upkeep.

## Nice to have
- **N1.** `install.py:355-363`: if `classify` raises on a later link, the report names the previous link as the
  failing one. Set `current` before `classify`.
- **N2.** `install.py:350`: someone who installed into the checkout with the earlier version can no longer uninstall
  with the tool; the message could say to remove the links by hand.
- **N3.** `docs/adopting.md:34` is not wrapped.
- **N4 (extra):** the dry-run plan does not list the folders it would create; only the report does.

**Not checked:** a live `claude` run; the `mklink /J` fallback; WSL or Linux; macOS; Ctrl-C; a real OS-level removal
failure (injected instead).
