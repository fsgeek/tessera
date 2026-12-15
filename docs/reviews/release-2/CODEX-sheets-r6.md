**6 ANSWERED, 3 PARTIAL, 0 NOT ANSWERED.**

Read-only throughout. Both scripts passed `bash -n`. Both r6 sheets match their required mark tables. I exercised the storage filters with simulated output failures. No files changed, network calls, signing or live Tails testing.

| Abbreviation | File |
|---|---|
| S | `docs/ceremony/sign-release.sh` |
| P | `docs/ceremony/release-v1-2-PRODUCTION-SHEET.md` |
| D | `docs/ceremony/release-v1-2-DRYRUN-SHEET.md` |
| N | `docs/ceremony/release-v1-2-NOTES.md` |
| H | `scripts/hooks/post-commit` |

## 1. Confirmation of r5 findings

| Finding | Disposition | Evidence |
|---|---|---|
| M4 — Tails storage identification | **ANSWERED** | S:76–101,138–164. Filter output failures propagate. |
| M5 — Removal and isolation | **ANSWERED** | S:82–94,168–179,228–233. Failed filtering cannot certify absence in the tested paths. |
| M10 — Pipeline false successes | **ANSWERED** | S:84,88,117. Local `pipefail` covers both remaining storage pipelines. |
| N1 — Failed observations certify locked or removed media | **ANSWERED** | S:86–94,194–206,228–233. Simulated output failures prevented successful observations and removal confirmation. |
| N9 — Recovery bypasses records | **ANSWERED** | P:561–568. Channel correction explicitly requires K, renewed C and repeated D. |
| N17 — C's contents and completion | **PARTIAL** | P:536–556. All six paths are present. Completion inherits N23's remaining problem. |
| N22 — Records stale after channel correction | **ANSWERED** | P:563–566. Both channels are photographed again, records 4–6 updated in new commits, and C reconfirmed before D. |
| N23 — Commit taken as stamping | **PARTIAL** | P:536–538,552–556. Proof existence is required, but the new check can accept an uncommitted or invalid proof. |
| N24 — Partial release publication | **PARTIAL** | P:558–560,570–586. The irreversible boundary and retry rule are explicit. The recovery instructions still have two gaps below. |

## 2. New HIGH or MEDIUM problems introduced by the fixes

### MEDIUM — N25. A local `.ots` file can satisfy C without preserved stamp evidence

P:536–538,552–556; H:39–56.

The hook creates the stamp before committing its two files. If stamping succeeds and the subsequent `git add` or `git commit` fails, the `.ots` file remains locally. The sheet's `ls` succeeds. Its missing-proof recovery rule never applies.

An empty, malformed or unrelated proof under the expected filename also satisfies that test.

**Fix:** Require the commit-ID file and its corresponding initial proof to be committed, readable and correctly bound to the expected commit-ID bytes. Retain deferred Bitcoin anchoring.

### MEDIUM — N26. The partial-publication rule references files D never accepted

P:558–560,570–576.

D accepts the archive and signatures. R also publishes the relying-party guide and service-page text.

If publication stops after the signed archive becomes public, the instruction to finish with the same files D accepted supplies no authoritative comparison value for the guide or page. The SHA-256 completion test consequently lacks a defined reference for those two objects.

**Fix:** Identify and freeze their exact publication bytes before R begins. Require comparison against those retained versions.

### MEDIUM — N27. R's new exclusive halt rule conflicts with the general halt rule

P:573–586.

Suppose publication is interrupted after the archive becomes public and an SLH stick subsequently fails. R says to halt **only** for an irreplaceable public mismatch or downloaded-copy refusal. The general rule expressly requires a halt for stick failure.

The general instruction to withhold release 2 also remains impossible to perform literally once R has begun.

**Fix:** Limit R's exclusive rule to publication failures involving intact accepted material. Preserve the general custody and compromise rules explicitly. For a halt after R begins, stop further publication and record what is already public.

The downloaded-copy acceptance check should also be an explicit instruction with a required successful result, rather than appearing solely as a condition for halting (P:574–576).

---

The correction loop and filtered-output changes introduce no further HIGH or MEDIUM findings. I accept all three named residuals (N:326–330) and the corrected steward rulings (N:332–368).

The unfinished statement template and release-content prerequisites remain separately declared dependencies (T:11–29, `docs/releases/v1-2/reanchor-template.txt`; N:369–376).

ready after fixes