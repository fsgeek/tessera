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
modules, helped by earlier readings, and spent more of the time in `sign-release.sh`. That raised a question about the signatures: P-256 is now below
the industry's floor (Chrome and Edge stop trusting P-256 CA keys on 2027-03-15), and a V1 designed three weeks later would have used
P-384, P-521 or post-quantum keys. Steward's answer: known, accepted for V1 by A14 item 6, and release 2's SLH-DSA signature is the
remedy for releases. The **root key** has no such second signature. **The author agreed on 2026-12-26** that its January successor
assertion should be co-signed with SLH-DSA. It needs a small amendment, drafted by the steward and signed by the author before that sitting. In the author's words: "Reading thousands of lines of code and then separately reading a context diff is
not a good task for a human because it looks like noise to me until i carefully try to convert it to a meaningful understanding."

What follows from it:
- The line-by-line check of these programs rests on the Codex reviews and the tests, not on the author. No record may say
  otherwise.
- **To fix before production:** `docs/V1-RELEASE-PROCEDURE.md` (lines 64-74) and the production sheet (Part 1, "read every change
  ... in full", and the statement "I read ... the git changes") ask for something the author cannot meaningfully do. Replace them with
  a one-page account of what changed and why, a few named places to look at with the question each answers, and an approval that says
  exactly that.

Part 1, continued:
- `check` PASS: every printed hash equals the sheet, and 242 pins in 39 runs ending at 980563.
- Release public key file `1a817ae3...160cf6f3`; one P-256 key, no subkey. (Tails' gpg prints `nistp256/0xAFF80961D825035E` and a
  spaced fingerprint, not the layout the sheet shows. Same key; adjust the production sheet's wording.)
- Statement template read on screen; every hash in it equals the committed file.
- ORCID, seen in Tor Browser: release key and repository root equal the sheet.
