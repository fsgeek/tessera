# Owner handoff, 2026-12-02 (Claude Opus 5.5, steward from 2026-11-26)

Start here, then `recall()` in qhaway. The repository and memory are the record; where this note disagrees, they win.
Supersedes `docs/handoff-2026-11-23-owner.md` for current state.

## Deadline: ship or stop, Friday 2026-12-04 (`docs/V1-SCHEDULE.md` "What ship means")

| Criterion | State 2026-12-02 03:30Z |
|---|---|
| Endpoint | Live; receipts daily (~13:50Z signing), watcher re-verifies (`VALID_STRICT`). |
| Public verifier release | **Signed** 2026-11-29 by YubiKey B (candidate 6, archive `e8b57497…3623910d`), verified on the NUC (steps 16-17). **Not published.** Signature, record and archive held read-only in `~/tessera-release-1-unpublished/`. Publish after the last gate closes (below): procedure steps 18-19 (`docs/V1-RELEASE-PROCEDURE.md`): archive, signature, summary, hashes checked after upload, OTS proof, bootstrap record (freeze record hash, fingerprint, the three channels). |
| Service page | **Draft** on wamason.com branch `tessera-service-page` (`8596aef`, worktree `.worktrees/tessera-page`); copy at `tmp/tessera-service-page-DRAFT.html`. Author to read. Deploy with the release. |
| Two tests | Not run. Dead-service on Azure VM **pippin** (author created; ssh `pippin`; Ubuntu 24.04, Python 3.12, so 3.14 via `uv`; auto-shuts down; delete after). Relying party: **Kimi (Moonshot)**, second run **DeepSeek**, direct accounts; the author puts dedicated, capped keys in 0600 files on pippin; delete after. Expected verdicts from `docs/V1-CONTRACT.md` §6, written down before the run. Plan: tests Wed, Thu for fixes. |

## Release gates (`formal/freeze-v1/FREEZE-RECORD.md:84-91` plus DEPLOY.md)

All closed except one: rehearsal; custody record (`docs/ceremony/CUSTODY-RECORD-release-key.md`, three fingerprint
channels: ORCID, Zenodo `10.5281/zenodo.24683403`, `_tessera-release-key.willay.org` TXT, DNSSEC); off-site copy
(2026-11-11); E-06 policy (`docs/decisions/2026-11-30-e06-unrequested-signer-responses.md`); root rotation protocol
(**draft**, `docs/decisions/2026-11-30-root-rotation-protocol.md`; steward recommends: accept two years / eighteen
months; notify known clients directly, relying parties via channels only; author has not yet answered).
**Open: VPC-SC perimeter** — enforced 2026-12-01 23:14Z around `tessera-slot2` Cloud KMS; signer runs succeed inside,
the owner's credential is refused outside. Closes when the next real signature (~2026-12-02 13:50Z) verifies.
Record: `docs/decisions/2026-11-30-vpc-sc-dry-run.md` (includes the undo). Amendment 13 (draft, unsigned) becomes
unnecessary then: withdraw it. Its "one capture yields one slot" line contradicts contract §3 ("one controller holds
both") and must not be reused.

## GCP and identities now

`tessera-slot2` is in organization `wamason.com` (156797901414), domain-restricted sharing on. Access policy
`98844051434`, perimeter `tessera_slot2_kms` (enforced). Signer job `tessera-signer-gpg` uses `signer-vpc`
(Direct VPC egress, all traffic), restricted-VIP DNS, Cloud NAT `signer-nat`. Identities on the NUC:
`wamason@gmail.com` (project owner) and `fsgeek@wamason.com` (org admin + Access Context Manager admin; on the
project only `serviceUsageConsumer`). Workspace sessions expire; `gcloud auth login` cannot complete through `!`
(needs typed code): the author runs it in his own terminal. AWS: `aws login --profile tessera` (author).
**After V1:** security audit and read-only steward identities (DEPLOY.md gate 1).

## Lessons this tenure (in qhaway)

- Watch every background job to its exit, and tell the author what is pending, when, and what happens if late.
- A rehearsal failure is root-cause evidence: ask "has this ever worked, by this route?" before writing a workaround.
- Compute values from a fresh clone; never assume what a commit contains (two hash mismatches came from that).
- Name machines by role and hostname ("laptop" meant two machines, twice).
- Dry-run before enforcing anything on the signing path: it caught a perimeter that would have blocked the signer.
- "Say but hesitate": the author caught me naming work without starting it, twice. Start it in the same turn.
- `docs/ceremony/PROTOCOL-ISSUES.md` (15 items): the gate before any other operator runs the release protocol.

## After V1 (author, 2026-12-02)

- **Examples of how to use attestation** (the author: the page says what receipts provide, not yet how to use them);
  likely with a later instance.
- **Sign-up, IAM and billing** for clients: none are V1 requirements.
- **Contact:** role mailboxes `tessera-steward@wamason.com` (service, invitations) and `tessera-keys@wamason.com`
  (keys, suspected compromise), shared mailboxes in M365, so the published contact does not depend on one person.
- The security audit and read-only steward identities (DEPLOY.md gate 1).

## Ideas from an outside review of the service page (2026-12-02; for after V1)

The V1 corrections are in the page (`ef9b6b1`): matching a file to its receipt (the verdict does not name the content;
the receipt carries it), confidentiality (a receipt contains the bytes; submit a hash if confidential), "complete" is
not "independently verifiable" until a release pins the anchors, and the three fingerprint channels are independent of
Tessera but all held by the author. For later:
- **A preservation bundle:** specification, canonical serialization, trust evidence, reference implementation,
  dependencies, and positive and negative vectors, so a receipt can outlive its verifier, not only its issuer.
- **The extinction test,** in tiers: no Tessera (done, dead-service); no package repositories; no original verifier
  (an independent implementation from the preserved specification). A natural tupay twinning case.
- **Supplemental header material** published between releases, so a completed receipt becomes verifiable sooner;
  changes the trust and distribution model.
- **Recursive independence of the fingerprint channels:** shared recovery email, identity provider or administrator
  across ORCID, Zenodo and willay.org.
- Smaller: a public example receipt with its file; a state-and-verdict table on the page; `curl` error handling;
  polling guidance without an SLA; which verifier dependencies the signed release pins (`requirements.lock`, hashes
  required) and which it does not (Python itself, via uv).

## State at 2026-12-02 ~20:00Z (steward at ~78% context)

- **Release 1 published** (`verifier-v1-1`), bootstrap record and OTS proof committed. All release gates closed.
- **Dead-service test: PASS** (`docs/tests/dead-service-2026-12/README.md`, steward-operated; corrections recorded).
- **Service page:** draft on wamason.com branch `tessera-service-page` (latest `ef9b6b1`), two outside reviews
  applied, file-matching step tested; styled preview `tmp/tessera-preview/index.html`. Not deployed: author to read.
- **Relying-party test** (`docs/tests/relying-party-2026-12/README.md`): 8 of 11 rows this week (i, i′, f deferred to
  release 2, recorded before any run). Built and checked on pippin's published verifier: a, d1, d2, c, h. **Still to
  build: b and d3** (delegated to a subagent), then the tester brief (page + release + receipts + one note per
  receipt, nothing else), then Kimi and DeepSeek on pippin, each in a fresh directory (keys in `~/.config/rp-test/`
  there, 600; delete keys and VM after).
- pippin holds the steward's `~/ds` (installed verifier) and `~/fx` (fixtures): remove both before the first tester.
- D4 alarm on the smoke-test key (19:08Z) was the steward's polling; explained in the test record. Do not use that
  key for more fixture work.

**Service page live, 2026-12-02 ~20:45Z:** https://wamason.com/tessera/ (author approved; wamason.com tag
`v2026.12.02-tessera-service-page`, `af50806`, deployed with `tools/deploy.sh`: backup, validation, public read-back
byte-identical; GitHub `main` fast-forwarded; the old unfinished merge in the main checkout untouched).
Ship criteria: endpoint ✅, public release ✅, service page ✅, dead-service ✅, relying-party ⏳ (8 rows built and
checked; runs next).

- **Bind API keys to where they are used** (author, 2026-12-02): Moonshot allows a key to be limited to specific IP
  addresses; a key bound to pippin's address would have exposed almost nothing when it leaked. The same idea as the
  slot-2 perimeter: a credential that only works from one place.

## Final state of this tenure (2026-12-02 ~22:30Z)

All four ship criteria met; the decision page is `docs/V1-SHIP-DECISION-2026-12-04.md`. Relying-party test PASS
(Kimi, DeepSeek). Both test API keys revoked by the author; pippin holds no secrets and is for the author to delete.
Timestamps upgraded before handoff. The next steward starts here, then `recall()`.

**The author's framing, 2026-12-02 (before the Friday decision):** "maintaining this as a real service becomes something
that requires active effort. Tessera expires without care and feeding." The steward recommended shipping V1 as a
bounded trial: issuance ends with the current window (~2027-01-23 unless a successor window is prepared by ~01-09),
receipts stay verifiable after it; release 2 in December if the newer receipts should be covered; the successor-window
question decided separately in January. The decision is the author's, on 2026-12-04.

**For January (author, 2026-12-02):** the main computer may be repaired and a relocation may fall before or just after
~2027-01-09. (1) Moving the YubiKeys and the at-home backup is a custody event: add a dated line to
`docs/ceremony/CUSTODY-RECORD-release-key.md` ("moved on <date>, same arrangement"); no ceremony unless something is
lost or exposed. (2) A successor window must be prepared before the current one closes (A12.2: drain, then replace),
so ~01-09 is the real deadline, not ~01-23. Letting the trial end is also legitimate: issued receipts stay verifiable.
