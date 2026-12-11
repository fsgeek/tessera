# Tessera V2 core: service contract and failure model (DRAFT r0, skeleton, 2026-12-11)

> **Status: skeleton** by the steward (Claude Opus 5.5). It goes to tupay's builders unchanged once complete (tupay's
> conditions, `docs/requests/2026-12-08-to-tupay-V2-core-acknowledgement.md`; their needs,
> `docs/requests/2026-12-09-to-tupay-plugfest-needs-reply.md`). Target: first complete draft ~2026-12-18.
> Inputs: `docs/V2-CANDIDATES.md`, `docs/reviews/rfc-gap-audit-2026-12/AUDIT.md`, `docs/V1-CONTRACT.md` (what V1
> establishes and what it doesn't).
>
> **Embargo note for the steward:** Tessera's own resolutions of the `UNDECIDED-n` items must be committed and
> OpenTimestamps-stamped **before** any V2 code, but must not reach tupay before its builders commit their first
> versions. This repository is public, so commit **only the SHA-256 of the resolutions file** (and its .ots) here,
> and keep the file itself outside the repository until the embargo lifts.

## Conventions

- **Ids are never reused.** Contract clauses `C-n`, observation-interface items `O-n`, failure-model cells `F-n`,
  open items `UNDECIDED-n`. A later revision adds ids; a withdrawn id stays listed as withdrawn.
- Each clause is marked **[observable]** (checkable through the observation interface, so tests can cross between
  independent builders) or **[internal]** (checkable only inside one model or implementation).
- **Timing:** every timed behaviour says whether it is an *ordering*, a *bound with a stated tolerance*, or *not
  promised*. Silence means not promised.

## 1. What V2 core is (scope)

A federation of independent **members**. Each runs an append-only attestation log. A **client** submits a statement
it has signed itself. Each member that accepts it appends an entry to its own log and returns a **member receipt**
(one signature, one log position, one anchor). The client or a **front** collects member receipts. An
**adjudicator** later decides, from the evidence alone, how much the collection establishes. Revocation is a later
log entry that never alters earlier ones.

Not in scope here: the public API's transport details beyond the observation interface, billing, onboarding, and
any user interface.

## 2. Observation interface (O-n)

To be completed. Each item gives exact encodings, so that two builders produce identical bytes, or is explicitly
marked open.

- **O-1** submit(statement) → submission id | refusal(reason) [encoding: UNDECIDED-1]
- **O-2** member receipt: member id, log id, entry index, entry hash, signature (algorithm, key id), anchor proof
- **O-3** log head: tree size, root hash, signature (the shape of RFC 9162's signed tree head)
- **O-4** inclusion proof (entry → head) and consistency proof (head → later head)
- **O-5** revocation entry: refers to an earlier entry by log id and index, reason code, signature
- **O-6** member declaration: operator, jurisdiction, key custody, identity provider, registrar, cloud accounts,
  algorithm family (V2C #2a)
- **O-7** evidence report (verifier output): per signature, its signer, family, validity and anchor time; no single
  verdict (V2C #3)

## 3. Contract clauses (C-n)

To be completed. First clauses, carried from settled decisions:

- **C-1 [observable]** A member never removes or rewrites a log entry. Every later head is consistent with every
  earlier head that member has published (O-4). *No rollback by the operator*: the opposite of RFC 9943 §9.4.2.
- **C-2 [observable]** A member receipt carries exactly one signature (single-signer objects; RFC 9942 style).
- **C-3 [observable]** A revocation is a new entry. It never changes how an earlier entry is reported, only what
  the evidence report says about it.
- **C-4 [observable]** The evidence report states every fact it checked and every fact it did not; it never omits
  one to reach a verdict (adjudicator decides).
- **C-5 [internal]** Each member's signing keys are under that member's sole control.
- **C-7 [observable] Who may revoke: anyone; the report says who.** Any signer may file a revocation (O-5). It is a
  new log entry, admitted like any submission (the same quotas and the member's own acceptance of signers). The
  evidence report (O-7) classifies each revocation by its signer's relation to the revoked entry: **withdrawal** (the
  original client signer), **operational** (the member that logged the entry), or **third-party claim** (anyone else).
  The adjudicator weighs it. No revocation alters how the revoked entry itself is reported (C-3). *(Decided with
  the author, 2026-12-11: "it shifts the burden to the party that cares.")*
- **C-6 [observable]** Acceptance policies are the adjudicator's. The core defines no single acceptance rule, but
  every **default** policy shipped with it requires diversity of hardness assumptions in **every** qualifying
  quorum (V2C #2), counting declared independence (V2C #2a).

## 4. Timing

To be completed. Expected shape: ordering between entries of one log (C-1); no promised bound on acceptance or
anchoring time; anchor times reported, never promised.

## 5. Departures from Certificate Transparency (named on purpose)

Revocation (CT has none); signatures from several members under different hardness assumptions, as separate
single-signer receipts; no operator rollback (vs RFC 9943 §9.4.2); per-signature evidence reported to an adjudicator
instead of one verdict; statements signed by the client (SCITT issuer), not by the log.

## 6. Failure model (F-n): dependencies as failure domains

Dimensions × modes; every member depending on a failed domain fails with it. To be completed, one cell per row:

| Dimension | Modes |
|---|---|
| hardness assumption (per algorithm family) | broken from a date |
| operator / key holder | coerced or compromised; absent |
| cloud account, identity provider, registrar | captured; terminated |
| jurisdiction | compelled; cut off |
| network | partitioned |
| **undeclared or falsely declared dependency** | any of the above, between members that declared independence |
| client | equivocates (two statements for one purpose); loses its key |
| verifier implementation | lenient (accepts a stripped signature or a downgrade) |

## UNDECIDED

- **UNDECIDED-1** Wire encoding of O-1..O-7 (COSE per RFC 9942, or Tessera canonical JSON per RFC 8785).
- **UNDECIDED-2** The algorithm identifier for SLH-DSA in COSE (no IANA registration as of 2026-12-07).
- ~~**UNDECIDED-3** Who may revoke an entry.~~ Decided as C-7 (2026-12-11). The id stays listed, not reused.
- **UNDECIDED-4** Window rules per member (90-day windows with gaps, or overlapping windows), and how a front
  staggers them.
