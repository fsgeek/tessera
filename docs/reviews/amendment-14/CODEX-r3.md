## Open findings

1. **PARTIAL** — A14.1(d) now quotes the R5 and §5 successor language, but A14.1(c) says R3 “Becomes, for release 2 and later: the same, followed by” and thereby retains “the bootstrapped key or an authenticated successor,” while A14.2(4) changes the loss-or-compromise rule without quoting the registered sentence it changes.
2. **ANSWERED** — “From release 2, the successor route is suspended for both keys” and “`release_key_successor` must be null” remove the rotation mechanism and the need for a new manifest field.
3. **ANSWERED** — Finding 6’s channel-control gap is closed by “neither its login credentials nor any session for it are held in the operational environment, and it cannot be changed by any release authority,” with the custody record and qualifying channels required before release 2.
4. **ANSWERED** — Finding 7’s operative compromise claim now applies to an “independently obtained check that enforces both keys, with both keys authenticated out of band,” and §5 adopts the same condition.
5. **ANSWERED** — Finding 9’s historical claim now requires “the independently authenticated release archive (the verifier with its compiled trust configuration), or an independently authenticated digest of it, and the receipt’s original evidence,” under the original verification assumptions.
6. **PARTIAL** — The first acceptance “must apply the **full** R3 and R3a predicates,” and the evidence gate covers the independent procedure, but the enumerated instructions omit the pinned or qualified `gpgv` requirement and the gate does not expressly require refusal of a signature that `gpgv` accepts but rule O rejects.

## New HIGH

- **The first-acceptance procedure leaves the handoff from verification to unpacking unspecified.** A14.1(c) requires both signatures over the same bytes, but A14.2(2) describes separate tools followed by trust in the embedded checker without requiring the procedure to unpack the exact bytes those tools verified. Reopening a replaceable download path can let the checks consume different bytes or let unpacking consume an unchecked archive. Carry forward release 1’s existing private-copy discipline for both checks and unpacking. [A14 first acceptance](/home/tony/projects/tessera/.claude/worktrees/steward-2026-12-11/docs/phase-0-prereg-amendment-14.md:119) · [Release 1 acquisition](/home/tony/projects/tessera/.claude/worktrees/steward-2026-12-11/docs/releases/v1-1/SUMMARY.md:274)

sign after fixes (make the R3 identity and R5 loss-or-compromise replacements explicit, carry the `gpgv` pin and a rule O rejection vector into first acceptance, and use the same private archive copy through both checks and unpacking)

