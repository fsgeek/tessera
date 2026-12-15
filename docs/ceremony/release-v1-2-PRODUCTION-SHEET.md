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

**PRODUCTION. Real keys. If you are holding the dry-run sheet, stop: this is not it.**

At this sitting you build release 2 yourself from GitHub and check it; then, offline, you generate the **SLH key**
(the release key's second leg, SLH-DSA-SHA2-256s) and the **NEXT key** (its pre-committed successor), write two
encrypted copies of each and restore from every copy, sign the **re-anchoring statement** with the SLH key, and
sign release 2 with **both** YubiKey B and the SLH key. Your two signatures say: *this exact archive is Tessera's
second production verifier release.* The statement says: *these were the chain heads at the cutoff, and these are
the SLH and NEXT keys.*

**Time:** Part 0 (gazelle) about 30 minutes; Part 1 about 60; Part 2 about 90 (six sticks, one at a time).

**Before the sitting (owner; tick each):** A14 signed by the author, commit `<FILL: commit id>` ___ ;
the keyless dry run done on `<FILL: date>`, its sheet filled in and at hand ___ ; the steward ran
`docs/ceremony/release-v1-2-values.sh <source commit> --network` against this file on `<FILL: date and time>`,
"0 missing" ___ .

**Keep this sheet outside the release tree.** Checking out the source commit rewinds the repository's copy of this
file to an older one. Part 1 copies it to `~/sheet.md` before the checkout; copy and paste only from that copy,
after comparing it with this printout.

## Names used on this sheet

| Name | What it is |
|---|---|
| **gazelle** (hostname `pop-os`) | Part 0 only: two network checks over a direct connection. Signs nothing, holds no key. |
| **the Pangolin** | Parts 1 and 2, always booted from the Tails stick. Never called "laptop" here. |
| **the NUC** (`wam-nuc`) | the owner's machine. OUT goes there after Part 2. No other stick from this sitting ever enters it. |
| **YubiKey B** | the P-256 release key `CADC 96CF … D825 035E`, serial 39975596, white tag (the runbook's "release key"; the profile's "YubiKey 2") |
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
| two passphrases | one for SLH-1/SLH-2, another for NEXT-1/NEXT-2, chosen before the sitting | on a paper kept apart from the sticks; never photographed, typed into chat or spoken aloud |
| Paper | your 2026-11-10 ceremony record; your filled-in **dry-run** sheet | at hand for every part |

Every command is on its own line: type one, press Enter, read the result, then the next. **[PHOTO]** = photograph
the screen; every hex value is photographed. **[WRITE]** = write on this sheet: only decisions, times, short
identifiers, and the first and last 8 characters of a value. Never photograph or write a PIN or passphrase. Hashes
are shown in groups of 8.

**Stop rule, all parts:** if anything differs from what is written here, or paper, ORCID and screen disagree: stop,
**[PHOTO]**, write it in the part's deviation log, shut down, tell the owner. Nothing leaves Part 2 until its last
step writes OUT. A session stopped before then is simply discarded: its keys die at shutdown, and any SLH or NEXT
stick it wrote is reformatted before reuse.

Values (each must equal what you see, in full; each step repeats the one it needs):

| Name | Value |
|---|---|
| source commit | `<FILL: 40 hex, groups of 8>` |
| source commit at the dry run | `<FILL: from the dry-run sheet>` |
| baseline commit (release 1's source) | `88c0b4ff 4a60c338 d2612315 50530e49 4b2fe05b` |
| archive `tessera-verifier-v1-2.parts` | `<FILL: groups of 8>` |
| `release_tool.py` | `<FILL>` |
| `sign-release.sh` | `<FILL>` |
| `reanchor-template.txt` (INPUT's `reanchor.txt`) | `<FILL>` |
| release public key file | `1a817ae3 9f974501 84d85e5c 09bbdc0a 301b18be 65c8c397 5144d3d8 160cf6f3` |
| change list, last line | `<FILL: the whole DIFF line>` |
| change list, whole file `/tmp/diff.txt` | `<FILL>` |
| Tails version at the dry run | ______________________ (from your dry-run sheet) |
| release key fingerprint (YubiKey B) | `CADC 96CF 0023 55F8 E83F E97F AFF8 0961 D825 035E` |
| repository root fingerprint (YubiKey A) | `6BDA 2155 9F18 D5DB 8E13 12C3 6321 0B5F F92A D30A` |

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
and mempool.space`, then `SOURCES PASS: 2 KSKs and 212 pins equal their public sources.` (10 to 20 minutes).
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
cp tessera/docs/ceremony/release-v1-2-PRODUCTION-SHEET.md ~/sheet.md
```
(From here on, copy and paste only from `~/sheet.md`, opened in *Text Editor*.)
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

**Platform check** (OpenSSL 3.5 or later with SLH-DSA, the random generator, the tools on this image):
```
bash docs/ceremony/sign-release.sh platform service/verifier/release/release_tool.py
```
Want: `Tails:` equal to the dry run's (table above); `gpgv: none (expected on Tails; …)`; the two `openssl:` lines
and the `SLH-DSA-SHA2-256s: a throwaway key generated, signed (29792 bytes), verified, refused a changed message;
destroyed` line; then `==> PASS: platform.` **[PHOTO]** A different Tails version is a stop.

**The change list.**
```
python3 service/verifier/release/release_tool.py diff --repo . --base 88c0b4ff4a60c338d261231550530e494b2fe05b --commit HEAD --release 2 --out /tmp/diff.txt
```
Want one line: `<FILL: the whole DIFF line>`.
```
sha256sum /tmp/diff.txt
```
Want: `<FILL: change list, whole file>`, and its first and last 8 equal to those you wrote at the dry run.
**If the source commit is the dry run's,** this is the change list you read and approved then: go on.
**If it is not,** read what changed since the dry run, on this screen:
```
python3 service/verifier/release/release_tool.py diff --repo . --base <FILL: dry-run source commit, 40 hex> --commit HEAD --release 2 --out /tmp/delta.txt
```
```
less /tmp/delta.txt
```
**[PHOTO]** its last line. **[WRITE]** I approve the changes since the dry run, as read on this screen: yes / no ____ .
No is a stop.
```
grep -E '  (service/verifier/release/release_tool.py|docs/ceremony/sign-release.sh)$' /tmp/diff.txt
```
Want two lines whose hashes equal `<FILL: release_tool.py>` and `<FILL: sign-release.sh>`.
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
Want exactly these lines (the pins: one run per line, as printed here). Compare the repository key with your paper
ceremony record. **[PHOTO]** each screen.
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

**The statement you will sign.** Read it whole, on this screen. Offline, the script fills in exactly three marks:
`@KIND@` becomes `PRODUCTION`, `@SLH@` and `@NEXT@` the two new fingerprints. Nothing else changes.
```
cat docs/releases/v1-2/reanchor-template.txt
```
**[PHOTO]** **[WRITE]** I have read the statement and will sign it with the SLH key: yes / no ____ . No is a stop.

**The fingerprint check.** In Tor Browser open `https://orcid.org/0000-0002-0651-5019`. Compare the release key and
the repository root in the Biography with your **paper ceremony record** and with the table above.
**[WRITE]** ORCID = paper = sheet, both keys: yes / no ____ . No is a stop.

**Your decision.** Sign only if every Want above held. **[WRITE]** approve release 2, archive as photographed:
yes / no ____ , time ________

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
Want exactly five lines, one per file (in any order): `reanchor.txt` `<FILL: reanchor-template.txt>`; `release.pub.asc` `1a817ae3 … 160cf6f3`
(the table's); `release_tool.py` `<FILL: release_tool.py>`; `sign-release.sh` `<FILL: sign-release.sh>`;
`tessera-verifier-v1-2.parts` `<FILL: archive>`. **[PHOTO]** Eject INPUT in *Files*; remove it; shut down.

Deviations (what, when, why, what was restored): ____________________________________________________________

## Part 2: keys, statement, signatures (the Pangolin, a new Tails boot, network OFF)

**Everything in this part is typed by hand** from this printout: the offline session has no copy of the sheet.
Every command is short. Six sticks pass through, **one at a time**; only the Tails stick stays in.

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
Want: INPUT's UUID equal to the one you wrote in Part 1; no line whose TRAN is not `usb` (the internal disk,
`nvme…`) shows a mount point. **[PHOTO]** Open INPUT in *Files*.

**2.2**
```
cp /media/amnesia/INPUT/sign-release.sh /tmp/s.sh
```
```
sha256sum /tmp/s.sh
```
Want: `<FILL: sign-release.sh>`.

**If any step prints `==> FAIL`:** **[PHOTO]**, stop, shut down, tell the owner. Nothing has left the session.
**If a PIN is refused once:** stop; do not try again; remove YubiKey B, shut down, tell the owner. Never reset the
card. **If a step asks a question whose answer is not yes:** type anything else; the step stops.

**2.3 Start.**
```
bash /tmp/s.sh start sign
```
It asks, in order:
1. Four values: `tessera-verifier-v1-2.parts` `<FILL: archive>`; `release_tool.py` `<FILL: release_tool.py>`;
   `release.pub.asc` `1a817ae3 9f974501 84d85e5c 09bbdc0a 301b18be 65c8c397 5144d3d8 160cf6f3`;
   `reanchor.txt` `<FILL: reanchor-template.txt>`. Type `yes`.
2. `INPUT: INPUT <UUID> vfat`: the UUID you wrote in Part 1. Type `yes`.
3. Eject INPUT in *Files*, remove it, press Enter.

Then: `INSPECT PASS: PRODUCTION release 2, 31 parts, successor None, R2 bindings hold.`; `key file holds exactly the
key CADC 96CF 0023 55F8 E83F E97F AFF8 0961 D825 035E`; `<FILL: the template line, "ASCII, n lines, …">`;
the platform lines with `Tails:` equal to the dry run's; `==> PASS: start (sign). Archive <FILL: archive>`.
**[PHOTO]**

**2.4 The SLH key.**
```
bash /tmp/s.sh keygen SLH
```
Want: `SLH key fingerprint …` and eight groups; `==> PASS: keygen SLH.` **[PHOTO]**
**[WRITE]** SLH fingerprint, first 8 ________ last 8 ________

**2.5 SLH-1.** Insert the stick labelled SLH-1. In *Disks*: it → *Format Disk* → `+` → *Internal disk for use with
Linux systems only (Ext4)*, volume name `SLH-1`, **Password protect volume (LUKS)**, the SLH passphrase. Open it in
*Files*.
```
bash /tmp/s.sh copy SLH-1
```
sudo asks the administration password. Want: `type: LUKS2`, a `cipher:` line, `key.pem`, `key.pub.der`,
`fingerprint.txt`, `SLH-1 LUKS UUID: …`, `==> PASS: copy SLH-1.` **[PHOTO]** Eject SLH-1 in *Files*; remove it.

**2.6 SLH-2.** The same with the stick labelled SLH-2, volume name `SLH-2`, the same SLH passphrase.
```
bash /tmp/s.sh copy SLH-2
```
Want: as 2.5, with `SLH-2`. **[PHOTO]** Eject SLH-2; remove it.

**2.7 Restore SLH-1.** Insert SLH-1; unlock it in *Files* with the SLH passphrase (typed again: that is the test).
```
bash /tmp/s.sh restore SLH-1
```
Want: `fingerprint` equal to 2.4's (first 8 ________ last 8 ________ as you wrote them);
`test signature: 29792 bytes, openssl: Signature Verified Successfully`; `==> PASS: restore SLH-1.` **[PHOTO]**
Eject SLH-1; remove it.

**2.8 Restore SLH-2.**
```
bash /tmp/s.sh restore SLH-2
```
Want: as 2.7, with `SLH-2`. **[PHOTO]** Eject SLH-2; remove it.

**2.9 The NEXT key.**
```
bash /tmp/s.sh keygen NEXT
```
Want: `NEXT key fingerprint …` and eight groups, **different from the SLH key's**; `==> PASS: keygen NEXT.`
**[PHOTO]** **[WRITE]** NEXT fingerprint, first 8 ________ last 8 ________

**2.10, 2.11 NEXT-1, NEXT-2.** As 2.5 and 2.6, with the sticks labelled NEXT-1 and NEXT-2, volume names `NEXT-1`
and `NEXT-2`, and the **NEXT** passphrase.
```
bash /tmp/s.sh copy NEXT-1
```
```
bash /tmp/s.sh copy NEXT-2
```
Want each: `type: LUKS2`, `==> PASS: copy NEXT-1.` (then `NEXT-2`). **[PHOTO]** each. Eject and remove each.

**2.12, 2.13 Restore NEXT-1, NEXT-2.** As 2.7, with the NEXT passphrase.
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
It shows the statement. Want: the text you read in Part 1, with `PRODUCTION` on line 2, the SLH fingerprint of 2.4
after `second leg`, the NEXT fingerprint of 2.9 after `pre-committed`. **[PHOTO]** the whole statement (scroll if
needed). Type `yes`. Then: `statement sha256 …`, `signature sha256 …`, `signature 29792 bytes; openssl: Signature
Verified Successfully`, `==> PASS: statement`. **[PHOTO]**

**2.15 Sign release 2 with both keys.**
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
`P-256 VERIFIED by gpg with a keyring holding only CADC 96CF 0023 55F8 E83F E97F AFF8 0961 D825 035E`;
`SLH-DSA openssl: Signature Verified Successfully`; `SLH-DSA R3a PASS: 29792 bytes, key hashes to the
fingerprint, verified`; the two signature hashes, `(29792 bytes)`; `The SLH key has left memory: …`;
`==> PASS: sign.` **[PHOTO]**

**2.16 OUT.** Insert OUT (new). In *Disks*: OUT → *Format Disk* → `+` → *For use with all systems (FAT)*, volume
name `OUT`. Open it in *Files*.
```
bash /tmp/s.sh out
```
Want `OUT: OUT <UUID> vfat`, a UUID different from INPUT's; type `yes`. Then exactly six hash lines:
`reanchor-statement.txt` (its hash equal to 2.14's statement hash), `reanchor-statement.txt.slhdsa.sig`,
`record.txt`, `release-slhdsa-<SLH fingerprint>.pub.der` (its hash equal to the SLH fingerprint),
`tessera-verifier-v1-2.parts.sig`, `tessera-verifier-v1-2.parts.slhdsa.sig`;
the two signature hashes equal to 2.15's; `==> PASS: out (sign).` **[PHOTO]** If it says OUT IS QUARANTINED: write
QUARANTINE on OUT; nothing on it is used; tell the owner.

**2.17 Your own check that OUT holds no secret** (typed; not by the script):
```
ls -la /media/amnesia/OUT
```
Want: the six names above and nothing else.
```
grep -l PRIVATE /media/amnesia/OUT/*
```
Want: no output at all. **[PHOTO]**

**2.18** Shut down. Remove OUT once the screen is dark. **End time:** ________

Deviations (what, when, why, what was restored): ____________________________________________________________

## After

- **Where things go** (the custody record states the arrangement, never the places): OUT to the owner. YubiKey B
  back to its place. SLH-1 and SLH-2 to two different places; NEXT-1 and NEXT-2 to two places apart from the SLH
  sticks; each passphrase paper apart from its sticks. No place should hold an SLH stick together with YubiKey B or
  its backup. SLH and NEXT sticks only ever enter the Pangolin in an offline Tails session.
- **You publish the SLH fingerprint** in the ORCID record and in the Zenodo record, typed from your photograph of
  step 2.4, not from the NUC, the repository or OUT. Each states the role "Tessera verifier release key, second
  leg", the lineage (release 1's, from release 2), the algorithm SLH-DSA-SHA2-256s and the fingerprint (A14 R5a).
  Tell the owner "signed", the times, and when both channels show it.
- **The owner, on the NUC:** mounts OUT read-only; checks the files against the record; runs the nine release-format
  vectors on the qualified upstream 2.4.4 `gpgv`; writes the dated bootstrap record for the second leg (A14 R5a);
  runs `first-accept.sh` with the fingerprints read from ORCID, Zenodo and that record, and `release_tool.py
  acquire`, both on the NUC's own build of the archive; checks that a copy with one changed byte is refused; commits
  and OpenTimestamps-stamps the statement and its signature; updates the custody record (the SLH key, its two
  copies and their LUKS UUIDs, the NEXT key's fingerprint and copies, and A14.2 item 5's exposure, word for word);
  then publishes. Any failure means a new signing sitting, and nothing is published.
