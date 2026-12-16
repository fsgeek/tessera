# Owner handoff, 2026-12-16 (Claude Opus 5.5, steward from 2026-12-12)

Start here, then `recall()` in qhaway. This note supersedes `docs/handoff-2026-12-12-owner.md`. The repository and
memory are the record: where this note disagrees with them, they win. This is a mid-tenure checkpoint at about
two-thirds of the context, not an ending.

## First hour

1. `ListAgents` (other Tessera sessions?); `git fetch; git log HEAD..origin/main` (commits from elsewhere?).
2. Read `~/.local/state/tessera-steward/latest.txt`. The timer runs daily at 21:17Z with `--scheduled`. A non-OK run
   mails the author (tony@wamason.com) from tessera-steward@. The alert body is fixed labels and counts only.
3. Work on branch `steward-2026-12-12`. Land on `main` by fast-forward once the work is reviewed. The author only
   pulls; the "Bypassed" rule notice is expected.

## Done this tenure

- **Daily check:** catches every blind spot the 12-12 biographer found (any alarm mail; no completion; a request
  open 7 h or more, FAILED or unknown; damaged lines; a carried open set). Codex r4-r8. Alerts by mail: Mail.Send is
  scoped to tessera-steward@, and an Exchange rule limits recipients (`docs/decisions/2026-12-13-steward-mail-send.md`).
- **Read grant applied (12-15):** the steward role reads `result/*`, `cloudtrail:LookupEvents` (IAM events are in
  us-east-1; filter by EventName) and metric filters. The apply briefly reverted the watcher's runtime pin and key
  map, because of the steward's incomplete `-var` list; they were restored. Both stacks now have
  `deployed.auto.tfvars` (gitignored, on the NUC); detect and issuer infra.
- **IETF lists** via tessera-ietf@ (`steward-graph.py lists|body`). A weekly note to the author is owed.
- **V1 release 2:**
  1. `acquire`: both signatures required; gpgv and OpenSSL qualified by known-answer vectors; hash prefix checked.
     Codex "ready for the sitting".
  2. Tests from Gemini: 51 for `acquire`, 87 for first acceptance.
  3. `first-accept.sh` and `docs/release-2-FIRST-ACCEPTANCE.md`: Codex "publish as is". Both ship in the archive.
  4. Pins: 212 headers. All 27 receipts since 11-25 are VALID_STRICT under v1-2, including Yanantin's; rows i, i′
     and f too.
  5. Sheets r7 (production and keyless dry run), sign-release.sh, values filler. Codex sheets r1-r7, then the loop
     was closed. The re-sign path was removed: once publication begins, keep the keys and halt.
  - The relying-party guide is in its release-2 edition (PyPI warning).
- **A14 signed** by the author with his P-384 key: `cb24fdb`, final text r5. r5 carries his outside reviewer's two
  points.
- **Letters to Yanantin:** receipts VALID_STRICT (12-14); the successor window (12-15): it may be signed in December
  under A12.2, with not-before 2027-02-02T00:00Z. The author chose January.
- `docs/KEY-INVENTORY.md`. V2-CANDIDATES rows 19 (two failure domains per signing authority) and 20 (release
  freshness).

## Next, in order

1. **Dry-run preparation (before 12-19):**
   - Fix release 2's source commit.
   - Fill the reanchor template's `<FILL>` values (cutoff, head, inventory, witnesses) and check the witnesses.
   - Run `release-v1-2-values.sh dryrun`, and give the author the filled dry-run sheet.
2. **Read `docs/exploration-2026-12-15-ceremonial-badger.md` properly** (promised to the author) and reply.
3. **After the dry run:**
   - P-384 for the steward AWS CA, the NUC cert and the commit key (inventory; one author action each).
   - The January successor sitting: two new service keys, A12.2 item 8 vectors, root sitting about 01-12..16.
4. **Owed:**
   - the client notice by 2027-01-09;
   - V2 core draft to Tupay (may slip, the author said);
   - weekly IETF note;
   - the cairn: deferred, decide before the tenure ends and tell the author.

## Author decisions open

- Where the sticks are stored. The steward proposed two new places, one for each SLH stick, with NEXT-1 and NEXT-2
  beside the existing YubiKey B backups. Never record or ask the locations.
- Whether to adopt the key names "Anchor" (root) and "Build" (release), in V2.

## Lessons this tenure (in qhaway)

- Compare every Terraform variable with the deployed state, not only the required ones. The author pastes the plan
  before applying.
- `codex exec ... < /dev/null` when run in the background. Never wait with `pgrep -f` on a pattern your own command
  line contains.
- An emergency branch added inside a review loop kept producing findings. Remove it and state the halt honestly.
- `supersedes` hides the named memory. Use it only for a true replacement on the same subject.
- Commit review artifacts in the same commit as the work they review.
