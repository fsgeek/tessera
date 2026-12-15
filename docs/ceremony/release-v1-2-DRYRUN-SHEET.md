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

**DRY RUN. Throwaway keys. Nothing made today is a release, a key or a statement of Tessera's. YubiKey B is not
used and is not brought to the table.**

This is the production sitting's sheet, step for step and in the same order, with three differences: the offline
session starts with `start dryrun`; a throwaway P-256 key made in memory stands in for YubiKey B; and every stick
name begins `DRY-`, and every file written to DRY-OUT begins `DRYRUN-`. It checks the Tails image (OpenSSL 3.5 or
later with SLH-DSA), SLH-DSA key generation, two encrypted copies of each key and a restore from each, the NEXT key,
the re-anchoring statement and both signatures; then the owner runs the published first acceptance and `acquire`
on what you made (Part 3). It is also where you **read and approve release 2's change list** on the Pangolin's
screen; the production sitting compares against what you approve here (A14.3: a rehearsal on the exact live-boot
image).

**Time:** Part 0 (gazelle) about 30 minutes; Part 1 about 60, plus about 2 hours reading the change list; Part 2
about 90 (six sticks, one at a time); Part 3 (the owner, on the NUC) about 15.

**Keep this sheet outside the release tree.** Checking out the source commit rewinds the repository's copy of this
file. Part 1 copies it to `~/sheet.md` before the checkout; copy and paste only from that copy, after comparing it
with this printout.

## Names used on this sheet

| Name | What it is |
|---|---|
| **gazelle** (hostname `pop-os`) | Part 0 only: two network checks over a direct connection. Signs nothing, holds no key. |
| **the Pangolin** | Parts 1 and 2, always booted from the Tails stick. Never called "laptop" here. |
| **the NUC** (`wam-nuc`) | the owner's machine; Part 3. DRY-OUT goes there. No other stick from today enters it. |
| throwaway P-256 key | made in memory by the script in Part 2; stands in for YubiKey B (`CADC 96CF … D825 035E`) |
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

Every command is on its own line: type one, press Enter, read the result, then the next. **[PHOTO]** = photograph
the screen; every hex value is photographed. **[WRITE]** = write on this sheet: only decisions, times, short
identifiers, and the first and last 8 characters of a value. Hashes are shown in groups of 8.

**Stop rule, all parts:** if anything differs from what is written here: stop, **[PHOTO]**, write it in the part's
deviation log. In the dry run you may then continue if the owner can tell you why and the cause is written down;
every difference is a finding to fix before production.

Values (each must equal what you see, in full; each step repeats the one it needs):

| Name | Value |
|---|---|
| source commit | `<FILL: 40 hex, groups of 8>` |
| baseline commit (release 1's source) | `88c0b4ff 4a60c338 d2612315 50530e49 4b2fe05b` |
| archive `tessera-verifier-v1-2.parts` | `<FILL: groups of 8>` |
| `release_tool.py` | `<FILL>` |
| `sign-release.sh` | `<FILL>` |
| `reanchor-template.txt` (DRY-INPUT's `reanchor.txt`) | `<FILL>` |
| release public key file | `1a817ae3 9f974501 84d85e5c 09bbdc0a 301b18be 65c8c397 5144d3d8 160cf6f3` |
| change list, last line | `<FILL: the whole DIFF line>` |
| change list, whole file `/tmp/diff.txt` | `<FILL>` |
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
git checkout <FILL: source commit, 40 hex>
```
```
sha256sum service/verifier/release/release_tool.py
```
Want: `<FILL: release_tool.py>`.
```
python3 service/verifier/release/release_tool.py baseline --repo . --commit 88c0b4ff4a60c338d261231550530e494b2fe05b --source HEAD
```
Want exactly two lines: `<FILL: the BASELINE PASS line>` and
`  freeze commit 52ee17918c5ed841587d78cb2ca3e8c54c4682d2 is its ancestor.` **[PHOTO]**
```
python3 service/verifier/release/release_tool.py build --repo . --commit HEAD --release 2 --out /tmp/out0
```
Want one line: `BUILT tessera-verifier-v1-2.parts  sha256 <FILL: archive>`.
```
python3 service/verifier/release/release_tool.py sources /tmp/out0/tessera-verifier-v1-2.parts
```
Want exactly 215 lines: 2 `KSK-… digest equals IANA root-anchors.xml`, 212 `height … pin equals blockstream.info
and mempool.space`, then `SOURCES PASS: 2 KSKs and 212 pins equal their public sources.` **[PHOTO]**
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
cp tessera/docs/ceremony/release-v1-2-DRYRUN-SHEET.md ~/sheet.md
```
```
cd tessera
```
```
git checkout <FILL: source commit, 40 hex>
```
```
git rev-parse HEAD
```
Want: `<FILL: source commit, 40 hex>`.
```
sha256sum service/verifier/release/release_tool.py docs/ceremony/sign-release.sh docs/releases/v1-2/reanchor-template.txt
```
Want, in that order: `<FILL: release_tool.py>`, `<FILL: sign-release.sh>`, `<FILL: reanchor-template.txt>`.

**Platform check:**
```
bash docs/ceremony/sign-release.sh platform service/verifier/release/release_tool.py
```
Want: the `Tails:` line; `gpgv: none (expected on Tails; …)`; the two `openssl:` lines; `SLH-DSA-SHA2-256s: a
throwaway key generated, signed (29792 bytes), verified, refused a changed message; destroyed`;
`==> PASS: platform.` **[PHOTO]** **[WRITE]** the `Tails:` line exactly: ______________________________ (the
production sitting must show the same).

**The change list.**
```
python3 service/verifier/release/release_tool.py diff --repo . --base 88c0b4ff4a60c338d261231550530e494b2fe05b --commit HEAD --release 2 --out /tmp/diff.txt
```
Want one line: `<FILL: the whole DIFF line>`.
```
sha256sum /tmp/diff.txt
```
Want: `<FILL: change list, whole file>`. **[PHOTO]** **[WRITE]** first 8 ________ last 8 ________ (the production
sitting compares against these).
```
grep -E '  (service/verifier/release/release_tool.py|docs/ceremony/sign-release.sh)$' /tmp/diff.txt
```
Want two lines whose hashes equal `<FILL: release_tool.py>` and `<FILL: sign-release.sh>`.

**Read the change.** The release tool writes the change list, including its own text, so read the two scripts from
the files themselves:
```
less service/verifier/release/release_tool.py docs/ceremony/sign-release.sh
```
(Space: next page; `b`: back; `:n`: the second file; `q`: quit.) Then the whole change list:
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
spec.bin                      470034 397581f781830b38ce1d07a25867f26d2c025e439cdd2a94e83ee77685d26daf
vectors.bin                  3123748 19ac772a155daf3808727587407a09410572e8291235524b8c36a1ac870bdf3f
preamble.bin                    1205 1eebd4a8c2ac405117ba5c4951f053c92459952194a760993dafea1c8959468f
dependency-manifest.json       41181 20020475a8ef852fbd3d9331b370a3161e925a44cddf83c8f51d26be2ac9e063
catalog.json                     662 aaf4306fed070119022c8486219f5160dc869edaa929f323d962fbb679e27fc2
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
CHECK PASS: grammar, R2 bindings, every part equals its blob at the source commit, catalog = freeze record.
  archive        tessera-verifier-v1-2.parts  sha256 <FILL: archive>
  namespace      PRODUCTION   release 2   successor None
  source commit  <FILL: source commit, 40 hex>
  freeze commit  52ee17918c5ed841587d78cb2ca3e8c54c4682d2   record sha256 05542967 b091424a 614afd38 a32cfb84 7b9b6b3f 0e5a7b71 03b11cd2 2d95575e
  catalog        sha256 aaf4306f ed070119 022c8486 219f5160 dc869eda a929f323 d962fbb6 79e27fc2
  trust file     sha256 1d99ad36 94afe2da 89ea3938 c8a3c561 585ed1a2 15b3d7de c647b76f d0022d46   version 2   as_of 2026-12-14T15:49:22Z
  parts          31
  repository key 6BDA 2155 9F18 D5DB 8E13 12C3 6321 0B5F F92A D30A  from 2026-11-10T19:44:55Z to None
  root KSK       KSK-2017 tag 20326 DS e06d44b8 0b8f1d39 a95c0b0d 7c65d084 58e88040 9bbc6834 57104237 c7f8ec8d
  root KSK       KSK-2024 tag 38696 DS 683d2d0a cb8c9b71 2a1948b2 7f741219 298d0a45 0d612c48 3af444a4 c0fb2b16
  header pins    212 heights in 34 runs, one run per line:
    975705 975706 975707 975708 975709 975710
    976141 976142 976143 976144 976145 976146
    976209 976210 976211 976212 976213 976214
    976283 976284 976285 976286 976287 976288
    976445 976446 976447 976448 976449 976450
    976596 976597 976598 976599 976600 976601
    976735 976736 976737 976738 976739 976740
    976918 976919 976920 976921 976922 976923
    977072 977073 977074 977075 977076 977077
    977216 977217 977218 977219 977220 977221
    977379 977380 977381 977382 977383 977384
    977531 977532 977533 977534 977535 977536
    977690 977691 977692 977693 977694 977695
    977825 977826 977827 977828 977829 977830
    977958 977959 977960 977961 977962 977963
    978078 978079 978080 978081 978082 978083
    978206 978207 978208 978209 978210 978211
    978339 978340 978341 978342 978343 978344
    978481 978482 978483 978484 978485 978486
    978503 978504 978505 978506 978507 978508
    978638 978639 978640 978641 978642 978643
    978770 978771 978772 978773 978774 978775
    978896 978897 978898 978899 978900 978901
    979022 979023 979024 979025 979026 979027
    979177 979178 979179 979180 979181 979182
    979294 979295 979296 979297 979298 979299
    979445 979446 979447 979448 979449 979450
    979470 979471 979472 979473 979474 979475
    979564 979565 979566 979567 979568 979569
    979697 979698 979699 979700 979701 979702
    979731 979732 979733 979734 979735 979736
    979831 979832 979833 979834 979835 979836
    979989 979990 979991 979992 979993 979994 979995 979996 979997 979998 979999
    980149 980150 980151 980152 980153 980154 980155 980156 980157
```
```
sha256sum docs/ceremony/keys/release-CADC96CF002355F8E83FE97FAFF80961D825035E.pub.asc
```
Want: `1a817ae3 9f974501 84d85e5c 09bbdc0a 301b18be 65c8c397 5144d3d8 160cf6f3`.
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

**The fingerprint check.** In Tor Browser open `https://orcid.org/0000-0002-0651-5019`; compare the two keys in the
Biography with your paper ceremony record and the table above. **[WRITE]** ORCID = paper = sheet: yes / no ____ .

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
`release.pub.asc` `1a817ae3 … 160cf6f3`; `release_tool.py` `<FILL: release_tool.py>`; `sign-release.sh`
`<FILL: sign-release.sh>`; `tessera-verifier-v1-2.parts` `<FILL: archive>`. **[PHOTO]** Eject DRY-INPUT; remove
it; shut down.

Deviations (what, when, why, what was restored): ____________________________________________________________

## Part 2: keys, statement, signatures (the Pangolin, a new Tails boot, network OFF) (DRY RUN)

**Everything in this part is typed by hand** from this printout. Six sticks pass through, **one at a time**.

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
Want: DRY-INPUT's UUID equal to the one you wrote in Part 1; no line whose TRAN is not `usb` shows a mount point.
**[PHOTO]** Open DRY-INPUT in *Files*.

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
It asks: the four values (`tessera-verifier-v1-2.parts` `<FILL: archive>`; `release_tool.py`
`<FILL: release_tool.py>`; `release.pub.asc` `1a817ae3 9f974501 84d85e5c 09bbdc0a 301b18be 65c8c397 5144d3d8
160cf6f3`; `reanchor.txt` `<FILL: reanchor-template.txt>`), type `yes`; `DRY-INPUT: DRY-INPUT <UUID> vfat`, the
UUID you wrote, type `yes`; eject DRY-INPUT, remove it, press Enter. Then `INSPECT PASS: PRODUCTION release 2, 31
parts, successor None, R2 bindings hold.`; `key file holds exactly the key CADC 96CF 0023 55F8 E83F E97F AFF8 0961
D825 035E`; `<FILL: the template line, "ASCII, n lines, …">`; the platform lines; `==> PASS: start (dryrun). Archive
<FILL: archive>`. **[PHOTO]**

**2.4 The SLH key (throwaway).**
```
bash /tmp/s.sh keygen SLH
```
Want: `SLH key fingerprint …`, eight groups; `==> PASS: keygen SLH.` **[PHOTO]**
**[WRITE]** first 8 ________ last 8 ________

**2.5 DRY-SLH-1.** Insert the stick labelled DRY-SLH-1. In *Disks*: it → *Format Disk* → `+` → *Internal disk for
use with Linux systems only (Ext4)*, volume name `DRY-SLH-1`, **Password protect volume (LUKS)**, today's throwaway
SLH passphrase. Open it in *Files*.
```
bash /tmp/s.sh copy SLH-1
```
(Type `SLH-1`, as at production; the script adds `DRY-`.) sudo asks the administration password. Want:
`type: LUKS2`, a `cipher:` line, `key.pem`, `key.pub.der`, `fingerprint.txt`, `DRY-SLH-1 LUKS UUID: …`,
`==> PASS: copy DRY-SLH-1.` **[PHOTO]** Eject; remove.

**2.6 DRY-SLH-2.** The same with DRY-SLH-2, volume name `DRY-SLH-2`, the same passphrase.
```
bash /tmp/s.sh copy SLH-2
```
**[PHOTO]** Eject; remove.

**2.7 Restore DRY-SLH-1.** Insert DRY-SLH-1; unlock it in *Files* with its passphrase.
```
bash /tmp/s.sh restore SLH-1
```
Want: `fingerprint` equal to 2.4's; `test signature: 29792 bytes, openssl: Signature Verified Successfully`;
`==> PASS: restore DRY-SLH-1.` **[PHOTO]** Eject; remove.
**Also try once, on purpose:** before 2.8, run `bash /tmp/s.sh restore SLH-2` **without** inserting DRY-SLH-2.
Want `==> FAIL: /media/amnesia/DRY-SLH-2 is not mounted …`. Then insert and unlock it.

**2.8 Restore DRY-SLH-2.**
```
bash /tmp/s.sh restore SLH-2
```
Want: as 2.7, with `DRY-SLH-2`. **[PHOTO]** Eject; remove.

**2.9 The NEXT key (throwaway).**
```
bash /tmp/s.sh keygen NEXT
```
Want: `NEXT key fingerprint …`, different from the SLH key's; `==> PASS: keygen NEXT.` **[PHOTO]**
**[WRITE]** first 8 ________ last 8 ________

**2.10, 2.11 DRY-NEXT-1, DRY-NEXT-2.** As 2.5 and 2.6, volume names `DRY-NEXT-1` and `DRY-NEXT-2`, today's
throwaway NEXT passphrase (not the SLH one).
```
bash /tmp/s.sh copy NEXT-1
```
```
bash /tmp/s.sh copy NEXT-2
```
**[PHOTO]** each. Eject and remove each.

**2.12, 2.13 Restore DRY-NEXT-1, DRY-NEXT-2.**
```
bash /tmp/s.sh restore NEXT-1
```
```
bash /tmp/s.sh restore NEXT-2
```
Want each: the NEXT fingerprint of 2.9 and `Signature Verified Successfully`; after NEXT-2 also `The NEXT key has
left memory: …`. **[PHOTO]** each. Eject and remove each.

**2.14 The re-anchoring statement.**
```
bash /tmp/s.sh statement
```
Want: the text you read in Part 1, with `DRY RUN, THROWAWAY KEYS, NOT A TESSERA STATEMENT` on line 2 and today's two
fingerprints. **[PHOTO]** the whole statement. Type `yes`. Then the statement and signature hashes,
`signature 29792 bytes; openssl: Signature Verified Successfully`, `==> PASS: statement`. **[PHOTO]**
**[WRITE]** how many screens the statement took, and anything hard to read: ________________________________

**2.15 Sign with both throwaway keys.**
```
bash /tmp/s.sh sign
```
Want `Dry run: a throwaway P-256 key in memory stands in for YubiKey B.` and `throwaway key <40 hex>`, not
`CADC…`. It asks: the archive `<FILL: archive>`; type `yes`. No PIN, no touch. Then:
`P-256 RULE O PASS, signer <the throwaway key>`; `P-256 VERIFIED by gpg with a keyring holding only <the same>`;
`SLH-DSA openssl: Signature Verified Successfully`; `SLH-DSA R3a PASS: 29792 bytes, key hashes to the fingerprint,
verified`; the two signature hashes; `==> PASS: sign.` **[PHOTO]** **[WRITE]** how long the signing took: ________

**2.16 DRY-OUT.** Insert DRY-OUT. In *Disks*: *Format Disk* → `+` → FAT, volume name `DRY-OUT`. Open it in *Files*.
```
bash /tmp/s.sh out
```
Want `DRY-OUT: DRY-OUT <UUID> vfat`, a UUID different from DRY-INPUT's; type `yes`. Then exactly seven hash lines,
every name beginning `DRYRUN-`: `p256.pub.pgp`, `reanchor-statement.txt`, `reanchor-statement.txt.slhdsa.sig`,
`record.txt`, `release-slhdsa-<SLH fingerprint>.pub.der`, `tessera-verifier-v1-2.parts.sig`,
`tessera-verifier-v1-2.parts.slhdsa.sig`; `==> PASS: out (dryrun).` **[PHOTO]**

**2.17 Your own check** (typed):
```
ls -la /media/amnesia/DRY-OUT
```
Want: the seven names above and nothing else.
```
grep -l PRIVATE /media/amnesia/DRY-OUT/*
```
Want: no output. **[PHOTO]**

**2.18** Shut down. Remove DRY-OUT once the screen is dark. **End time:** ________

Deviations (what, when, why, what was restored): ____________________________________________________________

## Part 3: first acceptance and acquire on the result (the owner, on the NUC) (DRY RUN)

The owner mounts DRY-OUT read-only and noexec at `/mnt/dry` and builds the archive from the same source commit at
`/tmp/out/tessera-verifier-v1-2.parts` (equal to `<FILL: archive>`). `GPGV` is the qualified upstream 2.4.4 `gpgv`
(its 9/9 vector run recorded first). `P` is the throwaway P-256 fingerprint and `H` the throwaway SLH fingerprint,
**typed from the author's photographs** of 2.15 and 2.4, and compared with `DRYRUN-record.txt`. Each command's
output is recorded in `docs/releases/v1-2/evidence/dry-run-<date>.md`.

1. **First acceptance, as a relying party would** (the three fingerprint sources all given the throwaway values):
   `first-accept.sh --archive A --sig /mnt/dry/DRYRUN-tessera-verifier-v1-2.parts.sig --key
   /mnt/dry/DRYRUN-p256.pub.pgp --slh-sig /mnt/dry/DRYRUN-tessera-verifier-v1-2.parts.slhdsa.sig --slh-key
   /mnt/dry/DRYRUN-release-slhdsa-$H.pub.der --p256-orcid $P --p256-zenodo $P --p256-bootstrap $P --slh-orcid $H
   --slh-zenodo $H --slh-bootstrap $H --gpgv $GPGV`. Want exit 0, `ACCEPTED: both signatures verify over <archive>`.
2. **`acquire`** with the same files and `--fingerprint $P --slh-fingerprint $H --gpgv $GPGV`. Want
   `ACQUIRED PRODUCTION release 2, sha256 <archive>; not unpacked (no --out)`.
3. **Production fingerprint refuses the dry run** (A10 row 36's counterpart): `acquire` with `--fingerprint
   CADC96CF002355F8E83FE97FAFF80961D825035E --key` the production key file, `--out /tmp/acq-dry`. Want `REFUSED:
   RELEASE_SIG: signed by <P>, not by the authenticated key CADC96CF002355F8E83FE97FAFF80961D825035E`, exit 1, and
   no `/tmp/acq-dry`. The same with `first-accept.sh` and the production P-256 fingerprint: `REFUSED: RELEASE_SIG`.
4. **Disagreeing channels stop:** `first-accept.sh` as in 1 with one `--slh-zenodo` digit changed. Want exit 3,
   `STOP:`.
5. **The statement:** `openssl pkeyutl -verify -pubin -keyform DER -inkey /mnt/dry/DRYRUN-release-slhdsa-$H.pub.der
   -rawin -in /mnt/dry/DRYRUN-reanchor-statement.txt -sigfile /mnt/dry/DRYRUN-reanchor-statement.txt.slhdsa.sig`.
   Want `Signature Verified Successfully`; and the statement's second line reads `DRY RUN, THROWAWAY KEYS, NOT A
   TESSERA STATEMENT`.

## After the dry run

- DRY-SLH-1, DRY-SLH-2, DRY-NEXT-1, DRY-NEXT-2 are reformatted (or destroyed) after Part 3 and never brought to the
  production sitting. DRY-OUT and DRY-INPUT likewise. Nothing named `DRYRUN-` is ever published.
- Every deviation and every **[WRITE]** comment above goes to the owner, who fixes the sheet or the script before
  production. A fix that changes `sign-release.sh` or `release_tool.py` changes the source commit; the production
  sheet then has you read only what changed since today (its Part 1).
- The `Tails:` line you wrote is the production sitting's image. If Tails publishes a new version before then, tell
  the owner before you upgrade the Tails stick.
