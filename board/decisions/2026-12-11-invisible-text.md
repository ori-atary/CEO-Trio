---
date: 2026-12-11
kind: ruling
brief: ceo-trio-20261211-4
---
# No invisible characters where the CEO's go or an instruction applies

**The CEO's words**, asked about lane C's fifth review, Should-fix 1 (`board/reviews/issue-ceo-trio-20261211-1-merge-tool-154e611c.md`):
"Yes, refuse them".

**The ruling.** It extends `2026-12-11-instruction-files.md` and `2026-12-11-gitattributes-governing.md`.
- The merge tool refuses a merge result in which a CEO-gated, governing or instruction file holds a character of
  Unicode category Cf, Co, Cn or Cs: invisible formatting, private use, unassigned or surrogate. Such characters can
  spell text that a terminal and `git diff` do not show, so a go would approve words the CEO cannot see.
- `main` holds none today. Built in brief 4's lane N2b, which changes the merge tool next.

**The CTO's ranking, same day (not the CEO's ruling).** `board/**` is written only by the roles, directly on `main`,
never through a branch. A branch that touches `board/**` is refused by the merge tool, because roles read briefs and
state files at boot (the TL's finding from lane C's fifth review). This goes into the N3 plus D patch, which the CEO
sees in the `/atrio` window.

**Forward line, 2026-12-11 (the CTO, under this ruling's stated purpose).** Control characters (category Cc) hide text
the same way: an escape sequence, or a carriage return that overwrites a line. The refusal also covers Cc, except
TAB, LF, and CR directly before LF (N2b's review, Should-fix 1). `main` holds none. Reported to the CEO the same day.

**Forward line, 2026-12-11 (the CTO, under this ruling's stated purpose): an allowlist instead of a category list.**
N2b's second review showed hidden text in further forms: variation selectors after an emoji, line and paragraph
separators, Hangul fillers, the combining grapheme joiner and braille blanks. Rather than chase each form, the merge
tool accepts, in CEO-gated, governing and instruction files, only printable ASCII, TAB, LF, CR directly before LF, and
a short allowlist of the characters these files use today: `§` U+00A7, `…` U+2026, `≠` U+2260 and `→` U+2192. Any
other character is refused. The allowlist grows only through the governing config, in the CEO's window. `main`
passes as it stands. Reported to the CEO the same day.
