**Hold the dry run for corrections.** The revised procedure addresses most of r1. The remaining consequential gaps are in failure handling, approval of changed content, pre-print validation and recovery after publication begins.

Read-only throughout. Both scripts passed `bash -n`. I also exercised selected helpers and the sheet substitution logic in memory. No files changed, network calls, signing or live Tails testing.

## 1. Confirmation of r1 findings

File abbreviations below refer to the current files.

| Abbreviation | File |
|---|---|
| S | `docs/ceremony/sign-release.sh` |
| V | `docs/ceremony/release-v1-2-values.sh` |
| P | `docs/ceremony/release-v1-2-PRODUCTION-SHEET.md` |
| D | `docs/ceremony/release-v1-2-DRYRUN-SHEET.md` |
| N | `docs/ceremony/release-v1-2-NOTES.md` |
| T | `docs/releases/v1-2/reanchor-template.txt` |

### High

| Finding | Disposition | Evidence |
|---|---|---|
| H1 — Restore without passphrase evidence | **PARTIAL** | S:139–153, P:353–359, D:324–344, N:191–193,212–214. Correct locked-then-unlocked design and manual instruction. Failed observations can still establish an apparent locked state. |
| H2 — Four records without four surviving copies | **ANSWERED** | S:298–299,334–350,357,487–488, P:57–60,407–414. Distinct UUIDs, physical separation, fresh key checks on all four volumes and a mandatory inventory before signing. |
| H3 — Publication before usability | **PARTIAL** | P:484–520. A establishes usability before B. Recovery during partial publication and the proposed repeat signing remain incomplete. |
| H4 — Changed-source approval | **PARTIAL** | P:167–206. The branch and new digest approval are correct. The changed-source branch never displays the new change list for reading. |
| H5 — Incorrect sheets passing pre-print checks | **PARTIAL** | V:17–34,84–85,112–135. Named substitution and computation failures are improved. Missing required marks and already-filled sheets can still pass. |

### Medium

| Finding | Disposition | Evidence |
|---|---|---|
| M1 — Tails upgrade ruling | **PARTIAL** | N:203–205,224–226, S:46,180, P:87–88,162–165, D:152–156,503–505. Corrected rehearsal rule. Production compares only 16 hexadecimal characters of the image digest. |
| M2 — Bootstrap-record chronology | **ANSWERED** | N:199–202,219–221, T:23–24, P:505–508. The later bootstrap record references the earlier signed artifacts. |
| M3 — Statement claims unchecked | **PARTIAL** | V:83–109, T:11–29, N:227–229. Several substantive claims are checked, and the population is qualified. An arbitrary ancestor remains acceptable as the cutoff head. The cutoff itself is unchecked. Witness verification is explicitly external. |
| M4 — Tails storage identification | **PARTIAL** | S:62–75,104–111,116–124. `sudo` is consistently applied and individual disk identification is improved. Enumeration failures can still disappear. |
| M5 — Removal and isolation | **PARTIAL** | S:19–22,116–124,167,324–328,468. Cleanup ordering and wording are improved. Media enumeration and the `.pem` search still accept certain failed commands as empty results. |
| M6 — Failure after writing OUT | **PARTIAL** | S:48–53,494–503, P:455–471, D:421–434. Explicit failures, trapped signals and failed manual inspections are covered. An interrupted session without a terminal disposition still lacks an unconditional quarantine rule. |
| M7 — Statement verification and publication evidence | **ANSWERED** | P:455–458,484–495,505–509. Independent verification, photographed hashes, DER publication and stamping are all specified. |
| M8 — A14.3 evidence | **PARTIAL** | S:487–488, P:509–514. The evidence record now identifies the tests, authorship, source and uncovered cases. There is no explicit publication stop for an unmet prerequisite. |
| M9 — Production YubiKey branch | **ANSWERED** | D:13–24, P:444–448, N:184. The rehearsal limitation, inherited evidence and production stop procedure are explicit. |
| M10 — Pipeline false successes | **PARTIAL** | S:58–59,65–75,104–108,437–440,491–499, V:12,24–34. Several original examples are fixed. Storage pipelines, sorted listings and failures inside command substitutions remain consequential. |

### Low

| Finding | Disposition | Evidence |
|---|---|---|
| L1 — Displaced expected values | **ANSWERED** | P:244–247,322–329,353–372,393–405, D:221–224,293–299,324–350,372–385. Full computed values and common restore instructions are present. |
| L2 — Premature shutdown | **ANSWERED** | S:503, P:462–473, D:426–436. The terminal directs the operator to the independent inspection. |
| L3 — Part 3 pseudocode | **PARTIAL** | D:451–494. Commands, paths and deviation log are substantially improved. `H2` is described but never assigned in a command. |
| L4 — Fixed part count | **ANSWERED** | V:55–56,67–69, P:225,327, D:202,296. Both the check block and offline part count are computed. |

**Total: 7 ANSWERED, 12 PARTIAL, 0 NOT ANSWERED.**

## 2. New HIGH and MEDIUM problems introduced by the fixes

### HIGH — N1. Failed storage observations can certify a locked or removed stick

S:65–75,116–124,139–152,171–173,340–348.

The new restore check depends on distinguishing three outcomes:

- The mapping is absent.
- The mapping is present.
- The mapping could not be inspected.

The helpers collapse the first and third outcomes. `crypt_over`, `open_crypts` and `luks_dev` return the status of their final pipeline commands. A failed `lsblk` can therefore produce a successful empty result.

I confirmed with in-memory substitutions that:

- `expect_media` returned success when both enumeration producers failed.
- `unlock_fresh` printed `is inserted and LOCKED` when the UUID lookup succeeded but mapping enumeration failed.
- `wait_removed` returned success when device enumeration failed.

A later successful observation can consequently complete a restore whose locked intermediate state was never established.

The deliberate dry-run refusal at D:331–339 also permits the ordinary mounted-volume check to reject the attempt before the encrypted-mapping check is exercised.

**Fix:** Require successful enumeration before interpreting absence. Add a deliberate test with the filesystem unmounted and its encrypted mapping still open. Exercise enumeration failure separately.

### HIGH — N2. Recovery has no defined state for publication in progress

P:497–520.

B consists of two independently fallible public actions. The recovery rules cover failure in A and failure *after* B.

Consider ORCID successfully publishing K, followed by a failed Zenodo update. K now has public authentication evidence. B has not completed, and the assertion that K is authenticated by the required channels is premature.

There is also a contradiction between C publishing records and the final instruction that nothing is published until agreement.

**Fix:** Make the first attempted public update the irreversible boundary. Preserve K and NEXT from that point, record each channel's observed state, reconcile interrupted or incorrect publication, and distinguish withholding the release from withholding evidence already made public.

### HIGH — N3. The prescribed repeat signing cannot be performed by this ceremony

P:516–519, S:210–257,261–283,314–330,334–359,387–394.

The recovery instruction requires signing again with the same keys restored from an existing SLH stick.

The script only supports generating a new SLH key. Its restore operation requires a copy recorded in the current session, compares against the current session's fingerprint, tests the restored key and removes the temporary private key.

There is no entry path for an existing authenticated SLH key or preservation of the existing NEXT commitment in a later signing session.

**Fix:** Either provide a separately reviewed recovery ceremony or explicitly stop pending one. A channel correction or successful re-verification of unchanged artifacts should not itself require fresh signatures.

### HIGH — N4. The new filler accepts an already-filled or incomplete sheet

V:17–23,112–135, P:26–29, D:29–30.

The substitution loop validates marks that exist. It has no required inventory of marks, occurrences or sheet identities.

I exercised the actual substitution loop in memory with already-filled versions of both sheets, altered their contents, and supplied empty value dictionaries. Both passed unchanged with zero accumulated errors.

Consequently, an old filled production sheet can bypass even the requirement for production manual values. A deleted archive mark replaced by a stale literal has the same problem.

Refilling and comparing cannot detect a stale literal carried through both computations.

**Fix:** Require the intended pristine sheet templates and validate their required marks and occurrences before substitution. Reject already-filled input and missing production facts independently of which marks happen to remain.

### MEDIUM — N5. The production approval records reading that the procedure never performs

P:181–206, D:173–184.

The changed-source branch displays a repository-wide statistical summary and the full changes to three programs. It generates the new release change list, hashes it, and asks the operator to attest to reading the changes.

It never displays `/tmp/diff.txt`. Other changed archive members receive no corresponding substantive reading.

**Fix:** Display and read the new change list before approval, retaining the independent Git inspection of the three programs.

### MEDIUM — N6. The new image identity check is weaker than the corrected ruling

S:46,177–181, P:87–88,162–165, D:152–156, N:224–226.

The script hashes `filesystem.squashfs`. Production compares only the first and last eight hexadecimal characters. That establishes agreement on 64 selected bits of one image component.

The corrected ruling says the image SHA-256 must match.

**Fix:** Require comparison of the full photographed digest and identify precisely which image component it covers. Preserve the same-stick and repeat-rehearsal rules.

### MEDIUM — N7. A failed fill can leave usable-looking output

V:21–24,129–135.

The script creates its destination before validation and writes completed sheets individually. A failure opening or writing the second sheet leaves the first `.filled.md` available.

This contradicts the stated failure behavior at V:11 and N:175.

**Fix:** Write all outputs into a temporary directory and publish the completed directory only after every write succeeds.

---

The corrected steward rulings on same-boot restoration, bootstrap-record direction and repeat rehearsal are defensible. The inventory's four-copy reconciliation is also sound for the original accidental-reformatting scenario, subject to N1.

The unfinished template and outstanding release-content prerequisites remain separately declared dependencies. I have not counted them as newly introduced findings.

ready after fixes