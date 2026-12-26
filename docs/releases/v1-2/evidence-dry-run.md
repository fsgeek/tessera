# V1 release 2: dry-run record (kept by the steward from the author's photographs and words)

Sheet r9, source commit `2878d74abf398c9c2eaa97dd49e9e422f40725d4`. Status: **PASSED 2026-12-26** (Parts 0 to 3), with findings F1 to F5 and the reading (deviation 2) to fix before production.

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
- DRY-INPUT, UUID C261-F8A7: five files, hashes equal to the sheet. The author reports no other deviations in Part 1.

## 2026-12-26, Part 2 (offline boot)
- 2.1 to 2.3 as expected; `/tmp/s.sh` hash equal; same Tails and image; PASS start (dryrun). The password was asked for three times, then no more.
- 2.4 throwaway SLH key fingerprint `805f99ce 48ad00a6 da9ac7f0 e6c1c426 4addcb21 abafe22c e045fdfc 6a261af5`.
- 2.5, 2.6 copies: LUKS2, UUIDs `7a9467c1-1e95-4773-96f2-19714d0bbe55` (SLH-1), `0eda4d84-6228-4e90-a2c4-0f00a5cabfed` (SLH-2).
- 2.7, 2.8 restores: both reproduce the fingerprint and verify; PASS. The "volume is mounted" refusal was seen in 2.7.

**Findings in Part 2, to fix before production:**
- F1. The unlock window on Tails 7.16 has **no "Forget password immediately"**. It has one tick box, *Remember Password*, off by default.
  The script and both sheets tell the operator to choose an option that does not exist. Say: "leave *Remember Password* unticked".
- F2. **Files or Disks?** The author was not sure which to use to unlock. Unlocking in Disks does not open the stick where the
  script looks, so the step refused twice ("not unlocked and open in Files"). Say plainly: Disks only formats, unmounts and locks;
  Files always unlocks. The refusal should say so too.
- F3. Files also lists the laptop's own encrypted disk ("2.0 TB Encrypted") beside the stick. Warn: never open that one.
- F4. Step 2.2 is a hash check with no [PHOTO] mark. Sticks show two mount points on Tails (`/run/nosymfollow/...`): say it is normal.
- 2.7: both deliberate refusals seen ("mounted", and "an encrypted volume is unlocked"). Disks has a separate lock button; there,
  unlocking and mounting are two operations, while Files does both.
- 2.9 throwaway NEXT key `d9f4c76c 58299751 a1969841 fcf38b90 afa99cb0 f7cfab7c f30bc0ee d70e5722`. 2.10, 2.11 copies: LUKS UUIDs
  `2df56b0a-0ab3-4b64-b81e-8674121990cf` (NEXT-1), `46bdec23-e283-4d38-8f22-9c832beb0462` (NEXT-2). 2.12, 2.13 restores PASS.
- 2.14 inventory PASS, all four. 2.15 statement `17a934b8...d970d587`, one screen; the steward rebuilt it on the NUC from the template and
  the two fingerprints and got the same hash.
- 2.16 sign PASS, throwaway P-256 key `2D8FFF6F583F77D238DF53AAB24A43736BA59F87`; signatures `fdb3e979...0c4cabd4` (P-256),
  `8c38d6c1...358e66be` (SLH-DSA).
- 2.17 DRY-OUT, UUID ADEE-2599: seven files, `record.txt` sha256
  `bc88d3d11a0ada6f1e8cbc57db0e4ac7a80898f16ee39b4f7aecba5901290dc5`. 2.18: nothing else on it, no PRIVATE. Done about 23:18Z,
  about 1 h 50 min after the offline boot.
- F5. The author: "It is a long ritual." Each key stick is inserted three times (copy, restore, inventory). Before production,
  decide which steps earn their place.

## 2026-12-26, Part 3 (the steward, on the NUC): PASS
Upstream `gpgv` 2.4.4, sha256 `b3bd08079d5f583d617ab67740576f72207871605f90bc05b1ef8779f998fa81`, vectors `9/9 match` first. It needs
`LD_LIBRARY_PATH` set to the libraries built beside it (`service/release-vectors/README.md`); the production sheet should say so.
DRY-OUT mounted read-only, noexec; its seven files equal the author's photograph of 2.17. Clone at the source commit; archive rebuilt, equal.

| Check | Result |
|---|---|
| 1. `first-accept.sh` | exit 0, `ACCEPTED: both signatures verify over 4f867253...cd5278f3` |
| 2. `acquire` | exit 0, `ACQUIRED PRODUCTION release 2` |
| 3. The production fingerprint, `acquire` and `first-accept.sh` | exit 1 both, `REFUSED: RELEASE_SIG`; nothing unpacked |
| 4. Disagreeing channels | exit 3, `STOP: the SLH-DSA fingerprints disagree (orcid vs zenodo)` |
| 5. The statement | `Signature Verified Successfully`; line 2 says DRY RUN |

From `record.txt`: started 21:28:34Z, finished 23:17:19Z; the inventory took under 7 minutes (last restore 22:39:26Z, inventory 22:46:07Z).
**Not rehearsed, because it cannot be:** YubiKey B's branch of `sign`.
