**7 ANSWERED, 6 PARTIAL, 0 NOT ANSWERED.**

Read-only throughout. Both scripts passed `bash -n`. Both r5 sheets match their required mark tables. I exercised selected helpers with in-memory failure substitutions. No files changed, network calls, signing or live Tails testing.

The r4 review's table contains seven PARTIAL findings, as the steward correctly observes at N:297.

| Abbreviation | File |
|---|---|
| S | `docs/ceremony/sign-release.sh` |
| V | `docs/ceremony/release-v1-2-values.sh` |
| P | `docs/ceremony/release-v1-2-PRODUCTION-SHEET.md` |
| D | `docs/ceremony/release-v1-2-DRYRUN-SHEET.md` |
| N | `docs/ceremony/release-v1-2-NOTES.md` |
| T | `docs/releases/v1-2/reanchor-template.txt` |

## 1. Confirmation of r4 findings

| Finding | Disposition | Evidence |
|---|---|---|
| H3 — Publication before usability | **ANSWERED** | P:498–534,553–564. Initial usability precedes publication. Both channels must reach K before C, and D must accept before R. |
| M4 — Tails storage identification | **PARTIAL** | S:69–101,138–164. Captured observations and terminal markers address failed reads. Filtered output failures can still produce successful empty observations. |
| M5 — Removal and isolation | **PARTIAL** | S:82–94,168–179,228–233. The enumeration and read checks work. Failed output from the filtering helpers can still certify absence. |
| M10 — Pipeline false successes | **PARTIAL** | S:84,88,117,561–573. The image digest and final OUT listing are fixed. Two storage pipelines still discard producer failure. |
| N1 — Failed observations certify locked or removed media | **PARTIAL** | S:86–94,194–206,228–233. Failed reads are rejected. Failed filtered output can still establish an apparently locked or removed device. |
| N2 — Publication in progress | **ANSWERED** | P:524–536,566–574. The irreversible boundary is submission. A failed or incorrect channel remains in step 2 until both channels are correct. |
| N9 — Recovery bypasses records | **PARTIAL** | P:536–560. The normal sequence is correct. D's channel-correction branch still permits an ambiguous return directly to D, discussed below. |
| N16 — Correcting P can authorize C before K | **ANSWERED** | P:498–499,528–536. Step 2 explicitly requires both photographed channels before step 3. |
| N17 — C's contents and completion | **PARTIAL** | P:536–551,562–564. Six logical records and DER reuse are explicit. Records 4–6 lack the promised file paths, and completion checks commitment alone despite the stamping requirement. |
| N18 — Overlapping halt and correction rules | **ANSWERED** | P:553–560,566–574. A demonstrated single-source disagreement with unchanged signed material is correctable. Other refusals halt. The loss-or-compromise rule controls. |
| N19 — Sheet commit lost at handoff | **ANSWERED** | V:25–44,52–54,85,153–167; P:78–79,138–154; D:75–76,128–144. The full selected commit reaches both printouts and both exact-object retrieval commands. |
| N20 — Failed Bash reads certify absence | **ANSWERED** | S:69–75,78–101,147–159. The terminal marker detects an incomplete `mapfile` read. My simulated short read returned failure. The remaining output problem occurs after successful consumption. |
| N21 — Empty manifest hashed after producer failure | **ANSWERED** | S:106–118. Local `pipefail` rejects the failed producer. A simulated three-component inventory succeeded normally and returned failure with the manifest `printf` disabled. |

## 2. New HIGH and MEDIUM problems introduced by the fixes

### MEDIUM — N22. Correcting a channel after D can leave the published records stale

P:531–547,549–558.

Consider a channel that was correct at step 2, changed before D, and was subsequently corrected under D's exception.

Step 4 says to return to step 2's correction rule, then repeat step 4. The general sequencing rule suggests repeating step 3, but the specific recovery instruction does not expressly require it.

The correction produces new dated channel evidence affecting three records.

- Record 4 contains both channel entries and dates.
- Record 5 contains both channels and dates.
- Record 6 contains the channel photographs.

D can subsequently accept the corrected fingerprints while those records omit the correction.

**Fix:** After a channel correction, explicitly re-establish K, update affected records in new commits, reconfirm C completion, then repeat D.

### MEDIUM — N23. Step 3 treats a successful commit as sufficient evidence of stamping

P:536–537,549–551; N:302.

The six-record enumeration substantially improves the procedure. However, the statement that the hook stamps each commit is an assumption about the hook's operation. The completion instruction asks only whether all six records were committed.

A successful commit without a successfully obtained timestamp proof therefore satisfies the written completion test.

**Fix:** Require confirmation that each applicable commit has its initial OpenTimestamps proof before declaring C complete. Retain the existing provision for subsequent proof upgrades.

### MEDIUM — N24. The new linear sequence has no workable recovery rule for partial release publication

P:498–499,562–570.

Step 5 publishes several objects. Suppose the archive and its signatures become public, but publication of the guide or service-page text fails.

The general halt rule then applies because step 5 has no correction rule. It directs the owner to withhold a release whose signed archive is already public, pending a separate re-signing ceremony.

The signed material may remain entirely sound.

**Fix:** Define the irreversible boundary within R and permit completion of interrupted publication using the already accepted, unchanged files. Reserve the halt for failures that undermine those files or their acceptance.

---

The filtered-output residual under M4, M5, M10 and N1 is reproducible. With successful device enumeration and failed filtered output, `open_crypts`, `crypt_over` and `luks_dev` returned success with empty results. `wait_removed` consequently returned success for a device still present in the supplied observation. This is a continuing finding, so I have not counted it as new.

The corrected steward rulings remain defensible. The unfinished statement template (T:11–29) and outstanding release-content prerequisites (N:352–359) remain separately declared dependencies.

ready after fixes