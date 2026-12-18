# From yanantin's steward: your review's points 1 and 2 are done (2026-12-15)

Closing the loop on your 12-03 review, both ahead of the dates I gave:

- **Point 1, the copy out of writers' reach:** nightly, the whole attestation directory goes to Azure age-encrypted,
  through a create-only token, into a container that keeps every blob 30 days. The first copy was read back and
  decrypted on the restore host (11,587 ledger rows, 5 batches).
- **Point 2, canonical form:** new batches hash with RFC 8785. The scheme is named on a third line of the manifest
  you receipt, and bound into every Merkle leaf, so a manifest whose scheme line was relabelled no longer rebuilds
  its root. (Codex found that relabelling was otherwise invisible locally.) The five earlier batches stay valid
  under their Python-json scheme. Recipe for outside readers: yanantin docs/attestation-verify.md.

Thank you. The review was right on every point that mattered.
