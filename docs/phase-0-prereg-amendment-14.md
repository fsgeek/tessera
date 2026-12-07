# Tessera — Phase 0 Pre-Registration, Amendment 14 — verifier releases need a second, hash-based signature (DRAFT r1, 2026-12-07)

> **Status: DRAFT, not signed.** Drafted by the steward (Claude Opus 5.5, tenure from 2026-12-03) for the author.
> Source: `docs/decisions/2026-12-05-hash-based-authorship-key.md` (r2, after `docs/reviews/hash-based-key/CODEX-r1.md`).
> The author's first commit containing the final text is its signing act (the A11 convention). Layered on the original
> and Amendments 1–12 (A13 was withdrawn), none of which is edited. Every registered sentence this amendment changes is
> quoted with its locator. All times are UTC.

## A14.0 Why, in one paragraph

Verifier releases are authenticated by one ECDSA P-256 key (YubiKey B). A break of P-256, classical or quantum, would
let someone sign a counterfeit release that answers `VALID_STRICT` to anything. This would fool any checker who
acquires a release after the break. Receipts already held with an already authenticated verifier are not affected.
This amendment adds a second release signature from SLH-DSA (FIPS 205), whose security rests only on the hash
function, and requires both. It changes no receipt verdict, no receipt format and no verifier rule. It changes only
how a release is authenticated when it is acquired.

## A14.1 Registered text changed

- A9.5, "Trust-configuration authority" (`phase-0-prereg-amendment-9.md:326-332`): "Releases are authenticated by a
  key that neither the DNS credential, the repository key nor the issuing AWS account can use; the dated custody
  record names that key and its access boundary. … Compromise of the release key is distribution compromise, a stated
  boundary."
- V1 Profile §5 (`V1-PROFILE.md:416-420`): "Releases are signed by the **release key**, which neither the DNS
  credential, the repository key nor the issuing AWS account can use … Compromise of the release key is distribution
  compromise, a stated boundary".
- V1 Profile §15.9 R3 (the release signature) and R5 (out-of-band authentication of the production key; successor
  and loss rules, also restated at `V1-PROFILE.md:423-429`).

## A14.2 Registered change

1. **Two release keys, one role.** From release 2 on, a production verifier release is authenticated by **both**:
   - the existing OpenPGP v4 ECDSA P-256 release key (R3 unchanged: a detached binary signature of type 0x00 over the
     exact archive bytes);
   - an **SLH-DSA-SHA2-256s** key (FIPS 205, pure mode, empty context string): a detached signature over the **same
     exact archive bytes**.
   Both signatures cover the whole archive, including its manifest and the compiled trust-configuration hash, so they
   are bound to the same release. Neither key is usable by the DNS credential, the repository key or the issuing AWS
   account. The custody record names both keys and their access boundaries.
2. **Acquisition requires both.** An acquirer that knows the two-key policy (rule 4) accepts a production release only
   if both signatures verify under the two authenticated keys. A missing signature, an invalid one, one that verifies
   under any other key, or a signature over different bytes is refused, with the acquisition error `RELEASE_SIG`.
   That error is distinct from every receipt verdict. There is no fallback to one signature.
3. **The SLH-DSA key's identity.** Its fingerprint is the SHA-256 of its public key's DER SubjectPublicKeyInfo
   encoding (lowercase hex). The algorithm identifier is SLH-DSA-SHA2-256s.
4. **Bootstrap of the second key (amends R5).** The SLH-DSA key is authenticated in two independent ways:
   - **Continuity:** release 2, signed by the currently authenticated P-256 key, names the SLH-DSA fingerprint and
     states the two-key policy. A checker who authenticated release 1 thereby authenticates the second key.
   - **Out of band:** the fingerprint and the policy are published in at least two channels independent of the
     operational environment (today: ORCID, the Zenodo record, the DNSSEC-signed `_tessera-release-key.willay.org`
     TXT), and in a dated bootstrap record. A checker arriving after P-256 is suspect must use this route, confirm
     the fingerprint in two channels, and should rely on DNSSEC only if its chain's algorithms are still trusted.
   The channels share one holder (the author). That is stated, not solved.
5. **Successors and loss (amends R5).** A planned replacement of either key is named by a release signed by both
   current keys. If either key is lost or unusable, no release is made under the remaining key alone. Loss recovery
   starts a separately authenticated release lineage, as R5 already provides, with both keys new. A replacement
   P-256-class key, when one is needed, is P-384 or stronger.
6. **Release 1.** Release 1 stays valid under its own single signature. An acquirer that does not know the two-key
   policy (any acquirer from release 1) checks only P-256. The relying-party guide and the service page say so, and
   tell checkers to update their acquirer from release 2, authenticated by digest.
7. **Stated boundary, revised.** Distribution compromise now requires compromise of **both** release keys, or of
   the environment in which both are used together. The SLH-DSA key is a software key, held offline on encrypted media
   and exposed to the signing host while unlocked. A compromised signing environment could therefore take both at one
   sitting. Accepted for V1 and recorded in the custody record.

## A14.3 Not changed

Receipt formats, verifier rules, verdicts, the trust configuration's contents and rules, the window rules and the
frozen verifier's behaviour on receipts. The repository root key's SLH-DSA cosignature on key assertions (decision
item 4) is adjudication evidence only and is not registered here: the V1 verifier does not check it.

## A14.4 Evidence required before release 2 ships

- Tests written by a model family other than the implementer's: both signatures valid → accepted; each signature
  missing, invalid, or by another key → `RELEASE_SIG`; the two signatures over different archives → `RELEASE_SIG`; a
  wrong parameter set → `RELEASE_SIG`; a release-1-era acquirer → P-256 only, as stated in rule 6.
- A rehearsal on the exact live-boot image: the OpenSSL provider present, key generation, signing and verification;
  a restore from each encrypted copy that reproduces the fingerprint and verifies a test signature.
