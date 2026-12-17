# Release 2: header pins (build item 4), 2026-12-14

**Source.** The results bucket, read with the author's `tessera` profile (`aws login`, 2026-12-14): read-only
actions only (ListObjectsV2 on `result/`, GetObject). 44 retained objects. 37 are digest-named, and each one's SHA-256
equals its name. The other 7 are older `receipt.json` objects, all from before 2026-11-22.

**Receipts since 2026-11-25:** 27. Their `layers[0].headers` hold 26 distinct six-header runs. 2 were already
pinned, and 24 were added:
977690, 977825, 977958, 978078, 978206, 978339, 978481, 978503, 978638, 978770, 978896, 979022, 979177, 979294,
979445, 979470, 979564, 979697, 979731, 979831, 979989, 979994, 980149, 980152.

**Command:** `release_tool.py pins --trust service/verifier/release/v1-2/trust.json --heights <the 24>`. Result:
`PINS ADDED 140`, 212 pins in total, `as_of 2026-12-14T15:49:22Z`, trust sha256
`1d99ad36 94afe2da 89ea3938 c8a3c561 585ed1a2 15b3d7de c647b76f d0022d46`, and `release_constants.py`
regenerated. Each header was fetched from both explorers and checked to hash to its ID and link to its predecessor.

**Checks:**
- `tessera-verify --previous release/v1-1/trust.json --next release/v1-2/trust.json` → `ACCEPT` (v1-2 is a
  conforming extension of v1-1).
- All 27 receipts since 11-25 verified offline under the v1-2 trust and constants: **27 `VALID_STRICT`**. This
  includes Apacheta's batches and Yanantin's first attestation. Yanantin's request `4607df92…`, accepted 2026-12-09
  18:36:32Z, is the only request first seen at 18:36Z that day: internal `181213e121f4…`, completed 22:46Z.
- The verifier suite passes 319/319.

**Not done here:** test rows i, i′ and f (deferred from the 12-02 relying-party test; build brief item 4) still need
their definitions read and run.

## Refresh, 2026-12-17 (before fixing the source commit)

Read with the steward's own role (the read grant applied 12-15). 44 receipts retained. 5 new anchor runs pinned:
980202, 980284, 980420, 980433, 980558 (30 headers; 242 in total; `as_of 2026-12-17T16:01:35Z`). Trust sha256
`362e676e…e628bfdf`; constants regenerated. `--previous v1-1 --next v1-2`: ACCEPT. **All 44 retained receipts:
VALID_STRICT under v1-2.** The inventory is `docs/releases/v1-2/RECEIPT-INVENTORY.txt`. Release 1's archive proof
(`docs/releases/v1-1/published/tessera-verifier-v1-1.parts.ots`) was upgraded from pending to anchored (blocks
978495, 978498, 978529; each checked on both explorers).
