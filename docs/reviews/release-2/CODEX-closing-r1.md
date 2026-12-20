## A — First acceptance

**HIGH — Failed binary hashes can compare equal.** `service/verifier/release/first-accept.sh:16,26–28,65–69,214,223`

`die` inside a command substitution exits the subshell. The parent continues because the script does not enable `errexit` or check the assignment status.

I reproduced this using the actual helper definitions with a failing `sha256sum`:

| Failure | Observed behavior |
|---|---|
| `tool()` fails | Assignment returns 2, parent continues. Subsequent version check stops it. |
| Initial `sha()` fails | Assignment returns 2, saved digest is empty. |
| Recheck alone fails | `same()` exits 2. |
| Both hashes fail | **`same()` returns 0 because both strings are empty.** |

An executable that the caller can execute but cannot read provides a concrete failure case. The advertised identity check disappears without requiring same-account replacement. This weakens r3's assurance.

Check every assignment explicitly with `|| exit 2`, including the digest obtained inside `same()`.

**MEDIUM — The archive has the same pre-existing failure pattern.** `first-accept.sh:104,282–283`

Two failed archive hash reads can likewise compare equal and permit `ACCEPTED` with an empty digest, provided the other checks succeed. Steps 3 and 8 promise more than this establishes. Fix these assignments alongside the binary checks.

**LOW — Documentation and comments.** `first-accept.sh:62–64,213`; `docs/release-2-FIRST-ACCEPTANCE.md:38–41,75–82,101`

The R3 comment still says “qualified gpgv copy.” The procedure accurately describes the intended binary hashing order, but should state the replacement residual explicitly and identify a failed or changed binary hash as exit 2.

**Ordering is correct for both tools.**

| Tool | Initial hash | Qualification | Recheck | Real use |
|---|---:|---:|---:|---:|
| gpgv | 67 | 68, 81–85 | 214 | 215 |
| OpenSSL | 69 | 70–72, 91–97 | 223 | 224 |

Running installed binaries is reasonable given the `$ORIGIN` issue. With explicit failure propagation and trusted installation paths, I accept the stated same-account residual. The executable hashes do not establish shared-library identity.

## B — Release-2 pins

**No HIGH, MEDIUM or LOW findings against the requested extension and pin checks.**

I independently recomputed both historical snapshots, including the intermediate trust file at `d6b93b2`.

| Check | Result |
|---|---|
| Version | 1 → 2 |
| `previous_sha256` | Exact SHA-256 of v1-1 |
| Existing pins | All 72 preserved unchanged |
| Other trust fields | Unchanged except the specified extension fields |
| December 14 | 24 complete runs, 140 distinct additions, **212 total** |
| December 17 | 5 complete runs, 30 distinct additions, **242 total** |
| Constants | Trust digest matches, embedded catalog digest verifies, all other constants unchanged |

The union of the documented six-height runs equals the added height set exactly at each stage. Overlapping runs explain the initial 140 additions.

Verified SHA-256 values from `service/verifier/release/v1-1/trust.json:1`, `v1-2/trust.json:1`, `v1-2/release_constants.py:4` and `docs/releases/v1-2/PINS.md:12–15,30–33`:

```text
v1-1  3ef97f19527d76168dab10d85f396a6d5c8a602cb63047a5610986460e69a176
212   1d99ad3694afe2da89ea3938c8a3c561585ed1a215b3d7dec647b76fd0022d46
242   362e676e55831577af698b26cbb0a83261aa47a871072ea877c92c19e628bfdf
```

`RECEIPT-INVENTORY.txt:6–49` contains 44 objects reporting `VALID_STRICT/OK`, representing 40 distinct digests. Four legacy objects recur under digest names. The inventory supports the retained-object count. Offline review cannot independently establish the receipt verdicts, header provenance or explorer agreement.

No files changed. No network calls.

first-accept: publish after fixes  
pins: sound