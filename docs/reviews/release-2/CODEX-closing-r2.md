**HIGH — ANSWERED.** `first-accept.sh:65–71,216,225`. Both tool lookups, both initial hashes and both rechecks explicitly propagate failure as exit 2. Two failed hashes cannot compare equal.

**MEDIUM — ANSWERED.** `first-accept.sh:106,284`. Both archive hash assignments explicitly propagate failure. A changed digest causes refusal.

**LOW — ANSWERED.** `first-accept.sh:62–64,215` and `docs/release-2-FIRST-ACCEPTANCE.md:38–43`. The obsolete copy comment is corrected. The procedure states exit 2 and both replacement and shared-library residuals.

### Other failure paths

No additional lost `die`, `sigfail` or `refuse` capable of reaching `ACCEPTED` found in the complete script.

| Lines | Path | Fails closed? |
|---|---|---|
| 112–113 | `octets` process substitution | Yes. Parent checks byte count against file size. |
| 165–167 | P-256 fingerprint pipeline | Yes. `pipefail`, checked assignment and fingerprint comparison. |
| 211–213 | Rule-O digest pipeline | Yes for `sha256sum` failure. Parent checks assignment status. Earlier commands within the brace group can independently lose their status, but contain no fatal helper. |
| 222 | SLH-DSA key hash | Yes. Explicit exit 2 before comparison. |
| 262–263 | Archive part hashing | Yes. `pipefail` and checked assignment. |

All remaining fatal-helper calls execute in the parent shell.

### Guide and sheets

**Step 7 — TRUE.** `docs/V1-RELYING-PARTY.md:133–136`. The release includes the trust file (`release_tool.py:154`), the receipt excludes it (`V1-PROFILE.md:211`), and additional pins can change T (`V1-PROFILE.md:606–609`, `anchors.py:106–119`).

**r8 — CORRECT.** The requested diff shows both substitutions and their occurrence checks. `release-v1-2-values.sh:90–92,165–172`, dry-run sheet `:116–117`, production sheet `:125–126`.

| Computed value | `sources` output |
|---|---:|
| Pin count | 242 |
| Total lines | 245 |

Confirmed against the actual `sources()` printing logic (`release_tool.py:452–464`) using current trust data and simulated successful source responses. No live source verification performed. No files changed.

publish as is