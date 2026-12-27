Reviewed `steward/production-sheet` at `f254ed6` against `a0dfc63`. **Nine findings answered, six partial, none unanswered.** No files changed.

## HIGH

| Finding | Status | Assessment |
|---|---|---|
| H1 — Reliance on invalid receipts | **ANSWERED** | `docs/releases/v1-2/service-page.template.html:147–156` explicitly requires `VALID_STRICT`, explains both other verdicts, and connects extraction to comparison with `&&`. |
| H2 — Loss or compromise | **PARTIAL** | `docs/ceremony/release-v1-2-PRODUCTION-SHEET.md:610–615` correctly names both keys and all three conditions. The pre-P qualification still leaves an exception that A14.2 item 4 does not state. |

**H2 remains consequential.** The sheet permits a written steward ruling concerning reuse of YubiKey B before P and limits the SLH override to state P onward. `docs/phase-0-prereg-amendment-14.md:159–164` contains neither qualification. The distinction between abandoning an unpublished candidate and recovering from actual key compromise needs explicit resolution. A written ruling cannot restore continuity after an established A14.2 item 4 event.

## MEDIUM

| Finding | Status | Assessment |
|---|---|---|
| M1 — Retry permission | **PARTIAL** | `docs/ceremony/release-v1-2-PRODUCTION-SHEET.md:70–73,319–324,363–369` subordinates the stop rule, names the refusals and restarts inventory. The identification condition still needs tightening. |
| M2 — Approval account | **ANSWERED** | `docs/ceremony/release-v1-2-PRODUCTION-SHEET.md:236–249` accounts for regenerated `RELEASE.json`, identifies the external script and confines the verification claim to the 44 retained receipts. The configuration files are among the named changes. |
| M3 — Publication dependencies | **ANSWERED** | `docs/ceremony/release-v1-2-PRODUCTION-SHEET.md:543–545,587–596` requires both fingerprints, publishes the named P-256 key and provides an archive-specific timestamp, upgrade and confirmation sequence. `docs/releases/v1-2/service-page.template.html:116,130–131,159` distinguishes pending proof from confirmation. |
| M4 — First acceptance | **ANSWERED** | `docs/releases/v1-2/service-page.template.html:132–146` supplies the prerequisites, qualification requirement, custom tool paths, unspaced fingerprints, fresh directories and both success messages plus exit zero. |
| M5 — Height integrity | **PARTIAL** | `scripts/receipt-heights.py:8–16,23–44,50–58` rejects duplicate JSON keys and multiple layers, checks consecutive links and explicitly limits the claim to stated heights. Existing-row validation remains insufficient. |
| M6 — Receipt discovery | **PARTIAL** | `scripts/receipt-heights.py:53–60,82–90` accounts for legacy and unexpected objects. Reconciliation establishes substantially less than completed-receipt coverage. |
| M7 — Approval amendment | **ANSWERED** | `docs/V1-RELEASE-PROCEDURE.md:73–78,134–138` consistently scopes the earlier reading obligations to release 1 and describes the evidence without claiming exhaustive review. |

### Remaining medium issues

**M1.** Seeing only the expected physical stick does not establish that the reported offending volume belongs to it. `docs/ceremony/sign-release.sh:189–200,215–229` can report a mounted volume or encrypted mapping independently of the expected stick's identity. Require positive identification of the reported mount or mapping as belonging to the expected stick, with no unexplained volume. Also make the instructions at sheet lines 367–369 expressly conditional on that identification.

**M5.** I confirmed in memory that the new row expression accepts a reversed run such as `981000-980999:` followed by 64 hexadecimal characters. Such a row suppresses recollection. A syntactically intact row missing an entire trailing run also survives. Validate run ordering and bounds, and compare retained rows against available original objects before they expire. The explicit disclaimer about unverified header labels answers that separate part of the original finding.

**M6.** Two distinct gaps remain.

- A nonexistent or empty report directory produces an empty completion set and a successful reconciliation. `scripts/receipt-heights.py:83–89`.
- The comparison uses 12-character request prefixes. Even a full request ID would be insufficient because a stale result object can exist under the same request with another digest. `service/issuer/tessera_issue/pipeline.py:1318–1325` writes the result before committing completion. `service/issuer/tessera_issue/api.py:170–176` identifies the durable completion digest as authoritative.

The latter matters because `docs/releases/v1-3/README.md:3–7` still states the objective as every receipt. Reconcile against completed receipt digests and detect missing report coverage, or explicitly narrow the collection claim.

## LOW

| Finding | Status | Assessment |
|---|---|---|
| L1 — Historical source pin | **ANSWERED** | `docs/ceremony/release-v1-2-values.sh:28–29` pins the full rehearsed commit. |
| L2 — Obsolete dry-run mode | **PARTIAL** | `docs/ceremony/release-v1-2-values.sh:6–7,24–27` rejects dry-run mode, but the usage error still advertises `production\|dryrun`. |
| L3 — Literal directory listing | **ANSWERED** | `docs/ceremony/release-v1-2-PRODUCTION-SHEET.md:476` explains `.` and `..`. |
| L4 — Page generator | **ANSWERED** | `scripts/make-release2-page.py:18–28` validates the operation, fingerprint form, both mark counts and four approved source references. |
| L5 — Concurrent writers | **ANSWERED** | `scripts/receipt-heights.py:15,47–52,77–80` uses an exclusive lock, unique temporary file and atomic replacement, and labels S3 modification time correctly. |
| L6 — Public contract boundaries | **PARTIAL** | `docs/releases/v1-2/service-page.template.html:60–70,82–83,147` adds the window limitation, standing and UTC qualification. G10's protection of honestly signed material following authority capture remains absent. |

## Confirmation checks

- All **54 filler marks across 21 names** match the production requirements.
- The page contains exactly five ungrouped fingerprint marks, one grouped mark and four approved source references.
- All **49** migrated TSV entries preserve their previous receipt digest, modification time and expanded height list.
- Steps 3–7 agree with the frozen acceptance and acquisition interfaces and the verifier's canonical verdict output.

No additional HIGH or MEDIUM findings beyond the residuals above. Checks were local and read-only. I did not exercise AWS, publication, physical media or signing hardware.

**Production sheet with filler — publish after fixes**  
**Service page with generator — publish as is**  
**`receipt-heights.py` — publish after fixes**

