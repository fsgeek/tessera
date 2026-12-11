- **Item 1 — ANSWERED.** A14.1(c) explicitly replaces R3’s key-identity parenthetical, and A14.1(e) explicitly applies R5’s loss-or-compromise rule to the pair. “A14.2 rule 4 states the consequence.” [A14.1(c)–(e)](docs/phase-0-prereg-amendment-14.md# a141-registered-text-changed-quoted-in-full)
- **Item 6 — ANSWERED.** First acceptance requires upstream GnuPG 2.4.4 `gpgv` and refusal whenever rule O rejects. A14.3 includes a `RELEASE_SIG` vector for a signature that `gpgv` accepts but rule O rejects. “The independent first-acceptance procedure is tested against the same vectors.” [A14.2–A14.3](docs/phase-0-prereg-amendment-14.md#a142-registered-change)
- **r3 HIGH — ANSWERED.** A14.2(2) says, “Every check and any unpacking read one private copy of the archive, written once to a directory only the relying party can write, with its SHA-256 printed before the checks and compared before unpacking (release 1's private-copy discipline, `docs/releases/v1-1/SUMMARY.md`, Publication); nothing is re-read from the download path.” A14.3 also tests replacement at the download path after the checks. [A14.2–A14.3](docs/phase-0-prereg-amendment-14.md#a142-registered-change)

**Quotation check.** All six registered-text excerpts in A14.1(a)–(e) match their sources after normalizing line wrapping. The separate `[AUTHOR COMMENT …]` reference in (d)’s replacement instructions abbreviates the citation, which is reproduced in full in the excerpt above it.

**New HIGH findings in r4** — None.

sign as is