# Read-only review — production r10

Reviewed `steward/production-sheet` at `a0dfc63` against `origin/main`, with `2878d74` fixed as the signing source. I also reviewed `receipt-heights.py`, which is already on `origin/main`.

**The decision to retain the rehearsed source commit is sound.** None of my findings requires changing the archive or `sign-release.sh`.

## HIGH

**H1 — The service page can lead a reader to rely on an invalid receipt.**  
`docs/releases/v1-2/service-page.template.html:145–154`

The page runs the verifier and then instructs the reader to extract and compare the content, without explicitly requiring `stable.verdict == VALID_STRICT` before relying on the result.

`INVALID` and `UNVERIFIABLE` both exit zero (`service/verifier/tessera_verify/cli.py:7–10`). I ran the extraction against the honest and attacker-key fixtures. Both succeeded and returned identical content.

A reader can therefore see “this receipt is for YOUR-FILE” after a failed verification.

Require `VALID_STRICT` explicitly. Explain what to do with the other two verdicts, and make successful extraction a prerequisite for `cmp`.

**H2 — The halt rule omits half of Amendment 14's loss-or-compromise rule.**  
`docs/ceremony/release-v1-2-PRODUCTION-SHEET.md:597–605`

The special recovery rule names only the SLH key, and only loss or suspected compromise. A14.2 item 4 applies to **either key**, including a key that becomes unusable.

As written, failure of YubiKey B can fall into the ordinary halt-and-prepare-another-ceremony route when A14 requires a new lineage with both keys new. Make the A14 override explicit for either key and all three conditions, throughout the ceremony.

## MEDIUM

**M1 — The new retry permission is insufficiently precise.**  
`docs/ceremony/release-v1-2-PRODUCTION-SHEET.md:70–73,318–321,359–365`  
`docs/ceremony/sign-release.sh:189–200,215–229,410–446`

The intended exception is reasonable. The script rechecks the locked state, recorded UUID, read-only mount, fingerprint and test signature. Inventory records success only after all four copies pass.

The problem is identifying the permitted refusal. `unlock_fresh` calls `expect_media` first. An already-open stick will normally produce the generic mounted-volume or encrypted-volume refusal before the named-stick refusal. The same generic messages can indicate an unexpected volume.

Specify that correction is permitted only when the operator positively identifies the expected stick as the sole offending volume. Unknown or additional volumes, observation failures, UUID disagreement and verification failures remain unconditional stops. Restart `inventory` from its beginning after a permitted correction.

Also explicitly subordinate the general stop rule to this narrow exception.

**M2 — The approval account overstates archive identity and receipt coverage.**  
`docs/ceremony/release-v1-2-PRODUCTION-SHEET.md:236–248`

I independently rebuilt both archives. The seven-file change list is correct, but two statements need qualification.

- “Everything else in the archive is release 1's, byte for byte” overlooks the regenerated `RELEASE.json`. The release-specific configuration paths also change from `v1-1` to `v1-2`. The signing script itself is outside the archive.
- “Receipts up to 2026-12-17 verify” exceeds the evidence. The inventory establishes that the 44 retained objects checked on that date verified. It does not establish coverage of every earlier receipt.

The unchanged receipt-verdict code, 170 additional pins, dual-signature acquisition, three-source acceptance and guide changes are accurately described.

**M3 — The publication instructions do not supply everything the service page promises.**  
`docs/ceremony/release-v1-2-PRODUCTION-SHEET.md:539–542,568–589`  
`docs/releases/v1-2/service-page.template.html:114,128–129,157`

Three dependencies need explicit treatment.

- Record 4 must contain the P-256 fingerprint as well as the SLH fingerprint. Naming release 1's bootstrap record by hash alone does not give the three-source procedure everything it asks the reader to obtain.
- Step R must publish or identify the P-256 public key at the download location promised by the page.
- The page says each archive is OpenTimestamps-anchored and tells readers to retain its proof. Step R neither creates nor publishes that archive proof. The commit proofs in step C are different evidence.

Distinguish a pending archive timestamp from a confirmed Bitcoin anchor.

**M4 — First acceptance requires a stronger success condition and clearer tool instructions.**  
`docs/releases/v1-2/service-page.template.html:130–144`  
`service/verifier/release/first-accept.sh:283–296`

`ACCEPTED` is printed **before** optional unpacking. A subsequent write failure can leave an incomplete `CHECKED` directory and a nonzero exit.

Require exit zero and `UNPACKED into CHECKED` before executing the extracted tool. Also:

- Quote spaced P-256 fingerprints or remove their spaces.
- Carry custom `--gpgv` and `--openssl` paths into `acquire` too.
- State the upstream 2.4.4 qualification requirement for distribution builds, Bash 4.3+, coreutils and `gpg` for the supplied armored key.
- Require fresh output directories.

The use of `acquire --out` correctly repairs the frozen document's step 9 error.

**M5 — The height collector can permanently accept incomplete or incorrect height records.**  
`scripts/receipt-heights.py:16–21,26–32,40–41`

The digest check establishes agreement with the object's name. The remaining checks establish only that the first layer contains a plausible-looking header dictionary.

The collector accepts multiple layers, missing proof material, arbitrary 80-byte header values and incorrectly labelled heights. I confirmed it accepts both the two-layer and renewal-wrapper fixtures.

It also trusts an existing TSV row solely by its first field. A truncated row containing a valid digest suppresses future collection even while the original receipt is still available.

Validate the existing rows, enforce the single-layer V1 shape, reject duplicate JSON keys, and establish that recorded heights correspond to the receipt evidence. At minimum, distinguish unverified header labels from verified dependencies.

**M6 — Receipt discovery can silently omit objects.**  
`scripts/receipt-heights.py:27–32`

Every unexpected key under `result/` is silently ignored. The release-2 inventory demonstrates that legacy `receipt.json` objects actually existed. They appear to predate the current collection objective, but the collector has no explicit exclusion rule or diagnostic.

More importantly, the bucket listing alone cannot establish completeness against completed requests. A missing result object produces no error because there is nothing to enumerate.

Report unexpected names, explicitly account for legacy exclusions, and reconcile against completed receipt digests if the intended claim remains *every receipt*. Ordinary AWS CLI pagination is enabled by default here. I found no inherent 1,000-object truncation.

**M7 — Item 4's amendment leaves contradictory instructions in force.**  
`docs/V1-RELEASE-PROCEDURE.md:62–78,133–136`

The new paragraph correctly records the dry-run deviation and the revised human approval model. However, the preceding text still requires reading the change list, item 5 still describes the author's reading of the checker, and operational step B5 still expressly requires reading both scripts and the whole list.

Scope the earlier language to release 1 and update B5 and item 5 consistently. Also describe outside reviews and tests as the evidence relied upon, without implying demonstrated exhaustive line-by-line coverage.

## LOW

**L1 — The filler enforces equality, not the particular historical commit.**  
`docs/ceremony/release-v1-2-values.sh:94–106`  
`docs/ceremony/release-v1-2-NOTES.md:509–512`

The equality check works. Supplying a different dry-run commit produces the intended failure. However, two matching alternative inputs satisfy that particular check. The notes' claim that the filler refuses any other source commit is stronger than its implementation.

Either pin the approved full commit explicitly for r10 or describe the actual equality check accurately. The independently photographed change-list digest remains an important additional check.

**L2 — The dry-run mode advertised by the filler is obsolete.**  
`docs/ceremony/release-v1-2-values.sh:6–9,175–186`

The shared revision check requires r10, while the dry-run sheet intentionally remains r9. Consequently, the advertised dry-run mode cannot fill that sheet. This does not obstruct production.

**L3 — One literal Want cannot hold.**  
`docs/ceremony/release-v1-2-PRODUCTION-SHEET.md:470–472`

`ls -la` also lists `.` and `..`. Say to disregard those two entries, or use `ls -lA`. This matters because the general stop rule otherwise treats any difference as a failure.

**L4 — The page generator's validation is weaker than its description.**  
`scripts/make-release2-page.py:13–25,56`

`fill` accepts a template with missing fingerprint marks and no remaining `@SLH` substring. It also accepts an already-filled template. Check the expected counts before replacement, validate the subcommand, and check that the template's source commit remains the approved one.

**L5 — Height-file replacement assumes one writer.**  
`scripts/receipt-heights.py:45–52`

A fixed `.new` pathname and an unlocked read-modify-replace sequence permit overlapping manual and scheduled runs to interfere. Serialize writers and use a unique temporary file. `LastModified` should also be labelled as object modification time, since it does not independently establish request completion time.

**L6 — The public contract summary omits useful boundaries.**  
`docs/releases/v1-2/service-page.template.html:58–86`

The seven-item summary is broadly faithful. I would add the G7 window limitation, G10's protection of honestly signed material after authority capture, and the absence of standing. State that a reported UTC bound is usable only with a valid receipt and A-UTC.

## Checks that passed

| Check | Result |
|---|---|
| Release 1 reconstruction | 31 parts, `e8b57497…3623910d` |
| Release 2 reconstruction | 33 parts, `4f867253…cd5278f3` |
| Change-list reconstruction | Seven added or changed, zero removed, `98037689…6e61ab03` |
| Trust extension | `ACCEPT`, all 72 old pins retained, 242 total |
| Production filler | All 53 marks across 21 names match `REQ` |
| Dry-run commit mismatch | Refused |
| Page fingerprint substitution | Five ungrouped marks and one grouped mark filled |
| Page shell blocks | All five pass Bash syntax checking |
| Receipt-height snapshot | 49 distinct digests, 18 needing 92 additional heights |

**Dry-run findings.** F1–F4 are answered. F5 has an explicit, defensible disposition to retain the rehearsed inventory and restore sequence. The GnuPG layout and `LD_LIBRARY_PATH` findings are addressed. The revised approval is substantially better aligned with what the author can meaningfully judge.

**Removing the changed-source branch** loses no necessary production capability under the fixed-source decision. Preserve the independent comparison with the dry-run photographs.

**A14.2 item 3 passes.** The page at line 114 explicitly says that release 1's procedure provides only P-256 protection. The frozen relying-party guide says the same at lines 125–126.

I checked the signing commands and expected outputs against the frozen programs. Apart from the findings above, I found no material mismatch in the command sequence, production six-file OUT set, signature checks or expected fingerprint handling.

This was a read-only review. I used in-memory archive reconstruction, local fixture checks and isolated validation of the filler and page substitutions. I did not repeat the live network checks, AWS collection, full installation, Tails session or hardware-token signing. No files were changed.

## Publication decisions

**Production sheet with filler — publish after fixes**  
**Service page — publish after fixes**  
**`receipt-heights.py` — publish after fixes**