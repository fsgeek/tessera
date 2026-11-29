# Custody record: the production release key (DRAFT for the author, 2026-11-29; items 1-3 answered)

The dated public record of custody required by A10.4.2 and the custody procedure
(`docs/V1-RELEASE-KEY-CUSTODY-DRAFT.md` §6, §8). It contains no secret and no physical location. Items in
**[AUTHOR: …]** are for the author to confirm or correct; the steward has not been told, and must not be told, where
anything is kept.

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
2. **[AUTHOR: open.]** A Zenodo record created by hand under the author's ORCID, not from a GitHub release (R5 lists
   this repository in the operational environment, and a fingerprint from there authenticates nothing; the Zenodo
   login must not go through GitHub, nor through ORCID, which would tie it to channel 1).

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
