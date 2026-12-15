# Release 2 sheets: notes for the author (steward draft, 2026-12-15)

Files: `release-v1-2-PRODUCTION-SHEET.md`, `release-v1-2-DRYRUN-SHEET.md`, `sign-release.sh` (rewritten for release
2), `release-v1-2-values.sh` (new), `docs/releases/v1-2/reanchor-template.txt` (new, draft, still has `<FILL>`
marks), and a print-only change to `release_tool.py check` (item 15 below). Source: the build brief items 5 and 6,
A14 r4 (unsigned), the 2026-12-05 decision, PROTOCOL-ISSUES, and the 12-12 decision to pre-commit the next SLH-DSA
key only.

## 1. Design choices the registered text does not decide (please confirm or change)

1. **`sign-release.sh` rewritten in place, not a new `sign-release-2.sh`.** `release_tool.py diff` already lists
   `docs/ceremony/sign-release.sh` (READ_ALSO), so the change list you approve, and the sheet's `grep` that ties the
   running script to it, cover the new script with no tool change. A new file would sit outside the approved list.
   Release 1's script stays at commit 88c0b4ff. The old `rehearse` mode is gone: its `acquire` call was release 1's.
2. **Encrypted copies: LUKS2 made in GNOME Disks (Ext4 inside), checked by the script** (`cryptsetup status` must say
   LUKS2; the LUKS UUID is recorded). Why not `gpg --symmetric`: LUKS2 is what YubiKey B's backups use (custody record,
   "the same custody arrangement", decision item 1); you have done it before (11-10 ceremony); its KDF is argon2id,
   memory-hard, where OpenPGP's iterated S2K is not; and gpg-agent caches symmetric passphrases unless told not to,
   which would hollow out a restore test. Inside, `key.pem` is the unencrypted PKCS#8 key: one barrier, as at the
   ceremony. Cost: GUI steps in Disks for each stick (not typed).
3. **Two copies of the NEXT key**, like the SLH key (NEXT-1, NEXT-2). Losing it defeats the pre-commitment. One copy
   would save a stick and two steps.
4. **One passphrase per key**, shared by its two sticks; the SLH and NEXT passphrases differ.
5. **Order in Part 2:** SLH key, its two copies, both restores; NEXT key, its copies, both restores; statement;
   both release signatures; OUT. Only one stick in at a time (the Pangolin's ports). The NEXT private key leaves RAM
   after its second restore; the SLH private key right after signing, before OUT is inserted. OUT is formatted
   last and receives public files only; the script refuses any staged file containing `PRIVATE KEY`, and you check
   with `grep -l PRIVATE` by hand.
6. **Restore tests run in the same boot**, after the stick has been ejected and unlocked again (the script refuses
   a restore until the stick's mount has changed, so the passphrase is really retyped). Each restore reads the key
   from the stick, reproduces the fingerprint from it, checks the stick's public key file, and makes and verifies a
   test signature (A14.3).
7. **The re-anchoring statement is a template** (`docs/releases/v1-2/reanchor-template.txt`) read in Part 1; offline,
   exactly three marks are filled: `@KIND@` (`PRODUCTION` or the dry-run warning), `@SLH@`, `@NEXT@`. The exact signed
   bytes are shown and hashed on screen. Only the SLH key signs it (no P-256 cosignature: the decision names the new
   key alone). Lines are at most 75 characters so an 80-column screen shows them unwrapped.
8. **The NEXT key's public key never leaves its two sticks;** only its fingerprint, in the statement (the forward
   reference: a digest now, the key when it is used).
9. **P-256 verification in the session uses `gpg --verify`** with a keyring holding only the signer's key (it must
   report VALIDSIG with that fingerprint), plus rule O. The brief asked for `gpgv`, but Tails has none (decision 3).
   R3's pinned upstream 2.4.4 `gpgv` runs afterwards on the NUC, in `acquire` and `first-accept.sh`. Release 1's
   session did no cryptographic check of its signature at all; this one does.
10. **SLH verification in the session** prints `openssl pkeyutl -verify`'s own line and then runs
    `release_tool.verify_slh` (29,792 bytes, the SPKI form, the fingerprint, OpenSSL's known-answer check).
11. **SLH-DSA signing uses OpenSSL's defaults**: pure mode, empty context (as A14 requires), and randomized
    ("hedged") rather than deterministic signing. A14 does not choose between them; both verify the same way.
12. **Change-list baseline: release 1's source commit 88c0b4ff** (you approved its content; it is OTS-anchored, and
    Part 0's `baseline` checks that anchor). You read the full list at the dry run. If the source commit changes
    after the dry run (likely: the dry run will find things), production Part 1 shows only the changes since the
    dry run's commit (`diff --base <dry-run commit>`).
13. **Dry-run markings:** the dry run signs the real PRODUCTION archive (as release 1's rehearsal did), because
    `first-accept.sh` accepts only PRODUCTION; every stick is `DRY-…`, every OUT file `DRYRUN-…`, the statement's
    second line reads `DRY RUN, THROWAWAY KEYS, NOT A TESSERA STATEMENT`, and Part 3 shows that the production
    fingerprint refuses the result.
14. **Stick identity by volume UUID**: FAT UUID for INPUT and OUT (OUT must differ from INPUT, checked); LUKS UUID
    for the key sticks (a restore refuses any other stick). No device serials.
15. **The Tails image is pinned to the dry run's**: decline upgrades; Part 1's platform line must match.
16. **You type the SLH fingerprint into ORCID and Zenodo from your photograph** of step 2.4, never from the NUC,
    the repository or OUT, so neither channel takes its value from the operational environment.
17. **Storage (recommendation):** no place holds an SLH stick together with YubiKey B or its backup, and the NEXT
    sticks are kept apart from the SLH sticks (your decision). That is up to six places plus passphrase papers.

## 2. Values to fill in or compute before printing (never copied)

The **source commit** is fixed only after: the template is filled (below), the receipt inventory is committed,
release 2's content is final (see question 10), and every fix from the dry run is in. Then, on the NUC, after the
commit is on GitHub:

`bash docs/ceremony/release-v1-2-values.sh <source commit> --network docs/ceremony/release-v1-2-PRODUCTION-SHEET.md docs/ceremony/release-v1-2-DRYRUN-SHEET.md`

It clones from GitHub, checks out the commit, and prints each value: the source commit (grouped and in full),
`release_tool.py`, `sign-release.sh`, the template, the template line (`ASCII, n lines, …`), the BUILT line and
archive, the DIFF line, the change list's whole-file digest, the full `check` output, the freeze lines and (with
`--network`) the BASELINE PASS line. It then reports every value missing from each sheet and every `<FILL>` left.
Fill the sheets from its output, commit, and run it again until both sheets say "0 missing, 0 <FILL> marks left".
(A sheet fix changes no value it checks, since sheets are not in the archive.) Then fill by hand:

- **Production only:** the A14 signing commit (`git log` for the author's signing commit); the dry run's date and
  source commit (from the dry-run sheet); the date and time of the values run.
- **The author, at the dry run:** the `Tails:` line, the change list's first and last 8, DRY-INPUT's UUID.
- **The template's `<FILL>` marks**, at the cutoff (the session refuses a template that still has one):
  - `cutoff`: the UTC time the steward stops adding to the inventory.
  - `repository head`: `git rev-parse HEAD` on main at the cutoff, **before** the commit that adds the filled
    template (a commit cannot name itself).
  - release 1's bootstrap record: `sha256sum docs/releases/v1-1/BOOTSTRAP-RECORD.md` at that head.
  - `docs/releases/v1-2/RECEIPT-INVENTORY.txt`: proposed form, one line per receipt retained in the results bucket
    at the cutoff, `<sha256 of the receipt bytes> <issued UTC>`, sorted, LF; its `sha256sum`; the count.
  - `witnesses checked`: one line each (what, how, result, date). Proposed: the key-assertion commit's OTS proof
    (block 975705, both explorers); release 1's archive OTS proof; every inventoried receipt `VALID_STRICT` under
    the release-2 trust (as in `docs/releases/v1-2/PINS.md`).
- **Never copy** a hash from these notes, an earlier sheet or memory; the values script is the source.

## 3. PROTOCOL-ISSUES: where each is addressed

| # | Issue | Where |
|---|---|---|
| 1 | `sudo` for `lsblk` | every `lsblk` on both sheets is `sudo lsblk …` (Part 1 INPUT, step 2.1) |
| 2 | value at the step | each Want repeats its value (e.g. 2.3's four values, 2.15's card lines and archive) |
| 3 | Part 2 typed by hand | "Everything in this part is typed by hand"; Part 2 is 19 typed lines, the longest 51 characters (`sudo lsblk …MOUNTPOINTS`) |
| 4 | photos, not handwriting | conventions paragraph: every hex value **[PHOTO]**; **[WRITE]** only decisions, UUIDs, first and last 8 |
| 5 | sheet rewound by checkout | "Keep this sheet outside the release tree"; Part 1 `cp … ~/sheet.md` before `git checkout` |
| 6 | names don't say which | file names and titles `PRODUCTION` / `DRY RUN`; DRY RUN on every Part heading; `DRY-`/`DRYRUN-` names |
| 7 | platform untested | `sign-release.sh platform` in Part 1 and inside `start` (Tails, gpgv, OpenSSL ≥ 3.5, SLH-DSA, random); Tails version pinned to the dry run's |
| 8 | values copied | `release-v1-2-values.sh` computes every value from a fresh clone; section 2 |
| 9 | values checked mid-sitting | the same script checks each sheet before printing ("0 missing") |
| 10 | keys named two ways | "Names used on this sheet": YubiKey B = runbook "release key" = profile "YubiKey 2"; SLH key; NEXT key |
| 11 | no deviation log | "Deviations (what, when, why, what was restored)" at the end of every part |
| 12 | stick identity by serial | INPUT and OUT by FAT UUID ("This, not a serial, is how Part 2 knows the stick"); key sticks by LUKS UUID; the script checks both |
| 13 | "your laptop" | "Names used": gazelle, the Pangolin, the NUC; "Never called 'laptop' here" |
| 14 | eject then shut down | 2.18 "Shut down. Remove OUT once the screen is dark."; the script's last line says the same |
| 15 | pins as one blob | `release_tool.py check` now prints one consecutive run per line (34 lines); the sheets show the same 34 lines |

## 4. Open questions for the author

1. **NEXT copies:** two (as drafted) or one?
2. **Restore tests:** same boot after re-unlocking (as drafted), or a separate boot as the 11-10 ceremony's `verify`
   did? A separate boot shows the copies alone suffice, at the cost of a third boot.
3. **Hedged or deterministic SLH-DSA signing?** A14 says pure mode and empty context only.
4. **Where the NEXT fingerprint is published:** only in the anchored statement (the decision's wording), or also in
   ORCID and Zenodo?
5. **The bootstrap record for the second leg** is drafted as a separate document the owner writes after the sitting.
   Should the statement and the bootstrap record be one document?
6. **The successor window's key assertion:** should the statement name it, and is decision item 4's SLH-DSA
   cosignature of it done at this sitting? Neither sheet does either now.
7. **If Tails releases a new version** between the dry run and the sitting, does A14.3's "exact live-boot image"
   require a new dry run, or is Part 1's platform check on the new image enough?
8. **Witnesses:** which must the statement record as checked, and by whom (the steward before the cutoff, or you in
   Part 0)? The decision says only that it records which were checked.
9. **Storage:** do you accept item 17 of section 1?
10. **Release 2's content is not final.** The change list from 88c0b4ff currently shows 4 files: `release_tool.py`,
    the trust file, the constants, `sign-release.sh`. Still open per the brief: the relying-party guide
    (`docs/V1-RELYING-PARTY.md`, stale; first acceptance; the never-install-from-PyPI warning), shipping
    `first-accept.sh`, and test rows i, i′ and f. All must land before the dry run if the dry run's reading is to
    count.
11. **A14 is r4 and unsigned.** The sheets follow r4; the production sheet's first tick is its signing commit.

## 5. What was tested (2026-12-15, NUC, no Tails)

- `bash -n` on `sign-release.sh` and `release-v1-2-values.sh`: clean.
- The whole dry-run flow on a copy of `sign-release.sh` with test stubs inserted before its dispatch (paths under a
  scratch directory; stubbed network, USB, LUKS and mount checks; nothing in the production script was changed for
  testing): `start dryrun`, `keygen` ×2, `copy` ×4, `restore` ×4, `statement`, `sign`, `out` all PASS, real OpenSSL
  3.5.5 SLH-DSA-SHA2-256s keys and real gpg 2.4.8 throwaway P-256. Signatures 29,792 bytes; no private key left in
  memory or on OUT.
- On the result, with the upstream GnuPG 2.4.4 `gpgv`: `first-accept.sh` ACCEPTED; `acquire` ACQUIRED; both refused
  with RELEASE_SIG under the production fingerprint CADC…035E (no output directory); disagreeing channels STOP
  (exit 3); the statement's signature verified.
- Refusals: template with `<FILL`, `start` twice, unknown label, copy before keygen, keygen twice, NEXT before the
  SLH restores, non-LUKS and non-empty sticks, copy twice, restore before re-unlocking, restore from another stick,
  corrupt `key.pem`, OUT with INPUT's UUID, non-empty OUT, a planted private key in the OUT staging.
- `release_tool.py` release suites after the `check` change: 111 passed (`test_release_tool`,
  `test_release2_acquire`, `test_release_auth`).
- `release-v1-2-values.sh` against a scratch commit: exactly the 11 `<FILL>` values were reported missing, all
  fixed values present.
- **Not tested, and the dry run must:** `sign` mode with YubiKey B; Disks/LUKS/`sudo cryptsetup` on Tails; Tails'
  OpenSSL and gpg versions; `/etc/amnesia/version`; mount IDs after eject and unlock in Files; the Pangolin's ports.

## Steward's rulings on the open questions (2026-12-15)

The steward answered the questions that are the steward's to answer. The author's are marked **[AUTHOR]**.
1. **NEXT key copies:** two, each restore-tested. Same treatment as the current key; losing the NEXT key only forfeits
   the pre-commitment, but two copies cost one stick.
2. **Restore tests:** in the same boot, after ejecting and re-unlocking the stick, as drafted. A separate boot adds
   time and tests nothing more about the stick.
3. **SLH-DSA signing mode:** OpenSSL's default (randomized, "hedged"). A14 fixes pure mode and the empty context,
   and verification is the same either way.
4. **The NEXT fingerprint goes in the anchored statement only.** It reaches ORCID and Zenodo when the key becomes
   active, under the later amendment that makes the commitment binding.
5. **The statement and the second leg's bootstrap record stay separate.** The bootstrap record is registered (A14.2);
   the statement names it by hash.
6. **The successor window's key assertion is not at this sitting** unless the author decides otherwise. The
   steward's recommendation is a separate root-key sitting in mid-January (**[AUTHOR]** to confirm).
7. **A new Tails version between the dry run and the sitting:** redo Part 1's platform check (OpenSSL and SLH-DSA
   present, the random generator) on the new image. Repeating the whole dry run is not required, and the deviation
   log records it.
8. **Witnesses in the statement:** the steward checks them before printing (the OTS proofs of the repository head,
   release 1's archive and every receipt in the inventory, against Bitcoin through two explorers) and lists in the
   statement what was checked.
9. **Storage of the sticks [AUTHOR]:** the recommendation stands, and only the author can say whether it is
   practical: no place holds an SLH stick together with YubiKey B or its backup.
10. **Release 2's content is the steward's to finish before the dry run:**
    - the relying-party guide updated (it is stale);
    - the PyPI name warning;
    - `first-accept.sh` shipped in the archive;
    - test rows i, i′ and f.

    The source commit is fixed after these land, and the 11 `<FILL>` values are computed then.
11. **A14 r4 is unsigned [AUTHOR].** The author signs it, by committing the final text, before the sitting.

**The `check` print change** (pins one run per line, protocol issue 15) is part of release 2's reviewed content. It
goes to Codex with the sheets.
