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
