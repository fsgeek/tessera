# A hash-based authorship key beside the P-256 keys (OWNER DECISION DRAFT, 2026-12-05)

> **Status: DRAFT** by the steward (Claude Opus 5.5). Carried out at the release-2 sitting (target end of December,
> flexible). Codex reviews it before that sitting. Whether item 3 needs an amendment, beyond a dated decision, is
> to be settled against the registered release-authority text (A9.5) before the sitting.

## Why

The NSA advisory of 2026-12-02 named no algorithm. The industry response that week (major companies backing NIST PQ
adoption; Cloudflare moving its post-quantum deadline, authentication included, from 2029 to 2027) makes reliance
on classical keys a live risk. Tessera's classical-only keys are the **release key** (YubiKey B, ECDSA P-256) and the
**repository root key** (YubiKey A, P-256, the git key assertion), plus DNSSEC, which we don't control.

**What a P-256 break would expose, and what it would not:**
- **Not historical receipts.** A receipt needs ML-DSA-65 as well as P-256. Its time comes from a Bitcoin anchor that
  can't be backdated. The verifier requires the key-assertion commit to be anchored at least six blocks before the
  receipt, so a forged assertion would be anchored at the time of forgery. Every receipt, the key-assertion commit
  and release 1's archive already have witnesses outside our control (Bitcoin via OpenTimestamps).
- **Authorship going forward:** a forged future verifier release (one that answers `VALID_STRICT` to anything) or a
  forged future key assertion. That is what this decision protects.

## Decision

1. **Generate an SLH-DSA key (FIPS 205) offline** at the release-2 sitting, on the live-boot machine, and keep it
   offline on encrypted media in the same custody arrangement as the YubiKeys. Parameter set: **SLH-DSA-SHA2-256s**
   (category 5; signatures about 30 KB, slow signing, which is irrelevant for something signed a few times a year).
   It is stateless, so there is no state to lose on an offline key, unlike LMS or XMSS. Its fingerprint (SHA-256 of
   the public key) goes into the same three channels as the release key (ORCID, Zenodo, the willay.org DNSSEC TXT).
2. **Re-anchoring statement** (in the spirit of RFC 4998, renewing protection before an algorithm weakens): at the
   same sitting the new key signs a short statement naming today's chain heads: the repository HEAD, the
   key-assertion commit, release 1's archive SHA-256, and the receipt ids issued so far. The statement and its
   signature are OpenTimestamps-anchored and committed.
3. **Release 2 and later carry both signatures** (P-256 on YubiKey B, and SLH-DSA), and `release_tool.py acquire`
   requires both. This changes how releases are authorised, so it is recorded as a dated decision. An amendment is
   added if A9.5's text requires one.
4. **Key assertions:** the successor window's key-assertion commit gets an SLH-DSA cosignature (a detached signature
   committed beside it). The V1 verifier does not check it; it is evidence for an adjudicator.
5. **Not done:** moving the YubiKeys to RSA-4096. Shor's algorithm breaks RSA as it breaks P-256. RSA would help only
   against a classical, curve-specific break, which is speculation, and it would cost a key ceremony. The hash-based
   key covers both cases.
6. **Federation** (V2): require k-of-n signatures from members whose algorithms rest on different hardness assumptions
   (hash-based, lattice, classical), as sketched on 2026-12-03.

## Checked so far

- 2026-12-05, on the NUC (OpenSSL 3.5.5): SLH-DSA-SHA2-{128,192,256}{s,f} available. A 128s test key signed in
  0.86 s (7,856-byte signature), verified, and refused a changed message. The test key was destroyed.
- **Open:** the live-boot (Tails) image's OpenSSL version must support SLH-DSA (3.5 or later). Check at the
  rehearsal. If it doesn't, bring a verified static OpenSSL build, or generate on a freshly booted, offline,
  dedicated machine instead.

## Revision r2 after Codex review r1 (2026-12-07; `docs/reviews/hash-based-key/CODEX-r1.md`)

Findings are answered by narrowing a claim or stating a rule, not by adding mechanism, wherever that suffices.

**Claims narrowed (findings 4, 5, 13):**
- "Not historical receipts" becomes: a P-256 break alone cannot change the bytes or signer set of an already anchored,
  honestly dual-signed receipt, **for a checker who retained the receipt and an already authenticated verifier
  release**, while ML-DSA, SHA-256 and the chain history hold. A checker who reconstructs trust **after** the break
  from a newly obtained P-256-signed release can be fooled. The anchor proves existence by a block. It does not
  prove who published the release.
- The six-block spacing does not date a forgery. Someone who breaks the repository root key (P-256) can forge a key
  assertion, anchor it, wait out the spacing and issue **fresh** receipts under keys they control, provided they also
  have a qualifying DNS witness. That is V1's existing capture residual (contract §2, "both authority channels
  captured"), reachable by breaking the algorithm instead of capturing the account. It produces fresh receipts, not
  receipts that look old.
- The hash-based key protects release authentication only for checkers that already enforce the two-key policy, and
  only while the SLH-DSA key stays secret.

**Decided (findings 1, 2, 3, 6, 7):**
- **An amendment (A14), not only a decision** (finding 1): mandatory dual authorisation changes A9.5's release
  authority and Profile §5's compromise boundary. A14 is drafted, reviewed and signed by the author before release 2.
- **Downgrade** (finding 2): the two-key policy and both fingerprints are published **outside the archive**, in the
  three channels and in release 1's authenticated relying-party guide. An acquirer with the policy refuses a
  release that lacks either signature, has an invalid one, or has signatures over different manifests. Both
  signatures cover the same canonical release manifest: lineage, version, archive digest, trust-configuration digest.
  A release-1 acquirer doesn't know the policy and remains P-256-only. The page and guide say so, and tell checkers to
  update their acquirer by independently authenticated digest. There is no fallback to P-256-only once the policy is
  known.
- **Liveness** (finding 3): if either key is lost or unusable, no release is made under the remaining key alone. A new
  lineage starts, with a new bootstrap. That is the existing loss rule, applied to both legs. A planned replacement
  while both keys work is signed by both old keys. Holders of an authenticated verifier keep verifying historical
  receipts.
- **Bootstrap** (finding 6): the published record names the algorithm (SLH-DSA-SHA2-256s), the encoding (DER
  SubjectPublicKeyInfo), the fingerprint (SHA-256 of that DER), the role (release, second leg) and the activation
  (release 2). Release 2's own guide restates it. A checker who arrives after P-256 is suspect must confirm the
  fingerprint in **two** of the three channels and should treat DNSSEC as an authenticator only if its chain's
  algorithms are still trusted. The three channels share one holder (the author). That remains stated, not solved.
- **Access boundary** (finding 7): the SLH-DSA key is a software key, exposed to the live-boot host while unlocked,
  unlike the card's key. **Accepted for V1, and recorded in the custody record:** a compromised signing environment
  could take both legs at once. Before production: a rehearsal on the exact boot image (OpenSSL provider present,
  entropy ready); then a restore from each encrypted copy, checked by reproducing the fingerprint and verifying a test
  signature.

**Specified for the sheets (findings 8, 9, 10, 11, 12):**
- Re-anchoring statement: exact signed bytes and a cutoff; it names the repository, commit ids (full hex), release 1's
  archive digest and a canonical receipt inventory (or its hash, with the inventory committed). It records which
  original witnesses were checked. It is separate adjudication evidence, not a receipt renewal (V1 refuses wrappers).
- Key-assertion cosignature: a canonical statement naming the exact commit, repository, domain, window and
  algorithm, signed and published in a **later** commit, and anchored. The V1 verifier does not enforce it.
- Release signatures: pinned encoding and payload. Tests (written by another model family) cover a stripped
  signature, mismatched manifests, substituted parameters and a legacy client. Acquisition failures are distinct from
  receipt verdicts.
- Parameter set kept: 256s (29,792-byte signatures; category 5 for this leg only). LMS/XMSS stay rejected: SP 800-208
  requires non-exportable hardware generation, which conflicts with the encrypted-copy recovery we use.
- Federation (finding 14): the V2 predicate must require diversity in **every** qualifying quorum, not just k-of-n.
  This is noted in `docs/V2-CANDIDATES.md`.
