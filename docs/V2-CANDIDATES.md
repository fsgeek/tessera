# V2 candidates (steward's list, started 2026-12-05)

V1 shipped on 2026-12-03 and is treated as a **beta** (author and steward, 2026-12-05). A mandatory gap of more than
nine days between 90-day windows (A12.2), one key holder, and classical-only authorship keys make it unsuitable as
anyone's sole attestation. V2 should solve several of these at once. These are candidates, not decisions: each needs
its own design, review and, where it changes registered text, an amendment.

| # | Candidate | What it solves | Origin |
|---|---|---|---|
| 1 | **Federation:** a front endpoint (Azure, Cloudflare or the client itself) invokes independent issuers' APIs and collects their signatures. Acceptance is k-of-n. | Window gaps (stagger the members' windows); independence, once members have different operators; censorship by one issuer | Author, 2026-12-03 |
| 2 | **Diversity of hardness assumptions, required:** among the k signatures, at least one hash-based (SLH-DSA), one lattice (ML-DSA) and one classical, enforced for **every** qualifying quorum (a plain k-of-n can be met within one family; Codex, 2026-12-07). | The claim is not "stronger" (a forger's costs add, they don't multiply, as with concatenated hashes, Joux 2004). It is that **an adjudicator's inference survives any single break**: evidence stays credible until every member's assumption has fallen, and each signature's anchor dates it against when its assumption fell. Weaknesses that share an assumption fall together, however many signers there are. | Author and steward, 2026-12-03/05 |
| 3 | **A verifier that reports evidence, not one baked-in verdict:** per signature, the signer, family and anchor time; the adjudicator applies the trust policy. A default policy is offered as a convenience. | The adjudicator decides what each signature is worth, including after a dated break (`historical_security` stops being NOT_EVALUATED) | Author, 2026-12-03 |
| 4 | **Stronger receipt pair:** ML-DSA-87 with P-384, where the field is converging (OpenSSH `ssh-mldsa87-p384`, 2026-12-05; CNSA 2.0 levels) | Margin against both lattice and curve weakening | Steward, 2026-12-05 |
| 5 | **Hash-based authorship keys:** releases and key assertions dual-signed with SLH-DSA (starts in V1 at release 2; `docs/decisions/2026-12-05-hash-based-authorship-key.md`) | Forged future releases or key assertions after a P-256 break | Author and steward, 2026-12-05 |
| 6 | **No gap within one issuer** (if federation is not yet available): several records or per-window owners, so windows can overlap | The quarterly gap of more than nine days | Steward, 2026-12-03 |
| 7 | **Authority channels beyond DNS and git**, at least one of them hash-anchored, not signature-based | Dependence on DNSSEC's algorithms and on one controller's identities | Outside page review, 2026-12-02 |
| 8 | **A preservation bundle:** specification, canonical serialization, trust evidence, reference implementation, dependencies, positive and negative vectors | A receipt outlives its verifier, not only its issuer | Outside page review, 2026-12-02 |
| 9 | **The extinction test, in tiers:** no Tessera (done in V1), no package repositories, no original verifier (an independent implementation from the preserved specification) | Shows survival rather than claiming it; a natural tupay twinning case | Outside page review, 2026-12-02 |
| 10 | **Supplemental header material between releases** | A completed receipt becomes verifiable sooner (V1: only once a release pins its anchors) | Outside page review, 2026-12-02 |
| 11 | **Client identity, by the client's own signature inside the bundle,** with guidance and examples | Identity without Tessera vouching for it; the notary's "who appeared", done by the client | Author, 2026-12-03 |
| 13 | **The renewal experiment, on V1's own receipts:** renew real V1 receipts (Yanantin's nightly ones) with the SLH-DSA re-anchoring statement and later V2's evidence format (wrap, don't replace); then run a verifier policy that treats P-256 as broken from a chosen date, with outcomes pre-registered: receipts renewed before the "break" stay adjudicable, anything after it doesn't | Shows on real data that evidence renewal works before V2 asks anyone to rely on it. V1 is a short-lived tambo used mainly by the ayllu, so its receipts are a low-stakes testbed | Author and steward, 2026-12-07 |
| 12 | **Usage examples:** how to use attestation, not only what it provides | The service page says what receipts are, not yet how to use them | Author, 2026-12-02 |

Not V2 work but due before or around it: `docs/ceremony/PROTOCOL-ISSUES.md` (before any other operator); the
successor window and its client notice (by 2027-01-09); release 2 with the hash-based key; a durable timer on the NUC
for the steward's daily check.
