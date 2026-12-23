## HIGH

**H1 — Both sheets would stop a legitimate Tails 7.16 boot at step 2.1.**  
`docs/ceremony/release-v1-2-DRYRUN-SHEET.md:278–281`  
`docs/ceremony/release-v1-2-PRODUCTION-SHEET.md:310–313`  
`docs/ceremony/sign-release.sh:165–174`

Both sheets require that no mounted row have a TRAN other than `usb`. The observed `/dev/loop0` is mounted and normally has blank TRAN. Partition rows can also have blank TRAN even when their parent disk is USB.

The script correctly walks to the parent disk for non-loop devices. The sheets need the same rule, explicitly allowing the observed Tails squashfs loop mount.

**Check on Tails:**
```bash
sudo lsblk -o NAME,TYPE,TRAN,FSTYPE,MOUNTPOINTS
sudo lsblk -nrso NAME,TYPE /dev/sdc1
sudo lsblk -ndo TRAN /dev/sdc
```

**H2 — The documented source commit still selects the broken script.**  
`docs/ceremony/release-v1-2-NOTES.md:430–435,446–459`  
`docs/ceremony/release-v1-2-values.sh:37–44,79`

I verified that `6ed0f21c` contains both old paths and the old permissive `platform`. It is a first-parent ancestor of this branch. Consequently, the filler can accept an r9 sheet commit alongside that old source commit and faithfully populate the sheet with the broken script's hash.

Section 15 still says the filled r8 copies are the only ones to use. Section 16 does not explicitly supersede that instruction.

Select a source commit containing the fix, refill the sheets and explicitly retire the previous copies. The filler need not change its general ancestry rule.

## MEDIUM

**M1 — `out` trusts an unvalidated saved image identifier.**  
`docs/ceremony/sign-release.sh:133–143,296,328–330,539–561`

The normal execution chain is sound. A failed `start` leaves an initial state with empty `ARCH_SHA`, and `keygen` refuses it at line 343. Successful `start` saves the identified image.

However, `out` checks the freshly parsed version but never checks that saved `IMAGE` is 64 lowercase hexadecimal characters. An otherwise signed state containing `IMAGE=''` reaches record construction with an empty image field.

Add an explicit format check before constructing the record. Rehashing the entire image at `out` is unnecessary for the stated same-session model.

**M2 — `tails_version` accepts malformed identities.**  
`docs/ceremony/sign-release.sh:66–75`

The supplied Tails 7.16 values parse correctly. I confirmed the result directly with the actual function.

However, deleting every double quote allows malformed input to become valid. I also confirmed that these inputs succeed:

```text
ID="ta"ils
VERSION=" "
TAILS_GIT_COMMIT="?"
```

The resulting identification is ` , commit ?`. Duplicate fields silently take the last value.

Require properly delimited values, a plausible version and a 40-character hexadecimal commit. Reject conflicting duplicate identity fields. Reading without sourcing is a good choice.

**M3 — The mount checks exempt every loop device and permit additional USB mounts outside `/media/amnesia`.**  
`docs/ceremony/sign-release.sh:93–99,161–190`  
`docs/ceremony/release-v1-2-DRYRUN-SHEET.md:264–265`  
`docs/ceremony/release-v1-2-PRODUCTION-SHEET.md:296–297`

The observed Tails medium and squashfs mount are compatible with the script. Both sit outside `/media/amnesia`, so neither interferes with `expect_media`.

The limitation is that any loop mount receives the same exemption, and another unencrypted USB volume mounted elsewhere can pass. The sheets promise that nothing else is mounted.

Identify the permitted live-boot mounts explicitly, or narrow the sheets' claim and require the operator to inspect the remaining mounts.

**Check on Tails:**
```bash
findmnt -rn -o SOURCE,TARGET,FSTYPE
sudo losetup -l -O NAME,BACK-FILE
sudo lsblk -nrpo NAME,TYPE,FSTYPE,UUID
```

Establish whether Tails has additional legitimate loop devices before narrowing the exemption.

**M4 — The tests exercise real code, but their regression evidence is weaker than it appears.**  
`service/verifier/tests/test_sign_release_platform.py:16–35,38–62`

- They execute the real script, including its dispatch, with substituted paths. The independent manifest calculation is good.
- On the old script, all 11 cases fail at the harness assertion on line 32 because `OSREL=` does not exist. They never demonstrate the old behavioural failure.
- The negative version tests accept any failure, including an unrelated OpenSSL failure.
- The positive test skips before checking the identification output if OpenSSL qualification fails.
- Neither `start` nor `out` is exercised.

Require the specific version-refusal diagnostic, check identification before any OpenSSL skip, and add focused tests for `start` and `out`, including empty saved `IMAGE`. A compatibility harness for the previous script would establish behavioural regression directly.

I independently exercised the old and revised platform identification paths in memory. The old code continued past both unidentified values. The revised code exited 1 for missing version and missing image.

**M5 — Several existing command substitutions still swallow failures.**  
`docs/ceremony/sign-release.sh:298,329,446,455,532–533`

The new `v=$(tails_version) || fail`, `v=$(image_id) || fail` and `tv=$(tails_version) || fail` are correct. The image enumeration and component hashes also propagate failure correctly.

Elsewhere, `shaf` calls `fail` inside a command substitution. That exits the subshell, leaving the caller alive. In particular:

```bash
ARCH_SHA=$(shaf "$W/$NAME"); save
```

A failed hash can therefore be saved as diagnostic text and followed by `PASS: start`. The analogous statement assignment and nested display substitutions have the same problem. The later archive equality check offers some protection, but the earlier PASS is still wrong.

Use checked assignments in the calling shell before displaying or saving hashes.

## LOW

**L1 — The production sheet requests information the dry-run sheet no longer requires in writing.**  
`docs/ceremony/release-v1-2-DRYRUN-SHEET.md:158–160,517`  
`docs/ceremony/release-v1-2-PRODUCTION-SHEET.md:90–91,165–170`

The dry run writes only the version and photographs the commit. Production asks for the complete Tails line from the written sheet. Direct production to the dry-run photograph for the complete line.

**L2 — The photograph concession is incompletely propagated.**  
`docs/ceremony/sign-release.sh:354`  
`docs/ceremony/release-v1-2-PRODUCTION-SHEET.md:184,408`  
`docs/ceremony/release-v1-2-NOTES.md:1`

The script still instructs the operator to write fingerprint endpoints. Production sometimes assumes they were written. The notes heading still says r8. Align these with the r9 convention.

## Remaining Tails 7.16 checks

I read the entire 611-line script. These are the remaining machine-dependent assumptions worth settling before committing the sitting to key generation.

| Script lines | Check on running Tails | Required observation |
|---|---|---|
| 49,117–129 | `find /usr/lib/live/mount/medium/live -type f` | Ordinary user can enumerate and read every file. Top-level `vmlinuz*`, `initrd*` and `filesystem.squashfs` exist. The supplied observations establish only the last. |
| 46,89–95,146 | `findmnt -rn -o SOURCE,TARGET,FSTYPE` after opening DRY-INPUT | Exact target `/media/amnesia/DRY-INPUT`, without a suffix or alternative mount root. |
| 151–160 | `ip -br link`, `ip route show default`, `ip -6 route show default`, `cat /proc/swaps` | Physical interfaces report `down`, both default-route outputs are empty, swap is absent or zram only. |
| 175,293 | `findmnt -n -o FSTYPE --target /tmp` | Literally `tmpfs`. A RAM-backed overlay would still be refused. |
| 96–112,183–190 | `sudo lsblk -nrpo NAME,TYPE,FSTYPE,UUID` before and after unlocking DRY-SLH-1 | No pre-existing crypt mapping. Locked partition reports `crypto_LUKS` and its UUID. Unlocking adds exactly one `crypt` mapping. |
| 92,186–187 | `findmnt -n -o SOURCE --target /media/amnesia/DRY-SLH-1` | Source spelling exactly matches `lsblk -p`'s crypt name. `/dev/dm-N` versus `/dev/mapper/...` would cause a false refusal. |
| 109–113,368–371 | `sudo cryptsetup status "$(findmnt -n -o SOURCE --target /media/amnesia/DRY-SLH-1)"` | Successful status containing `type: LUKS2`. Confirm inverse `lsblk -nrso NAME,TYPE,UUID` on that mapper returns the recorded outer UUID. |
| 219,376 | `test -w /media/amnesia/DRY-SLH-1` before copying, then `findmnt -n -o OPTIONS --target /media/amnesia/DRY-SLH-1` during restore | Newly formatted Ext4 is writable by amnesia. After the script's restore remount, options begin with `ro`. |
| 239–244 | Repeat `sudo lsblk -nrpo NAME,TYPE,FSTYPE,UUID` after ejection and physical removal | The recorded LUKS UUID disappears. |
| 475–478 | Inspect the existing release-1 card-status evidence against the current GnuPG version | The serial and colon-format fingerprint extraction remain compatible. Keep YubiKey B out of the dry run. |

Both sheets carry the correct r9 date and corrected image path. I executed the filler's template-validation logic in memory against both sheets. Their titles, revisions and complete placeholder counts agree. `bash -n` passed. I did not run the filesystem-writing pytest fixtures, networked filler or a live Tails ceremony. No files changed.

**publish after fixes**