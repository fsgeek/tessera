---
geometry: margin=0.75in
header-includes:
  - \usepackage{fvextra}
  - \fvset{breaklines=true,breakanywhere=true}
  - \usepackage{xurl}
  - \setlength{\emergencystretch}{3em}
  - \sloppy
---

# DRY RUN: verifier release 2, throwaway keys only: operator sheet

Sheet revision r9 (2026-12-23).

**DRY RUN. Throwaway keys. Nothing made today is a release, a key or a statement of Tessera's. YubiKey B is not
used and is not brought to the table.**

This is the production sitting's sheet, step for step and in the same order, with three differences: the offline
session starts with `start dryrun`; a throwaway P-256 key made in memory stands in for YubiKey B; and every stick
name begins `DRY-`, and every file written to DRY-OUT begins `DRYRUN-`. It checks the Tails image (OpenSSL 3.5 or
later with SLH-DSA), SLH-DSA key generation, two encrypted copies of each key and a restore from each, the inventory
of all four, the NEXT key, the re-anchoring statement and both signatures; then the owner runs the published first
acceptance and `acquire` on what you made (Part 3). It is also where you **read and approve release 2's change
list** on the Pangolin's screen; the production sitting compares against what you approve here (A14.3: a rehearsal
on the exact live-boot image). The one production branch it cannot rehearse is YubiKey B itself (its code is
release 1's, used on 2026-11-29).

**Time:** Part 0 (gazelle) about 30 minutes; Part 1 about 60, plus about 2 hours reading the change list; Part 2
about 2 hours; Part 3 (the owner, on the NUC) about 15 minutes.

**This printout** is a `.filled.md` file written by `docs/ceremony/release-v1-2-values.sh` from the source commit
below; it computes every value, and nothing on it was typed by hand.

**Keep this sheet outside the release tree.** Checking out the source commit rewinds the repository's copy of this
file. Part 1 copies it to `~/sheet.md` before the checkout; copy and paste only from that copy, after comparing it
with this printout.

## Names used on this sheet

| Name | What it is |
|---|---|
| **gazelle** (hostname `pop-os`) | Part 0 only: two network checks over a direct connection. Signs nothing, holds no key. |
| **the Pangolin** | Parts 1 and 2, always booted from the Tails stick. Never called "laptop" here. |
| **the NUC** (`wam-nuc`) | the owner's machine; Part 3. DRY-OUT goes there. No other stick from today enters it. |
| throwaway P-256 key | made in memory by the script in Part 2; stands in for YubiKey B (`CADC 96CF 0023 55F8 E83F E97F AFF8 0961 D825 035E`) |
| **SLH key** (throwaway) | stands in for the SLH-DSA-SHA2-256s release key, second leg. On DRY-SLH-1, DRY-SLH-2. |
| **NEXT key** (throwaway) | stands in for the pre-committed next SLH-DSA release key. On DRY-NEXT-1, DRY-NEXT-2. |
| fingerprint (SLH, NEXT) | the SHA-256 of the key's DER public key, 64 lowercase hex characters |

| Item | What | Rule |
|---|---|---|
| DRY-INPUT | a stick never in the NUC or any everyday computer; tape marked DRY | written only in Part 1 |
| DRY-OUT | a stick never in any computer before; tape marked DRY | written at the end of Part 2; goes to the owner |
| DRY-SLH-1, DRY-SLH-2, DRY-NEXT-1, DRY-NEXT-2 | four sticks, tape marked DRY and labelled by hand | throwaway keys, LUKS2; reformatted after Part 3 and never used at the production sitting |
| two passphrases | throwaway ones for today, **not** the ones you will use at production | never photographed |
| Paper | your 2026-11-10 ceremony record | for the fingerprint check |

**Two places on the table, marked on paper:** **NEW** (the four unused key sticks, DRY-OUT) and **DONE** (every key
stick once it has been written). A stick goes from NEW to DONE after its `copy` step and never goes back: format only
sticks taken from NEW.

Every command is on its own line: type one, press Enter, read the result, then the next. **[PHOTO]** = photograph
the screen; every hex value is photographed. **[WRITE]** = write on this sheet: only decisions, times, short
identifiers, and the first and last 8 characters of a value (**for those, a readable photograph is enough**). Hashes are shown in groups of 8. Keep every
photograph: the evidence record indexes them by step number.

**Stop rule, all parts:** if anything differs from what is written here: stop, **[PHOTO]**, write it in the part's
deviation log. In the dry run you may then continue if the owner can tell you why and the cause is written down;
every difference is a finding to fix before production.

Values (each must equal what you see, in full; each step repeats the one it needs):

| Name | Value |
|---|---|
| source commit | `<FILL: source commit, groups>` |
| sheet commit (this sheet's text) | `<FILL: sheet commit>` |
| baseline commit (release 1's source) | `88c0b4ff 4a60c338 d2612315 50530e49 4b2fe05b` |
| archive `tessera-verifier-v1-2.parts` | `<FILL: archive>` |
| `release_tool.py` | `<FILL: release_tool.py>` |
| `sign-release.sh` | `<FILL: sign-release.sh>` |
| `first-accept.sh` | `<FILL: first-accept.sh>` |
| `reanchor-template.txt` (DRY-INPUT's `reanchor.txt`) | `<FILL: reanchor-template.txt>` |
| release public key file | `<FILL: release.pub.asc>` |
| change list, last line | `<FILL: DIFF line>` |
| change list, whole file `/tmp/diff.txt` | `<FILL: change list>` |
| release key fingerprint (YubiKey B; only compared today) | `CADC 96CF 0023 55F8 E83F E97F AFF8 0961 D825 035E` |
| repository root fingerprint (YubiKey A) | `6BDA 2155 9F18 D5DB 8E13 12C3 6321 0B5F F92A D30A` |

## Part 0: two network checks, on gazelle (DRY RUN)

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
and mempool.space`, then `SOURCES PASS: 2 KSKs and <FILL: pin count> pins equal their public sources.` **[PHOTO]**
**[WRITE]** how long it took: ________

Deviations (what, when, why, what was restored): ____________________________________________________________

## Part 1: check, build, read, decide (the Pangolin, a Tails boot, network ON) (DRY RUN)

Welcome Screen: **set an administration password**; do not unlock Persistent Storage. If Tails offers an upgrade,
decline it, and **[WRITE]** that it did: ________ . Connect to Tor. No stick inserted. Open a terminal and maximize
its window.
```
git clone https://github.com/fsgeek/tessera.git
```
```
git -C tessera show <FILL: sheet commit>:docs/ceremony/release-v1-2-DRYRUN-SHEET.md > ~/sheet.md
```
(`~/sheet.md` is the unfilled sheet: it shows a FILL mark where this printout shows values. Paste only commands that
have no FILL mark; type the others.)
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

**Platform check:**
```
bash docs/ceremony/sign-release.sh platform service/verifier/release/release_tool.py
```
Want: the `Tails:` line; `image: sha256 …` (eight groups: every file in `/usr/lib/live/mount/medium/live`, that is the
kernel, initrd and root filesystem); `gpgv: none (expected on Tails; …)`; the two `openssl:`
lines; `SLH-DSA-SHA2-256s: a throwaway key generated, signed (29792 bytes), verified, refused a changed message;
destroyed`; `==> PASS: platform.` **[PHOTO]** **[WRITE]** the version on the `Tails:` line (the photograph keeps its commit): __________
and the image's first 8 ________ last 8 ________ ; the **[PHOTO]** keeps all 64 characters, which the production
sitting compares in full. The production sitting must show the same image: do not upgrade
this Tails stick until then.

**The change list.**
```
python3 service/verifier/release/release_tool.py diff --repo . --base 88c0b4ff4a60c338d261231550530e494b2fe05b --commit HEAD --release 2 --out /tmp/diff.txt
```
Want one line: `<FILL: DIFF line>`.
```
sha256sum /tmp/diff.txt
```
Want: `<FILL: change list>`. **[PHOTO]** **[WRITE]** first 8 ________ last 8 ________ (the production sitting
compares against these if the source commit does not change).
```
grep -E '  (service/verifier/release/release_tool.py|service/verifier/release/first-accept.sh|docs/ceremony/sign-release.sh)$' /tmp/diff.txt
```
Want three lines whose hashes equal `<FILL: release_tool.py>`, `<FILL: first-accept.sh>` and `<FILL: sign-release.sh>`.

**Read the change.** The release tool writes the change list, including its own text, so read the three programs
from the files themselves:
```
less service/verifier/release/release_tool.py docs/ceremony/sign-release.sh service/verifier/release/first-accept.sh
```
(Space: next page; `b`: back; `:n`: the next file; `q`: quit.) Then the whole change list:
```
less /tmp/diff.txt
```
It lists every file that enters the archive, each with its SHA-256, and prints in full each one added or changed
since release 1's source commit. **[WRITE]** I approve the change list as read on this screen, whole-file digest as
photographed above: yes / no ____ .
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
Want exactly these lines (the pins: one run per line, as printed here). **[PHOTO]** each screen.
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
Want: one `pub nistp256 2026-11-10 [SC]` line, `CADC96CF002355F8E83FE97FAFF80961D825035E`,
`uid Tessera release key <tessera@wamason.com>`, and no `sub` line.

**The statement.** Read it whole. Offline, the script fills in exactly three marks: `@KIND@` (today: `DRY RUN,
THROWAWAY KEYS, NOT A TESSERA STATEMENT`), `@SLH@` and `@NEXT@` (today's throwaway fingerprints).
```
cat docs/releases/v1-2/reanchor-template.txt
```
**[PHOTO]** **[WRITE]** anything in it you would change before production: ____________________________________

**The fingerprint check.** In Tor Browser open `https://orcid.org/0000-0002-0651-5019`. In the Biography, the
release key must read `CADC 96CF 0023 55F8 E83F E97F AFF8 0961 D825 035E` and the repository root
`6BDA 2155 9F18 D5DB 8E13 12C3 6321 0B5F F92A D30A`, as on your paper ceremony record. **[WRITE]** ORCID = paper =
sheet: yes / no ____ .

**Your decision (practice).** **[WRITE]** every Want above held: yes / no ____ , time ________

Insert DRY-INPUT only now.
```
sudo lsblk -o NAME,TRAN,SIZE,LABEL,UUID
```
In *Disks*: the stick → *Format Disk* → `+` → *For use with all systems (FAT)*, volume name `DRY-INPUT`. Open it in
*Files*. Then again:
```
sudo lsblk -o NAME,TRAN,SIZE,LABEL,UUID
```
**[PHOTO]** **[WRITE]** DRY-INPUT's UUID (like `A1B2-C3D4`): ______________
```
cp /tmp/out/tessera-verifier-v1-2.parts service/verifier/release/release_tool.py docs/ceremony/sign-release.sh /media/amnesia/DRY-INPUT/
```
```
cp docs/ceremony/keys/release-CADC96CF002355F8E83FE97FAFF80961D825035E.pub.asc /media/amnesia/DRY-INPUT/release.pub.asc
```
```
cp docs/releases/v1-2/reanchor-template.txt /media/amnesia/DRY-INPUT/reanchor.txt
```
```
sha256sum /media/amnesia/DRY-INPUT/*
```
Want exactly five lines, one per file (in any order): `reanchor.txt` `<FILL: reanchor-template.txt>`;
`release.pub.asc` `<FILL: release.pub.asc>`; `release_tool.py` `<FILL: release_tool.py>`; `sign-release.sh`
`<FILL: sign-release.sh>`; `tessera-verifier-v1-2.parts` `<FILL: archive>`. **[PHOTO]** Eject DRY-INPUT; remove
it; shut down.

Deviations (what, when, why, what was restored): ____________________________________________________________

## Part 2: keys, statement, signatures (the Pangolin, a new Tails boot, network OFF) (DRY RUN)

**Everything in this part is typed by hand** from this printout. Six sticks pass through, **one at a time**. Each
step checks that no other stick is open in *Files* and no other encrypted volume is unlocked; sudo wants the administration password:
once in 2.1, twice at the start of 2.3, and then not again unless four hours pass without a
step, **as long as you stay in the same terminal tab**.

**What this session can do (A14.2 item 5, accepted for V1; the custody record states it):** while the SLH key
is in memory, this machine can read it; while YubiKey B is inserted and unlocked, it can have the card sign bytes of
its choosing. A compromised signing host could therefore take both signatures at one sitting. The live boot and the
offline session mitigate that; they do not eliminate it. At production, YubiKey B goes in only when the
script asks, and out as soon as it says. Today a throwaway key stands in for it.

Welcome Screen: **set an administration password**; do not unlock Persistent Storage; **Offline Mode**. Insert
DRY-INPUT only. Open a terminal and maximize its window.

**2.1**
```
sudo lsblk -o NAME,TRAN,SIZE,LABEL,UUID,MOUNTPOINTS
```
Want: DRY-INPUT's UUID equal to the one you wrote in Part 1; every mount point is on a stick
(a disk whose TRAN is `usb`, or a partition listed under one). Two exceptions are normal: `loop0`, Tails' own system image,
and `zram0`, swap in memory. The internal disk (`nvme…`) shows none. **[PHOTO]** Open DRY-INPUT in *Files*.

**2.2**
```
cp /media/amnesia/DRY-INPUT/sign-release.sh /tmp/s.sh
```
```
sha256sum /tmp/s.sh
```
Want: `<FILL: sign-release.sh>`.

**If any step prints `==> FAIL`:** **[PHOTO]**, write it in the deviation log, tell the owner.

**2.3 Start.**
```
bash /tmp/s.sh start dryrun
```
It asks for the administration password twice, then: the four values (`tessera-verifier-v1-2.parts` `<FILL: archive>`; `release_tool.py`
`<FILL: release_tool.py>`; `release.pub.asc` `<FILL: release.pub.asc>`; `reanchor.txt`
`<FILL: reanchor-template.txt>`), type `yes`; `DRY-INPUT: DRY-INPUT <UUID> vfat`, the UUID you wrote, type `yes`;
eject DRY-INPUT, remove it, press Enter. Then `INSPECT PASS: PRODUCTION release 2, <FILL: parts> parts, successor
None, R2 bindings hold.`; `key file holds exactly the key CADC 96CF 0023 55F8 E83F E97F AFF8 0961 D825 035E`;
`<FILL: template line>`; the platform lines, `Tails:` and `image:` equal to Part 1's; `==> PASS: start (dryrun).
Archive <FILL: archive>`. **[PHOTO]**

**2.4 The SLH key (throwaway).**
```
bash /tmp/s.sh keygen SLH
```
Want: `SLH key fingerprint …`, eight groups; `==> PASS: keygen SLH.` **[PHOTO]**
**[WRITE]** first 8 ________ last 8 ________

**2.5 DRY-SLH-1.** Take DRY-SLH-1 from NEW and insert it. In *Disks*: it → *Format Disk* → `+` → *Internal disk for
use with Linux systems only (Ext4)*, volume name `DRY-SLH-1`, **Password protect volume (LUKS)**, today's throwaway
SLH passphrase. Open it in *Files*.
```
bash /tmp/s.sh copy SLH-1
```
(Type `SLH-1`, as at production; the script adds `DRY-`.) Want: `type: LUKS2`, a `cipher:` line, `key.pem`,
`key.pub.der`, `fingerprint.txt`, `DRY-SLH-1 LUKS UUID: …`, `==> PASS: copy DRY-SLH-1.` **[PHOTO]** Eject; remove;
put it in **DONE**.

**2.6 DRY-SLH-2.** The same with DRY-SLH-2 from NEW, volume name `DRY-SLH-2`, the same passphrase.
```
bash /tmp/s.sh copy SLH-2
```
Want: as 2.5, with `DRY-SLH-2`. **[PHOTO]** Eject; remove; **DONE**.

**How every restore goes (2.7, 2.8, 2.12, 2.13, and each stick in 2.14):** insert the stick but **do not unlock
it**; if a passphrase window opens by itself, press *Cancel*. Run the step. It must say `<stick> is inserted and
LOCKED (LUKS UUID …)`. Only then unlock it in *Files*, typing the passphrase, and choose *Forget password
immediately*; press Enter. Want `unlocked by you just now, mounted read-only`, the fingerprint, and
`test signature: 29792 bytes, openssl: Signature Verified Successfully`. When it says so, eject the stick, remove
it, put it back in **DONE**, press Enter.

**2.7 Restore DRY-SLH-1.** **First, on purpose, the wrong way:** insert DRY-SLH-1 and unlock it in *Files* at once,
then run the step:
```
bash /tmp/s.sh restore SLH-1
```
Want a `==> FAIL:` line saying a volume is mounted: the script refuses a restore from a stick that was not locked
when the step began. **[PHOTO]** **Second wrong way:** in *Disks*, select it and **unmount it only** (the square
button), leaving it unlocked; run the same command again. Want `==> FAIL: an encrypted volume is unlocked …`: an
unmounted but unlocked stick is not a locked one. **[PHOTO]** **[WRITE]** did *Disks* show a separate lock button,
and did *Files* offer *Forget password immediately*? ________ . Now lock it (the lock button in *Disks*) and run the
same command a third time, the right way:
```
bash /tmp/s.sh restore SLH-1
```
Want: `DRY-SLH-1 is inserted and LOCKED`; after you unlock it, the fingerprint of 2.4; `Signature Verified
Successfully`; `==> PASS: restore DRY-SLH-1`. **[PHOTO]** both screens.

**2.8 Restore DRY-SLH-2** (as every restore goes).
```
bash /tmp/s.sh restore SLH-2
```
Want: `DRY-SLH-2 is inserted and LOCKED`; after you unlock it, the fingerprint of 2.4; `Signature Verified
Successfully`; `==> PASS: restore DRY-SLH-2` (as in 2.7's third, right-way run). **[PHOTO]**

**2.9 The NEXT key (throwaway).**
```
bash /tmp/s.sh keygen NEXT
```
Want: `NEXT key fingerprint …`, different from the SLH key's; `==> PASS: keygen NEXT.` **[PHOTO]**
**[WRITE]** first 8 ________ last 8 ________

**2.10 DRY-NEXT-1.** As 2.5, with DRY-NEXT-1 from NEW, volume name `DRY-NEXT-1`, today's throwaway NEXT passphrase
(not the SLH one).
```
bash /tmp/s.sh copy NEXT-1
```
Want: `type: LUKS2`, `DRY-NEXT-1 LUKS UUID: …`, `==> PASS: copy DRY-NEXT-1.` **[PHOTO]** Eject; remove; **DONE**.

**2.11 DRY-NEXT-2.** The same with DRY-NEXT-2, volume name `DRY-NEXT-2`.
```
bash /tmp/s.sh copy NEXT-2
```
Want: as 2.10, with `DRY-NEXT-2`. **[PHOTO]** Eject; remove; **DONE**.

**2.12 Restore DRY-NEXT-1.** Insert DRY-NEXT-1 from DONE, **do not unlock it**, run the step, unlock it when it says
LOCKED (NEXT passphrase).
```
bash /tmp/s.sh restore NEXT-1
```
Want: `DRY-NEXT-1 is inserted and LOCKED`; the NEXT fingerprint of 2.9; `Signature Verified Successfully`;
`==> PASS: restore DRY-NEXT-1`. **[PHOTO]**

**2.13 Restore DRY-NEXT-2.** The same with DRY-NEXT-2.
```
bash /tmp/s.sh restore NEXT-2
```
Want: as 2.12, with `DRY-NEXT-2`, and also `The NEXT key's file is removed from this session's working directory.`
**[PHOTO]**

**2.14 Inventory: all four copies once more.**
```
bash /tmp/s.sh inventory
```
It asks for DRY-SLH-1, DRY-SLH-2, DRY-NEXT-1, DRY-NEXT-2 in turn, each from DONE, each as every restore goes. Want
for each: `LOCKED`, then the fingerprint of 2.4 or 2.9 and `Signature Verified Successfully`; at the end
`All four copies are present, …` and `==> PASS: inventory`. **[PHOTO]** each stick's screen.
**[WRITE]** how long the inventory took: ________

**2.15 The re-anchoring statement.**
```
bash /tmp/s.sh statement
```
Want: the text you read in Part 1, with `DRY RUN, THROWAWAY KEYS, NOT A TESSERA STATEMENT` on line 2 and today's two
fingerprints. **[PHOTO]** the whole statement. Type `yes`. Then the statement and signature hashes,
`signature 29792 bytes; openssl: Signature Verified Successfully`, `==> PASS: statement`. **[PHOTO]**
**[WRITE]** how many screens the statement took, and anything hard to read: ________________________________

**2.16 Sign with both throwaway keys.**
```
bash /tmp/s.sh sign
```
Want `Dry run: a throwaway P-256 key in memory stands in for YubiKey B.` and `throwaway key <40 hex>`, not
`CADC…`. It asks: the archive `<FILL: archive>`; type `yes`. No PIN, no touch. Then:
`P-256 RULE O PASS, signer <the throwaway key>`; `P-256 VERIFIED by gpg (exit 0) with a keyring holding only that
key`; `SLH-DSA openssl: Signature Verified Successfully`; `SLH-DSA R3a PASS: 29792 bytes, key hashes to the
fingerprint, verified`; the archive and the two signature hashes; `==> PASS: sign.` **[PHOTO]** **[WRITE]** how long
the signing took: ________

**2.17 DRY-OUT.** Take DRY-OUT from NEW and insert it. In *Disks*: *Format Disk* → `+` → FAT, volume name
`DRY-OUT`. Open it in *Files*.
```
bash /tmp/s.sh out
```
Want `DRY-OUT: DRY-OUT <UUID> vfat`, a UUID different from DRY-INPUT's; type `yes`. Then exactly seven hash lines,
every name beginning `DRYRUN-`: `p256.pub.pgp`, `reanchor-statement.txt`, `reanchor-statement.txt.slhdsa.sig`,
`record.txt`, `release-slhdsa-<SLH fingerprint>.pub.der`, `tessera-verifier-v1-2.parts.sig`,
`tessera-verifier-v1-2.parts.slhdsa.sig`; `==> PASS: out (dryrun). Now your own check …`. **[PHOTO]**

**2.18 Your own check** (typed):
```
ls -la /media/amnesia/DRY-OUT
```
Want: the seven names above and nothing else.
```
grep -l PRIVATE /media/amnesia/DRY-OUT/*
```
Want: no output. **[PHOTO]** If either differs: write QUARANTINE on DRY-OUT and tell the owner.
Once `out` has started, any other ending (power lost, a crash, Ctrl-C) also means QUARANTINE: the script
writes `DRYRUN-INCOMPLETE` on DRY-OUT first and removes it last.

**2.19** Shut down. Remove DRY-OUT once the screen is dark. **End time:** ________

Deviations (what, when, why, what was restored): ____________________________________________________________

## Part 3: first acceptance and acquire on the result (the owner, on the NUC) (DRY RUN)

In a clone at the source commit, on the NUC. Mount DRY-OUT read-only and noexec at `/mnt/dry` first; a DRY-OUT
holding `DRYRUN-INCOMPLETE` is quarantined (stop). `P` and `H`
are typed by the owner from the author's photographs of 2.16 (the throwaway key) and 2.4, then compared with
`/mnt/dry/DRYRUN-record.txt`. `G` is the qualified upstream 2.4.4 `gpgv` (its `9/9 match` vector run recorded
first). Every command's output goes into `docs/releases/v1-2/evidence/dry-run-<date>.md`.
```
python3 service/verifier/release/release_tool.py build --repo . --commit HEAD --release 2 --out /tmp/out
```
Want: `BUILT tessera-verifier-v1-2.parts  sha256 <FILL: archive>`.
```
A=/tmp/out/tessera-verifier-v1-2.parts; O=/mnt/dry/DRYRUN-; FA=service/verifier/release/first-accept.sh
P=<40 hex, from the photograph of 2.16>; H=<64 hex, from the photograph of 2.4>; G=<path of the qualified gpgv>
C=CADC96CF002355F8E83FE97FAFF80961D825035E; CK=docs/ceremony/keys/release-$C.pub.asc
```
1. First acceptance, as a relying party would (all three sources of each fingerprint given the photographed values):
```
bash $FA --archive $A --sig ${O}tessera-verifier-v1-2.parts.sig --key ${O}p256.pub.pgp --slh-sig ${O}tessera-verifier-v1-2.parts.slhdsa.sig --slh-key ${O}release-slhdsa-$H.pub.der --p256-orcid $P --p256-zenodo $P --p256-bootstrap $P --slh-orcid $H --slh-zenodo $H --slh-bootstrap $H --gpgv $G
```
Want exit 0 and `ACCEPTED: both signatures verify over <the archive, 64 hex>`.

2. `acquire`:
```
python3 service/verifier/release/release_tool.py acquire $A ${O}tessera-verifier-v1-2.parts.sig --fingerprint $P --key ${O}p256.pub.pgp --slh-sig ${O}tessera-verifier-v1-2.parts.slhdsa.sig --slh-key ${O}release-slhdsa-$H.pub.der --slh-fingerprint $H --gpgv $G
```
Want `ACQUIRED PRODUCTION release 2, sha256 <FILL: archive>; not unpacked (no --out)`.

3. The production fingerprint refuses the dry run (A10 row 36's counterpart):
```
python3 service/verifier/release/release_tool.py acquire $A ${O}tessera-verifier-v1-2.parts.sig --fingerprint $C --key $CK --slh-sig ${O}tessera-verifier-v1-2.parts.slhdsa.sig --slh-key ${O}release-slhdsa-$H.pub.der --slh-fingerprint $H --gpgv $G --out /tmp/acq-dry
```
Want exit 1, `REFUSED: RELEASE_SIG: signed by <P>, not by the authenticated key CADC96CF002355F8E83FE97FAFF80961D825035E`,
and no `/tmp/acq-dry` (`ls -d /tmp/acq-dry` fails).
```
bash $FA --archive $A --sig ${O}tessera-verifier-v1-2.parts.sig --key $CK --slh-sig ${O}tessera-verifier-v1-2.parts.slhdsa.sig --slh-key ${O}release-slhdsa-$H.pub.der --p256-orcid $C --p256-zenodo $C --p256-bootstrap $C --slh-orcid $H --slh-zenodo $H --slh-bootstrap $H --gpgv $G
```
Want exit 1, `REFUSED: RELEASE_SIG: signed by <P>, …`.

4. Disagreeing channels stop (`H2` is `H` with its first digit changed):
```
H2=$(echo $H | sed 's/^0/1/;t;s/^./0/')
```
```
bash $FA --archive $A --sig ${O}tessera-verifier-v1-2.parts.sig --key ${O}p256.pub.pgp --slh-sig ${O}tessera-verifier-v1-2.parts.slhdsa.sig --slh-key ${O}release-slhdsa-$H.pub.der --p256-orcid $P --p256-zenodo $P --p256-bootstrap $P --slh-orcid $H --slh-zenodo $H2 --slh-bootstrap $H --gpgv $G
```
Want exit 3, `STOP: the SLH-DSA fingerprints disagree (orcid vs zenodo)`.

5. The statement:
```
openssl pkeyutl -verify -pubin -keyform DER -inkey ${O}release-slhdsa-$H.pub.der -rawin -in ${O}reanchor-statement.txt -sigfile ${O}reanchor-statement.txt.slhdsa.sig
```
Want `Signature Verified Successfully`.
```
sed -n 2p ${O}reanchor-statement.txt
```
Want `DRY RUN, THROWAWAY KEYS, NOT A TESSERA STATEMENT`.

Deviations (what, when, why, what was restored): ____________________________________________________________

## After the dry run

- DRY-SLH-1, DRY-SLH-2, DRY-NEXT-1, DRY-NEXT-2 are reformatted (or destroyed) after Part 3  and never brought to the
  production sitting. DRY-OUT and DRY-INPUT likewise. Nothing named `DRYRUN-` is ever published.
- Every deviation and every **[WRITE]** comment above goes to the owner, who fixes the sheet or the script before
  production. A fix that changes a file in the repository changes the source commit; the production sheet then has
  you read, with git, every change to the three programs since today, and approve the new change list.
- The `Tails:` line and image you wrote are the production sitting's image. Do not upgrade this Tails stick. If
  Tails must change before production, tell the owner: Parts 1 and 2 of this dry run are repeated on the new image
  first.
