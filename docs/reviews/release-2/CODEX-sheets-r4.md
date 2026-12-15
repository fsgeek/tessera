**11 ANSWERED, 8 PARTIAL, 0 NOT ANSWERED.** The steward’s removal of re-signing resolves the findings specific to that procedure. The remaining concerns involve publication sequencing and failure handling.

Read-only throughout. Both scripts passed `bash -n`. I checked the current template mark counts and exercised selected helpers with in-memory failure substitutions. No files changed, network calls, signing or live Tails testing.

## 1. Confirmation of r3 findings

| Abbreviation | File |
|---|---|
| S | `docs/ceremony/sign-release.sh` |
| V | `docs/ceremony/release-v1-2-values.sh` |
| P | `docs/ceremony/release-v1-2-PRODUCTION-SHEET.md` |
| D | `docs/ceremony/release-v1-2-DRYRUN-SHEET.md` |
| N | `docs/ceremony/release-v1-2-NOTES.md` |
| T | `docs/releases/v1-2/reanchor-template.txt` |

### Previously PARTIAL findings

| Finding | Disposition | Evidence |
|---|---|---|
| H3 — Publication before usability | **PARTIAL** | P:497–551,553–563. Initial acceptance and the irreversible boundary are correct. Recovery still has an ambiguous transition from P into C. |
| H5 — Incorrect sheets passing pre-print checks | **ANSWERED** | V:37–44,149–190,193–208. Git-sourced templates, revision checks, exact mark counts and reuse of validated bytes address the finding. |
| M1 — Tails upgrade ruling | **ANSWERED** | N:296–298; P:164–170; D:154–160,516–518; S:98–110. Enumeration and individual file hashes are checked. The corrected rehearsal ruling is implemented. |
| M4 — Tails storage identification | **PARTIAL** | S:66–93,139–151. The previous external filtering failures are removed. Failed Bash reads can still produce successful empty observations. |
| M5 — Removal and isolation | **PARTIAL** | S:71–84,139–151,217–221,281,521–525. Direct enumeration failures stop the operation. Filtering failures remain distinguishable only in some paths. |
| M10 — Pipeline false successes | **PARTIAL** | S:76,80,109,549–560. Several pipelines were eliminated. The image digest producer and final OUT comparison still have unchecked statuses. |
| N1 — Failed observations certify locked or removed media | **PARTIAL** | S:74–86,183–195,217–221. Failed enumeration is handled, but a failed loop read can still certify absence. |
| N2 — Publication in progress | **PARTIAL** | P:525–546,553–559. The boundary is explicit. The correction branch can still advance prematurely. |
| N3 — Repeat signing cannot be performed | **ANSWERED** | N:243–246; S:15–16,263,578–586; P:553–563. Resolved by the steward’s decision to remove the operation and halt releases when it would be needed. |
| N4 — Filled or incomplete sheet accepted | **ANSWERED** | V:39–44,166–190,193–208. Both current templates match their required revision and mark tables. |
| N6 — Image comparison on 64 bits | **ANSWERED** | S:98–110,228–230,306; P:164–170; D:154–160. The full comparison and failed-enumeration checks are present. The final hashing pipeline has a separate residual under M10. |

### New findings from r3

| Finding | Disposition | Evidence |
|---|---|---|
| N8 — Missing re-signing prerequisites in P | **ANSWERED** | N:243–250; S:263,578–586; P:553–559. Resolved by removal. |
| N9 — Recovery bypasses records | **PARTIAL** | P:532–555. C before D and both before R are explicit. The correction branch and definition of C completion remain insufficiently precise. |
| N10 — Re-signing inherits key destruction | **ANSWERED** | P:455–458,516–517,525–526,557–563. No authorized post-publication procedure imports the destruction instruction. |
| N11 — Superseded template accepted | **ANSWERED** | V:37–44,166–182,193–208; P:13; D:13. Git supplies the selected template, and the validated text is reused. Both current sheets carry r4. |
| N12 — Failed image enumeration produces an ID | **ANSWERED** | S:98–110. Failed `find`, empty enumeration, failed sorting, missing expected components and failed individual hashes are rejected. |
| N13 — Unrelated LUKS devices prevent loading | **ANSWERED** | S:263,578–586. The re-signing load operation has been removed. |
| N14 — Missing re-signing rehearsal preparation | **ANSWERED** | D:509–518; N:243–246. The rehearsal and its associated input requirements have been removed. |
| N15 — Incorrect second restore expectation | **ANSWERED** | D:335–357. Step 2.8 specifies successful output and correctly identifies the third run of 2.7. |

## 2. New HIGH and MEDIUM problems introduced by the fixes

### HIGH — N16. Correcting a failure in P can authorize C before K

P:525–536,553–556.

Consider this sequence.

1. ORCID displays an incorrect fingerprint.
2. Zenodo has not yet published its entry.
3. The author corrects ORCID.
4. The owner follows the new correction instruction to complete C, then D.

The correction instruction applies in both P and K. It does not require that both channels have reached the photographed, correct state before C begins.

That permits publication of the statement, bootstrap material and other records while the ceremony is still in P, contrary to the newly specified publication contents of K.

**Fix:** Require reconciliation of both channels and entry into K before beginning or completing C. Then require C and D in order.

### MEDIUM — N17. C’s completion check does not uniquely identify its required contents

P:532–551; N:251,291–293.

The sheet requires “all five records committed and stamped.” Its instructions identify the following objects:

- Statement.
- Statement signature.
- `record.txt`.
- Bootstrap record.
- DER public key.
- Custody record.
- Evidence record.

These can plausibly be grouped into five logical records, but the grouping is unspecified. The custody and evidence instructions say to update or write them without individually specifying their publication and stamping requirements.

There is also an overlap between K and R. K prohibits publication of the release files while explicitly publishing the DER public key, which R subsequently lists among the release files.

The corrected bootstrap reference direction itself is sound.

**Fix:** Enumerate the five logical records, their constituent files, their publication treatment and their stamping requirements. State that R reuses the already-published DER key.

### MEDIUM — N18. The halt and correction rules overlap when D refuses

P:553–563; N:243–246.

A wrong bootstrap fingerprint can cause D to refuse while every signed file remains correct.

The first failure branch authorizes correction followed by D. The second explicitly lists D refusing as grounds for halting releases until a separate ceremony exists.

Those instructions prescribe different outcomes for the same failure. The separate loss-or-compromise rule is clear and should remain controlling where applicable.

**Fix:** Specify whether a D refusal attributable solely to a demonstrated channel or record error is correctable. Require the halt for unexplained refusals and failures of the signed material.

### MEDIUM — N19. The selected Git sheet revision is lost at the operator handoff

V:24–44,76–87,211–215; P:28–35,137–148; D:31–36,127–138.

The filler now has two independently selected commits. The filled sheet identifies the source commit, but does not identify `SHEET_COMMIT`.

Part 1 obtains the electronic sheet from the default checkout of a fresh clone. That checkout can have advanced since printing.

The printed comparison mitigates this, but the prescribed procedure cannot reliably reconstruct the exact selected sheet when the repository has moved on.

**Fix:** Print the full sheet commit alongside the source commit. Obtain `~/sheet.md` from that exact Git object.

### MEDIUM — N20. Bash filtering can turn a failed read into successful absence

S:71–86,139–148,183–195,217–221.

The new loops treat unsuccessful `read` as ordinary end-of-input without verifying that the complete observation was consumed.

I substituted a failing `read` in memory while supplying nonempty mount and encrypted-device observations.

| Helper | Observed result |
|---|---|
| `media_mounts` | Success, empty |
| `mounted_at` | Reported absent |
| `open_crypts` | Success, empty |
| `crypt_over` | Success, empty |

This establishes the control-flow defect under injected read failure. It does not establish its frequency on Tails.

**Fix:** Require positive evidence that each observation was consumed completely, such as an explicit terminal sentinel checked after the loop, and reject failed input redirection.

### MEDIUM — N21. The new image digest can still hash an empty manifest after a producer failure

S:98–110.

The revised enumeration is substantially better. Its final operation remains:

```bash
h=$(printf '%s' "$out" | sha256sum)
```

With a failing manifest `printf` substituted in memory, a complete three-component inventory returned success, a file count of three and the SHA-256 of empty input:

```text
e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
```

The digest format check accepts that value. This is a different failure point from N12’s failed enumeration.

**Fix:** Check both pipeline stages, for example by enabling `pipefail` locally around that calculation.

---

The steward’s decision to remove re-signing is defensible. It eliminates several consequential recovery obligations while making the availability cost explicit. The corrected same-boot restore, bootstrap-reference direction and Tails rehearsal rulings remain defensible.

The unfinished statement template (T:11–29) and outstanding release-content prerequisites (N:304–311) remain separately declared dependencies.

ready after fixes