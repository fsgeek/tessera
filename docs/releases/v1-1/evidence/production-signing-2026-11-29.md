# Release 1, production signing, 2026-11-29 (author on the Pangolin; steward on the NUC)

Candidate 6: source 88c0b4ff4a60c338d261231550530e494b2fe05b, archive e8b57497...3623910d. Part 0 on gazelle (hostname pop-os), direct HTTPS: BASELINE PASS, BUILT e8b57497..., SOURCES PASS (72 pins). Part 1 on the Pangolin (Tails 7.16, upgrade offered and declined): CHECK PASS, change list fcfb4fc8...e6cbfdbd. Part 2 offline with YubiKey B (serial 39975596); OUT a new SanDisk 3.2Gen1 (serial 0501f1e7...5aa5bf0), INPUT the rehearsal's bulk stick.

**Not yet published.** Gates open (procedure, 'Before the first public verifier release'): a second fingerprint channel (R5), an off-site copy of YubiKey B's material, the custody record. The signature is held outside the public repository until they close.

## OUT, mounted on the NUC read-only, noexec
```
9be13e517625075242ba40753188c6f9baf233360f6664e296dad396cbc48b96  record.txt
75a0dd32ad98b4dea21f913a9d411f9caccbda36a66af30b6ede4ee1d817b9f3  tessera-verifier-v1-1.parts.sig
mode sign
started 2026-11-29T20:18:20Z
finished 2026-11-29T20:22:38Z
signer CADC96CF002355F8E83FE97FAFF80961D825035E
gpg (GnuPG) 2.4.7
e8b574976787193576e0d26fc0ea2a901a8b3681c7299b3c46b298ad3623910d  tessera-verifier-v1-1.parts
75a0dd32ad98b4dea21f913a9d411f9caccbda36a66af30b6ede4ee1d817b9f3  tessera-verifier-v1-1.parts.sig
```
## Steps 16 and 17 on the NUC
```
f14d026b9eae172c432e015bce227483293b4966f2f3fdcfa582f71d3dbb2ae8  /usr/bin/gpgv
9/9 match
SIGNATURE PASS: rule O, signer CADC 96CF 0023 55F8 E83F E97F AFF8 0961 D825 035E, gpgv exit 0 with only that key.
REFUSED: gpgv refused (exit 1): ['gpgv: BAD signature from "Tessera release key <tessera@wamason.com>"']
ACQUIRED PRODUCTION release 1, sha256 e8b57497 67871935 76e0d26f c0ea2a90 1a8b3681 c7299b3c 46b298ad 3623910d; not unpacked (no --out)
```
