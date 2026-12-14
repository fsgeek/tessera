# First acceptance of verifier release 2 (the published procedure; A14.2(2), last bullet)

**For:** anyone taking release 2, or any later dual-signed release, for the first time. It is also the text for
release 2's relying-party guide and the service page. **Status:** draft by the steward, 2026-12-14. Amendment 14 r4
(unsigned) is the source of every requirement.

## Why a separate procedure

Release 2's archive contains its own checker, `release_tool.py acquire`. You can't trust that checker before you've
checked the archive it came in. So the first acceptance uses **your own tools** and fingerprints you got **out of
band**, and it applies the full predicates, not just "two signature commands succeeded". After it passes, the tool
inside the archive is trusted for later releases, and only because this check passed.

Release 1 is different: it has one signature, and its acceptance under R3 stays valid for release 1 only. **If you
still use release 1's procedure, P-256 is your only protection.**

## What you need

- The release files: `tessera-verifier-v1-2.parts`, `.parts.sig` (OpenPGP, P-256), `.parts.slhdsa.sig` (SLH-DSA),
  the P-256 release key, and `release-slhdsa-<fingerprint>.pub.der`.
- **Both fingerprints, from at least two of these channels: the ORCID record, the Zenodo record, and the dated
  bootstrap record for the second leg.** The DNSSEC TXT record may carry them but does not count. DNS is part of
  the operational environment.
- **Upstream GnuPG 2.4.4 `gpgv`.** A distribution build is acceptable only if it gives upstream's exit status on all
  nine release-format vectors (`service/release-vectors/run.py`). If you qualified a binary that way, pass its
  SHA-256 with `--gpgv-sha256`.
- `gpg` (any recent version; used only to list packets and read the key, never to verify) and OpenSSL 3.5 or later.

## The steps

`service/verifier/release/first-accept.sh` carries out exactly these steps with those tools and nothing else. It is
about 150 lines. Read it before you run it: its trust comes from your reading it, not from where you downloaded it.

1. **Fingerprints agree.** Every channel gives the same P-256 fingerprint and the same SLH-DSA fingerprint. If any two
   disagree, **stop** (exit 3) until there is an authenticated resolution. All the channels have one holder, the
   author. That is stated, not solved.
2. **The tools are the right ones.** `gpgv --version` says `gpgv (GnuPG) 2.4.4` (and the binary's hash matches, if
   given). OpenSSL reports 3.5 or later.
3. **One private copy.** The archive, both signatures and both keys are copied once into a new directory only you
   can write. The archive's SHA-256 is printed. Nothing is read from the download paths after this.
4. **The P-256 key.** The key file holds exactly one v4 ECDSA P-256 primary key, no subkeys and no secret key, and
   its fingerprint is the agreed one.
5. **Rule O.** The signature is exactly one unarmored, old-format, minimally encoded v4 signature packet:
   - type 0x00, ECDSA, SHA-256;
   - creation time present exactly once, no expiry, no unknown critical subpacket;
   - if it names an issuer, the issuer is the agreed key;
   - two minimally encoded MPIs with 1 ≤ r, s < n, and nothing after them.

   **If rule O rejects, refuse, even if `gpgv` would accept.**
6. **R3.** The pinned `gpgv`, with a keyring holding only that key, accepts the signature over the private copy.
7. **R3a.** The SLH-DSA signature is exactly 29,792 bytes. The key file is an SLH-DSA-SHA2-256s DER SPKI whose
   SHA-256 is the agreed fingerprint. `openssl pkeyutl -verify -rawin` says `Signature Verified Successfully` over
   the private copy.
7a. **Not release 1, and a release-2 manifest.** `RELEASE.json`, read from the private copy, names a release other
   than 1. Release 1 is accepted only under its own procedure (A14.1(c)), and is refused here whatever its
   signatures. It also names no successor key (A14.1(d)) and is a PRODUCTION release. The manifest is canonical JSON
   (RFC 8785), so these are exact text matches.
8. **The same bytes.** The private copy's SHA-256 is computed again and must equal the value printed in step 3.
   Then `ACCEPTED`.
9. **Optional unpacking** (`--out NEWDIR`) of that private copy. Nothing is executed. Run `install.sh` yourself
   after reading it.

Any failure in steps 3 to 7 (a file missing or unreadable, the key, rule O, either signature) and a release-1
candidate in step 7a are `REFUSED: RELEASE_SIG: <reason>` (exit 1). The other manifest checks in 7a are
`REFUSED: <reason>` (exit 1). Only `ACCEPTED` (exit 0) lets you go on.

## Command line

```
first-accept.sh --archive A --sig A.sig --key RELEASE-KEY --slh-sig A.slhdsa.sig --slh-key SLH.pub.der \
    --p256-fp FPR --p256-fp FPR [--p256-fp FPR ...] --slh-fp HEX --slh-fp HEX [--slh-fp HEX ...] \
    [--gpgv PATH] [--gpgv-sha256 HEX] [--openssl PATH] [--out NEWDIR]
```

Give each fingerprint once for each channel you read it from (at least two). The P-256 fingerprint is 40 hex digits,
and the SLH-DSA fingerprint 64. Case is ignored for both, and spaces for the P-256 one. A fingerprint that is not in
that form is a usage error (exit 2), not a disagreement. The key file may be binary or ASCII-armored.
The signature must be binary.

| Exit | First line on stderr (stdout for success) | Meaning |
|---|---|---|
| 0 | `archive SHA-256 (private copy): <hex>` then `ACCEPTED: ...` (and `UNPACKED into ...` with `--out`) | accepted |
| 1 | `REFUSED: RELEASE_SIG: <reason>` (signature, key or rule O) or `REFUSED: <reason>` (unpacking) | refused |
| 2 | `ERROR: <reason>` | usage error, or a tool missing or not the pinned version |
| 3 | `STOP: <reason>` | the channels' fingerprints disagree |

With `--out`, the directory must not exist. That is checked before anything else (exit 2, `ERROR:`). The directory
is created only after `ACCEPTED`, and nothing in it is executed.

## What this does not establish

- That the author's channels are honest. They share one holder.
- That your `gpgv`, `gpg`, `openssl` and machine are sound. Your result is no stronger than they are.
- Anything about receipts. This checks the verifier release, not any receipt it later verifies.

## Evidence (A14.3)

A model family other than the steward's tests this script black-box against the same vectors as `acquire`, plus
the cases that only first acceptance can show: channel disagreement → stop, a `gpgv` that isn't 2.4.4 → refused,
and the private-copy hash compared before unpacking. Results go in `docs/reviews/release-2/`.
