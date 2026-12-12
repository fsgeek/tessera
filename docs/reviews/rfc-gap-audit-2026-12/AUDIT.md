# RFC gap audit for V2 design

> **Status: steward's working review, 2026-12-07. Decides nothing; input to V2 design.** It changes no registered
> text. Ratings and recommendations are the reviewer's.
>
> **Sources.** RFC 9943 from `docs/references/rfc9943.txt`. RFC 3161, 5816, 4998, 9162 and 9942 fetched from
> `https://www.rfc-editor.org/rfc/rfcNNNN.txt` on 2026-12-07 and read in the parts cited. The IANA COSE Algorithms
> registry (`https://www.iana.org/assignments/cose/algorithms.csv`) fetched the same day. Tessera citations are to
> `docs/V1-CONTRACT.md` (CONTRACT), `docs/V1-PROFILE.md` (PROFILE), `formal/p8/ENCODING-V1.md` (ENC) and
> `docs/V2-CANDIDATES.md` (V2C).
>
> **Status of the COSE receipt specification.** It is published: **RFC 9942**, "CBOR Object Signing and Encryption
> (COSE) Receipts", Standards Track, June 2026. RFC 9943 cites it normatively (§3, §5.1: "TSs MUST produce COSE
> Receipts [RFC9942]").

**Gap scale.** *none*; *format-only* (same meaning, different bytes); *semantic* (the artefact claims something
different); *architectural* (V1 lacks the component or role the RFC assumes).

## 1. RFC 3161 (Time-Stamp Protocol), with RFC 5816

**What it requires.** A TSA is a trusted third party that, per §2.1, MUST: use a trustworthy time source and put a
trustworthy time in each token (items 1–2); give each token a unique serial number (item 3; §2.4.2 says uniqueness
must survive a crash); name a policy OID (item 5); "only time-stamp a hash representation of the datum" and "not
examine the imprint being time-stamped in any way" beyond checking its length (items 6–8); not identify the requester
(item 9); and sign with a key reserved for time-stamping (item 10), whose certificate carries a critical
`id-kp-timeStamping` extended key usage (§2.3). The token is CMS `SignedData` over DER `TSTInfo` (§2.4.2), with
`genTime` the TSA's creation time, optional `accuracy`, and the nonce echoed if one was sent. §2.4.2 also says the
token "MUST NOT contain any signatures other than the signature of the TSA." RFC 5816 §2.2.1 keeps that sentence and
lets the certificate identifier be ESSCertIDv2, which allows non-SHA-1 certificate hashes. The requester SHALL check
the imprint, the certificate identifier and timeliness (§2.2). §4 items 1–3 handle key retirement and compromise
through CRL reason codes, and recommend re-stamping or notarizing tokens before keys expire.

**What V1 does instead.**
- It signs the **content**, not a hash. The client's value is `common.content` inside the signed payload (ENC §3.2),
  and the receipt carries it (PROFILE §2.1 member 2). That is the reverse of §2.1 items 6 and 8.
- It carries **two signatures**, ML-DSA-65 and OpenPGP P-256, over separate frames, joined in `A_sig` (PROFILE §1
  "Branch recorded", §8). §2.4.2's single-signature rule excludes this.
- Its **time is Bitcoin's**, not the issuer's clock: T is the lowest qualifying block's nTime (PROFILE §7.1). It
  claims "existed by a block", and real time only under A-UTC (CONTRACT §2, G5 and G6). The issuer's
  `declared_issue_time` is checked against chain time (PROFILE §7.1), not trusted as `genTime`.
- **Key authority** comes from DNSSEC and a git key-assertion commit, not X.509 or EKU (CONTRACT G4; PROFILE §6).
  Revocation is `NOT_EVALUATED` (PROFILE §3.4).
- It has no nonce, no policy OID and no serial number. The receipt id, SHA-256 of `A_sig`, names a receipt, not a
  presentation (CONTRACT §3).

**Gap: semantic.** A V1 receipt is not a timestamp token with different encoding. It binds content rather than an
imprint, has two signers, and draws its time from a public chain instead of an authority's clock.

**Recommendation for V2: stay outside as an emitter; adopt as a consumer.** Emitting RFC 3161 tokens would need a
CMS/DER stack, an X.509 certificate with the critical EKU, a policy OID, crash-safe serial numbers, a hash-only
interface, and one token per member signature, since §2.4.2 forbids co-signatures. Post-quantum CMS adds a dependency
I have not checked: I do not know the RFC status of ML-DSA or SLH-DSA in CMS, and that should be checked before
costing it. The payoff, compatibility with PDF and code-signing validators, serves a market V2 is not built for. Consuming is cheap and useful. An RFC 3161 TSA can be a k-of-n federation member or an
independent clock witness over `SHA256(receipt)`. That is the U2 candidate already costed in
`docs/decisions/2026-10-17-utc-bound-and-capture-visibility.md` ("U2") and `docs/decisions/2026-10-19-horizon-cost.md`
row 18. The federation format should carry an RFC 3161
token as an opaque, typed member signature.

## 2. RFC 4998 (Evidence Record Syntax)

**What it requires.** An `EvidenceRecord` (§3.1) holds an `ArchiveTimeStampSequence` of `ArchiveTimeStampChain`s.
Each `ArchiveTimeStamp` (§4.1) is an optional reduced Merkle hash tree plus a `timeStamp` (`ContentInfo`; RFC 3161
tokens are the example; "other types of timestamp MAY be used, if they contain time data, timestamped data, and a
cryptographically secure confirmation from the TSA"). Renewal has two modes (§1.2, §5):
- **Timestamp Renewal**, when a signature algorithm or TSA key weakens: stamp the old `timeStamp`. The chain's hash
  algorithm must stay the same (§5.1, §5.2).
- **Hash-Tree Renewal**, when the tree's hash weakens: re-hash the data together with the whole prior sequence under
  a new hash and start a new chain (§5.2, steps 1–6).

Verification (§5.3) requires that each stamp be "valid relative to the time of the following Archive Timestamp", that
each chain's hash "MUST be secure at the time of the first Archive Timestamp of the following" chain, and that the last
stamp be valid now. Data needed to verify the stamps "MUST be preserved" (§4.2). Spotting algorithm weakness is
explicitly out of band (§1.2). §7 ("Redundancy") recommends "at least two redundant Evidence Records … using different
hash algorithms and different TSAs using different signature algorithms."

**What V1 does instead.** It refuses renewal. The mode is "strict only. One layer. No wrappers, no renewal" (PROFILE
§1), and a renewal wrapper is `UNVERIFIABLE / OUT_OF_PROFILE` (PROFILE §3.1 D3, case h; CONTRACT §3, a registered
false reject). `historical_security` is `NOT_EVALUATED`. The report names what an examiner would have to supply: a
safe-before cutoff per algorithm and per key (PROFILE §3.4). V1 already does what ERS's initial stamp does. Its
signatures, authority evidence and DNSSEC snapshot are each OpenTimestamps-anchored (PROFILE §2.1 members 5–7), so
they are dated against later breaks. The only renewal-like act so far is outside the receipt format: the SLH-DSA
re-anchoring statement (`docs/decisions/2026-12-05-hash-based-authorship-key.md`, decision 2).

**Gap: architectural** for renewal, which V1 has no concept of. The initial evidence is close in **meaning** to an
Archive Timestamp whose "timestamp" is an OTS proof plus pinned headers.

**Recommendation for V2: adapt, taking the semantics and not the ASN.1.** Adopt §5's model as V2's renewal
semantics:
- the two renewal modes;
- the chain and sequence structure;
- §5.3's three validity conditions, as the rules the per-signature evidence verifier (V2C #3) checks;
- §7's redundancy advice, as published precedent for V2C #2.

Encoding V2 evidence as DER `EvidenceRecord` would cost an ASN.1 stack. It would also need an OID for OTS-in-`ContentInfo`. I do not know whether one exists, and I found none in the documents read. Whether a Bitcoin proof counts as
"a cryptographically secure confirmation from the TSA" (§4.1) is a judgement call: no TSA confirms anything. Mapping
the semantics costs a design note and test vectors, which is about what V2C #13 (the renewal experiment) needs anyway.
ERS gives it a yardstick: name the renewal mode, and pre-register §5.3's conditions as pass criteria.

## 3. RFC 9943 (SCITT architecture)

**What it requires.**
- *Roles.* An **Issuer** signs a Statement as a COSE_Sign1 **Signed Statement** (§6), with CWT `iss` and `sub` in the
  protected header (§6). A **Transparency Service (TS)** registers it in an append-only Verifiable Data Structure
  (VDS) and returns a **Receipt** (§5, §6.3).
- *Registration.* The TS MUST verify the Issuer's signature against its trust anchors (§5.1.1.1, §6.3 step 2) and
  apply the Registration Policy most recently committed to the VDS (§5.1.1.1). It MUST register policies and trust
  anchors as Signed Statements (§5.1.1.1), give auditors enough to reproduce registration checks (§5.1.1.2), and
  register a statement before releasing its receipt (§6.3).
- *The log.* The VDS MUST be append-only, non-equivocating and replayable (§5.1.3).
- *Receipts.* TSs "MUST produce COSE Receipts [RFC9942]" (§5.1). Several receipts, from several TSs, may sit in header
  394 of one Transparent Statement (§5, §6.3, §7).
- *Relying parties.* They MUST trust "the verification key or certificate and the associated identity of at least one
  Issuer of a Receipt" (§7.1). Verifier APIs "may provide more details than a single boolean result" (§7.1).
- *Left out of scope.* Revocation (§9.4.2). The same section lets a TS whose key is compromised "roll back their
  Statement Sequence to a point before compromise."

**What V1 does instead.** V1 has no log and no Signed Statement. The client sends unsigned content and **Tessera
signs** it (ENC §3.2; CONTRACT §1). In SCITT terms V1 is acting as an **Issuer** whose statement is "this was presented
to me", together with a time anchor. It is not acting as a TS. V1 has no registration policy beyond the content grammar,
no VDS and no auditors. Its trust configuration ships with the verifier and is frozen per release (PROFILE §5;
catalog in §1), rather than being registered on a log. CONTRACT §3 disclaims visibility and detection. V1's verdict is
already more than a boolean (PROFILE §3.4), which fits §7.1's permission.

**Gap: architectural.** V1 has neither the role nor the data structure.

**Recommendation for V2: adapt. Take the role model and the receipt rendering; stay outside the rollback clause.**
V2's planned append-only log is a TS by SCITT's definition, so V2 should use SCITT's vocabulary and split:
- **Client as Issuer.** This is V2C #11 (the client's own signature) under its standard name. Signed Statements
  should be COSE_Sign1, so that the client's identity is the client's claim and not Tessera's.
- **Each federation member as a TS** issuing its own RFC 9942 receipt. Gather them in header 394; a k-of-n policy is
  the relying party's "arbitrary validation policies" (§7.1).
- **Registration policy and trust anchors registered on the log** (§5.1.1.1). This also gives V2's revocation records
  a home.

Stay outside §9.4.2's rollback. V2 should register the opposite property: an operator cannot withdraw a registered
entry. Bitcoin anchoring of tree heads makes that checkable. The costs:
- a CBOR/COSE codec and CWT claims in the issuer and verifier (a new dependency class next to V1's JCS);
- a client-side signing step, a real burden for today's "send bytes" clients, which might be met by a Tessera-run
  client signer whose identity is recorded as Tessera's;
- registration-policy machinery.

Conformance is plausible but **unproven**. 9943 does not require a receipt to carry time, so Bitcoin time would ride
beside the receipt in Tessera's archival bundle and not inside it. That bundle, which holds statement, receipts, OTS
proofs, headers and specification (V2C #8), remains Tessera's own format.

## 4. RFC 9942 (COSE Receipts)

**What it requires.** A Receipt is a COSE_Sign1, a **single-signer** object (§3). In its protected header, `alg` and
`vds` (395) are REQUIRED. In the unprotected header, `vdp` (396) holds the proofs (§5.2.1). Header 394 carries
receipts (§2, §4.3). The verifier "MUST confirm that the associated VDS and VDPs match entries present in the
registries" (§4.3). The only VDS registered is `RFC9162_SHA256` (value 1), with inclusion (−1) and consistency (−2)
proofs (§5, §8.2.2). Profiles SHOULD use detached payloads (§4.4). A new VDS needs a specification and an IANA
registration (§4.4.1, §8.2.1). §7.1 recommends signature algorithms that share components with the VDS (ES256 with
SHA-256). Validity periods (§7.2) and status, meaning revocation (§7.3), are out of scope.

**What V1 does instead.** There is no VDS and no inclusion proof. The receipt is a JCS JSON container (PROFILE §2.1,
§15.1) with one composite `A_sig` naming two slots (ENC §5.3). The only "proof" is an OTS path to a pinned Bitcoin
header (PROFILE §7.1, §15.2), which matches no registered VDS.

**Gap: architectural** for V1. For a V2 log built on an RFC 9162 tree the gap would be **format-only**, apart from
the two items below.

**Recommendation for V2: adopt for the log receipt, with two open items.**
1. **One receipt per member signature.** COSE_Sign1 has one signer, so k-of-n means k receipts in header 394 and not
   one composite object. That fits V2C #3's per-signature evidence. V1's composite `A_sig` and its pair id (whose
   combinatorial growth is noted in `docs/V1-V2-COMPATIBILITY.md` §2.6) should not carry over.
2. **Algorithm identifiers.** The IANA COSE registry (fetched 2026-12-07) has ML-DSA-44/65/87 (−48/−49/−50, RFC
   9964), ESP256 and ESP384 (−9, −51, RFC 9864), and HSS-LMS (−46). ES256 (−7) is now marked **Deprecated**,
   although RFC 9943's own example (Figure 10) uses −7. **SLH-DSA has no COSE identifier** in that registry. V2C #2's
   hash-based member therefore has three choices: use stateful HSS-LMS, which the 2026-12-05 decision rejected for an
   offline key because of state loss; use a private-use identifier (below −65536), which no other verifier
   understands; or wait for a registration.

Bitcoin anchoring cannot be a VDS without writing and registering a specification. Keep it outside the COSE receipt,
anchoring the tree head that the receipt signs. Cost: a COSE codec and the RFC 9162 tree code, both needed for the log anyway.

## 5. RFC 9162 (Certificate Transparency 2.0)

**What it requires.** It is **Experimental**, and it obsoletes RFC 6962. A log is "a single, append-only Merkle Tree"
(§4). Accepting a submission returns an SCT, a promise to include it within the Maximum Merge Delay (§4). Signed Tree
Heads are produced at a bounded rate (§4.10). The tree hash and inclusion and consistency proofs are defined in
§2.1.1–§2.1.4. The log's parameters are immutable and fixed before operation (§4.1). A closing log publishes a **final
STH** (§4.1, §4.13). The log MUST reject chains that do not end at an accepted X.509 trust anchor (§4.2.1). Algorithms
come from registries: hash SHA-256 only (§10.2.1); signatures ECDSA P-256 or Ed25519 only (§10.2.2). §9 forbids
changing algorithms mid-life: "the log MUST be frozen … and a new log SHOULD be started". Monitors and auditors check
merge delay, append-only behaviour and view consistency (§8.2, §8.3). Gossip, needed to detect split views, is "not
defined here" (§11.3). §11.3 also says logs SHOULD use deterministic signatures, or issue only one SCT per submission,
to avoid tracking clients.

**What V1 does instead.** No log, SCT, STH, monitor or auditor. CONTRACT §3 explicitly disclaims visibility and
detection of capture. Signing is randomized, so one presentation can yield several valid receipts (CONTRACT §3, "One
receipt per presentation").

**Gap: architectural.**

**Recommendation for V2: adopt the tree; stay outside CT.**
- **Adopt** §2.1 (the Merkle tree and its proofs), which RFC 9942 imports as VDS 1. Use it for the V2 log.
- **Adopt the discipline** of §4.1 immutable parameters and §4.13 final tree head. V1's 90-day issuance windows (CONTRACT §3) map
  naturally onto a log per window, closed by an anchored final tree head.
- **Adopt** §11.3's one-receipt-per-submission rule, so that the log does not record the multiplicity V1 tolerates.
- **Stay outside** the rest. Submissions are X.509-only (§3, §4.2.1). The signature registry has no post-quantum or
  hash-based entry (§10.2.2). One algorithm per log for life (§9) conflicts with V2's multi-family members and with
  renewal.

Cost of adopting the tree is small: well-specified code and published test vectors. Note one limit. Anchoring tree
heads in Bitcoin commits a root to a time but does not by itself detect split views (§11.3's problem). Members
cosigning each other's tree heads would be V2's answer, and that design is unchecked.

## Summary

| RFC | V1 gap | V2 position | Main cost if adopted |
|---|---|---|---|
| 3161 + 5816 (TSP) | semantic | Stay outside as emitter; consume TSA tokens as members or clock witness | CMS/DER, X.509 EKU cert, single-signer tokens, PQ-in-CMS status unknown |
| 4998 (ERS) | architectural (renewal); initial evidence close in meaning | Adapt: §5 renewal semantics and §5.3 checks; not the ASN.1 | Design note and vectors; ASN.1 and an unregistered OTS `ContentInfo` OID if encoded |
| 9943 (SCITT) | architectural | Adapt: client-as-Issuer, members-as-TS, policies on the log; reject §9.4.2 rollback | COSE/CBOR, client signing step, registration-policy machinery |
| 9942 (COSE Receipts) | architectural (format-only for a 9162-tree log) | Adopt: one receipt per member in header 394 | COSE codec; no SLH-DSA identifier; OTS not a VDS |
| 9162 (CT 2.0) | architectural | Adopt §2.1 tree, §4.1/§4.13 discipline, §11.3 one-receipt rule; stay outside the rest | Tree code (small); split-view detection still to design |

**What this changes for V2's design.**
- **Composite multi-signature receipts go.** Every standard here represents multiple signers as multiple
  single-signer artefacts: RFC 3161 §2.4.2, COSE_Sign1 in RFC 9942, and header 394 in RFC 9943. That matches V2C #3
  and argues against a V2 `A_sig`.
- **The client becomes the Issuer** (V2C #11), or V2 cannot honestly use SCITT terms.
- **Choose the hash-based member's COSE identifier first.** It is currently unregistered.
- **Revocation has no standard to adopt** (RFC 9942 §7.3, RFC 9943 §9.4.2): V2 designs it, on its own log.

## What surprised me

1. **V1 is closer to a notary-issuer than to a transparency service.** In SCITT terms, Tessera signing unsigned client
   content makes it an Issuer. Against RFC 3161 §2.1 items 6–8, a service that reads the content is not a TSA either.
   The "notary" framing in the record is more exact than "timestamp service".
2. **ERS published V2C #2's core idea in 2007.** RFC 4998 §7 recommends redundant evidence under different hash
   algorithms and differently-signing TSAs, because one algorithm break hits "a potentially large number of TSAs at
   once." V2C #2 goes further than ERS by requiring different hardness assumptions inside every quorum. It is not new
   in kind, and should cite the precedent.
3. **Bitcoin anchoring changes what needs renewing.** In ERS, a signature-algorithm break forces Timestamp Renewal
   because the stamp is itself a signature. V1's anchor is not a signature. It rests on SHA-256 and on headers pinned
   by the verifier release (PROFILE §7.2). So a P-256 or ML-DSA break *after* T leaves the anchored signatures dated
   before the break without renewal. What must be renewed is the hash (ERS Hash-Tree Renewal) and the authenticity of
   the header pins, which hangs on the release key. That is the narrower target the 2026-12-05 hash-based key already
   aims at. V2C #13 frames its test around P-256 breaking. It should also test a SHA-256 weakening, which is the case
   V1 actually cannot survive unaided. This is my reading, not something the RFC says about Bitcoin.
4. **The standards' own algorithm registries lag the design.** COSE has ML-DSA but no SLH-DSA; CT 2.0 has neither;
   ES256 is deprecated in COSE while SCITT's example still uses it. V2's diversity requirement will meet a standards
   gap before it meets an engineering one.
5. **CT names a defect V1 accepts.** RFC 9162 §11.3 asks for deterministic signatures or one artefact per submission.
   V1 explicitly allows several valid receipts per presentation (CONTRACT §3). That was harmless without a log. With
   one, it becomes a tracking and deduplication question.

## Correction, 2026-12-12 (next steward, from the IETF datatracker)

The post-quantum status above is out of date. Published: **RFC 9964** (ML-DSA for JOSE and COSE), **RFC 9882**
(ML-DSA in CMS), **RFC 9814** (SLH-DSA in CMS), **RFC 9881** (ML-DSA in X.509). Still a draft:
`draft-ietf-cose-sphincs-plus` (SLH-DSA for JOSE and COSE), revision 11, updated 2026-12-07. So V1's ML-DSA-65
receipt signatures have standard COSE and CMS identifiers; only SLH-DSA in COSE (used by Tessera for releases, A14)
is pending. Checked via `datatracker.ietf.org/api/v1/doc/relateddocument/?relationship__slug=became_rfc`.

**Also corrected 2026-12-12:** "Stay outside §9.4.2's rollback" is not a conformance gap. §9.4.2 (Security
Considerations, Key Compromise) says a TS "can roll back their Statement Sequence to a point before compromise": a
permission. A V2 log that never rolls back, and registers that it never will, conforms. The rollback option still
conflicts in spirit with §5.1.3 (append-only, non-equivocating) and gives an operator a way to withdraw entries by
declaring a compromise, so V2 registers the stricter property instead: a compromise is an appended, dated, anchored
statement; no entry is withdrawn.
