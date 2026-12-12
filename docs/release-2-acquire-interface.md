# Release 2 `acquire`: interface contract (for implementers and test writers)

Written 2026-12-12 by the steward from Amendment 14 r4 (`docs/phase-0-prereg-amendment-14.md`: R3, R3a, R5a, A14.3)
and `docs/release-2-BUILD-BRIEF.md` item 1. It states only what is observable from outside the tool. The tests are
written from this file and A14, not from the implementation.

## Invocation

```
python3 service/verifier/release/release_tool.py acquire ARCHIVE SIG \
    --fingerprint F --key KEY \
    --slh-sig SLHSIG --slh-key SLHPUB --slh-fingerprint SF \
    [--namespace PRODUCTION|TEST] [--out DIR] [--gpgv PATH] [--openssl PATH]
```

- `ARCHIVE`: the release archive (R1). `SIG`: its unarmored OpenPGP signature (R3, unchanged from release 1).
- `F`, `KEY`: the P-256 release key's full v4 fingerprint (obtained out of band, R5) and a file holding that public
  key. Unchanged from release 1.
- `SLHSIG`: the file `<archive>.slhdsa.sig` (R3a): exactly **29,792 bytes**, the raw SLH-DSA-SHA2-256s signature,
  pure mode, empty context string, over the exact archive bytes. Nothing before or after.
- `SLHPUB`: the SLH-DSA public key as DER SubjectPublicKeyInfo (`release-slhdsa-<fingerprint>.pub.der`).
- `SF`: the SLH-DSA key's fingerprint as obtained out of band (R5a): lowercase hex SHA-256 of the DER SPKI bytes.
- `--openssl`: the OpenSSL ≥ 3.5 binary used to verify SLH-DSA (default `openssl`). `--gpgv`: as in release 1.

## Behaviour

On success: exit 0 and a line beginning `ACQUIRED`. With `--out`, the archive is unpacked into the new directory DIR
and its `install.sh` runs; without `--out`, nothing is written.

On any refusal: exit 1, a line on stderr beginning `REFUSED:`, **DIR is not created and nothing from the archive is
executed or unpacked.** Every signature-related refusal is reported as `REFUSED: RELEASE_SIG: <reason>`. That
includes:

1. `SIG` missing, empty, malformed, holding more than one signature, invalid, or made by a key other than `F`;
2. `SLHSIG` missing, not exactly 29,792 bytes (29,791, 29,793, truncated, empty), invalid, or made by another key;
3. `SHA-256(SLHPUB bytes) != SF`, or `SF` not 64 lowercase hex characters;
4. the two signatures valid but over **different** archives (each over some archive, not both over `ARCHIVE`);
5. a candidate whose manifest says release `1`: refused on this path whatever its signatures (release 1 is checked
   only by retained bytes or an independently authenticated digest);
6. any case where only one of the two signatures verifies: **there is no fallback to one signature.**

Both signatures are checked, in either order, before any unpacking or execution. Other refusals (R2 equalities,
namespace mismatch) keep release 1's wording without the `RELEASE_SIG` prefix.

**One private copy.** `ARCHIVE` and both signatures are read once; both checks and any unpacking use that copy and
nothing is re-read from the given paths. Replacing `ARCHIVE` on disk after the tool has read it must not change what
is checked or unpacked.

## Not in scope of the tool

Comparing `F` and `SF` across the two out-of-band channels (ORCID and Zenodo), and the first acceptance with the
relying party's own tools: those are the published procedure (A14 R5a), not `acquire`.
