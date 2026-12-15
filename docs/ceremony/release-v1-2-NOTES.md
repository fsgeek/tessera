# Release 2 sheets: notes for the author (steward draft, 2026-12-15; r2 after Codex sheets r1)

Files: `release-v1-2-PRODUCTION-SHEET.md`, `release-v1-2-DRYRUN-SHEET.md`, `sign-release.sh` (rewritten for release
2), `release-v1-2-values.sh` (fills the sheets), `docs/releases/v1-2/reanchor-template.txt` (draft, still has
`<FILL>` marks), and a print-only change to `release_tool.py check` (protocol issue 15). Source: the build brief
items 5 and 6, A14 r4 (unsigned), the 2026-12-05 decision, PROTOCOL-ISSUES, and the 12-12 decision to pre-commit
the next SLH-DSA key only. r2 answers `docs/reviews/release-2/CODEX-sheets-r1.md` (section 6 maps each finding).

## 1. Design choices the registered text does not decide (please confirm or change)

1. **`sign-release.sh` rewritten in place, not a new `sign-release-2.sh`.** `release_tool.py diff` already lists
   `docs/ceremony/sign-release.sh` (READ_ALSO), so the change list you approve, and the sheet's `grep` that ties the
   running script to it, cover the new script with no tool change. Release 1's script stays at commit 88c0b4ff.
2. **Encrypted copies: LUKS2 made in GNOME Disks (Ext4 inside), checked by the script** (`cryptsetup status` must say
   LUKS2; the LUKS UUID is recorded). Not `gpg --symmetric`: LUKS2 is what YubiKey B's backups use (custody record;
   "the same custody arrangement", decision item 1); you have done it before (11-10 ceremony); its KDF is argon2id,
   memory-hard, where OpenPGP's iterated S2K is not; and gpg-agent caches symmetric passphrases unless told not to.
   Inside, `key.pem` is the unencrypted PKCS#8 key: one barrier, as at the ceremony.
3. **Two copies of each key, one passphrase per key** (SLH and NEXT passphrases differ).
4. **Order in Part 2:** SLH key, two copies, two restores; NEXT key, two copies, two restores; **inventory** of all
   four; statement; both release signatures; OUT. One stick in at a time, and every step checks that nothing else is
   mounted and no other encrypted volume is unlocked. The NEXT private key's file leaves the working directory after
   its second restore, the SLH key's right after signing, before OUT is inserted; each removal is checked.
5. **What a restore establishes, and what it cannot (Codex r1 H1).** The script establishes: the stick with the
   recorded LUKS UUID was present with **no open mapping** (locked) when the step began; it was unlocked during the
   step; it was then remounted read-only; its key reproduces the fingerprint, its public-key file matches, and it
   makes a 29,792-byte signature that verifies. It **cannot** establish that a person typed the passphrase rather
   than GNOME supplying a remembered one: the sheet tells you to choose *Forget password immediately*, Tails is
   amnesic and the keyring starts empty each boot, and the dry run makes you see the dialog (2.7's deliberate wrong
   way first). Same boot, as the steward ruled; the stronger claim that the restore "proves the passphrase was
   retyped" is withdrawn.
6. **Inventory before signing (Codex r1 H2).** `inventory` takes each of the four sticks once more, from the DONE
   place, sees it locked, has you unlock it, checks its LUKS UUID against the one recorded at `copy`, remounts it
   read-only and re-derives the fingerprint and a test signature. A stick reformatted after its restore has a new
   LUKS UUID, so the inventory cannot pass without it. The table has two marked places, NEW and DONE; only sticks
   from NEW are formatted.
7. **The re-anchoring statement is a template** read in Part 1; offline, exactly three marks are filled (`@KIND@`,
   `@SLH@`, `@NEXT@`). Only the SLH key signs it. Its population claim is now "receipts retained in the results bucket
   at the cutoff", matching the inventory's definition (Codex r1 M3).
8. **The NEXT key's public key never leaves its two sticks;** only its fingerprint, in the statement.
9. **P-256 verification in the session uses `gpg --verify`** (its exit status and a VALIDSIG naming the signer, with a
   keyring holding only that key) plus rule O. Tails has no `gpgv` (decision 3); R3's pinned upstream 2.4.4 `gpgv`
   runs on the NUC, in `acquire` and `first-accept.sh`.
10. **SLH verification in the session** prints `openssl pkeyutl -verify`'s own line and runs `release_tool.verify_slh`.
11. **SLH-DSA signing uses OpenSSL's defaults**: pure mode, empty context (as A14 requires), randomized ("hedged").
12. **Change-list baseline: release 1's source commit 88c0b4ff.** You read the full list at the dry run. **If the
    source commit changes afterwards (Codex r1 H4)**, the old digest cannot match (the list names its own source
    commit), so production Part 1 branches first: with git, not with the possibly changed release tool, you see
    `git diff --stat` since the dry-run commit and read every change to `sign-release.sh`, `release_tool.py` and
    `first-accept.sh` in full; then you approve the new change-list digest explicitly.
13. **Dry-run markings:** the dry run signs the real PRODUCTION archive (as release 1's rehearsal did), because
    `first-accept.sh` accepts only PRODUCTION; every stick is `DRY-…`, every OUT file `DRYRUN-…`, the statement's
    second line reads `DRY RUN, THROWAWAY KEYS, NOT A TESSERA STATEMENT`, and Part 3 shows the production
    fingerprint refusing the result.
14. **Stick identity by volume UUID**: FAT UUID for INPUT and OUT (OUT must differ from INPUT); LUKS UUID for key
    sticks. No device serials.
15. **The image is the dry run's (Codex r1 M1).** `platform` now prints the SHA-256 of the live image
    (`/run/live/medium/live/filesystem.squashfs`) as well as the Tails line; production requires both to equal the
    dry run's. If Tails must change, Parts 1 and 2 of the dry run are repeated on the new image first (see the
    correction to ruling 7 below).
16. **Publication order (Codex r1 H3):** A, the owner shows on the NUC that the release is accepted using the
    photographed fingerprints; B, only then you publish the SLH fingerprint in ORCID and Zenodo (typed from your
    photograph); C, records (statement, bootstrap record, custody record, evidence); D, a final `first-accept.sh`
    with the published values, then release 2 is published. A failure before B: nothing published, new sitting, the
    unpublished keys abandoned. A failure after B: keep the SLH key, fix and re-sign at a later sitting with the same
    keys; a new key only under A14's loss-or-compromise rule. (A later re-signing sitting needs a script mode that
    restores the SLH key from a copy instead of generating one; it is not written, and not needed for this sitting.)
17. **Storage (recommendation):** no place holds an SLH stick together with YubiKey B or its backup; the NEXT sticks
    apart from the SLH sticks. That is up to six places plus passphrase papers.
18. **The sheets are filled by the values script, not by hand (Codex r1 H5).** The repository's sheets carry named
    marks; the script writes `.filled.md` copies, which are what is printed.

## 2. Values to fill in or compute before printing (never copied)

The **source commit** is fixed only after the template is filled, the receipt inventory committed, release 2's
content final, and every fix from the dry run in. Then, on the NUC, after the commit is on GitHub:

`bash docs/ceremony/release-v1-2-values.sh <source commit> <manual file> <new output dir> docs/ceremony/release-v1-2-PRODUCTION-SHEET.md docs/ceremony/release-v1-2-DRYRUN-SHEET.md`

It clones from GitHub at the source commit and computes every value: the source commit, the hashes of
`release_tool.py`, `sign-release.sh`, `first-accept.sh`, the template and the release key file; the BUILT line and
archive; the part count; the DIFF line and the change list's digest; the template line; the whole `check` output and
the freeze lines (as blocks); and the BASELINE PASS line (network: the two explorers). Each `<FILL: name>` is
replaced by the value of that name, where it stands; an unknown name, a value it cannot compute, a sheet argument
missing, a failed command or an unfilled template all fail, and then nothing is written. To check a printed sheet,
fill again into a new directory and `cmp` the two files.

It also checks the statement template against the repository (Codex r1 M3): the repository head is a commit before
the source commit; the key assertion commit equals `docs/ceremony/assertion/git-stamp.txt`; release 1's source
commit, archive digest (`docs/releases/v1-1/published/record.txt`) and signature digest; release 1's bootstrap
record and the receipt inventory hashed at the named head; the inventory's line count; the P-256 fingerprint. The
`witnesses checked` lines cannot be checked by a script: they are the steward's evidence, filed with the commit.

- **The manual file** (`name=value` lines, validated): production needs `A14 commit` (a commit in the repository),
  `dry-run date`, `dry-run commit` (an ancestor of the source commit). The dry-run sheet needs none.
- **The author writes by hand, at the dry run:** the `Tails:` line, the image's first and last 8, the change list's
  first and last 8, DRY-INPUT's UUID. The production sheet has blanks for the first two, copied from the dry-run
  sheet by the author.
- **The template's `<FILL>` marks**, at the cutoff:
  - `cutoff`: the UTC time the steward stops adding to the inventory.
  - `repository head`: main at the cutoff, **before** the commit that adds the filled template.
  - release 1's bootstrap record: its SHA-256 at that head.
  - `docs/releases/v1-2/RECEIPT-INVENTORY.txt`: one line per receipt retained in the results bucket at the cutoff,
    `<sha256 of the receipt bytes> <issued UTC>`, sorted, LF; its SHA-256; the count (lines).
  - `witnesses checked`: one line each (what, how, result, date), per ruling 8.

## 3. PROTOCOL-ISSUES: where each is addressed

| # | Issue | Where |
|---|---|---|
| 1 | `sudo` for `lsblk` | every `lsblk` on the sheets is `sudo lsblk`; inside the script every `lsblk` runs through `sudo` (`lsb`), and a storage fact it cannot read is a failure (Codex r1 M4) |
| 2 | value at the step | each Want repeats its value: the four INPUT values with full hashes, the ORCID fingerprints, each restore's expected fingerprint by step (Codex r1 L1) |
| 3 | Part 2 typed by hand | "Everything in this part is typed by hand"; 20 typed lines, the longest 51 characters |
| 4 | photos, not handwriting | every hex value **[PHOTO]**; **[WRITE]** only decisions, UUIDs, first and last 8; photographs indexed by step in the evidence record |
| 5 | sheet rewound by checkout | "Keep this sheet outside the release tree"; Part 1 `cp … ~/sheet.md` before `git checkout` |
| 6 | names don't say which | `PRODUCTION` / `DRY RUN` in file names and titles; `DRY-`/`DRYRUN-` names |
| 7 | platform untested | `sign-release.sh platform` in Part 1 and inside `start`: Tails line, image SHA-256, gpgv, OpenSSL ≥ 3.5, SLH-DSA, random; the image pinned to the dry run's |
| 8 | values copied | `release-v1-2-values.sh` computes every value and writes it into its named place |
| 9 | values checked mid-sitting | the filled sheet is produced by the script; any printed sheet is re-checked by refilling and `cmp` |
| 10 | keys named two ways | "Names used on this sheet": YubiKey B = runbook "release key" = profile "YubiKey 2"; SLH key; NEXT key |
| 11 | no deviation log | "Deviations (what, when, why, what was restored)" at the end of every part, Part 3 included (Codex r1 L3) |
| 12 | stick identity by serial | INPUT/OUT by FAT UUID, key sticks by LUKS UUID; NEW/DONE places and the inventory (Codex r1 H2) |
| 13 | "your laptop" | "Names used": gazelle, the Pangolin, the NUC; "Never called 'laptop' here" |
| 14 | eject then shut down | "Shut down. Remove OUT once the screen is dark."; the script now points to your own OUT check first (Codex r1 L2) |
| 15 | pins as one blob | `release_tool.py check` prints one consecutive run per line (34 lines) |

## 4. Open questions for the author

1. **The successor window's key assertion:** not at this sitting (ruling 6); confirm.
2. **Storage:** do you accept item 17 of section 1?
3. **A14 r4 is unsigned.** The production sheet's first tick is its signing commit.
4. **Tails image:** keep the dry run's Tails stick un-upgraded until production (proposed correction to ruling 7).

## 5. What was tested (2026-12-15, NUC, no Tails)

- `bash -n` on `sign-release.sh` and `release-v1-2-values.sh`: clean.
- **The whole dry-run flow** on a copy of `sign-release.sh` with test stubs inserted before its dispatch. The stubs
  model sticks as inserted, unlocked (mounted), mapping-open or absent, and act out the operator at each prompt;
  nothing in the production script was changed for testing. `start`, `keygen` ×2, `copy` ×4, `restore` ×4,
  `inventory`, `statement`, `sign`, `out`: 15 PASS, real OpenSSL 3.5.5 SLH-DSA-SHA2-256s keys and a real gpg 2.4.8
  throwaway P-256 key. No private key left in the working directory or on OUT.
- **Part 3, run literally** from the dry-run sheet's code blocks (only the photographed values substituted), with
  the upstream GnuPG 2.4.4 `gpgv`: `first-accept.sh` ACCEPTED; `acquire` ACQUIRED; both RELEASE_SIG under CADC…035E
  with no output directory; disagreeing channels STOP (exit 3); the statement verified and reads DRY RUN.
- **Refusals (each produced its own `==> FAIL`):** template with `<FILL`; start with a key stick also mounted;
  start twice; unknown label; copy before keygen; keygen with a stick mounted; keygen twice; NEXT before the SLH
  restores; non-LUKS stick; non-empty stick; copy with a second stick mounted; copy twice; **H1:** restore while
  still unlocked since copy, restore with the mapping open but the filesystem unmounted, restore with the stick
  absent, restore where the operator never unlocks; restore from another stick; corrupt `key.pem`; stick not removed
  after a restore; **H2:** inventory after SLH-1 was reformatted (new LUKS UUID), inventory with NEXT-2 holding
  another key; statement before inventory; sign before statement; out before OUT mounted; OUT with INPUT's UUID;
  OUT not empty; a `.pem` left in the working directory; a private key planted in the staging (nothing written);
  **M6:** a failure after OUT was written reports OUT IS QUARANTINED.
- **The values script** against a scratch commit with a filled template and an inventory (baseline over the network,
  read only): both sheets filled with no mark left (33 parts now, as the archive ships `first-accept.sh`); a refill
  is byte-identical and `cmp` catches an edited printed sheet. Failures, each with nothing written: no sheet
  argument; output directory exists; production sheet without the manual facts; a manual commit that does not
  exist; an unknown mark; a wrong inventory count; a template with `<FILL`; a wrong release 1 archive digest.
- `.venv/bin/pytest -q tests/test_release_tool.py tests/test_release2_acquire.py tests/test_first_accept.py`: see
  the report of 2026-12-15.
- **Not tested, and only the dry run can test:** Disks, LUKS and `sudo cryptsetup` on Tails; whether Tails' GNOME
  offers *Forget password immediately* and pops a passphrase window on insertion; `sudo lsblk` output on Tails;
  `/etc/amnesia/version` and the image path; read-only remount of a Files-mounted volume; the Pangolin's ports.
  **Never rehearsed on the current image:** the YubiKey B branch of `sign` (release 1's code, used 2026-11-29 on
  Tails 7.16); the production sheet carries its stop procedure.

## 6. Codex sheets r1: what changed per finding

| Finding | Change |
|---|---|
| H1 restore without passphrase evidence | `unlock_fresh`: the LUKS partition with the recorded UUID must be present with no open mapping, then be unlocked during the step, then remounted read-only; the sheet's "how every restore goes"; the dry run's deliberate wrong way; notes 1.5 say what is and is not established |
| H2 four records ≠ four copies | `inventory` step before the statement; NEW and DONE places; `record.txt` carries each copy's restore and inventory times |
| H3 publication before usability | After split into A (NUC acceptance with photographed values) → B (publish) → C (records) → D (final acceptance with published values); recovery stated for before and after B |
| H4 approval after a source change | Part 1 branches on the commit first; git diff of the three programs; new digest approved explicitly |
| H5 checker certifies wrong sheets | the script fills named marks in place, needs the sheets and a manual file, fails on an unfilled template, an unknown mark or any failed command, writes nothing on failure; refill-and-`cmp` re-checks a printed sheet |
| M1 Tails upgrade vs A14.3 | image SHA-256 printed and required equal; correction to ruling 7 proposed |
| M2 statement cannot name a later record | the bootstrap record names the statement and release 1's record (After C); correction to ruling 5 |
| M3 statement claims unchecked | the values script checks every claim it can; population wording aligned; witnesses stated as unchecked by script |
| M4 lsblk without sudo in the script | all `lsblk` through sudo; an unreadable type or disk is a failure; loop devices (Tails' image) are the one exception |
| M5 removal and isolation | removal of restored keys checked before success; NEXT cleanup before the restore is recorded; `expect_media` at every step; OUT refuses any `.pem` left in the working directory; wording qualified (freed RAM ends at shutdown) |
| M6 failure after writing OUT | `WRITING` makes every later failure, and Ctrl-C, a quarantine; the sheet quarantines on a failed manual check |
| M7 statement not verified in production | After A3 verifies it; 2.17 compares its hashes with 2.15; bootstrap record carries the DER key and is stamped |
| M8 A14.3 evidence | After C names the test evidence to record; `record.txt` has restore and inventory results; photographs indexed |
| M9 YubiKey branch unrehearsed | stated in both sheets and notes 5; production stop procedure under 2.16 |
| M10 pipelines | `sha` validates its output; gpg's exit status checked; grep's exit status checked (1 only); listings checked; `mktemp` checked in the values script |
| L1 values displaced | fingerprints and full hashes at each step; explicit insert/unlock per restore |
| L2 shut down before own check | `out` ends "Now your own check … only then shut down" |
| L3 Part 3 pseudocode | Part 3 is literal commands with defined variables, run as written in testing; its own deviation log |
| L4 fixed part count | `parts` and the whole `check` block are computed (now 33) |

**Where I disagree with Codex:** nowhere materially. One qualification on H1: no script on Tails can prove a human
typed a passphrase (a remembered one is indistinguishable at the block layer); the fix proves the locked state and
the unlock, and the sheet and dry run cover the human part.

## Corrections to the steward's rulings proposed after Codex r1 (accepted by the steward 2026-12-15; applied above)

- **Ruling 2** (same boot): kept, but its justification "tests nothing more about the stick" now rests on the
  locked-then-unlocked check of 1.5 above, not on a remount.
- **Ruling 5** (the statement names the bootstrap record by hash): impossible as ordered, since the bootstrap record
  is written after the statement is signed. Proposed: the **bootstrap record names the statement** (and its
  signature) and release 1's bootstrap record by hash, which keeps A14's direction of reference without a cycle.
  The sheets do this (After C).
- **Ruling 7** (a new Tails version needs only Part 1's platform check): conflicts with A14.3 ("a rehearsal on the
  exact live-boot image") and with both sheets. Proposed: keep the dry run's Tails stick un-upgraded until
  production; if Tails must change, repeat the dry run's Parts 1 and 2 on the new image (keyless) first.

## Steward's rulings on the open questions (2026-12-15)

The steward answered the questions that are the steward's to answer. The author's are marked **[AUTHOR]**.
1. **NEXT key copies:** two, each restore-tested. Same treatment as the current key; losing the NEXT key only forfeits
   the pre-commitment, but two copies cost one stick.
2. **Restore tests:** in the same boot, as drafted, *corrected after Codex r1*. That is justified only by the
   locked-then-unlocked check: the stick is locked with no open mapping, the passphrase is retyped, and the stick is
   remounted read-only. A remount alone proves nothing.
3. **SLH-DSA signing mode:** OpenSSL's default (randomized, "hedged"). A14 fixes pure mode and the empty context,
   and verification is the same either way.
4. **The NEXT fingerprint goes in the anchored statement only.** It reaches ORCID and Zenodo when the key becomes
   active, under the later amendment that makes the commitment binding.
5. **The bootstrap record names the statement**, *corrected after Codex r1*. The statement is signed first, so it
   cannot name a record written later. The second leg's bootstrap record names the statement, its signature and
   release 1's bootstrap record by hash.
6. **The successor window's key assertion is not at this sitting** unless the author decides otherwise. The
   steward's recommendation is a separate root-key sitting in mid-January (**[AUTHOR]** to confirm).
7. **Tails stays un-upgraded** from the dry run to production, *corrected after Codex r1, per A14.3's "exact live-boot
   image"*. The image SHA-256 is printed and must match the dry run's. If Tails must change, Parts 1 and 2 of the dry
   run are repeated (keyless) on the new image first.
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
