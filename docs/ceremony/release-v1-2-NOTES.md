# Release 2 sheets: notes for the author (steward draft, 2026-12-15; sheets r9, 2026-12-23)

## Status for the author

1. **What the sheets do:** a keyless dry run, then production: build and check release 2, generate the SLH key and the
   NEXT key offline, two LUKS2 copies of each with a restore from every copy and a final inventory, sign the
   re-anchoring statement, sign release 2 with YubiKey B and the SLH key; after it, five steps in one fixed order
   (NUC acceptance, publish the fingerprint, six records, final acceptance, release), each with its failure rule.
2. **Tested on the NUC, no Tails:** the whole session with throwaway keys (every step, 35 refusal cases), the owner's
   acceptance commands as printed, the sheet filler (12 refusal cases), the release tool's three test files (184).
3. **Only the Tails dry run can test:** Disks and LUKS, `sudo lsblk`/`cryptsetup` output, the passphrase dialog and
   *Forget password immediately*, the live-image path, read-only remount, the Pangolin's ports. YubiKey B's branch is
   release 1's code and cannot be rehearsed keylessly.
4. **Your decisions:** one is open: where the sticks live (§13 has a two-place proposal; never write the places down).
   Settled: A14 is signed (final text r5, `cb24fdb`, 2026-12-15); the successor key assertion is in January.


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
15. **The image is the dry run's (Codex r1 M1, r2 N6, r3 N12).** `platform` prints the Tails line and an image ID:
    the SHA-256 of the `hash  ./name` lines, in byte order, of every file in `/usr/lib/live/mount/medium/live` (corrected 2026-12-23, §16), which must
    include a kernel (`vmlinuz*`), an initrd (`initrd*`) and `filesystem.squashfs`; `find`, the sort and every hash
    are checked, and any failure gives no ID (it prints the file count beside the ID). Production compares all 64
    characters with the photograph of the dry run's and requires the same un-upgraded Tails stick; if Tails must
    change, the dry run's Parts 1 and 2 are repeated on the new image first (ruling 7 as corrected). `start` fails
    if the image cannot be identified.
16. **After the sitting: one sequence (Codex r4 N16, N18 supersede the wording below where they differ).** Step 1 A
    (state U), step 2 B (the first submission starts state P; only the two channel entries are published; step 2 ends
    when both channels show the photographed value, which is state K), step 3 C (six enumerated records, only in K),
    step 4 D (only after all six), step 5 R (only after D accepted; the DER key is the one already published as
    record 3). Each step has one failure rule; a D refusal is correctable only when it is a channel or record
    disagreement traced to one source while the signed files still hash as at A1; every other refusal halts.
    Earlier wording: **Publication states (Codex r1 H3, r2 N2, r3 N9; steward's decision on re-signing).** State U (unpublished): A,
    the owner shows on the NUC that the release is accepted using the photographed fingerprints, and that the A14.3
    evidence exists (A5). A failure in A1 to A4: nothing published, new sitting, the keys abandoned; missing A14.3
    evidence: stay in U. State P (publication begun) starts when the author **submits** the first channel update:
    the irreversible boundary; from then on the SLH and NEXT keys are kept; a half-done or wrong channel is finished
    or corrected beside what is already public; the release stays withheld. State K: both channels show the
    photographed value; what is published in K is the two channel entries and then the five records of C, nothing
    else. D (final acceptance with the published values) only after C is complete. State R: the release files are
    published only after C is complete and D accepted. **Failures in P or K:** a wrong channel or record with sound
    signed files is corrected beside the wrong value, C is completed, D repeated, and no new signature is made;
    **anything else** keeps the SLH and NEXT keys and all four sticks as stored, withholds release 2 and **halts
    releases until a separate re-signing ceremony is written, reviewed and rehearsed keylessly** (steward's
    decision after Codex r3; the r2 re-sign mode is removed). The halt costs release 2 only: release 1 stays as it
    was, and issuance and receipt verification are unaffected. A lost or compromised SLH key halts releases under
    A14's rule and is outside this sheet.
17. **Storage (recommendation):** no place holds an SLH stick together with YubiKey B or its backup; the NEXT sticks
    apart from the SLH sticks. That is up to six places plus passphrase papers.
18. **The sheets are filled by the values script, not by hand (Codex r1 H5).** The repository's sheets carry named
    marks; the script writes `.filled.md` copies, which are what is printed.

## 2. Values to fill in or compute before printing (never copied)

The **source commit** is fixed only after the template is filled, the receipt inventory committed, release 2's
content final, and every fix from the dry run in. Then, on the NUC, after the commit is on GitHub:

`bash docs/ceremony/release-v1-2-values.sh <source commit> <sheet commit> <manual file> <new output dir> dryrun`
(and again with `production` once the dry run's facts exist).

It clones from GitHub at the source commit and computes every value: the source commit, the hashes of
`release_tool.py`, `sign-release.sh`, `first-accept.sh`, the template and the release key file; the BUILT line and
archive; the part count; the DIFF line and the change list's digest; the template line; the whole `check` output and
the freeze lines (as blocks); and the BASELINE PASS line (network: the two explorers). Each `<FILL: name>` is
replaced by the value of that name, where it stands; an unknown name, a value it cannot compute, a failed command
or an unfilled template all fail. **The sheet is read from git** at the sheet commit, which must be the source
commit or a first-parent descendant of it (Codex r3 N11), so a sheet older than the source commit cannot be filled;
it is read once and those bytes are validated and filled. **It must be the pristine, current template** (r2 N4, r3
N11): it carries the line `Sheet revision r7 (2026-12-15).` that the script expects (bumped with every reviewed
revision), is identified by its title, must carry exactly the marks listed in the script's `REQ` table
(so a mark deleted or replaced by a stale literal fails), and may hold no literal 64-hex value (so an already-filled
sheet fails); a production sheet needs all three manual facts whatever marks remain. The filled copies are written
to a temporary directory and renamed to the output directory only when it succeeded (N7). To check a printed
sheet, fill again into a new directory and `cmp` the two files. A change to a sheet's marks changes `REQ` in the
same commit.

It also checks the statement template against the repository (Codex r1 M3, r2): the repository head is exactly the
parent of the commit that filled the template, and the cutoff lies between the two commits' times; the key assertion commit equals `docs/ceremony/assertion/git-stamp.txt`; release 1's source
commit, archive digest (`docs/releases/v1-1/published/record.txt`) and signature digest; release 1's bootstrap
record and the receipt inventory hashed at the named head; the inventory's line count; the P-256 fingerprint. The
`witnesses checked` lines cannot be checked by a script: they are the steward's evidence, filed with the commit.

- **The manual file** (`name=value` lines, validated): production needs `A14 commit` (a commit in the repository),
  `dry-run date`, `dry-run commit` (an ancestor of the source commit). The dry-run sheet needs none.
- **The author writes by hand, at the dry run:** the `Tails:` line, the image's first and last 8 (the photograph
  keeps all 64, which production compares in full), the change list's first and last 8, DRY-INPUT's UUID.
- **The template's `<FILL>` marks**, at the cutoff:
  - `cutoff`: the UTC time the steward stops adding to the inventory.
  - `repository head`: main at the cutoff; the very next commit on main must be the one that fills the template.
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

## 5. What was tested (2026-12-15, NUC, no Tails; rerun after Codex r4)

- `bash -n` on `sign-release.sh`, `release-v1-2-values.sh` and `first-accept.sh`: clean.
- **The whole dry-run flow** on a copy of `sign-release.sh` with test stubs inserted before its dispatch (sticks
  modelled as inserted, unlocked, mapping-open or absent; the operator acted out at each prompt; an observation can
  be made to fail). Nothing in the production script was changed for testing. 15 steps PASS with real OpenSSL 3.5.5
  SLH-DSA keys and a real gpg 2.4.8 throwaway P-256 key; no private key left in the working directory or on OUT.
- **N20, N21: the real observation helpers and `image_id`** extracted from the script with fake producers: normal
  results correct; with `mapfile` failing, or with the sentinel line lost (a short read), `media_mounts`,
  `open_crypts`, `luks_devs`, `luks_dev` and `crypt_over` each return failure and `mounted_at` fails the step;
  `image_id` gives no ID when the manifest `printf` fails, when `sha256sum` fails, or when `mapfile` fails.
- **N16, N18: the production sheet's After section** is checked by a script to hold steps 1 to 5 in order, with
  step 3 "only in state K", step 4 "only after step 3 is complete", step 5 "only after step 4 printed `ACCEPTED`",
  and a single halt paragraph.
- **The image ID** (the real `image_id` from the script, on fake live directories): stable on a complete directory;
  no ID for a missing `filesystem.squashfs`, an empty directory, a missing directory, an unreadable directory (`find`
  fails), one unreadable file, an unreadable subdirectory (`find` exits 1).
- **Part 3, run literally** from the dry-run sheet (photographed values substituted), with upstream GnuPG 2.4.4
  `gpgv`: ACCEPTED; ACQUIRED; RELEASE_SIG under CADC…035E with no output directory; STOP (exit 3); the statement
  verifies and reads DRY RUN.
- **Session refusals, each with its own `==> FAIL`:** 35 cases, including for H1 (unlocked since copy; mapping open
  but unmounted; absent; never unlocked), **N1** (crypt mapping, LUKS device, mount and mapping enumerations each
  failing; the removal check failing after unlock; the image unidentifiable at start; mounts unlistable at keygen),
  H2 (reformatted stick; wrong key at inventory), the removed re-sign step (`load`) refused, OUT and staging cases, and
  M6 (a failure after writing OUT is a quarantine; a session killed while writing leaves `DRYRUN-INCOMPLETE` on OUT).
- **The values script** on a scratch commit with an inventory head and a filling commit (baseline read over the
  network): both sheets filled. Refused with no output directory and no temporary directory left: wrong arguments;
  output exists; production without manual facts; **N11** sheets from the superseded commit `0c7cafa`, sheets from
  an ancestor of the source commit, a descendant commit that carries the superseded sheet; **N4** a mark replaced by
  a stale literal, a mark deleted; a manual commit that does not exist; a wrong inventory count; **M3** a cutoff
  before the head.
- `.venv/bin/pytest -q tests/test_release_tool.py tests/test_release2_acquire.py tests/test_first_accept.py`: 184
  passed.
- **Only the dry run can test:** Disks, LUKS and `sudo cryptsetup` on Tails; *Forget password immediately* and the
  passphrase pop-up; `sudo lsblk` output; `/etc/amnesia/version` and `/run/live/medium/live`; read-only remount of a
  Files-mounted volume; the Pangolin's ports. **Never rehearsed on the current image:** the YubiKey B branch of
  `sign` (release 1's code, used 2026-11-29); the production sheet carries its stop procedure.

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

## 7. Codex sheets r2: what changed per item

(Codex r2 counts 7 ANSWERED, 12 PARTIAL, 0 NOT ANSWERED; the coordinator's brief said 13 PARTIAL and 1 NOT ANSWERED.
Every PARTIAL in r2 is listed here.)

| Item | Change |
|---|---|
| N1 failed observations read as locked/absent | every storage helper returns nonzero when its producer fails or prints nothing (`all_blk`, `media_mounts`, `crypt_over`, `luks_dev(s)`, `blk_type`, `vol`, `luks_uuid`, `src_of`); every caller fails on that; the dry run's 2.7 now has a second wrong way (unmounted but unlocked) |
| N2 publication in progress | states U, P (from the first submitted channel update: keys kept), K, R, with the next action in each |
| N3 re-signing not performable | (r2: a re-sign mode; **removed after r3** by the steward's decision, section 8) |
| N4 filler accepts filled or incomplete sheets | title-identified templates, exact mark counts (`REQ`), no literal 64-hex values, production manual facts required independently |
| N5 approval of unread content | the changed-source branch shows `/tmp/diff.txt` in `less` before the approval, which names both readings |
| N6 image compared on 64 bits | full 64-character comparison with the dry-run photograph; the digest covers every file in `/run/live/medium/live`; same un-upgraded stick |
| N7 non-atomic output | temporary directory, renamed only after all writes (with fsync) succeed |
| H1 | N1 above |
| H3 | N2, N3 above |
| H4 | N5 above |
| H5 | N4, N7 above |
| M1 | N6 above |
| M3 | head = parent of the template-filling commit; cutoff between their times; witnesses remain the steward's evidence (stated) |
| M4, M5, M10 | fail-closed helpers (N1); `find` and `ls` status checked; `/proc/swaps`, mount lists and network lists checked |
| M6 | `INCOMPLETE` marker written first and removed last; the sheets quarantine any ending other than PASS plus the hand checks; the owner refuses an OUT holding the marker |
| M8 | After A5: missing or failing A14.3 evidence keeps the release in state U |
| L3 | `H2=…` is a printed command |

**Where I think Codex is wrong:** nowhere in substance. Two limits stand and are stated rather than fixed: no script
can prove a human typed a passphrase (H1), and the `witnesses checked` lines cannot be verified by the filler (M3).
(The r2 re-signing mode was removed after r3 by the steward's decision; see section 8.)

## 8. Codex sheets r3: what changed per item

Steward's decision first: the re-sign path (`start resign`, `start dryrun-resign`, `load`, the production sheet's
"Re-signing sitting") is removed. After state P any failure other than a correctable channel or record keeps the
published keys and their sticks as stored, withholds release 2 and halts releases until a separate re-signing
ceremony is written, reviewed and rehearsed keylessly.

| Item | Change |
|---|---|
| N8 re-signing prerequisites missing in P | resolved by removal: there is no re-signing in this ceremony |
| N9 recovery bypasses records | K publishes only the channel entries and C's five records; D only after C is complete (written on the sheet); R only after C and D; a correctable failure completes C before D; everything else halts |
| N10 re-signing inherits key destruction | resolved by removal; 2.16's "reformat" now applies only in state U, where it is right |
| N11 superseded template accepted | the filler reads the sheet from git at a sheet commit that must be the source commit or its first-parent descendant, once; plus `Sheet revision r4` required; plus the mark table |
| N12 failed image enumeration gives an ID | `image_id` checks `find`, the sort and every hash, requires kernel, initrd and squashfs, validates the digest; tested on six failure shapes |
| N13 load counts unrelated LUKS devices | resolved by removal |
| N14 re-sign rehearsal input | resolved by removal |
| N15 2.8 expectation after the wrong-way runs | 2.8 states its own successful output (2.7's third run) |
| H3, N2, N3 | N9 and the halt rule |
| H5, N4 | N11 |
| M1, N6 | N12 |
| M4, M5, M10, N1 (filter stages) | storage observations filter in bash itself (no `grep`/`awk` stage whose failure reads as "nothing"); `mounted_at` fails the step when it cannot observe, so "INPUT still mounted" cannot pass on an error; `/proc/swaps`, the mount-source list, the disk lookup and OUT's emptiness check are bash loops; the sorted staging list must be non-empty |

**Where I think Codex is wrong:** nowhere. Residuals stated, not fixed: a person typing the passphrase cannot be
proved; the witness lines are the steward's evidence; `gpg --card-status` failing for another reason reads as
"YubiKey B removed" (the operator removes it by hand when told, and the sheet says so).

## 9. Codex sheets r4: what changed per item

(Codex r4's header counts 11 ANSWERED and 8 PARTIAL; its table lists seven PARTIALs, all below.)

| Item | Change |
|---|---|
| N16 C could precede K | After is one sequence of five steps; each begins only when the one before is complete; step 2 (both channels) ends only in K, and step 3 runs only in K |
| N17 C's contents | six records enumerated with their files and paths; each committed (OTS by the hook); R points to the DER key already published as record 3 |
| N18 halt vs correction on a D refusal | step 4's rule: correctable only for a STOP traced to one channel or record 4 while every signed file hashes as at A1; any other refusal halts; A14's loss-or-compromise rule controls where it applies |
| N19 sheet commit lost at hand-off | the sheet commit is printed in the values table and Part 1 takes `~/sheet.md` from that exact git object (`git show <sheet commit>:…`); `Sheet revision r5` |
| N20 failed read reads as absence | every observation is split by `to_lines` (mapfile with a sentinel that must come back last); no `read` loop decides an observation |
| N21 empty manifest hashed | the image digest runs under a local `pipefail`, and the line count must equal the files hashed |
| H3, N2, N9 | N16, N17, N18 |
| M4, M5, N1 | N20 |
| M10 | N21; the final OUT listing's sort is checked |

**Where I think Codex is wrong:** nowhere. One judgement: splitting an observed line into words uses unquoted
expansion (`w=($l)`), which is safe because `lsblk -r` escapes every blank and special character; stated in the
script.

## 10. Codex sheets r5: what changed per item

| Item | Change |
|---|---|
| N22 records stale after a channel correction at D | step 4's exception now goes back through step 2 (both channels re-photographed, state K again) and step 3 (records 4, 5, 6 updated in new commits, proofs present, C complete written again) before D is repeated |
| N23 commit taken as stamping | step 3 is complete only when each record's commit has its proof file `timestamps/<commit id>.ots` (or under `timestamps/anchored/`); a commit without one is stamped and its proof committed; anchoring is not required at this step |
| N24 partial release publication | release begins with the first public file; an interrupted or partly failed publication is completed with the same files step 4 accepted, and the public copies are downloaded and compared by SHA-256; halt only if a public file differs and cannot be replaced, or the downloaded copies are refused |
| N17 | records 4, 5, 6 now carry their paths (`docs/releases/v1-2/BOOTSTRAP-RECORD-second-leg.md`, `docs/ceremony/CUSTODY-RECORD-release-key.md`, `docs/releases/v1-2/evidence/production-signing-<date>.md`); completion includes N23 |
| N9 | N22 |
| M4, M5, M10, N1 (filtered output) | every filter's output stage is checked: `printf` failures return failure, and `printf … \| sort` runs under a local `pipefail`; tested with failing `printf` and `sort` (`luks_devs`, `luks_dev`, `crypt_over` use no `sort`) |

Both sheets are now `Sheet revision r6`. **Where I think Codex is wrong:** nowhere. **Named residuals** (accepted,
not fixed; no new mechanism): (1) no script can prove a person typed a passphrase: the sheet says *Forget password
immediately* and the dry run shows the dialog; (2) the statement's witness lines are the steward's evidence, not
checked by the filler; (3) `gpg --card-status` failing for another reason reads as "YubiKey B removed": the operator
removes it by hand when told, as the sheet says.

## 11. Codex sheets r6: what changed per item

| Item | Change |
|---|---|
| N25 a local `.ots` satisfied C | step 3's proof check: `git ls-files --error-unmatch` on the id file and its `.ots` (committed, not only present), the id file reading exactly the commit id, and `ots info`'s `File sha256 hash` equal to the id file's SHA-256; a failure re-stamps and commits; anchoring still deferred |
| N26 guide and page text had no reference | step 4 freezes both texts as committed files, their SHA-256 written and photographed; R publishes exactly those bytes and compares against them |
| N27 R's halt rule vs the general rules | R's own rule covers only publication failures with intact accepted material; the general custody, halt and A14 rules apply after R begins; a halt after R begins means stop further publication and record what is public in a new commit; the downloaded-copy `first-accept.sh` is an explicit step that must print `ACCEPTED` |

Both sheets are now `Sheet revision r7`.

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

## 12. Review closed (2026-12-15)

Codex reviewed the sheets seven times (`docs/reviews/release-2/CODEX-sheets-r1.md` .. `r7.md`). r7, the final scoped
pass, found no HIGH problem: N25, N17 and N23 were PARTIAL for one reason, `git ls-files` accepting staged but
uncommitted files. The steward fixed it: the proof check reads both files from `HEAD` (`git show HEAD:...`). It was
tested on a real stamped commit, where the `ots info` hash equals the committed id file's SHA-256. The steward
closed the Codex loop here. Later rounds were finding smaller issues in the after-sitting paperwork, not in key
handling. The next review is the author's reading at the keyless dry run.

## 13. Author decisions (2026-12-15)

- **Successor key assertion: January** (author: "January is fine"). It gets a separate short root-key sitting, about
  2027-01-12..16, before the 01-23 acceptance stop. It is not part of the December sheets.
- **Stick storage:** the steward explained that the sticks are the LUKS USB copies (SLH-1/2, NEXT-1/2), not the
  YubiKeys, and proposed two new places: one for each SLH stick, neither holding YubiKey B or its backups, with
  NEXT-1 and NEXT-2 beside the existing backups. Awaiting the author's answer. Locations are never recorded or told
  to the steward (custody record).

## 14. Dry-run sheet prepared (2026-12-17)

- Final pin refresh (242 pins; all 44 retained receipts VALID_STRICT under v1-2). The receipt inventory is committed.
  Release 1's archive proof was upgraded to anchored.
- Statement template filled at `e8d4d93`: cutoff 2026-12-17T22:55:05Z, head `139770de…` (its parent). The witnesses
  were checked that day (`docs/releases/v1-2/reanchor-template.txt`).
- **Source commit `559c7b3c095336c7e29172b9c4fae5ce682669d8`** (and sheet commit). Filled with
  `release-v1-2-values.sh 559c7b3c095336c7e29172b9c4fae5ce682669d8 559c7b3c095336c7e29172b9c4fae5ce682669d8 <empty manual file> OUTDIR dryrun`. A refill was byte-identical.
- Filled sheet: `~/tessera-release2-dryrun/release-v1-2-DRYRUN-SHEET.filled.md` on the NUC (outside the release
  tree), SHA-256 `df5d3f05223131bffea71541e66db5dd40b9450069e57e7bcb0b80844e0b8bd4`. Printable PDF beside it, 11
  pages: pandoc and xelatex with fvextra line-breaking, so long commands wrap rather than being cut. Every code line
  and every hex value was checked present in the PDF's text.
- Two fixes to the filler on the way: the inventory count skips `#` comment lines, and compares bytes.

## 15. Corrected dry-run sheet, and a decision on pins (2026-12-20)

**The r7 sheet was wrong.** Part 0 expected 215 lines and 212 pins from `sources`; the right numbers are 245 and 242. They
had been typed into the template on 12-15 and went stale when 30 pins were added on 12-17. The steward had told the author
that nothing was typed by hand. The biographer found it. In r8 the filler computes both. Checked by running the command at
the source commit.

**The source commit moved to `6ed0f21c615833cb9601341603f486ed73aca74c`** (also the sheet commit), before the author had
started. Reason: a HIGH in `first-accept.sh`, introduced after Codex's "publish as is" and found by a closing review: two
hashes that both fail were equal empty strings, so the tool-identity check passed on nothing. Fixed, with tests that fail on
the old script; Codex closing r2: "publish as is". The guide gained step 7 (what to keep). Archive `b72b352f...3dc5d2ec`.
Full suite 323 passed. `sources` run at this commit: 245 lines, 242 pins. The filled r8 sheet and PDF in
`~/tessera-release2-dryrun/` are the only copies to use. §14 describes the earlier fill.

**Pins: do not refresh again before the sitting (steward's decision; the next steward may change it).** Release 2 covers
receipts anchored up to block 980563 (12-17). Later ones, about two a day, answer `UNVERIFIABLE / HEADERS_NOT_COVERED` under
release 2. Refreshing at production would move the source commit after the author has read and approved the change list, for a week
or so of coverage. Better: a V1 release 3 after acceptance stops on 01-23, pinning every remaining receipt of the window at
once. Yanantin has been told.

**The test harness for the 35 session refusals is not in the repository.** It lived in a temporary directory that is gone.
The cases are described in section 5; rerunning them means rebuilding it.

## 16. The dry run's first finding: the Tails paths were wrong (2026-12-23, sheets r9)

**Found by the author in Part 1.** On the Pangolin (Tails 7.16) `platform` printed `Tails: not Tails`, `image: not a live
boot` and then `==> PASS: platform.` Part 0 had passed. Two faults:
1. **Both paths were guesses never checked on Tails** (§5 listed them as untested). `/etc/amnesia` is empty there, and
   `/run/live` does not exist. The version is in `/etc/os-release` (`ID="tails"`, `VERSION="7.16"`, `TAILS_GIT_COMMIT`), and
   the image is in `/usr/lib/live/mount/medium/live`. Part 2's `start` would have refused to run.
2. **`platform` passed without identifying anything.** Only `start` required the image. Now both fail unless the version
   and the image are identified, and `out` fails rather than record an unknown version.

Tests: `service/verifier/tests/test_sign_release_platform.py` runs the script's own functions on fake images. It cannot show
that the two constants are right: only a Tails boot can.

**Source commit `6ed0f21c` and every filled r8 sheet are retired** (this replaces §15's "the only copies to use"): that commit
holds the broken script. The filler would still accept it, so check that the source commit on a filled sheet is a later one.

**Codex r1** (`docs/reviews/release-2/CODEX-tails-paths-r1.md`, "publish after fixes"), what changed:
- H1: step 2.1 forbade any mount not marked `usb`, but Tails always mounts its own image on `loop0`. Both sheets reworded.
- H2: the paragraph above. M1: `out` refuses without a 64-hex image identifier. M2: strict parsing of os-release.
- M3: the sheets now claim only what the script checks (no other stick open in Files, nothing else unlocked). The loop
  exemption is unchanged: an offline live boot with an operator present, and a false refusal costs a sitting.
- M4: tests require the exact refusal, and cover `out` and a failed hash. `start` calls the same `platform_checks`; it has
  no test of its own.
- M5: `shaf` is gone. `hash_to` checks in the calling shell, so `start` can no longer save a failed hash and print PASS.
- L1, L2: wording. The remaining LUKS assumptions: `docs/ceremony/tails-probe.sh`, run by the author on the Pangolin.

**Codex r2** ("publish after fixes"): an empty first duplicate in os-release passed the parser (fixed, tested); the probe could
write to a stick it had not identified (it now stops first, and uses a fresh file name).

**Codex r3:** `sign-release.sh` with both sheets, "publish as is". On the probe it still asks for protection against a mount being
replaced between check and write. Steward's decision: accepted as is. The probe is a one-off diagnostic for a throwaway stick,
with the author present, and it is not part of any ceremony.

**Run on the Pangolin by the author, 2026-12-23** (script and probe at `c1a2d503`): `platform` identified Tails 7.16, commit
`bc4ea73a20cfd2dae7379890e29334fdab33cacc`, image `2404a8a7 17982df8 669613f9 f6695e6a 6265a5c0 1f4a9b53 629ad31c
1eca6246` (5 files), PASS. The probe: all as expected, so LUKS2 creation in Disks, the locked and unlocked states, the UUIDs, the
read-only remount and removal behave on Tails as the script assumes.

**Tails asks for the password at every sudo** (`/etc/sudoers.d/always-ask-password`, `timestamp_timeout=0`): about twenty times in
the probe, and by estimate about 180 times in Part 2. `start` now writes `/etc/sudoers.d/zz-tessera`, tested by the author on the same
boot: the second sudo no longer asked. Cost, accepted: anything run in that terminal can use sudo without
asking until four hours pass without a sudo (each step renews it), and any other terminal where the password is typed gets the
same; it ends at shutdown. `start` checks that the machine is Tails and offline before it changes the setting (Codex r4). Running the script as root was considered (the author's question) and declined:
at production gpg would drive YubiKey B and its PIN window as root, which the keyless dry run cannot rehearse.

Also in r9, from the author: a readable photograph replaces writing the first and last 8 characters of a value.

## 17. Dry-run sheet r9 issued (2026-12-23)

**Source commit and sheet commit `2878d74abf398c9c2eaa97dd49e9e422f40725d4`.** Codex r1 to r5 on the Tails changes
(`docs/reviews/release-2/CODEX-tails-paths-r*.md`), last word "publish as is". The verifier's tests: 350 passed. The filled sheet
is in `~/tessera-release2-dryrun/` on the NUC (SHA-256 9909b1e8079cffb9f98ddfb5bef929b18d93e9dbdc4710ad7826ac39105b3996);
a refill was identical. The r7 and r8 copies there are in folders marked DO-NOT-USE.

**The PDF:** two plain renders cut long lines at the page edge, hashes included, with no warning, as on 12-17. The method now lives in
the repository: `docs/ceremony/print/render-sheet.sh` refuses to write a PDF that is missing any code line, inline command or hash.

**What the author does:** Part 0 is not repeated. It passed on 12-22 at `6ed0f21c`; its two checks cover the baseline commit and
the trust file's pins, and neither has changed. Part 1 is repeated in full (`release_tool.py` and `first-accept.sh` are unchanged
since `6ed0f21c`, so a reading of them then still counts). Then Parts 2 and 3.

## 18. Production sheet r10 (2026-12-27)

**The source commit stays the dry run's, `2878d74abf398c9c2eaa97dd49e9e422f40725d4`** (steward's decision). The author signs exactly
the archive and runs exactly the script that were rehearsed. The filler now refuses any other source commit, and the sheet's "source
commit changed" branch is gone. If the script ever has to change, the dry run's Part 2 is repeated.

| Dry-run finding | In r10 |
|---|---|
| F1 no "Forget password" option; F2 Files or Disks; F3 the laptop's own disk | one paragraph before Part 0, and in "How every restore goes". The script's prompt still names the missing option; the sheet says so |
| F4 | [PHOTO] on 2.2; two mount points called normal |
| F5 length | Not shortened. One pass could do both the restores' and the inventory's work, but only with an unrehearsed script; in the dry run the restores and inventory together took well under half an hour. For release 3 |
| Reading | replaced by "What you are approving": the seven files, why, and a question for each; `V1-RELEASE-PROCEDURE.md` item 4 amended |
| gpg's layout on Tails; `LD_LIBRARY_PATH` for the pinned `gpgv` | corrected |

Also: an already-unlocked or not-opened stick is now a refusal the author may correct at the table. In r9 every FAIL ended the session, which
the dry run showed would have ended it three times for nothing.

**Service page:** `docs/releases/v1-2/service-page.template.html`, made by `scripts/make-release2-page.py` from the live page. Its
commands were run on 2026-12-27 with throwaway keys on this archive: accepted, installed, a 2026-12-17 receipt `VALID_STRICT`, a
2026-12-26 receipt `HEADERS_NOT_COVERED`. **Erratum in the archive, kept:** `release-2-FIRST-ACCEPTANCE.md` step 9 says to run
`install.sh` yourself after `--out`. The installer refuses that and names `acquire --out`. It fails safely, so the rehearsed archive is not
changed for it; the page gives the working route and says so. Fix the document in release 3.

**Codex r10** (`docs/reviews/release-2/CODEX-production-r10.md`, "publish after fixes"): all findings answered; none touched the archive or
the script. H1: the page now says to rely only on `VALID_STRICT`. H2: the loss-or-compromise rule names either key and all three conditions,
as A14.2 item 4 does. M1: the retry exception names its messages and requires that only the asked-for stick is inserted. M2, M7: claims
narrowed. M3: the bootstrap record carries both fingerprints, and step R publishes the P-256 key and the archive's timestamp. M5, M6, L5: the
height keeper checks header links, file damage and completed requests; it still says plainly that it does not verify receipts. L1, L2: the filler
accepts only the rehearsed commit, and production only.

## 19. Production sheet r10 issued (2026-12-27)

Source commit `2878d74abf398c9c2eaa97dd49e9e422f40725d4` (rehearsed), sheet commit `16e84f4030a187ca4937e81d41258b208e8fab4e`. Codex r10,
r10b, r10c: sheet with filler and service page with generator "publish as is". Filled twice, identical; PDF checked by `render-sheet.sh`. Copies on the
NUC in `~/tessera-release2-production/`: `.md` SHA-256 `b281e32c125483a10f686baa1038895e61db5d75b47859cc4ae460d2cd9872fc`, PDF
`69cf525a9769d5a31bfcaf6b100f1c9a2743da0f0f841101348ce3d5a532a560`. Sitting: the author's window is 2026-12-28 to 2027-01-07; proposed
2027-01-04. Six new sticks and spares are at hand.

## 20. Sheet r11 (2026-12-27): two things a tourist saw

`docs/tourists/`. The sheet called the Pangolin a laptop while forbidding the word, and gave the spare sticks neither a place nor a rule. The rule follows the
script: `copy` writes the key before it records the stick, so a spare can replace a stick only before `copy` is run; a stick that fails during it
may hold the key (Codex r11, HIGH, on the steward's first wording). **r10 is
retired.** No command, value or expected output changed.

**r11 issued 2026-12-27**, sheet commit `be8bb2f99d91d64e7f01d7d31e34d5eeb24329bb`, same source commit and every hash as r10. Codex r11, r11b: "publish as
is". `.md` SHA-256 `124187210e298d168c8edf4db8768a15a326a921943bbdd88da3863812331b2c`, PDF
`557f2b392bcf7753c468a520571b3887f7e400a85e29fd2fb373315f14a3b479`, 13 pages, in `~/tessera-release2-production/`. r10 is in a DO-NOT-USE folder.
