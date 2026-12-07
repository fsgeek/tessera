# Custody record: the production release key (dated 2026-11-30)

The dated public record of custody required by A10.4.2 and the custody procedure
(`docs/V1-RELEASE-KEY-CUSTODY-DRAFT.md` §6, §8). It contains no secret and no physical location. The steward has not been told, and must not be told, where anything is kept; the
author's answers are quoted and dated.

## The key

- **Fingerprint:** `CADC 96CF 0023 55F8 E83F E97F AFF8 0961 D825 035E`. One v4 ECDSA P-256 primary key, no subkeys
  (profile §15.9 R3).
- **Generated:** 2026-11-10, in the key ceremony (`docs/ceremony/2026-11-10-operator-data.md`), on the card, offline,
  on the Pangolin under Tails.
- **Access boundary:** the key is usable only with the card and its PIN, offline. Neither the DNS credential, the
  repository key (`6BDA 2155 … F92A D30A`, YubiKey A), nor the issuing AWS account can use it (A10.4.2; registered row
  34).

## Custody mode

- **Primary in use: the card.** YubiKey 5, OpenPGP function, ceremony letter **B**, serial 39975596, white tag
  (`docs/V1-OPERATIONS-RUNBOOK.md` §1 maps the ceremony letters to the runbook's numbers; the release key has no
  number).
- **Backups:** two encrypted copies (LUKS2, aes-xts-plain64), each on its own medium, written and restored PASS at the
  ceremony. They are kept in two different places, neither with the NUC; one is out of reach of a fire at home.
  Off-site since **2026-11-11**, the day after the ceremony (author, 2026-11-29).

- **Continuity:** recovery of both keys depends on the key holder alone; accepted for the V1 trial (author,
  2026-12-02). Receipts already issued stay verifiable regardless.

## Procedure and signing setup

- **Procedure:** `docs/V1-RELEASE-PROCEDURE.md` at commit `79e485c`, SHA-256
  `98633d5aa1508c199fd75e6623720b7131a036527052620dd4133b064e853048`, with owner decisions 1-7.
- **Signing setup:** the Pangolin (System76), booted from a Tails stick that has only ever run Tails; Part 1 online
  over Tor, Part 2 a fresh boot with the network off; INPUT and OUT sticks that have never been in the NUC; the
  signing script `docs/ceremony/sign-release.sh` `9f249fcb…3bb9fd44`, run only after its hash matched the approved
  change list. No `gpgv` in the session (decision 3). `baseline` and `sources` on a second machine over direct HTTPS
  (decision 7).
- **The credential check** (custody §5, written when a persistent laptop was planned): the signing machine runs only
  amnesic Tails, with Persistent Storage never unlocked, so it holds no stored credentials between sessions.
  Persistent Storage was never enabled on the Tails stick (the default; author, 2026-11-29). The Part 0 machine
  (gazelle) signs nothing and holds no key; it reports two checks of public data, and shares nothing with the NUC
  (author, 2026-11-29). The §5 credential check is not applied to it: "it's only used to verify public information
  that we verified on other machines via other channels" (author, 2026-11-29).

## Fingerprint channels (R5: at least two, independent of the operational environment)

1. The author's ORCID record, `https://orcid.org/0000-0002-0651-5019`, verified three ways
   (`docs/V1-RELEASE-KEY-CUSTODY-DRAFT.md`).
2. **Zenodo record `10.5281/zenodo.24683403`**, created by hand by the author on 2026-11-30 under his ORCID, not from
   a GitHub release; Zenodo's links run outward to GitHub and ORCID, so neither can log in to it. The authoritative
   record is this DOI, not any other Zenodo record. Checked by the steward from outside, 2026-11-30: creator ORCID
   `0000-0002-0651-5019`; the fingerprint in the description; the key file byte-identical to
   `docs/ceremony/keys/release-CADC96CF002355F8E83FE97FAFF80961D825035E.pub.asc` (SHA-256 `1a817ae3…160cf6f3`).
3. **DNS: `_tessera-release-key.willay.org` TXT `CADC96CF002355F8E83FE97FAFF80961D825035E`**, DNSSEC-signed. willay.org
   is under a registrar account the operational environment does not hold (Namecheap DNS; moved off the Cloudflare
   account that serves wamason.com on 2026-11-29/30). Checked by the steward, 2026-11-30: `delv` "fully validated"
   through 1.1.1.1 and 9.9.9.9 (DS 18181 at `.org` matches the zone's KSK).

Each of the three was set by the author after checking the fingerprint against his paper ceremony record. R5's
two-channel rule is met.

**Control of the two qualifying channels (for A14 R5a, the second release key).** The author, 2026-12-07: neither
the ORCID nor the Zenodo account is logged in on wam-nuc, "nor have _ever_ been logged in" there. Neither account's
credentials are held by the repository, DNS, the issuing AWS account or the GCP project. So both meet R5a's
channel-control test. For A14 the DNS record (3) may carry the second key's fingerprint but does not count. The two are
linked only by the author's registration of his ORCID iD on his Zenodo account. ORCID is **not** used as a login for
Zenodo: the two accounts have separate credentials (author, 2026-12-07). Stated, not solved: both channels share one
holder, the author.

## Future direction: channels in other jurisdictions (owner decision, 2026-11-29)

If Tessera is used, the fingerprint channels should spread across jurisdictions (the author, 2026-11-29: Brazil,
China, India), held by an agent in each country, so that no one court, regulator or coerced person can change all of
them. It is the author's principle for the signing channels, applied to publication (`docs/band-1-docket.md`,
2026-09-06: "anything that requires all three to agree is socio-politically resistant to compromise"). Conditions:
the agents are independent of each other and of the author (three agents taking instructions from one person are one
channel); each channel is under its agent's own credentials; each agent checks the fingerprint against the author's
paper or a signed statement before publishing it, rather than copying it.

## Records

- Rehearsals: 2026-11-26 (stopped at `gpgv`), 2026-11-28 (`docs/releases/v1-1/evidence/rehearsal-2026-11-28.md`).
- First signing: release 1, 2026-11-29 (`docs/releases/v1-1/evidence/production-signing-2026-11-29.md`).
- Open protocol issues: `docs/ceremony/PROTOCOL-ISSUES.md`.
