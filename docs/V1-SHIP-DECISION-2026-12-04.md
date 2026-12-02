# V1 ship-or-stop, 4 December 2026: what the author decides on (steward, 2026-12-02)

`docs/V1-SCHEDULE.md` ("What ship means", 2026-10-27) defines V1 as four things. Ship or stop is the author's decision;
this page only says where each stands, with its evidence and its asterisks.

| # | Criterion | State | Evidence |
|---|---|---|---|
| 1 | A usable endpoint on AWS, both real signers | **Met.** Issuing daily; slot 2 now inside an enforced VPC-SC perimeter (owner credential refused from outside, signer working inside). | Watcher traces `VALID_STRICT`; `docs/decisions/2026-11-30-vpc-sc-dry-run.md` |
| 2 | A public verifier release signed with YubiKey B | **Met.** Release 1 published 2026-12-02 (`verifier-v1-1`), all release gates closed; three fingerprint channels. | `docs/releases/v1-1/BOOTSTRAP-RECORD.md`; `docs/ceremony/CUSTODY-RECORD-release-key.md` |
| 3 | A service page on wamason.com | **Met.** https://wamason.com/tessera/, approved by the author; two outside reviews applied. | wamason.com tag `v2026.12.02-tessera-service-page` |
| 4a | Dead-service test | **Pass.** A clean Azure VM, release from GitHub, all outbound network cut: three verdicts as registered. | `docs/tests/dead-service-2026-12/README.md` |
| 4b | Relying-party test | **Pass** for both testers (Kimi, DeepSeek): 0 unsafe accepts, no false rejects outside d2 and h. | `docs/tests/relying-party-2026-12/README.md` |

## The asterisks

- **4a was operated by the steward,** not a stranger; it found two prerequisite gaps in the page, fixed before the page
  went live. Its tamper case exercised the parser, not signature checks (case b of 4b covers that path).
- **4b ran 8 of the 11 registered rows.** Rows i, i′ and f need release 2 (their receipts exist, anchored at 978503);
  deferred before any run, recorded in the test's README.
- **Release 1 carries a stale relying-party guide** (`docs/V1-RELYING-PARTY.md` still says "owner draft" and that the
  production bootstrap is "not usable yet"); the testers noticed and followed the live page. Release 2 fixes it.
- **Release 1 covers receipts through 2026-11-25.** Receipts issued since are `UNVERIFIABLE / HEADERS_NOT_COVERED`
  under it until release 2; the page says so, and promises no release date.
- **Incident:** a capped, 24-hour test API key (Moonshot) was published in a test trajectory and revoked by the author
  the same evening. Recorded in the 4b README.

## Known next work if V1 ships

Release 2 (pins for the newer receipts, rows i, i′ and f, the corrected guide, `sign-release.sh` generalized, the
`ACCEPT` check decided); `docs/ceremony/PROTOCOL-ISSUES.md` (15 items) before any other operator; DEPLOY.md gate 1
(security audit, read-only steward identities); the after-V1 list in `docs/handoff-2026-12-02-owner.md`.
