# First production verifier release: bootstrap record (R5), 2026-12-02

Written and published by the steward on the day release 1 was published. Profile §15.9 R5; procedure step 19. The
freeze record is not amended.

- **Freeze record:** `formal/freeze-v1/FREEZE-RECORD.md` at commit `52ee179`, SHA-256 `05542967b091424a614afd38a32cfb847b9b6b3f0e5a7b7103b11cd22d95575e`.
- **Production release key:** v4 ECDSA P-256 primary, no subkeys, full fingerprint
  **`CADC 96CF 0023 55F8 E83F E97F AFF8 0961 D825 035E`** (YubiKey B, ceremony 2026-11-10).
- **Channels carrying the fingerprint, independent of the operational environment** (custody record
  `docs/ceremony/CUSTODY-RECORD-release-key.md`):
  1. ORCID `https://orcid.org/0000-0002-0651-5019`;
  2. Zenodo `10.5281/zenodo.24683403` (the key file, byte-identical to the repository's, SHA-256 `1a817ae3…160cf6f3`);
  3. DNS `_tessera-release-key.willay.org` TXT, DNSSEC-signed.
- **Release 1:** `https://github.com/fsgeek/tessera/releases/tag/verifier-v1-1`, tag at source commit
  `88c0b4ff4a60c338d261231550530e494b2fe05b`. Archive `tessera-verifier-v1-1.parts` SHA-256
  `e8b574976787193576e0d26fc0ea2a901a8b3681c7299b3c46b298ad3623910d`; signature SHA-256
  `75a0dd32ad98b4dea21f913a9d411f9caccbda36a66af30b6ede4ee1d817b9f3`. All seven published files downloaded back
  and compared byte for byte; `acquire` PASS on the downloaded copies (`/usr/bin/gpgv`, 9/9 on the vectors).
- **OpenTimestamps:** `docs/releases/v1-1/published/tessera-verifier-v1-1.parts.ots` (the archive); this record is
  stamped by the commit that adds it.
- **Release gates** closed before publication: `docs/V1-RELEASE-PROCEDURE.md`, "Before the first public verifier
  release".

*Correction, 2026-12-02 (steward):* the first commit of this record (`fc233de`) named the archive's `.ots` proof before
it existed: the steward's `ots stamp` failed (`ots` not on the shell's PATH; the repository's client is `.venv/bin/ots`)
and the error was missed. The proof was made and committed immediately after, in the next commit; `ots info` shows it
commits to `e8b57497…3623910d`.
