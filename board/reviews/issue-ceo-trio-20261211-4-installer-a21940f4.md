---
brief: ceo-trio-20261211-4
branch: issue/ceo-trio-20261211-4-installer
head: a21940f468ef0ee8a4d46fd7dd951e3c50dfc300
class: high-assurance
stage: 2
verdict: PASS-WITH-MINORS
must_fix: []
ceo_only: []
---
# Review of lane N1 at a21940f4: PASS-WITH-MINORS

Recorded by the TL from the reviewer's own result (a fresh reviewer). Suite at the head: `836 passed, 11 skipped`
(`skills tools`, Windows); `tools/test_install.py` 46 passed on Windows and in WSL `ceo-trio-test`.

**What this change does:** `install.py` learns two generations of names (`skills/trio` with `ceo-trio/`,
`skills/atrio` with `atrio/`) and converges the machine on the checkout it runs from. It removes the other
generation's link only when that link is ours, renames the other generation's profile folder in one step (refusing
when both folders exist), and makes this generation's links. `--old-checkout` remakes links into a renamed checkout.
Stage 1 passes: it follows the adopted design (consult §3), renames nothing, and is dormant on today's names.

## Must fix
None.

## Should fix
1. `install.py:268-277`: when the other generation's link exists and is not ours, the profile folder is still
   renamed, so that foreign install loses its machine rules. Reproduced on Windows and WSL, also with `--replace`.
   Fix: treat it as a conflict and change nothing.
2. `install.py:303-305`: an old profile folder holding only backups is planned as "profile exists"; a second run
   then creates `LOCAL.md`, so the second run is not a no-op. Fix: decide from whether `LOCAL.md` exists.
3. `install.py:362-365`: a failed `make_link` after `remove_link` reports "Nothing had been changed". Fix: record
   the removal at once.
4. (a) `install.ps1` has no `-OldCheckout`. (b) The rename script must leave the `GENERATIONS` table's old row alone
   (`install.py:28-30`, `tools/test_install.py:325`), or the installer refuses at the cut-over. Fix: a comment there,
   and the rule in lane N2a's map.

## Nice to have
1. `install.py:300-302`: name `--old-checkout` in the broken-link conflict message. `docs/migrating-to-atrio.md:126`
   (N4's): undoing stage 2 needs `--old-checkout <the new path>`.
2. `install.py:418`: the "no values block" check reads the new path before the rename on the migrating run.
3. `install.py:461-472`: uninstall does not mention a leftover old-generation link of ours.

**Probes:** profile loss and partial failure (P1 to P7) on Windows and WSL; a checkout path in another letter case
migrates correctly; the live junction's stored target is recognised (read only). **Not checked:** a rename while a
process holds the folder open; file symlinks or network paths; the stage-2 copy of the per-project folder; a merge
with lane P's `install.py` changes (0376e28).
