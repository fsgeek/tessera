# Repository root key: rotation protocol — OWNER DECISION, 2026-12-02 (drafted 2026-11-30)

Release gate (`service/issuer/DEPLOY.md`, owner 2026-11-06, on the author's question "why don't we have a rotation
protocol for it"): a cryptoperiod, triggers, the procedure, and how relying parties learn of it. The release key's
own rotation is a separate matter (profile R5 "Rotation"); this is the repository root only.

**The key.** `6BDA 2155 9F18 D5DB 8E13 12C3 6321 0B5F F92A D30A`, ceremony letter A (runbook "YubiKey 2"), generated
2026-11-10. It signs key-publication and rotation commits and the end-of-issuance statement. Relying parties trust it
only through a verifier release's trust file (`repository_keys`, profile §5 "Open endpoints"), so every rotation
reaches them through a signed release.

## 1. Cryptoperiod

At most **two years** from `signing_start` (2026-11-10T19:44:55Z): the new key is in use by **2028-11-10**. Planned
rotation starts at eighteen months (May 2028), so a slipped sitting does not breach the limit.

## 2. Triggers

- **Schedule:** the cryptoperiod above.
- **Custody event:** the card or a backup is lost, its place is no longer trusted, the PIN or admin PIN is blocked, or
  the person who holds it changes.
- **Suspected compromise:** a commit or key assertion signed by the root that the author did not make; a detection
  alarm that implicates it; any reason to think the card or a backup and its passphrase were exposed.
- **Algorithm:** P-256 or SHA-256 is deprecated for this use.

## 3. Planned rotation (the old key is trusted)

1. **New key.** A key ceremony on a spare YubiKey (C or D) under `docs/ceremony/CEREMONY.md`, with its two backups
   and the off-site rule; a new fingerprint on paper.
2. **Succession commit.** The outgoing root signs a commit naming the successor's full fingerprint and its intended
   `signing_start`. That commit is the old key's last act.
3. **Release.** The next verifier release (signed with the release key under `docs/V1-RELEASE-PROCEDURE.md`) adds a
   `repository_keys` entry for the successor and closes the old entry with `signing_end` at the cutover. The release
   invariants require that end to be no earlier than the previous release's `as_of`; nothing is removed, so receipts
   signed under the old key stay verifiable within its closed interval.
4. **Publication.** The successor's fingerprint goes out on the release-key channels (ORCID, Zenodo, willay.org) as
   a dated note, for transparency; its authority comes from the release, not from the note.
5. **The old card** is kept, PIN-locked, with its backups, until no supported release lists the key as open; it is
   never used to sign again.

## 4. Rotation after suspected compromise (the old key is not trusted)

The outgoing root cannot be trusted to name its successor; step 2 is skipped. The release key alone authorizes the
change: a release adds the successor and closes the old entry at the earliest time the invariants allow, which is the
previous release's `as_of`, not the moment of compromise. **Limit, stated plainly:** anything the attacker signed with
the old key between the compromise and that `as_of` still verifies under the old entry's interval; the protocol cannot
reach back past `as_of`. The mitigation is to keep each release's `as_of` no later than needed (steward policy: newest
pinned header time, never the future), which bounds that window, and to publish a dated compromise statement on every
channel naming the suspected interval, so a relying party can weigh receipts from it.

## 5. How relying parties learn of it

Through the next verifier release, acquired and checked under the release key (R3, R5): its trust file carries the
new entry and the closed old one, and its change list shows both. The dated notes on the channels and on the service
page say that a rotation happened and why; they authenticate nothing by themselves.

## Decided 2026-12-02 (steward, under the author's delegation; the author may override)

- **Cryptoperiod as above.** The root signs rarely, on a token, offline, so its exposure barely grows with use: the
  realistic trigger is a custody event, not the calendar. Two years sits within common guidance for signing keys. The
  V1 issuance window ends about 2027-01-23, so for V1 the limit is moot; it binds only if Tessera continues.
- **Who is told after a compromise.** Known **clients** (API-key holders) are told directly, as an obligation: we
  hold their contact, so it costs nothing. **Relying parties** are not promised direct notice: Tessera does not know
  who they are and should not keep a register of them; they learn from the dated statements on every channel, the
  service page and the next release.
