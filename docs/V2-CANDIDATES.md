# V2 candidates (steward's list, started 2026-12-05)

V1 shipped on 2026-12-03 and is treated as a **beta** (author and steward, 2026-12-05). A mandatory gap of more than
nine days between 90-day windows (A12.2), one key holder, and classical-only authorship keys make it unsuitable as
anyone's sole attestation. V2 should solve several of these at once. These are candidates, not decisions: each needs
its own design, review and, where it changes registered text, an amendment.

| # | Candidate | What it solves | Origin |
|---|---|---|---|
| 1 | **Federation:** a front endpoint (Azure, Cloudflare or the client itself) invokes independent issuers' APIs and collects their signatures. Acceptance is k-of-n. | Window gaps (stagger the members' windows); independence, once members have different operators; censorship by one issuer | Author, 2026-12-03 |
| 2 | **Diversity of hardness assumptions, required:** among the k signatures, at least one hash-based (SLH-DSA), one lattice (ML-DSA) and one classical, enforced for **every** qualifying quorum (a plain k-of-n can be met within one family; Codex, 2026-12-07). | The claim is not "stronger" (a forger's costs add, they don't multiply, as with concatenated hashes, Joux 2004). It is that **an adjudicator's inference survives any single break**: evidence stays credible until every member's assumption has fallen, and each signature's anchor dates it against when its assumption fell. Weaknesses that share an assumption fall together, however many signers there are. | Author and steward, 2026-12-03/05 |
| 2a | **Independence, declared and countable:** each member publishes its dependencies (operator, jurisdiction, cloud accounts, key custody, identity provider, DNS registrar), and acceptance counts independence on those dimensions as well as on hardness assumptions. No federated login between members, or between the systems any member's trust depends on | The federation's value is its independence (author, 2026-12-07). Members that share an identity provider, account, registrar, operator or jurisdiction can fail together, whatever their algorithms. "Sign in with Google" is a small One Ring | Author and steward, 2026-12-07 |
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
| 14 | **Adjudicator judges** (test instrument first): panels from different model families plus at least one human legal or archival reader. They get only the preservation bundle and a dated scenario ("2061; P-256 broken in 2041; was this attested in 2027?"), with genuine, forged-after-break, stripped, unrenewed and undeclared-dependency cases. Conclusions are pre-registered. **Scored on justification by citation:** every step cites a bundle element that can be checked mechanically; an uncheckable citation fails the judge. Re-run over time | Shows whether the bundle lets a future adjudicator decide, rather than assuming it does. Divergence between judges is a finding about the bundle or the claims. Citation scoring keeps a model from winging it. Whether judges could become part of the service (adjudication witnesses) is left open | Author and steward, 2026-12-07 |
| 15 | **What the adjudicator needs, as the preservation-bundle clause:** claims and limits; the evidence; a reimplementable specification with copies of the standards it depends on (by hash); test vectors; trust evidence; block headers; the renewal history. The adjudicator brings only the dates of breaks | The adjudicator can reconstruct the verifier rather than depend on ours (the khipukamayuq lesson: preserve the reading, not only the knots) | Author and steward, 2026-12-07 |
| 12 | **Usage examples:** how to use attestation, not only what it provides | The service page says what receipts are, not yet how to use them | Author, 2026-12-02 |

Not V2 work but due before or around it: `docs/ceremony/PROTOCOL-ISSUES.md` (before any other operator); the
successor window and its client notice (by 2027-01-09); release 2 with the hash-based key; a durable timer on the NUC
for the steward's daily check.

## Direction (author, 2026-12-05): V2 is driven by commercial use

Arenas named: agentic contracts (the easiest entry: modules for existing agent frameworks, then promote them; no
contacts, few entrenched players); academic references (RefChecker plus HotCRP, a warm path through Russinovich and
Kohler; the need is a **cache** of attested reference checks plus **revocation**, which leads to the append-only log
and C-7); regulatory compliance (the Titan motivation) and law, both through strategic partners. Funding note: the
independence that makes federation valuable makes it unattractive to investors. The likely shape is a protocol plus
members who each earn their own living, like notaries, CT logs or Let's Encrypt.

## Adjacent project noted 2026-12-12: lexagor/tessera (not ours)

A separate project also called Tessera (github.com/lexagor/tessera; PyPI `tessera-verify`, see
`docs/incidents/2026-12-09-dependency-confusion.md`): an agent action broker that mints single-use, argument-bound
credentials and records each decision as an EIP-712 receipt signed by the broker, chained per agent and
Merkle-anchored to an Ethereum contract (`docs/rfcs/0001-action-broker.md`, first committed 2026-11-12 though dated
2026-09-15). Overlap with our V2 commercial direction (modules for agent frameworks): receipts, an offline verifier,
anchoring, export bundles for auditors. Differences: the broker vouches for its own decisions; signer keys are taken
from the broker's own endpoint; classical cryptography only; time is bounded only by the anchor batches. These are
the gaps a Tessera receipt underneath would cover, which makes them a possible complement rather than a competitor.
The name collision is an open question for the author (raised 2026-12-12).
