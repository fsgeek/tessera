---
geometry: margin=0.75in
header-includes:
  - \usepackage{fvextra}
  - \fvset{breaklines=true,breakanywhere=true}
  - \usepackage{xurl}
  - \setlength{\emergencystretch}{3em}
  - \sloppy
---

# PRODUCTION: verifier release 2 (YubiKey B and the SLH key): operator sheet

Sheet revision r11 (2026-12-27).

**PRODUCTION. Real keys. If you are holding the dry-run sheet, stop: this is not it.**

At this sitting you build release 2 yourself from GitHub and check it; then, offline, you generate the **SLH key**
(the release key's second leg, SLH-DSA-SHA2-256s) and the **NEXT key** (its pre-committed successor), write two
encrypted copies of each and restore from every copy, check all four copies once more, sign the **re-anchoring
statement** with the SLH key, and sign release 2 with **both** YubiKey B and the SLH key. Your two signatures say:
*this exact archive is Tessera's second production verifier release.* The statement says: *these were the chain
heads at the cutoff, and these are the SLH and NEXT keys.* Nothing is published until the owner has shown, on the
NUC, that the signed release is accepted (After, step 1).

**Time, from the dry run:** Part 0 (gazelle) about 10 minutes; Part 1 about 45; Part 2 a little under 2 hours (four key
sticks, each handled three times, one at a time). You may stop between parts and continue another day.

**Before the sitting (owner; tick each):** A14 signed by the author, commit `<FILL: A14 commit>` ___ ; the keyless
dry run passed on `<FILL: dry-run date>` at source commit `<FILL: dry-run commit, groups>`, which is **this sheet's source
commit too**: same archive, same script; its photographs at hand ___ ; this printout is a `.filled.md` file written by `docs/ceremony/release-v1-2-values.sh` from the source
commit below (it computes every value; nothing on it was typed by hand) ___ .

**Keep this sheet outside the release tree.** Checking out the source commit rewinds the repository's copy of this
file. Part 1 copies it to `~/sheet.md` before the checkout; copy and paste only from that copy, after comparing it
with this printout.

## Names used on this sheet

| Name | What it is |
|---|---|
| **gazelle** (hostname `pop-os`) | Part 0 only: two network checks over a direct connection. Signs nothing, holds no key. |
| **the Pangolin** | Parts 1 and 2, always booted from the Tails stick. Never called "laptop" here. |
| **the NUC** (`wam-nuc`) | the owner's machine. OUT goes there after Part 2. No other stick from this sitting ever enters it. |
| **YubiKey B** | the P-256 release key `CADC 96CF 0023 55F8 E83F E97F AFF8 0961 D825 035E`, serial 39975596, white tag (the runbook's "release key"; the profile's "YubiKey 2") |
| **SLH key** | the new SLH-DSA-SHA2-256s release key, second leg. Lives only on SLH-1 and SLH-2. |
| **NEXT key** | the next SLH-DSA release key, pre-committed by fingerprint only. Lives only on NEXT-1 and NEXT-2. |
| fingerprint (SLH, NEXT) | the SHA-256 of the key's DER public key, 64 lowercase hex characters |

| Item | What | Rule |
|---|---|---|
| INPUT | a stick never in the NUC or any everyday computer | written only in Part 1 |
| OUT | a **new** stick, never in any computer before | written only at the end of Part 2; goes to the owner; never returns to a signing session |
| SLH-1, SLH-2 | two **new** sticks, labelled by hand | the SLH key, LUKS2-encrypted; only ever in the Pangolin, offline |
| NEXT-1, NEXT-2 | two **new** sticks, labelled by hand | the NEXT key, LUKS2-encrypted; only ever in the Pangolin, offline |
| YubiKey B | the release key | inserted only when the script asks |
| spares | two or three **new** sticks | only for a stick that will not format or open **before anything of ours is on it**: a key stick before its `copy` command is run, INPUT before the first `cp`, OUT before `out` is run. Write FAILED on the bad one, put it aside, label the spare with its name, format it, go on (for INPUT, write down the spare's UUID). **After that moment no spare helps:** any FAIL is the stop rule, and a stick that failed during or after `copy` may hold a private key: treat it as a key stick until it is reformatted or destroyed |
| two passphrases | one for SLH-1/SLH-2, another for NEXT-1/NEXT-2, chosen before the sitting | on a paper kept apart from the sticks; never photographed, typed into chat or spoken aloud |
| Paper | your 2026-11-10 ceremony record; your **dry-run photographs** | at hand for every part |

**Two places on the table, marked on paper** (spares stay off it, in their packet): **NEW** (the four unused key sticks, OUT) and **DONE** (every key
stick once it has been written). A stick goes from NEW to DONE after its `copy` step and never goes back: **format
only sticks taken from NEW.** The `inventory` step proves, before anything is signed, that all four DONE sticks still
hold their keys.

Every command is on its own line: type one, press Enter, read the result, then the next. **[PHOTO]** = photograph
the screen; every hex value is photographed. **[WRITE]** = write on this sheet: only decisions, times, short
identifiers, and the first and last 8 characters of a value (**for those, a readable photograph is enough**). Never photograph or write a PIN or passphrase. Hashes
are shown in groups of 8. Keep every photograph: the evidence record indexes them by step number.

**Stop rule, all parts** (one narrow exception, in Part 2, "If any step prints FAIL"): if anything differs from what is written here, or paper, ORCID and screen disagree: stop,
**[PHOTO]**, write it in the part's deviation log, shut down, tell the owner. Nothing leaves Part 2 until step 2.17
writes OUT. A session stopped before then is simply discarded: its keys die at shutdown, and any SLH or NEXT stick
it wrote is reformatted before reuse. Nothing is published until After, step 2.

Values (each must equal what you see, in full; each step repeats the one it needs):

| Name | Value |
|---|---|
| source commit | `<FILL: source commit, groups>` |
| sheet commit (this sheet's text) | `<FILL: sheet commit>` |
| source commit at the dry run | `<FILL: dry-run commit, groups>` |
| baseline commit (release 1's source) | `88c0b4ff 4a60c338 d2612315 50530e49 4b2fe05b` |
| archive `tessera-verifier-v1-2.parts` | `<FILL: archive>` |
| `release_tool.py` | `<FILL: release_tool.py>` |
| `sign-release.sh` | `<FILL: sign-release.sh>` |
| `first-accept.sh` | `<FILL: first-accept.sh>` |
| `reanchor-template.txt` (INPUT's `reanchor.txt`) | `<FILL: reanchor-template.txt>` |
| release public key file | `<FILL: release.pub.asc>` |
| change list, last line | `<FILL: DIFF line>` |
| change list, whole file `/tmp/diff.txt` | `<FILL: change list>` |
| Tails line at the dry run | your **photograph** of the dry run's `Tails:` line (version and commit) |
| image at the dry run | your **photograph** of the dry run's `image:` line (all 64 characters) |
| release key fingerprint (YubiKey B) | `CADC 96CF 0023 55F8 E83F E97F AFF8 0961 D825 035E` |
| repository root fingerprint (YubiKey A) | `6BDA 2155 9F18 D5DB 8E13 12C3 6321 0B5F F92A D30A` |

**Files or Disks?** *Disks* only formats, unmounts and locks. **To unlock a stick, always use *Files*:** Files unlocks and opens
it in one act, while Disks unlocks without opening it, and the script then refuses. In the passphrase window leave
***Remember Password* unticked**. (The script's prompt says "choose 'Forget password immediately'". Tails has no such option: an
unticked box is that choice.) Files also lists the Pangolin's own disk, "2.0 TB Encrypted": **never open that one.** Never
photograph the passphrase window: even the dots show the length.

## Part 0: two network checks, on gazelle (any time before Part 1)

`baseline` and `sources` ask blockstream.info and mempool.space for Bitcoin headers. mempool.space has never
answered over Tor, so they run on gazelle over a direct connection (decision 7), not on the Pangolin and not on the
NUC.
```
git clone https://github.com/fsgeek/tessera.git /tmp/t0
```
```
cd /tmp/t0
```
```
git checkout <FILL: source commit>
```
```
sha256sum service/verifier/release/release_tool.py
```
Want: `<FILL: release_tool.py>`.
```
python3 service/verifier/release/release_tool.py baseline --repo . --commit 88c0b4ff4a60c338d261231550530e494b2fe05b --source HEAD
```
Want exactly two lines: `<FILL: BASELINE line>` and
`  freeze commit 52ee17918c5ed841587d78cb2ca3e8c54c4682d2 is its ancestor.` **[PHOTO]**
```
python3 service/verifier/release/release_tool.py build --repo . --commit HEAD --release 2 --out /tmp/out0
```
Want one line: `BUILT tessera-verifier-v1-2.parts  sha256 <FILL: archive>`.
```
python3 service/verifier/release/release_tool.py sources /tmp/out0/tessera-verifier-v1-2.parts
```
Want exactly <FILL: sources lines> lines: 2 `KSK-… digest equals IANA root-anchors.xml`, <FILL: pin count> `height … pin equals blockstream.info
and mempool.space`, then `SOURCES PASS: 2 KSKs and <FILL: pin count> pins equal their public sources.` (about 2 minutes).
**[PHOTO]** the last screen. A network error (not an unequal value): run it once more; a second failure, or any
unequal value, is a stop. **[WRITE]** both passed on gazelle, date and time: ______________

Deviations (what, when, why, what was restored): ____________________________________________________________

## Part 1: check, build, decide (the Pangolin, a Tails boot, network ON)

Welcome Screen: **set an administration password**; do not unlock Persistent Storage. If Tails offers an upgrade,
**decline it**: the image must be the dry run's. Connect to Tor. No stick and no YubiKey inserted. Open a terminal
and maximize its window.
```
git clone https://github.com/fsgeek/tessera.git
```
```
git -C tessera show <FILL: sheet commit>:docs/ceremony/release-v1-2-PRODUCTION-SHEET.md > ~/sheet.md
```
(From here on, copy and paste only from `~/sheet.md`, opened in *Text Editor*. It is the unfilled sheet: it shows
a FILL mark where this printout shows values. Paste only commands that have no FILL mark; type the others.)
```
cd tessera
```
```
git checkout <FILL: source commit>
```
```
git rev-parse HEAD
```
Want: `<FILL: source commit>`.
```
sha256sum service/verifier/release/release_tool.py docs/ceremony/sign-release.sh service/verifier/release/first-accept.sh docs/releases/v1-2/reanchor-template.txt
```
Want, in that order: `<FILL: release_tool.py>`, `<FILL: sign-release.sh>`, `<FILL: first-accept.sh>`,
`<FILL: reanchor-template.txt>`.

**Platform check** (the image, OpenSSL 3.5 or later with SLH-DSA, the random generator):
```
bash docs/ceremony/sign-release.sh platform service/verifier/release/release_tool.py
```
Want: `Tails:` equal to the dry run's (table above); `image: sha256 …` (every file in `/usr/lib/live/mount/medium/live`:
kernel, initrd and root filesystem) equal in **all 64 characters** to your photograph of the dry run's;
`gpgv: none (expected on Tails; …)`; the two `openssl:` lines and the `SLH-DSA-SHA2-256s: a throwaway key generated,
signed (29792 bytes), verified, refused a changed message; destroyed` line; then `==> PASS: platform.` **[PHOTO]**
**[WRITE]** image equal to the dry run's, all 64 characters: yes / no ____ . A different Tails line or image is a
stop: the rehearsed image, on the same un-upgraded Tails stick, is the one used (A14.3; ruling 7 as corrected). If
the image had to change, the dry run's Parts 1 and 2 are repeated on the new image before this sitting.

**The change list.** The source commit is the dry run's, so this is the same list, made again here:
```
python3 service/verifier/release/release_tool.py diff --repo . --base 88c0b4ff4a60c338d261231550530e494b2fe05b --commit HEAD --release 2 --out /tmp/diff.txt
```
Want one line: `<FILL: DIFF line>`.
```
sha256sum /tmp/diff.txt
```
Want: `<FILL: change list>`, equal to your photograph of the dry run's. **[PHOTO]**
```
grep -E '  (service/verifier/release/release_tool.py|service/verifier/release/first-accept.sh|docs/ceremony/sign-release.sh)$' /tmp/diff.txt
```
Want three lines whose hashes equal `<FILL: release_tool.py>`, `<FILL: first-accept.sh>` and
`<FILL: sign-release.sh>`.
```
python3 formal/freeze-v1/assemble.py --repo . --commit 270ca49 --out /tmp/fz
```
Want exactly these five lines:
```
<FILL-BLOCK: freeze>
```
```
python3 service/verifier/release/release_tool.py build --repo . --commit HEAD --release 2 --out /tmp/out
```
Want one line: `BUILT tessera-verifier-v1-2.parts  sha256 <FILL: archive>`. **[PHOTO]** **[WRITE]** first 8
________ last 8 ________
```
python3 service/verifier/release/release_tool.py check /tmp/out/tessera-verifier-v1-2.parts --repo .
```
Want exactly these lines (the pins: one run per line, as printed here). Compare the repository key with your paper
ceremony record: `6BDA 2155 9F18 D5DB 8E13 12C3 6321 0B5F F92A D30A`. **[PHOTO]** each screen.
```
<FILL-BLOCK: check>
```
```
sha256sum docs/ceremony/keys/release-CADC96CF002355F8E83FE97FAFF80961D825035E.pub.asc
```
Want: `<FILL: release.pub.asc>`.
```
gpg --show-keys docs/ceremony/keys/release-CADC96CF002355F8E83FE97FAFF80961D825035E.pub.asc
```
Want: one `pub   nistp256/0xAFF80961D825035E 2026-11-10 [SC]` line, `Key fingerprint = CADC 96CF 0023 55F8 E83F  E97F AFF8 0961
D825 035E`, `uid … Tessera release key <tessera@wamason.com>`, and no `sub` line. **[PHOTO]**

**The statement you will sign.** Read it whole, on this screen. Offline, the script fills in exactly three marks:
`@KIND@` becomes `PRODUCTION`, `@SLH@` and `@NEXT@` the two new fingerprints. Nothing else changes.
```
cat docs/releases/v1-2/reanchor-template.txt
```
**[PHOTO]** **[WRITE]** I have read the statement and will sign it with the SLH key: yes / no ____ . No is a stop.

**The fingerprint check.** In Tor Browser open `https://orcid.org/0000-0002-0651-5019`. In the Biography, the
release key must read `CADC 96CF 0023 55F8 E83F E97F AFF8 0961 D825 035E` and the repository root
`6BDA 2155 9F18 D5DB 8E13 12C3 6321 0B5F F92A D30A`, as on your **paper ceremony record**.
**[WRITE]** ORCID = paper = sheet, both keys: yes / no ____ . No is a stop.

**What you are approving.** The change list has seven files. Apart from them, and the archive's own table of contents (`RELEASE.json`), which names them, every file
in the archive is release 1's, byte for byte.

| What changed | Why | The question to ask yourself |
|---|---|---|
| `trust.json`, `release_constants.py` | 170 more Bitcoin blocks pinned (72 to 242), so that the 44 receipts we held on 2026-12-17 verify; all 44 did | Did Part 0 say every pin equals both public explorers? |
| `release_tool.py` | getting release 2 needs **both** signatures, and checks its own tools first | Do I want a release to be refused unless both keys signed it? |
| `first-accept.sh` and its guide (new) | how someone who has never trusted us accepts release 2: three published copies of each fingerprint must agree | Am I ready to publish the SLH fingerprint on ORCID and Zenodo and keep it there? |
| `sign-release.sh` (not in the archive) | this session: makes and backs up the two keys, signs twice | Is this the script I rehearsed? (Its hash says so.) |
| `V1-RELYING-PARTY.md` | tells holders the new procedure and what to keep | Is this what I would want to be told? |

The code that decides whether a receipt is valid has not changed. **Who checked the details:** for the details, the evidence is
reviews by another model family and the tests, not your reading. Neither proves there is no mistake. You skimmed the programs at the dry run, and that is what the
record says. What is yours to judge is that these are the changes you want, and that what you sign is what you rehearsed.

**Your decision.** Sign only if every Want above held. **[WRITE]** these are the changes I want, and I approve release 2, archive as
photographed: yes / no ____ , time ________

Insert INPUT only now.
```
sudo lsblk -o NAME,TRAN,SIZE,LABEL,UUID
```
INPUT is the `usb` line that is not your Tails stick. In *Disks*: INPUT → *Format Disk* → `+` → *For use with all
systems (FAT)*, volume name `INPUT`. Open it in *Files*. Then the same command again:
```
sudo lsblk -o NAME,TRAN,SIZE,LABEL,UUID
```
**[PHOTO]** **[WRITE]** INPUT's UUID (the line labelled `INPUT`, like `A1B2-C3D4`): ______________ . This, not a
serial, is how Part 2 knows the stick.
```
cp /tmp/out/tessera-verifier-v1-2.parts service/verifier/release/release_tool.py docs/ceremony/sign-release.sh /media/amnesia/INPUT/
```
```
cp docs/ceremony/keys/release-CADC96CF002355F8E83FE97FAFF80961D825035E.pub.asc /media/amnesia/INPUT/release.pub.asc
```
```
cp docs/releases/v1-2/reanchor-template.txt /media/amnesia/INPUT/reanchor.txt
```
```
sha256sum /media/amnesia/INPUT/*
```
Want exactly five lines, one per file (in any order): `reanchor.txt` `<FILL: reanchor-template.txt>`;
`release.pub.asc` `<FILL: release.pub.asc>`; `release_tool.py` `<FILL: release_tool.py>`; `sign-release.sh`
`<FILL: sign-release.sh>`; `tessera-verifier-v1-2.parts` `<FILL: archive>`. **[PHOTO]** Eject INPUT in *Files*;
remove it; shut down.

Deviations (what, when, why, what was restored): ____________________________________________________________

## Part 2: keys, statement, signatures (the Pangolin, a new Tails boot, network OFF)

**Everything in this part is typed by hand** from this printout: the offline session has no copy of the sheet.
Every command is short. Six sticks pass through, **one at a time**; only the Tails stick stays in. Each step checks
that no other stick is open in *Files* and no other encrypted volume is unlocked; sudo wants the administration password:
once in 2.1, twice at the start of 2.3, and then not again unless four hours pass without a
step, **as long as you stay in the same terminal tab**.

**What this session can do (A14.2 item 5, accepted for V1; the custody record states it):** while the SLH key
is in memory, this machine can read it; while YubiKey B is inserted and unlocked, it can have the card sign bytes of
its choosing. A compromised signing host could therefore take both signatures at one sitting. The live boot and the
offline session mitigate that; they do not eliminate it. So YubiKey B goes in only when the script asks, and out
as soon as it says.

Welcome Screen: **set an administration password**; do not unlock Persistent Storage; **Offline Mode**. Insert
INPUT only. Open a terminal and maximize its window.

**2.1**
```
sudo lsblk -o NAME,TRAN,SIZE,LABEL,UUID,MOUNTPOINTS
```
Want: INPUT's UUID equal to the one you wrote in Part 1; every mount point is on a stick (a disk
whose TRAN is `usb`, or a partition listed under one). Two exceptions are normal: `loop0`, Tails' own system image, and
`zram0`, swap in memory. A stick shows two mount points, one under `/run/nosymfollow`: that is normal. The internal disk (`nvme…`)
shows none. **[PHOTO]** Open INPUT in *Files*.

**2.2**
```
cp /media/amnesia/INPUT/sign-release.sh /tmp/s.sh
```
```
sha256sum /tmp/s.sh
```
Want: `<FILL: sign-release.sh>`. **[PHOTO]**

**If any step prints `==> FAIL`:** **[PHOTO]**, stop, shut down, tell the owner. Nothing has left the session unless the message says OUT
IS QUARANTINED. **The one exception:** in `restore` or `inventory`, when the message says a volume is mounted, an encrypted volume is
unlocked, the stick is already unlocked, or it is not unlocked and open in Files, **and both of these hold**: the message itself names the
stick the step asked for, and only that one (its name, `/media/amnesia/<its name>`, or `luks-` followed by the LUKS UUID in your photograph
of its `copy` step); and it is the only stick in the Pangolin besides Tails. Then photograph the message, lock that stick in *Disks*, and run
the same command again (`inventory` starts over from SLH-1). Any other name, UUID or stick, any other message, or a second refusal you
cannot explain: stop.
**If a step asks a question whose answer is not yes:** type anything
else; the step stops.

**2.3 Start.**
```
bash /tmp/s.sh start sign
```
It asks for the administration password twice, then, in order:
1. Four values: `tessera-verifier-v1-2.parts` `<FILL: archive>`; `release_tool.py` `<FILL: release_tool.py>`;
   `release.pub.asc` `<FILL: release.pub.asc>`; `reanchor.txt` `<FILL: reanchor-template.txt>`. Type `yes`.
2. `INPUT: INPUT <UUID> vfat`: the UUID you wrote in Part 1. Type `yes`.
3. Eject INPUT in *Files*, remove it, press Enter.

Then: `INSPECT PASS: PRODUCTION release 2, <FILL: parts> parts, successor None, R2 bindings hold.`; `key file holds
exactly the key CADC 96CF 0023 55F8 E83F E97F AFF8 0961 D825 035E`; `<FILL: template line>`; the platform lines,
`Tails:` and `image:` equal to Part 1's; `==> PASS: start (sign). Archive <FILL: archive>`. **[PHOTO]**

**2.4 The SLH key.**
```
bash /tmp/s.sh keygen SLH
```
Want: `SLH key fingerprint …` and eight groups; `==> PASS: keygen SLH.` **[PHOTO]**
**[WRITE]** SLH fingerprint, first 8 ________ last 8 ________

**2.5 SLH-1.** Take the stick labelled SLH-1 from NEW and insert it. In *Disks*: it → *Format Disk* → `+` →
*Internal disk for use with Linux systems only (Ext4)*, volume name `SLH-1`, **Password protect volume (LUKS)**,
the SLH passphrase. Open it in *Files*.
```
bash /tmp/s.sh copy SLH-1
```
Want: `type: LUKS2`, a `cipher:` line, `key.pem`, `key.pub.der`, `fingerprint.txt`, `SLH-1 LUKS UUID: …`,
`==> PASS: copy SLH-1.` **[PHOTO]** Eject SLH-1 in *Files*; remove it; put it in **DONE**.

**2.6 SLH-2.** The same with the stick labelled SLH-2 from NEW, volume name `SLH-2`, the same SLH passphrase.
```
bash /tmp/s.sh copy SLH-2
```
Want: as 2.5, with `SLH-2`. **[PHOTO]** Eject; remove; put it in **DONE**.

**How every restore goes (2.7, 2.8, 2.12, 2.13, and each stick in 2.14):** insert the stick but **do not unlock
it**; if a passphrase window opens by itself, press *Cancel*. Run the step. It must say `<stick> is inserted and
LOCKED (LUKS UUID …)`. Only then unlock it **in *Files***, *Remember Password* unticked, and press Enter in the terminal. Want `unlocked by you just now, mounted read-only`, the fingerprint, and
`test signature: 29792 bytes, openssl: Signature Verified Successfully`. When it says so, eject the stick, remove
it, put it back in **DONE**, press Enter. (If it says the stick is already unlocked: in *Disks*, select it, press
the lock button, and run the step again. If it says the stick is not unlocked and open in Files: you probably used *Disks*; lock it
there and run the step again. Do either only if both conditions of the one exception above hold.)

**2.7 Restore SLH-1** (SLH passphrase).
```
bash /tmp/s.sh restore SLH-1
```
Want: `SLH-1 is inserted and LOCKED`; after you unlock it, the SLH fingerprint of 2.4 (your
photograph); `Signature Verified Successfully`; `==> PASS: restore SLH-1`. **[PHOTO]** both screens.

**2.8 Restore SLH-2** (SLH passphrase).
```
bash /tmp/s.sh restore SLH-2
```
Want: as 2.7, with `SLH-2`. **[PHOTO]**

**2.9 The NEXT key.**
```
bash /tmp/s.sh keygen NEXT
```
Want: `NEXT key fingerprint …` and eight groups, **different from the SLH key's**; `==> PASS: keygen NEXT.`
**[PHOTO]** **[WRITE]** NEXT fingerprint, first 8 ________ last 8 ________

**2.10 NEXT-1.** As 2.5, with the stick labelled NEXT-1 from NEW, volume name `NEXT-1`, the **NEXT** passphrase.
```
bash /tmp/s.sh copy NEXT-1
```
Want: `type: LUKS2`, `NEXT-1 LUKS UUID: …`, `==> PASS: copy NEXT-1.` **[PHOTO]** Eject; remove; **DONE**.

**2.11 NEXT-2.** The same with NEXT-2, volume name `NEXT-2`, the NEXT passphrase.
```
bash /tmp/s.sh copy NEXT-2
```
Want: as 2.10, with `NEXT-2`. **[PHOTO]** Eject; remove; **DONE**.

**2.12 Restore NEXT-1** (NEXT passphrase; as every restore goes, above).
```
bash /tmp/s.sh restore NEXT-1
```
Want: `NEXT-1 is inserted and LOCKED`; the NEXT fingerprint of 2.9 (your photograph);
`Signature Verified Successfully`; `==> PASS: restore NEXT-1`. **[PHOTO]**

**2.13 Restore NEXT-2** (NEXT passphrase).
```
bash /tmp/s.sh restore NEXT-2
```
Want: as 2.12, with `NEXT-2`, and also `The NEXT key's file is removed from this session's working directory.`
**[PHOTO]**

**2.14 Inventory: all four copies once more, before anything is signed.**
```
bash /tmp/s.sh inventory
```
It asks for SLH-1, SLH-2, NEXT-1, NEXT-2 in turn, each from **DONE**, each as every restore goes (SLH passphrase
for the SLH sticks, NEXT for the NEXT sticks). Want for each: `LOCKED`, then the fingerprint of 2.4 (SLH sticks) or
2.9 (NEXT sticks) and `Signature Verified Successfully`; at the end `All four copies are present, …` and
`==> PASS: inventory`. **[PHOTO]** each stick's screen.

**2.15 The re-anchoring statement.**
```
bash /tmp/s.sh statement
```
It shows the statement. Want: the text you read in Part 1, with `PRODUCTION` on line 2, the SLH fingerprint of 2.4
after `second leg`, the NEXT fingerprint of 2.9 after `pre-committed`. **[PHOTO]** the whole statement (scroll if
needed). Type `yes`. Then: `statement sha256 …`, `signature sha256 …`, `signature 29792 bytes; openssl: Signature
Verified Successfully`, `==> PASS: statement`. **[PHOTO]** **[WRITE]** statement sha256, first 8 ________ last 8
________

**2.16 Sign release 2 with both keys.**
```
bash /tmp/s.sh sign
```
It asks, in order:
1. `Paper, ORCID and screen all read CADC 96CF 0023 55F8 E83F E97F AFF8 0961 D825 035E?` As checked in Part 1:
   type `yes`.
2. Insert YubiKey B, press Enter. Want exactly two card lines: `Serial number ....: 39975596` and
   `Signature key ....: CADC 96CF 0023 55F8 E83F  E97F AFF8 0961 D825 035E`. The script refuses any other.
3. The archive: `<FILL: archive>`, equal to what you photographed in Part 1. Type `yes`. **This signs.**
4. Enter the user PIN; touch YubiKey B when it blinks.
5. Remove YubiKey B, press Enter.

Then, in order: `P-256 RULE O PASS, signer CADC 96CF 0023 55F8 E83F E97F AFF8 0961 D825 035E`;
`P-256 VERIFIED by gpg (exit 0) with a keyring holding only that key`; `SLH-DSA openssl: Signature Verified
Successfully`; `SLH-DSA R3a PASS: 29792 bytes, key hashes to the fingerprint, verified`; the archive and the two
signature hashes, `(29792 bytes)`; `The SLH key's file is removed …`; `==> PASS: sign.` **[PHOTO]**

**YubiKey B is the one part the keyless dry run could not rehearse** (its code is release 1's, used on 2026-11-29).
If anything in 2.16 goes wrong: a PIN refused once: stop, do not try again, remove YubiKey B, shut down, tell the
owner (the retry counter must never run out); card lines that differ: Ctrl-C, remove YubiKey B, shut down; any
`==> FAIL`: remove YubiKey B, **[PHOTO]**, shut down. Never reset the card. Nothing has left the session; the SLH and
NEXT keys of this session are not published, and their sticks are reformatted before reuse.

**2.17 OUT.** Take OUT (new) from NEW and insert it. In *Disks*: OUT → *Format Disk* → `+` → *For use with all
systems (FAT)*, volume name `OUT`. Open it in *Files*.
```
bash /tmp/s.sh out
```
Want `OUT: OUT <UUID> vfat`, a UUID different from INPUT's; type `yes`. Then exactly six hash lines:
`reanchor-statement.txt` (its hash equal to 2.15's statement hash), `reanchor-statement.txt.slhdsa.sig` (equal to
2.15's signature hash), `record.txt`, `release-slhdsa-<SLH fingerprint>.pub.der` (its hash equal to the SLH
fingerprint), `tessera-verifier-v1-2.parts.sig` and `tessera-verifier-v1-2.parts.slhdsa.sig` (equal to 2.16's);
`==> PASS: out (sign). Now your own check …`. **[PHOTO]** If it says OUT IS QUARANTINED: write QUARANTINE on OUT;
nothing on it is used; tell the owner.

**2.18 Your own check that OUT holds no secret** (typed; not by the script):
```
ls -la /media/amnesia/OUT
```
Want: the six names above and nothing else (`.` and `..` are the directory itself and its parent).
```
grep -l PRIVATE /media/amnesia/OUT/*
```
Want: no output at all. **[PHOTO]** **If either differs: write QUARANTINE on OUT;** nothing on it is used; tell
the owner. **And unconditionally:** once `out` has started, if the session ends in any way other than
`==> PASS: out` followed by these two checks (power lost, a crash, Ctrl-C, the terminal closed), write QUARANTINE on
OUT. The script writes `INCOMPLETE` on OUT first and removes it last, so an OUT that still holds it is quarantined
whatever anyone remembers.

**2.19** Shut down. Remove OUT once the screen is dark. **End time:** ________

Deviations (what, when, why, what was restored): ____________________________________________________________

## After: one sequence of steps

- **Where things go** (the custody record states the arrangement, never the places): OUT to the owner. YubiKey B
  back to its place. SLH-1 and SLH-2 to two different places; NEXT-1 and NEXT-2 to two places apart from the SLH
  sticks; each passphrase paper apart from its sticks. No place should hold an SLH stick together with YubiKey B or
  its backup. SLH and NEXT sticks only ever enter the Pangolin in an offline Tails session.

The steps below run in this order, one at a time; each says what is published in it and what happens if it fails.
A step begins only when the one before it is complete.

**Step 1, A: state U, unpublished.** Nothing is published.

**A. Show the release is usable (the owner, on the NUC).** The SLH fingerprint used here is typed by the owner from
**your photograph of step 2.4**, and compared with `record.txt`; no channel is involved yet.
1. Mount OUT read-only, noexec. **An OUT holding `INCOMPLETE`, or without `record.txt`, is quarantined**: stop.
   Compare every file's hash with your photographs of 2.15, 2.16 and 2.17.
2. Run the nine release-format vectors on the qualified upstream 2.4.4 `gpgv` (`9/9 match`), with `LD_LIBRARY_PATH` set to the
   libraries built beside it, here and in every later use; its SHA-256 must be the dry run's (evidence, Part 3).
3. Verify the statement on its own: `openssl pkeyutl -verify` over `reanchor-statement.txt` with
   `release-slhdsa-<fingerprint>.pub.der` says `Signature Verified Successfully`; its line 2 is `PRODUCTION`; its two
   fingerprints equal your photographs of 2.4 and 2.9.
4. Build the archive from the source commit on the NUC; it must equal `<FILL: archive>`. Run `first-accept.sh` with
   all three sources of each fingerprint set to the photographed values (`CADC…035E` and the SLH fingerprint), and
   `release_tool.py acquire` with the same; both must accept. A copy of the archive with one changed byte must be
   refused by both.
5. The A14.3 evidence exists and passes: the acquisition and first-acceptance tests by another model family (the
   test files, author, model and source commit recorded), the dry run's record, and every restore and the
   inventory of this sitting. **If any is missing or failing: stay in state U** (nothing is published) until it
   exists; the signatures of this sitting still stand.

*If A1 to A4 fail:* nothing has been published. A new signing sitting follows; the SLH and NEXT keys of this
sitting are abandoned (never published) and their sticks reformatted. *If A5 fails:* stay in step 1 until the
evidence exists; the signatures of this sitting still stand.

**Step 2, B: publish the key, then state P (the author).** Publish the SLH fingerprint in the ORCID record, then in
the Zenodo record, typed from your photograph of step 2.4 (not from the NUC, the repository or OUT). Each states the
role "Tessera verifier release key, second leg", the lineage (release 1's, from release 2), the algorithm
SLH-DSA-SHA2-256s and the fingerprint (A14 R5a). The NEXT fingerprint is not published there (it is in the
statement). **From the moment the first update is submitted, whether or not it shows yet, this is state P: the SLH
and NEXT keys and all four sticks are kept as stored, from here on, whatever happens.** In P the two channel entries
are the only things published.
*If a submission fails or a channel shows a wrong value:* retry or correct that channel (a correction goes beside the
wrong value, dated, never in place of it), photograph it, and stay in step 2. Step 2 is complete, and state K
begins, only when **both** channels show the photographed fingerprint, each photographed with its date and time:
ORCID ________ Zenodo ________ .

**Step 3, C: the records (the owner), only in state K.** Six records, each committed to the repository. The repository's
post-commit hook writes an OpenTimestamps proof for each commit as `timestamps/<commit id>.ots`; that file existing
with its id file `timestamps/<commit id>`, in a commit of their own; the proof check below is the stamp evidence
required here (Bitcoin anchoring comes later and is not required at this step):
1. the statement: `reanchor-statement.txt` and `reanchor-statement.txt.slhdsa.sig`, in `docs/releases/v1-2/`;
2. the session record: `record.txt`, in `docs/releases/v1-2/`;
3. the SLH public key: `docs/releases/v1-2/release-slhdsa-<SLH fingerprint>.pub.der`, the DER bytes from OUT;
4. the dated **bootstrap record for the second leg** (A14 R5a), `docs/releases/v1-2/BOOTSTRAP-RECORD-second-leg.md`:
   the P-256 fingerprint `CADC…035E` and the SLH fingerprint, both in full (a reader takes both from here), the DER key (hex), the policy
   "from release 2, both keys required", release 1's bootstrap record by hash, the statement and its signature by
   hash, and the two channel entries with their dates;
5. the custody record, `docs/ceremony/CUSTODY-RECORD-release-key.md`, updated: the SLH key, its two copies and
   their LUKS UUIDs, the NEXT key's fingerprint and
   copies, A14.2 item 5's exposure word for word, both channels with their dates;
6. the evidence record, `docs/releases/v1-2/evidence/production-signing-<date>.md`: every photograph indexed by
   step, each copy's restore and inventory result, the A14.3 evidence of A5, and the channel photographs of step 2.

These six are published as they are committed; the release files are not. *If a record is wrong or cannot be
committed:* correct it in a new commit (the wrong one stays in history) and stay in step 3. **The proof check, for
each commit `<id>` that carries a record** (`<dir>` is `timestamps` or, once upgraded, `timestamps/anchored`):
```
git show HEAD:<dir>/<id>
```
```
git show HEAD:<dir>/<id> | sha256sum
```
```
git show HEAD:<dir>/<id>.ots > /tmp/p.ots && .venv/bin/ots info /tmp/p.ots | head -1
```
Want: each command succeeds, which means both files are in the committed tree at `HEAD`, not merely staged or on
disk; the first prints exactly `<id>`; and `File sha256 hash:` equals the `sha256sum` line, so the committed proof
is over that commit's id. (Codex sheets r7: read from `HEAD`, not the working tree.) *If any part fails:* stamp the id file
again (`.venv/bin/ots stamp <dir>/<id>`), commit both files, run the check again; stay in step 3. Bitcoin anchoring
is not required at this step. Step 3 is complete when all six records are committed and every one of their commits
passes the proof check: **[WRITE]** C complete, commits ________ , date ________ .

**Step 4, D: final acceptance (the owner), only after step 3 is complete.** Run `first-accept.sh` with the
fingerprints read from ORCID, from Zenodo and from the bootstrap record (record 4), on the NUC's build of the archive
(equal to `<FILL: archive>`) and the signature files from OUT. It must print `ACCEPTED`.
At the same step, freeze the two texts R will publish besides the signed files: the relying-party guide and the
service page text (made from its reviewed template: `python3 scripts/make-release2-page.py fill <SLH fingerprint> docs/releases/v1-2/service-page.html`), as files on the NUC, committed. **[WRITE]** their SHA-256, first and last 8, and **[PHOTO]** the
full values: guide ________ … ________ page ________ … ________ . R publishes exactly these bytes.
*If it stops (`STOP:`, exit 3) because the three sources disagree, and the one that differs is shown, by comparison
with the photographs, to be a channel or record 4 while every signed file still hashes as at A1:* correct it, then
go through the steps again from there: **a channel** — step 2's correction rule until both channels show the
photographed value again (state K, re-photographed and dated), then step 3 again: records 4, 5 and 6 updated in
new commits with the correction and its date, each passing the proof check, C complete written again; **record 4** —
step 3's rule, then C complete again. Then repeat step 4. **Any other refusal of
step 4** (`REFUSED:` or `ERROR:`, a disagreement that cannot be traced to one channel or record, a signed file that
no longer hashes as at A1): **halt** (below).

**Step 5, R: release (the owner), only after step 4 printed `ACCEPTED`.** First stamp the accepted archive
(`.venv/bin/ots stamp`) and commit the proof as `docs/releases/v1-2/published/tessera-verifier-v1-2.parts.ots`. It is pending until
Bitcoin confirms it: upgrade it, check it, and commit it again within a few days. Then publish, as GitHub release `verifier-v1-2`, the
archive the NUC built, its two signatures, the P-256 public key file `release-CADC96CF002355F8E83FE97FAFF80961D825035E.pub.asc`
(`<FILL: release.pub.asc>`), and the guide and page text frozen at step 4, and point to the SLH public key already published as
record 3 (it is not published again). Nothing is released without the six records of step 3. Release begins when
the first of these is made public. Then **download every published file** into a new directory and check it:
the archive and signatures equal by SHA-256 to those step 4 accepted, the guide and page text equal to the hashes
frozen at step 4, and `first-accept.sh`, run as in step 4 on the downloaded archive and signatures, prints
`ACCEPTED`. **[WRITE]** downloaded copies equal and ACCEPTED: yes / no ____ , date ________ .
*If publishing is interrupted or one part fails* (an upload, the guide, the page), and the accepted files and the
frozen texts are intact: complete it with exactly those bytes, and repeat the download check until it passes. This
rule covers only publication failures with intact accepted material. If a published file differs from its accepted
or frozen version and cannot be replaced by it, or the downloaded copies are not `ACCEPTED`: **halt** (below). The
general rules still apply after release begins: a stick, key or custody failure, or a suspected compromise, follows
the halt or A14's loss-or-compromise rule as below.

**Halt, from state P on.** Steward's decision (2026-12-15): there is no re-signing in this ceremony. Any failure
after step 2 has begun that its step's rule above does not correct (the signed files cannot be used, a signature or
OUT is lost, step 4 refuses for any other reason, an SLH or NEXT stick fails) means: **keep the SLH and NEXT keys and
all four sticks exactly as stored, withhold release 2, and halt releases** until a separate re-signing ceremony is
written, reviewed and rehearsed keylessly. Nothing is improvised at the table. What the halt costs: no release 2
until then; release 1 remains exactly as it was, with its own acquisition procedure; issuance and receipt
verification are unaffected. **If either key, YubiKey B's or the SLH key, is lost, unusable or
suspected compromised** (for the SLH key, lost or unusable means both copies): Amendment 14's rule (A14.2 item 4) controls instead, at any
point in this sheet: no release under the other key alone, new releases stop, and recovery is only a new lineage with **both** keys new,
which needs its own sheet and amendment. Nobody can waive that at the table or afterwards. For YubiKey B this holds from the first line of
Part 0. The SLH key becomes the release key's second leg in state P; before that it is a candidate, and discarding it with its session is not a
loss. A PIN refused once is not a loss either: stop as 2.16 says, and the steward finds out why before any new sitting.
**A halt after release has begun** cannot withhold what is already public: it means stop all further publication, and record exactly what is public (each file, its URL, its SHA-256, the time) in a new commit.
