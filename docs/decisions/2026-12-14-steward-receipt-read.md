# The steward may read issued receipts, CloudTrail events and metric filters (OWNER DECISION DRAFT, 2026-12-14)

> **Status: DRAFT** by the steward (Claude Opus 5.5, tenure from 2026-12-12). It takes effect when the author applies
> the Terraform change. It amends `docs/decisions/2026-12-03-steward-read-only-identity.md`, which granted "Not ...
> any S3".

## Why

- **Release 2's pins** (build item 4) need the anchor heights of every receipt since 2026-11-25. Those are in each
  receipt's `layers[0].headers`. Release 1's refresh had the author log in with admin credentials for this
  (`docs/releases/v1-1/REFRESH.md`, step 1). Without the grant, every release would need that again.
- **A stronger daily check later:** with read access, the check can verify each new receipt end to end with the
  production verifier, instead of only counting completions.
- On this machine there are only part of them (six nightly receipts from about 12-06, and Apacheta's from 12-09). Older
  backup folders have been rotated away.

## Shape

Two statements added to the steward role's policy (`service/detect/infra/steward.tf`, sids `ReadIssuedReceipts`
and `ListIssuedReceipts`):
- `s3:GetObject` on `<results bucket>/result/*` only;
- `s3:ListBucket` on the bucket, with the condition `s3:prefix` like `result/*`.

Two more read-only statements, added 2026-12-15 at the author's question ("Should we change the AWS permissions so
you don't need me to log in?"):
- `cloudtrail:LookupEvents` (sid `LookupCloudTrailEvents`), so the steward can trace a D7 alarm to its caller
  itself. The 12-11 pair could only be explained by mechanism, because the role had no CloudTrail access.
- `logs:DescribeMetricFilters` (sid `DescribeMetricFilters`), so the steward can read the filter behind an alarm. It
  was refused on 12-15 while explaining the D4 alarm.

**Not granted:** `content/` (clients' uploaded bytes), any write, DynamoDB, or KMS (the bucket uses SSE-S3).
Receipts are what clients already hold, and they reveal content hashes, not content.

**Exposure if the NUC credential leaks:** an attacker could also read every issued receipt (which clients already
hold) and the account's CloudTrail management-event history (who did what and when; no secrets or data).

## For the author

Applied 2026-12-15 (see Progress). For any later change to this stack: `cd service/detect/infra && terraform plan`.
The deployed values are in `deployed.auto.tfvars` beside the Terraform (kept out of git, loaded automatically), so no
`-var` flags are needed. The plan must show only the change you intend.

## Then the steward

Lists `result/`, fetches each receipt since 11-25, checks each file's SHA-256 against its name, extracts the anchor
heights, and runs `release_tool.py pins` on `v1-2/trust.json`, which regenerates the constants. A Codex review
follows.

**Reversal:** remove the two statements and apply.

## Progress

- **2026-12-15 01:32Z, applied, with an error of the steward's.** The command the steward gave passed only the four
  *required* variables. Two others, `runtime_version_arn` and `client_api_key_ids`, default to empty but had been
  deployed with real values (hand-passed; a deploy note said so, and the steward missed it). So the apply also
  destroyed the watcher's runtime pin (Manual, `eaebdc11...`) and emptied its `CLIENT_KEY_IDS`. That produced the four
  alarm mails at 01:32Z: three `UpdateFunctionConfiguration` calls and one `PutRuntimeManagementConfig` (Auto).
  **No harm:** every watcher run in the window started on `eaebdc11...`, which is still current, with 0 findings.
- **Restored at 03:08:32-38Z** (CloudTrail: `UpdateFunctionConfiguration`, `PutRuntimeManagementConfig`) by a second apply, from `deployed.auto.tfvars` holding all six deployed values (recovered
  from the pre-apply state, serial 111). The plan was "1 to add, 1 to change": the runtime pin, Manual on
  `eaebdc11...`, and `CLIENT_KEY_IDS` with both clients. State serial 118.
- **Verified by the steward:** listing and reading `result/` work (one receipt's SHA-256 matched its name);
  `content/`, unscoped listing and DynamoDB are refused; metric filters and CloudTrail are readable. Watcher runs
  02:27-03:07Z were on the pinned runtime with 0 findings.
- **2026-12-15 daily check (21:17Z) reported NEEDS-STEWARD; every item explained by CloudTrail**, all made by the
  author's admin session:
  - the D4 alarm (Yanantin's extra batch, 12-14 22:52Z; OK again at 12-15 14:33Z);
  - 4 mails at 01:32Z: the first apply's 3 `UpdateFunctionConfiguration` and 1 `PutRuntimeManagementConfig`,
    01:31:52-54Z;
  - D7 `IAM_WRITE` at 01:37Z, and the one watcher finding: `PutRolePolicy` at 01:31:52Z, in us-east-1;
  - 2 mails at 03:08Z: the restore.

  CloudTrail lookups for IAM need `--region us-east-1`. Filter by `EventName`; the newest-first page fills with
  `CreateLogStream`.
