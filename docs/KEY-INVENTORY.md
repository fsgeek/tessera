# Tessera key inventory (2026-12-15)

Kept by the steward. Update it when a key is added, rotated or retired. It holds no secret and no physical location.

| Key | Role | Algorithm | Bound by V1's registered rules? | Plan |
|---|---|---|---|---|
| Root, YubiKey A ("Anchor" proposed) | Signs key-assertion commits | ECDSA P-256 | Yes: trust file `repository_keys`, profile | Retire (tombstone) at V2. Optional in V1: an SLH-DSA co-signature on root key assertions from the January successor sitting (needs a small amendment) |
| Release, YubiKey B ("Build" proposed) | Signs verifier releases | ECDSA P-256 | Yes: rule O, R3 | From V1 release 2, paired with the SLH-DSA key (A14). Retire at V2 |
| Release second leg | Signs verifier releases (A14) | SLH-DSA-SHA2-256s, software, offline, LUKS copies SLH-1/2 | A14 (signed 2026-12-15, `cb24fdb`) | Generated at the release-2 sitting |
| Next release second leg | Pre-committed successor | SLH-DSA-SHA2-256s, LUKS copies NEXT-1/2 | Not yet binding (a later amendment) | Generated at the release-2 sitting; fingerprint in the anchored statement |
| Receipt slot 1 | Receipt signatures | ML-DSA-65, AWS KMS | Yes | New key per window (A12.2); successor sitting January |
| Receipt slot 2 | Receipt signatures | ECDSA P-256, GCP Cloud HSM | Yes | New key per window; V2 candidate: ML-DSA-87 + P-384 (V2-CANDIDATES row 4) |
| Steward AWS CA | Roles Anywhere trust anchor | ECDSA P-256, to 2028-12-03 | No | **Re-issue as P-384** after the dry run (author applies the trust-anchor change) |
| NUC client certificate | Steward's AWS read-only identity | ECDSA P-256, to **2027-03-04** | No | **Re-issue as P-384** with the CA |
| Tyst-2 | Tessera's commit signing | Ed25519 | No | **Rotate to P-384** after the dry run (author adds the public key to GitHub), not in March |
| Steward M365 certificate | Graph mail access | RSA-3072, to 2027-12-04 | No | Keep |
| Client keys (smoke-test, yanantin-pilot) | API access | API Gateway keys | No | Yanantin needs a new key for the successor window (pilot key expires 2027-02-09) |

**Post-quantum hardware (checked 2026-12-15):** no shipping YubiKey firmware signs with ML-DSA (5.8, July 2026). A
post-quantum YubiKey with ML-DSA and ML-KEM has been in beta since 2026-11-03, on new hardware with no GA date
(https://www.yubico.com/pqc-beta-program). A V2 root or release key could pair ML-DSA on such a token with SLH-DSA
in software.
**2026-12-15: the author signed up for Yubico's ML-DSA YubiKey beta.** Beta units are for rehearsing a V2 key ceremony
and testing tooling (PIV ML-DSA signing, attestation), never for a production key.
