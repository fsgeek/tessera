**Hold the dry run for corrections.** The revisions substantially improve the ordinary signing ceremony. The remaining consequential problems are concentrated in recovery, template identity and failure handling.

Read-only throughout. Both scripts passed `bash -n`. I exercised selected helpers and the filler’s validation and substitution logic in memory. No files changed, network calls, signing or live Tails testing.

## 1. Confirmation of r2 findings

| Abbreviation | File |
|---|---|
| S | `docs/ceremony/sign-release.sh` |
| V | `docs/ceremony/release-v1-2-values.sh` |
| P | `docs/ceremony/release-v1-2-PRODUCTION-SHEET.md` |
| D | `docs/ceremony/release-v1-2-DRYRUN-SHEET.md` |
| N | `docs/ceremony/release-v1-2-NOTES.md` |
| T | `docs/releases/v1-2/reanchor-template.txt` |

### Previously PARTIAL r1 findings

| Finding | Disposition | Evidence |
|---|---|---|
| H1 — Restore without passphrase evidence | **ANSWERED** | S:72–76,160–175; P:361–367; D:333–348. Direct observation failures stop the locked-then-unlocked test. Both deliberate refusal cases are present. The human passphrase limitation remains explicit. |
| H3 — Publication before usability | **PARTIAL** | P:495–549,553–573. Initial usability and the irreversible publication boundary are correct. Recovery remains inconsistent across states. |
| H4 — Changed-source approval | **ANSWERED** | P:184–207. Independent Git inspection, display of the new change list and explicit approval are present. |
| H5 — Incorrect sheets passing pre-print checks | **PARTIAL** | V:139–194. Required marks, multiplicities and production facts are checked. A superseded template still passes. |
| M1 — Tails upgrade ruling | **PARTIAL** | N:242–244,263–265; P:162–168; D:152–158,514–516; S:85–88. The comparison and rehearsal rules are correct. Image enumeration can silently fail. |
| M3 — Statement claims unchecked | **ANSWERED** | V:91–136; T:11–29; N:266–268. The first-parent and cutoff-time checks address the finding. Witness verification remains explicitly external. |
| M4 — Tails storage identification | **PARTIAL** | S:69–84,120–128,134–145. Primary enumeration failures are checked. Downstream filtering failures can still disappear. |
| M5 — Removal and isolation | **PARTIAL** | S:71–76,194–199,259,534–538. The `.pem` search and UUID removal check are improved. Mount observation and isolation still have false-success paths. |
| M6 — Failure after writing OUT | **ANSWERED** | S:569–582; P:478–482,499–500; D:438–440,448–449. The unconditional quarantine rule covers the interval after marker removal and before successful completion. |
| M8 — A14.3 evidence | **ANSWERED** | P:509–512,517. Missing or failing evidence explicitly prevents publication in U. |
| M10 — Pipeline false successes | **PARTIAL** | S:71–73,85–88,119–121,567–578. Several original cases are fixed. Unchecked pipeline stages and substitutions remain. |
| L3 — Part 3 pseudocode | **ANSWERED** | D:485–492. `H2` is assigned by an executable command. |

### New findings from r2

| Finding | Disposition | Evidence |
|---|---|---|
| N1 — Failed observations certify locked or removed media | **PARTIAL** | S:71–76,160–175,194–199; D:333–348. The original failed-producer cases are addressed. Filtering failures can still certify absence. |
| N2 — Publication in progress | **PARTIAL** | P:517–549,572. The first submission establishes an irreversible boundary. Recovery can skip required intermediate work. |
| N3 — Repeat signing cannot be performed | **PARTIAL** | S:103–108,274–278,390–413,453–454,546–562; P:553–573. Existing-key signing is implemented. The prescribed recovery procedure is not executable in every state where it is authorized. |
| N4 — Filled or incomplete sheet accepted | **PARTIAL** | V:139–194. Already-filled sheets and missing marks are rejected. Template identity remains insufficient. |
| N5 — Approval of unread content | **ANSWERED** | P:189–207. Both readings precede approval. |
| N6 — Image comparison on 64 bits | **PARTIAL** | S:85–88,205–207; P:162–168; D:152–158. Full comparison is required, but a failed enumeration can produce a valid-looking digest. |
| N7 — Non-atomic filler output | **ANSWERED** | V:29–32,197–203. All sheets are written and flushed before the destination directory is published. |

**Total — 8 ANSWERED, 11 PARTIAL, 0 NOT ANSWERED.**

## 2. New HIGH and MEDIUM problems introduced by the fixes

### HIGH — N8. State P authorizes a re-signing sitting whose prerequisites do not exist

P:523–539,547–549,553–569; S:274–278,403–405.

Consider this permitted sequence.

1. A passes.
2. ORCID publishes the SLH fingerprint. Zenodo has not.
3. An archive signature is lost.
4. The owner follows the state P recovery instruction.

The re-signing sitting requires the published DER file, both channels, the bootstrap record and the custody record's LUKS UUID.

The second channel is incomplete by construction. The DER file, bootstrap record and custody record are outputs of C, which occurs in K.

Even reaching K does not establish that C has completed.

**Fix:** Require completion of channel reconciliation and preservation of the necessary original evidence before entering re-signing. Alternatively, define a separate recovery entry using independently authenticated first-sitting evidence available before C.

### HIGH — N9. Recovery can bypass required records and leave the wrong release evidence published

P:532–549,555–573; S:551–564.

Two transitions are incomplete.

- A channel or record correction in P directs the owner to repeat D. C may never have occurred.
- Re-signing directs the owner to perform A without A3, then D. It never directs the owner to publish the replacement `record.txt`, update the evidence record or reconcile the original archive and signature hashes with their replacements.

The replacement record identifies the newly signed archive and signatures. The original published record can therefore describe different artifacts from those ultimately released.

A5 also requires every restore and inventory **of this sitting**, neither of which the re-signing sitting performs.

**Fix:** Define the recovery sequence through completion or reconciliation of C before D. Preserve both sitting records, explicitly link the replacement artifacts, and specify which original custody evidence carries forward and which evidence must be produced anew.

### HIGH — N10. Re-signing inherits a contradictory key-destruction instruction

P:452–456,523–524,544–551,569–572.

The re-signing procedure explicitly imports step 2.16.

Its failure instruction says the SLH and NEXT keys are unpublished and their sticks are reformatted before reuse. In a re-signing sitting, the SLH key is already subject to the irreversible preservation rule. NEXT remains committed by the original statement.

Following the inherited instruction could destroy precisely the key material recovery is supposed to preserve.

**Fix:** Give re-signing its own failure disposition. Shut down, quarantine any incomplete OUT, preserve all original key sticks and apply the P/K recovery rules.

### HIGH — N11. The new template identification accepts the superseded ceremony

V:139–174,179–194; P:26–29; D:29–30.

I ran the current validation and substitution code in memory against the actual production and dry-run templates from commit `0c7cafa`, immediately preceding these fixes.

| Input | Current title and mark validation |
|---|---|
| Current production sheet | PASS |
| Current dry-run sheet | PASS |
| Superseded production sheet | PASS |
| Superseded dry-run sheet | PASS |

Both superseded sheets also completed substitution with zero accumulated errors using supplied test values.

This is consequential because those sheets lack the very procedural corrections under review. They can receive current computed values and look like newly prepared ceremony sheets. Refilling and comparing the same stale input will reproduce the error.

The second opening of each input at V:180 also separates validation from the bytes actually filled.

**Fix:** Obtain the canonical sheet bytes from an explicitly selected, reviewed Git revision and fill those bytes directly. If external sheet arguments remain supported, require byte equality with the canonical templates.

### HIGH — N12. Failed image enumeration can produce a repeatable image identity

S:38,85–88,205–207,291–293; P:162–168.

The new image calculation uses:

```bash
find . -type f -print0 | sort -z | xargs -0 sha256sum
```

The signing script does not enable `pipefail`. Moreover, `xargs` without `-r` invokes `sha256sum` even on empty input.

I substituted a failing `find` in memory. `image_id` returned success and this digest:

```text
abcfa6a9d4df344d1781bc2560b5e4cdcae08b39ed303063535e7e1e926a304a
```

Two identical enumeration failures can therefore satisfy the full 64-character comparison without identifying the image.

**Fix:** Check every pipeline stage, reject an empty file inventory and validate the final digest. Exercise failed and partial enumeration independently.

### MEDIUM — N13. The re-signing load step counts unrelated encrypted devices

S:72–75,396–405; P:302,553–569.

`step_load` requires exactly one LUKS device across the entire machine.

A locked internal encrypted disk or an encrypted Persistent Storage partition on the Tails stick contributes to that count. Neither needs to be mounted or unlocked.

Consequently, a conforming offline session with exactly one inserted SLH stick can be refused before the operator can identify it.

The notes report mocked storage testing, so this remains a platform-dependent blocker.

**Fix:** Identify the intended removable device by its recorded LUKS UUID and backing USB disk. Retain the prohibition on unexpected open mappings and mounts.

### MEDIUM — N14. The re-signing rehearsal lacks its required input preparation

P:555–573; D:240–254,508–510; S:103–106,246,274–278.

The normal dry run prepares DRY-INPUT with `reanchor.txt`. The subsequent `start dryrun-resign` requires `slh.pub.der`, generated during the preceding offline session.

The sheet never specifies how that DER file reaches the new DRY-INPUT, how its hash is checked, or how the rehearsal answers the script's question about ORCID, Zenodo and the bootstrap record for a throwaway key.

The production re-signing instructions also jump directly to `/tmp/s.sh` on a new boot without explicitly restoring steps 2.1–2.2.

**Fix:** Supply a complete short rehearsal sequence covering input preparation, script verification, comparison against the original throwaway fingerprint, expected output and acceptance.

### MEDIUM — N15. The added refusal test makes the next restore's expected result wrong

D:333–354.

Step 2.7 now has three runs. The second deliberately fails because the mapping remains open. The third succeeds.

Step 2.8 still says to expect the second run's result. A correct restore of DRY-SLH-2 therefore contradicts the printed expectation.

**Fix:** Refer to the third run or state the successful restore output explicitly.

---

The corrected steward rulings remain defensible. The original storage-producer failures are materially improved. I also confirmed that a failing `grep` in `media_mounts` and a failing `awk` in `open_crypts` can still produce successful empty observations. I count those under the existing N1/M10 findings, rather than as new findings.

The unfinished statement template and outstanding release-content prerequisites remain separately declared dependencies. This review does not establish live Tails behavior or production qualification.

ready after fixes