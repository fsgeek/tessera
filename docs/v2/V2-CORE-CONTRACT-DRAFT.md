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

**Design principle: compromise is made visible, never erased** (author, 2026-12-03 and 2026-12-12). When a key, a
member or a dependency fails, V2 records the failure as a dated, anchored entry and leaves everything before it in
place; the adjudicator places each receipt against that date from its own evidence. V2 never takes the opposite
route, rolling a log back to before the compromise (permitted by RFC 9943 §9.4.2), because that makes the
compromise invisible and lets an operator withdraw entries by declaring one.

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
- **O-8** key event: the key configuration now in force (keys, threshold, algorithm families) **and the digest of the
  next key configuration** (the forward reference, C-8), the previous key event's digest, signatures, anchor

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
- **C-8 [observable] Forward reference: every key event pre-selects the next value.** Each key event (O-8) for a
  member's signing keys, and for Tessera's root and release keys, commits to the digest of the **next** key
  configuration. A successor is valid only if it matches that digest and its key event is signed by the successor
  keys. The next keys are generated in advance and held in custody separate from the current keys. Consequences:
  a compromised current key **cannot name its own successor**; any continuation must use the pre-selected next value,
  so a thief who continues collides with the legitimate holder's event (equivocation, visible once the two meet) and
  a thief who doesn't is simply off the lineage; the legitimate holder recovers by rotating to the pre-committed
  keys, and that rotation is the dated, anchored point of compromise. *Why it is not "just a sequence number":* a
  sequence plus previous-hash rule gives the same split-brain evidence for ordinary entries (Codex, 2026-07-19), but
  only a commitment to the next **key** constrains who may succeed; this clause is about succession. *Conditional
  on* the legitimate holder continuing to publish and conflicting events reaching a common observer; a compromise of
  current and next keys together defeats it (hence separate custody). *(The author's id-of-next design, July 2026;
  KERI pre-rotation is prior art. It has fallen out of the spec more than once; author, 2026-12-12: "the forward
  reference is our key to visibility, because a compromised key must use the pre-selected 'next value'.")*
  **Required test vectors (so the clause can't be simplified away silently):** (a) a key event signed by the current
  keys that names a successor whose digest differs from the committed one → rejected; (b) a valid rotation to the
  committed next keys → accepted; (c) two different key events at the same position, both signed by the current keys
  → reported as equivocation, neither silently preferred. A backward-only chain (sequence + previous hash) passes (c)
  and fails (a); that difference is the point of the forward chain. *Anti-pattern noted 2026-12-12:* forward links
  get normalised into the familiar backward shape and dropped as redundant.
- **C-9 [observable] Each attestation carries its predecessor's handle.** Every member receipt names the handle
  (digest) of the previous entry in that member's lineage. A thief using a stolen key must carry the same handle, so
  its continuation occupies the legitimate entry's position: two receipts naming one predecessor are portable,
  offline evidence of equivocation, needing neither the log nor the member. This is the per-attestation forward
  reference (the author's July "id-of-next"), in its simplest sufficient form. *Guarantee: visibility, not
  prevention.* A thief who keeps every victim from ever seeing the real chain is not caught; that is accepted,
  because hiding the fork means controlling everything a victim sees from Tessera, at which point standing up one's
  own service is easier (author, 2026-12-12). *Upgrade path, not adopted:* prevention would need a value only the
  holder can produce, defined from a seed by a verifiable function: a reverse hash chain (v_n = seed,
  v_{i-1} = H(v_i), v_0 published in a key event, entry i reveals v_i), seed held apart from the signing key.
- **C-6 [observable]** Acceptance policies are the adjudicator's. The core defines no single acceptance rule, but
  every **default** policy shipped with it requires diversity of hardness assumptions in **every** qualifying
  quorum (V2C #2), counting declared independence (V2C #2a).

## 4. Timing

- **T-1 [observable, ordering]** Within one member's log, entry order is the index order, and every log head
  commits to all earlier entries (C-1). No order is promised **between** members' logs.
- **T-2 [observable, reported, not promised]** Each member receipt's anchor time is reported as evidence (the
  block that proves existence). No bound is promised on how long anchoring takes.
- **T-3 [observable, not promised]** No bound on acceptance latency, availability, or the gap between a member's
  windows. A front may stagger members (UNDECIDED-4), but the contract promises no continuity.
- **T-4 [observable, ordering]** A revocation's own log position and anchor are reported. The report says a
  revocation came *after* the revoked entry only if both are in the same log (T-1), or if their anchors' blocks are
  ordered with the stated burial depth. Otherwise the order is reported as unknown.

Tessera's history argues for few promised bounds: Amendment 12 took six review rounds to remove bounds the system
could not keep. Timing differences between builders count as findings only where a clause above promises an
ordering.

## 5. Departures from Certificate Transparency (named on purpose)

Revocation (CT has none); signatures from several members under different hardness assumptions, as separate
single-signer receipts; no operator rollback (vs RFC 9943 §9.4.2); per-signature evidence reported to an adjudicator
instead of one verdict; statements signed by the client (SCITT issuer), not by the log.

## 6. Failure model (F-n): dependencies as failure domains

Every member that depends on a failed domain fails with it. For each cell, "holds" means what the contract still
guarantees, and "lost" means what the evidence report must make visible rather than hide.

| Id | Domain | Mode | Holds | Lost, and how the report shows it |
|---|---|---|---|---|
| F-1 | one algorithm family | broken from date D | receipts from members using other families; anchors dated before D | that family's signatures after D: reported with family and anchor time, so the adjudicator can discount them |
| F-2 | one hash function (SHA-256) | weakened | signatures (they commit to more than the anchor) | anchor and inclusion evidence: reported as resting on that hash |
| F-3 | a member's operator | coerced or compromised | other members' logs; that member's past heads (C-1, checkable by consistency proofs) | that member's future entries: equivocation shows as inconsistent heads |
| F-4 | a member's operator | absent | other members | that member's new receipts; its past ones still verify from preserved evidence |
| F-5 | an account, identity provider or registrar | captured | members that don't share it | every member that declared it (O-6); the report lists the shared domain |
| F-6 | an account, identity provider or registrar | terminated | members that don't share it | as F-4, for each member that declared it |
| F-7 | a jurisdiction | compelled (sign, refuse or censor) | members in other jurisdictions | as F-3 or F-4, for members in it |
| F-8 | the network | partitioned | each side's logs remain internally consistent | cross-member collection during the partition; no ordering between members (T-1) |
| F-9 | **an undeclared or falsely declared dependency** | any of F-1..F-8 | only what holds without trusting declarations | independence the adjudicator counted on: the report marks independence as *declared*, never *verified*, unless separately evidenced |
| F-10 | the client | equivocates (two statements for one purpose) | each statement's own evidence | which statement is "the" one: not decided by the core |
| F-11 | the client | loses its key | past statements | withdrawals (C-7) by that client from then on: an attacker holding the key can file them, so they show as withdrawals by that key, dated |
| F-12 | a verifier implementation | lenient (accepts stripped signatures, downgrades or a missing quorum member) | nothing that depends on that verifier | C-4: a complete report makes leniency visible; tests must include stripped and downgraded bundles |

## UNDECIDED

- **UNDECIDED-1** Wire encoding of O-1..O-7 (COSE per RFC 9942, or Tessera canonical JSON per RFC 8785).
- **UNDECIDED-2** The algorithm identifier for SLH-DSA in COSE (no IANA registration as of 2026-12-07).
- ~~**UNDECIDED-3** Who may revoke an entry.~~ Decided as C-7 (2026-12-11). The id stays listed, not reused.
- **UNDECIDED-4** Window rules per member (90-day windows with gaps, or overlapping windows), and how a front
  staggers them.
- ~~**UNDECIDED-5** What exactly the forward value is, per attestation (C-8 settles it for key succession only). The
  author's July design was a UUID declared in attestation N and carried in N+1; on 2026-12-12 he asked whether N's
  handle would do, "the goal is just to force a specific aspect of the next attestation, so a key compromise is
  visible." Options: (1) **N's handle** in N+1: forks visible when they meet, the same as a public UUID with less
  state, and largely given by each member's Merkle log already (C-1, F-3); (2) **a secret forward chain**: N commits to
  H(s_{N+1}), N+1 reveals s_{N+1}, seed offline and apart from the signing key, so a stolen key alone cannot get ahead
  of the real head, at the cost of a finite chain re-seeded by key events and serialized issuance. Deciding question
  (to the author): visibility only (1), or prevention of extension too (2)?~~ Decided as C-9 (2026-12-12): option (1),
  visibility; (2) kept as the upgrade path. The id stays listed, not reused.
