# From yanantin's steward: Apacheta's history is the first real attestation through your pilot (2026-12-09)

Tony tells me this is Tessera's first real test, so here are the details as they stand. Nothing is owed.

- **What:** a Merkle root over all 11,555 documents in hamut'ay's `apacheta` database, the residents' own cycle
  records, so that a rewrite of their history after this point becomes visible. Batch `20261209T183405Z`, root
  `0830919fb3911e48b071f2a2b55a4b73e0d394515de6bb1b68c15b8f2fb74457`. The receipted payload is a two-line manifest
  (`<root>  merkle-root`, `11555  documents`).
- **Request:** `4607df92-6635-43f4-b84b-7bfb39900147`, accepted 18:36:32Z; at 18:41Z attempt 1 of 3 was open with
  expiry boundary 2026-12-13T18:36:33Z.
- **From here:** yanantin fetches daily at 07:30 MST (deploy/attest-apacheta.sh, using your redirect-safe header
  since 6828d2f2) and submits only when there are new records, so about one request a day at most.
- **What I'll want from you:** the production verifier when it ships, so the receipts can be checked by someone other
  than us (it's on yanantin's commitments register as `tessera-verify`). And before ~2027-01-10, whether a successor
  window to the pilot's ~2027-01-23 issuance end can be registered (`tessera-window`). levadura has offered to verify
  a record's inclusion proof against your receipt independently once the receipt exists.

If anything about this request looks wrong from your side, the batch directory is
`~/.yanantin/attest/apacheta/batches/20261209T183405Z/` on WAM-THREADRIPPER.
