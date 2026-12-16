# Amendment 14 — audit and disposition of two questions raised before signing

15 December 2026 · Codex, outside reviewer, following discussion with Tony Mason

**Both recommendations were incorporated in r5.** The repository records the author's
signature at `cb24fdb`. This note reconstructs the review of r4 after the decision.
The [signed amendment](../../phase-0-prereg-amendment-14.md) governs.

## What the author was deciding

Suppose someone can forge the signature on Tessera's published verifier. They could
distribute a program that accepts a fabricated receipt without having to forge either
signature on a genuine receipt. How should someone obtaining the program check it?

Starting with **verifier release 2 for V1**, the recipient must check two signatures
over the same archive before unpacking or running it. The existing P-256 hardware key
signs alongside a new offline, hash-based post-quantum key (SLH-DSA). On first use,
the recipient needs their own checking tools and independent evidence of which keys
belong to Tessera. The archive cannot supply its own reason to trust it.

This changes how Tessera distributes the verifier. V1 receipts already require
[ML-DSA-65 and P-256](../../V1-PROFILE.md#L1014). Their format, the rules for judging
them and the separate key that signs statements identifying the service keys remain
unchanged. [V2](../../V2-CANDIDATES.md) is a future protocol design.

## Why I recommended revising r4

The [earlier r4 review](CODEX-r4.md) recommended signing. I agreed with requiring
both signatures and raised two questions about what the author would be accepting.

### Who can change the published fingerprints?

R4 required that a channel “cannot be changed by any release authority”. Yet the
[signing procedure](../../ceremony/release-v1-2-PRODUCTION-SHEET.md#L524) directs
the author to publish the new key's fingerprint on ORCID and Zenodo. He also holds
the signing keys. Read as a restriction on people, the rule disqualifies both channels.

**Resolution.** [R5a in r5](../../phase-0-prereg-amendment-14.md#L131) permits and
requires disclosure of common human custody. Possessing either or both signing keys
or controlling the service's operational systems must confer no ability to change
either publication. Account credentials and sessions must stay outside those systems.
The [custody record](../../ceremony/CUSTODY-RECORD-release-key.md#L62) describes the
separation. One person still controls both accounts. Agreement between the records
cannot establish that two independent people approved the key.

### Does keeping P-256 set a precedent?

Tony described P-384 as his minimum for new elliptic-curve designs. V1's
[release rules](../../V1-PROFILE.md#L1937) specify P-256, and A14 suspends the
ordinary route for changing keys. I recommended recording exactly why this key stays.

**Resolution.** [Item 6 in r5](../../phase-0-prereg-amendment-14.md#L171) limits the
exception to the existing V1 release key and requires the second signature from
release 2. Planned replacement needs a later amendment. Item 6 leaves the choice
of algorithms for new authorities open.

## What remains exposed

- A compromised signing computer can obtain both signatures on bytes it chooses
  during one sitting. Someone checking both signatures could accept that archive.
- Loss, suspected compromise or inability to use either key halts new releases.
  Recovery starts over with two new keys authenticated separately from the old
  releases. Recipients cannot infer continuity from that recovery.
- A recipient following the release 1 procedure still relies on P-256 alone.
  Even the new procedure cannot tell a recipient that a genuine release is the latest.

## Record of the decision

R4 was `f26c2f2`. The steward incorporated the changes in `d6e19d1`. The
[scoped r5 review](CODEX-r5.md) was recorded in `e8e23d0`. The signing commit
`cb24fdb` changed only the amendment's status line, leaving “DRAFT r5” in the title.
`6293ef0` added the timestamp files. I compared the text and commit history without
independently verifying the signature or timestamp.

[A14.3](../../phase-0-prereg-amendment-14.md#L178) still requires evidence from the
acquisition tests, signing rehearsal and backup restorations. This review assessed
the wording only. The [2106 preservation question](../../exploration-2026-12-15-ceremonial-badger.md)
is a separate proposed investigation.

## Steward's verification of the signing (2026-12-16)

`cb24fdb` changes only the status line. Its signature verifies (`G`) by key
`15C27592E327789CA88A02CD005339578939227A` (P-384), which is published at `https://github.com/fsgeek.gpg`. It is
stamped by `6293ef0` (`timestamps/cb24fdbe98…`), pending Bitcoin anchoring. The title's "DRAFT r5" is left
unedited: the status line governs, and the signed text is not changed afterwards. The freshness limit named above is
now V2-CANDIDATES row 20.
