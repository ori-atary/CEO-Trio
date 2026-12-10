# Architect state

Written only by the Architect, rewritten in place at each hand-over (STANDARD §8); history is in git. This file is public:
name a file outside the repository by a placeholder, never a machine path.

## Decisions and where each is recorded
- None yet. First boot on 2026-12-11; the three findings from it are in `board/BACKLOG.md` ("Findings awaiting the
  CTO's rank", A1 to A3).

## Work in flight (agent task ids, brief ids)
- `ceo-trio-20261211-1`: waiting for the TL's consults. Lanes A, B and C are high-assurance in the CTO's reading, so
  each is consulted before building.
  - The seat-file format shared by lanes A and B.
  - The verdict, waiver and go record formats for lane C, and what stands in for "a PR" and "a required check".
- No sub-agents running.

**Prepared for the seat-file consult.** Read from `skills/compaction-roleopt/roleopt_gauge.py` at commit `0886cd1`;
readings of the code, none tested:
- The gauge's role key is the full skill name (`ceo-trio-architect`). The standard and the role skills name the seat
  file by the short role (`architect.json`). Settle one mapping.
- `write_json` gives up silently after 10 failed replaces. That suits gauge state and not a claim: the guard must
  fail closed on a missing or unreadable seat file, so a lost claim shows as a refusal.
- `Lock` takes over a dead lock by reading its age and then removing it, in two steps. Two waiters can both pass a
  dead lock. A claim needs its read-generation-then-replace inside a lock without that gap, or a test that shows the
  outcome is still one holder.
- The hook swallows every error and exits 0, so a failed claim is invisible to the window. The boot's seat check is
  what catches it.
- `handed-off --retire` clears the gauge's role and leaves the seat file. The retired session stays the named holder
  until the next claim. Decide whether that is wanted.
- The seats folder is under `.claude/**` (governing) and ignored by git. The hook process writes it, not a tool
  call, so no guard sees that write.

## Messages received, not yet handled

## Messages sent, not yet acknowledged

## Message ids handled since the last hand-over
- The CTO's check-in of 2026-12-11 (no id; not a consequential message).

## Messages drafted, not sent

## Files outside the repo

## Honest misses

## Lessons

## Local procedures
- No seat file exists until lane B lands, so fencing is a check of the session list, and it is weaker than the
  standard intends. Say so in each check-in until then.

## Checklist
- [ ] The TL's seat-file consult answered, and the format written under `docs/`.
- [ ] The TL's record-format consult answered, and the formats written under `docs/`.
- [ ] A1 ruled by the CTO; then backlog item 9.
- [ ] After each merge of the brief: fix `docs/**`, and add the verified behaviours to `docs/harness-facts.md` with
      their tests and the Claude Code version.
