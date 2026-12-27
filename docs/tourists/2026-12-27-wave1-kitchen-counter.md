<!-- Wave 1, 2026-12-27. A Claude Haiku tourist (claude-haiku-5-5), door: kitchen-counter. Verbatim; nobody checked it. -->

# Sketchbook: the release 2 production sheet, r10

**Path I took.** I started on the printout (`release-v1-2-PRODUCTION-SHEET.filled.md`), read all 672 lines, then the first two pages of the PDF. From there I went into the repo, read-only: I checked that the commits the sheet names exist, compared the repo copy of the sheet against the printout, rehashed the four files Part 1 checks, counted the header pins, and traced the sheet's git history. I read the statement template and the print README, and hashed both printouts against the values the repo's notes record. I did not run anything that writes, did not use the network, did not touch `tmp/`, and did not open any credential files. I did not read PDF pages 3 to 12 or the other ceremony documents (A14, the custody record, the release tool's source).

**What surprised me.**
- The printout is consistent with the repo, almost everywhere I looked. The sheet's text at `16e84f4` is byte-identical to the working copy. The four file hashes match. The 242 header pins are in 39 runs, as the sheet says. Both printout hashes match the ones in the notes. The PDF's first two pages match the markdown.
- The sheet's history is a record of its own mistakes. The commit `677d82e` says the sources check used to expect 215 lines and 212 pins, and that the correct figures are 245 and 242, "found by the biographer". Earlier versions also had a rule that a photograph replaces first and last 8 characters, and a Tails `sudo` rule that a dry run exposed. The fix that interests me most is that the printed values are now computed by `release-v1-2-values.sh` and not typed. That is a better fix than checking the typing.
- The "Part 1" trap is clever: the sheet lives in the same repo it tells you to check out, and a checkout rewinds it. So step 1 copies it to `~/sheet.md` first. I'd not have thought to guard that.
- The sitting window in the notes is 2026-12-28 to 2027-01-07, with 2027-01-04 proposed. Today is 2026-12-27, so this is close.

**What I enjoyed.** The cross-checking. Every "Want:" line is a fact that can be checked, and most of them are. The state sequence U → P → K is a neat way to say when things become irreversible. The "Files or Disks?" box, with its note that the passphrase window must never be photographed, reads like someone who got burned once.

**What I didn't enjoy.**
- The density of cross-references. The sheet leans on A14.2 item 5, A14.3, R5a, "ruling 7 as corrected", "decision 7", "Codex sheets r7", and "L1, L2", none of which it explains. A cold reader can't resolve them from the sheet alone.
- The retry exception in the Part 2 stop rule (lines 373–379) is hard to follow on one read.
- Long hash lines wrap badly in the markdown. The PDF handles this better.

**Things I saw and didn't dig into.**
- The values script `docs/ceremony/release-v1-2-values.sh`. Its header says a printed sheet can be checked by filling it again into a new directory and comparing with `cmp`. That would be the strongest check of the printout, but it needs a clone and the network, so I did not run it. It is the one thing I'd most like another tourist to do.
- `docs/releases/v1-2/RECEIPT-INVENTORY.txt` and the 44-receipt claim.
- `release-v1-2-NOTES.md`. It is 49 KB and holds the review trail: "Codex r10 answered", "r10b", and so on. I read only the last commit's 8 lines.
- The printed `NUC` copies. The notes say the copies are on the NUC, in `~/tessera-release2-production/`. This folder is where I found the printout. I did not check which machine I'm on.

**Things that puzzled me, with how sure I am.**
1. **The laptop.** Line 42 says the Pangolin is "never called 'laptop' here". Line 99 then says "the laptop's own disk". This is a small slip, but on a sheet that bans the word for a reason, it matters. Confidence it is a slip: high. Confidence it matters: low.
2. **Where spares go.** Line 56 lists "two or three new sticks" as spares. Line 60 defines NEW as "the four unused key sticks, OUT". I could not find where the spares sit during Part 2, or whether they ever go to DONE. Confidence this is a gap: medium.
3. **The freeze commit.** Part 1 runs `assemble.py --commit 270ca49`. The freeze record elsewhere says `52ee1791`. `270ca49` is a real commit from 2026-10-24, so this is probably deliberate. I can't tell from here. Confidence it's wrong: low.
4. **Two trust-file times.** Part 1's `check` output gives the trust file `as_of 2026-12-17T16:01:35Z`. The statement's cutoff is `2026-12-17T22:55:05Z`. These are on the same day and probably fine, but I don't know what `as_of` means. Confidence it's a problem: low.

**The question to end on.** Yes, there is more for another tourist. The best place to go next is the values script and a fresh fill into a new directory, compared byte-for-byte with the printout. That would test the printout's claim that nothing on it was typed by hand. After that, the custody record and the A14 amendment, to decode the cross-references. The spares question also deserves a clear answer before the sitting, since the rest of the sheet is so careful about where each stick lives.
