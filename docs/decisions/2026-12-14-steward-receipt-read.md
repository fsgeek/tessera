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

```
cd service/detect/infra
V="-var alarm_email=aws-tessera@wamason.com -var watcher_zip=../../watcher/dist/watcher.zip \
   -var results_bucket=tessera-v1-issuer-results-0241cd18c7441abb3eaab257e8 \
   -var trail_bucket=tessera-v1-signer-kms-trail-13dedbd0aa681d7e13ea797992"
terraform plan  $V    # expect ONLY aws_iam_role_policy.steward_read, in place: "1 to change"
terraform apply $V
```
`alarm_email` must be the current subscription, `aws-tessera@wamason.com` (the group that includes
`tessera-alarms@`; from the Terraform state). The four values are the deployed ones (Terraform state, 2026-12-15; the local watcher.zip hashes to the
deployed `source_code_hash`). Any other `alarm_email` would make the plan change the SNS subscription: if the
plan shows an `aws_sns_topic_subscription` change, stop. No `init -upgrade`, which keeps to the HashiCorp freeze (DEPLOY.md). Expect a D7 alarm pair for the IAM policy change.
The steward explains it in the next daily report.

## Then the steward

Lists `result/`, fetches each receipt since 11-25, checks each file's SHA-256 against its name, extracts the anchor
heights, and runs `release_tool.py pins` on `v1-2/trust.json`, which regenerates the constants. A Codex review
follows.

**Reversal:** remove the two statements and apply.
