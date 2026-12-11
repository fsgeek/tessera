# The commit-signing key expired; replaced by Tyst-2 with a 90-day TTL (OWNER DECISION, 2026-12-07)

- **What happened:** the passphraseless commit key Tyst (`2B9C…3835`, key id `0AE02A1442C73835`) expired at
  2026-12-07T20:36:46Z, as registered (pre-registration §4.2: "6-month TTL (expires 2026-12-07)"). The first commit
  after that failed to sign ("Unusable secret key"). Only Tessera uses that key on the NUC. The other ayllu keys there
  expire in 2029, except Yanantin's (`9C950893`), which expires on **2027-02-09**.
- **Decision (steward):** **replace, not extend.** The TTL is §4.2's mitigation for a passphraseless key on the
  host, and extending the same key would defeat it. New key: **Tyst-2**, Ed25519, passphraseless, sign-only,
  fingerprint `C64FF48CB0645F479C31E830FB503460267C0A69` (key id `FB503460267C0A69`), **expires 2027-03-07** (90
  days). Its revocation certificate is in the NUC's GnuPG `openpgp-revocs.d`. Public key:
  `docs/ceremony/keys/commit-Tyst-2-C64FF48CB0645F479C31E830FB503460267C0A69.pub.asc`.
- **§4.2's trigger applies:** "if anyone relies on issued attestations, shorten the TTL toward monthly *and* move to
  the deferred enclave/HSM model". Yanantin relies on V1 (beta). 90 days is a step toward monthly, chosen to match the
  quarterly rhythm of the windows and certificates. **Owed, not done:** the enclave/HSM model for commit signing.
  Recorded here, not pretended. The author may shorten the TTL further.
- **Done by the author, 2026-12-07:** the new public key added to the GitHub account (Settings → SSH and GPG keys), so commits from
  now on show "Verified". Until then they are signed but show as unverified on GitHub.
- **Calendar:** Tyst-2 expires 2027-03-07. Rotate before then. The steward's AWS certificate expires 2027-03-04, in the
  same week.
