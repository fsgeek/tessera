# V1 release 2: dry-run record (kept by the steward from the author's photographs and words)

Sheet r9, source commit `2878d74abf398c9c2eaa97dd49e9e422f40725d4`. Status: IN PROGRESS.

## 2026-12-22, 2026-12-23 (sheet r8, source `6ed0f21c`)
- Part 0 PASS on gazelle: 2 KSKs and 242 pins equal their public sources. Not repeated for r9 (notes, section 17).
- Part 1 stopped at `platform`; the script was wrong. See `docs/ceremony/release-v1-2-NOTES.md` section 16.

## 2026-12-26, Part 1 (sheet r9)
- Tails offered 7.19.1; declined (*Upgrade later*).
- HEAD, the four file hashes, Tails 7.16 and image `2404a8a7...1eca6246`: equal to the sheet and to 2026-12-23.
- Change list `98037689...6e61ab03`, its DIFF line, and the three programs' lines in it: equal to the sheet.
- Freeze files (five) and archive `4f867253...cd5278f3`: equal to the sheet.
- Deviation 1: a digit was left out of the baseline commit when typing it; the tool refused; retyped.

**Deviation 2: the reading. The author skimmed and did not read line by line.** The author looked at structure, functions and imported
modules, helped by earlier readings, and spent more of the time in `sign-release.sh`. That raised a question about the signatures, which
the author thinks is a mistake only V2 can fix (details asked for, not yet recorded). In the author's words: "Reading thousands of lines of code and then separately reading a context diff is
not a good task for a human because it looks like noise to me until i carefully try to convert it to a meaningful understanding."

What follows from it:
- The line-by-line check of these programs rests on the Codex reviews and the tests, not on the author. No record may say
  otherwise.
- **To fix before production:** `docs/V1-RELEASE-PROCEDURE.md` (lines 64-74) and the production sheet (Part 1, "read every change
  ... in full", and the statement "I read ... the git changes") ask for something the author cannot meaningfully do. Replace them with
  a one-page account of what changed and why, a few named places to look at with the question each answers, and an approval that says
  exactly that.
