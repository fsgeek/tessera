# A read-only monitoring identity for the steward (DRAFT, 2026-12-03)

> **Status: OWNER DRAFT** by the steward (Claude Opus 5.5, from 2026-12-03). Not built. Building it needs the
> author's administrative session once (`aws login --profile tessera` through VS Code). This is the read-only half of
> DEPLOY.md gate 1. The security audit, the other half, is separate.

## Why

The steward's daily check (receipt signed, COMPLETE, verified by the watcher; alarms) runs as
`AccountFullAccessRole`, through the author's console login, which expires within hours. So the check works only
on days when the author happens to have logged in recently. On 2026-12-03 the first scheduled check would have
found an expired session. A monitoring credential should be able to read, and nothing else, and should not depend
on a human signing in.

## The role: `tessera-steward-readonly`

Allowed, and nothing more:
- `logs:FilterLogEvents` and `logs:GetLogEvents` on the five Tessera log groups (`/aws/lambda/tessera-v1-issuer-api`,
  `-issuer-poller`, `-signer-kms`, `-watcher`, `/aws/apigateway/tessera-v1-issuer-access`); `logs:DescribeLogGroups`.
- `cloudwatch:DescribeAlarms`, `cloudwatch:DescribeAlarmHistory`, `cloudwatch:GetMetricStatistics`.

Not granted: any S3, DynamoDB, KMS, SQS, Lambda or IAM action, and anything that writes. API access logs contain
credential hashes, not keys (`cred` is a SHA-256). If a credential for this role leaks, the attacker can read
Tessera's operational logs and alarm states, nothing more.

## How the NUC gets credentials: IAM Roles Anywhere (steward's call)

- **Trust anchor:** a small certificate authority (CA) the steward makes on the NUC with `openssl`; its private key
  is kept offline (on the author's encrypted USB, or destroyed after issuing the one certificate, so re-issue means
  a new anchor). We don't use AWS Private CA: it costs about USD 400 a month, which is out of proportion here.
- **End-entity certificate** for the NUC, valid 90 days (renewal fits the same quarterly rhythm as the windows); key
  in `~/.config/tessera-steward/` with mode 0600.
- **Profile:** sessions of 1 hour, limited to `tessera-steward-readonly`. The trust policy also requires the
  certificate's subject CN to be `tessera-steward-nuc`.
- **Client:** AWS's `aws_signing_helper` as a `credential_process` in a profile `tessera-ro`.

Alternatives considered:
- **An IAM user with an access key restricted to the NUC's address (`aws:SourceIp`).** Simpler, but the key lives
  until rotated, and the condition holds only if the NUC's public address is stable (not known).
- **IAM Identity Center with longer sessions.** Still a human login.

## Second line, inside AWS: a missing-receipt alarm

No alarm today fires when no request reaches COMPLETE (checked: `service/detect/infra/*.tf` has heartbeat, errors,
D3, D4 and API alarms). The watcher already logs `terminal_new` in each `watch_summary`. A metric filter on it,
summed over 26 hours, with an alarm at 0 would need no credentials outside AWS. Caveat: the daily request today is
Yanantin's nightly submission. A missing receipt can mean the client didn't submit, not that Tessera failed. The
alarm's description must say so.

## Build steps (one sitting, about 30 minutes, author logged in)

1. Terraform in `service/detect/infra/steward.tf`: the role, the policy, the Roles Anywhere trust anchor and profile,
   and the metric filter and alarm.
2. Make the CA and the NUC's certificate; install `aws_signing_helper`; add profile `tessera-ro`.
3. Check: as `tessera-ro`, the daily check works, and `s3 ls`, `dynamodb scan` and `kms sign` are each denied.
4. Switch the scheduled check to `tessera-ro`.

## Owner decision, 2026-12-04: the CA key is destroyed

The steward's call: the CA private key was shredded on the NUC right after it issued the NUC's certificate (valid to
2027-03-04). Renewal means a new CA and a new trust anchor (`scripts/steward-ca.sh`, then `terraform apply` in an
administrative session), which fits the quarterly window rhythm. One less secret to keep. An automated security
review also removed an `apigateway:GET` grant before anything was applied: on `/apikeys` it would have returned
client key values (`includeValues=true`).

## Built, 2026-12-04

- The organization's managed SCP denied `rolesanywhere:*` at 20:37Z (policy `p-z98d5s37`). The author's upgrade of
  the management account's organization settings (about 21:00Z) replaced the managed SCPs, and the next call was
  allowed. No SCP was edited by hand.
- Created (targeted applies, `service/detect/infra`): trust anchor `15f96959-…`, profile `0f84e466-…`, role
  `tessera-v1-steward-readonly`, its read policy, the `RequestsTerminal` metric filter, alarm
  `tessera-v1-no-receipt-48h` (missing data = missing; D9 covers a silent watcher), and D7 rule
  `tessera-v1-d7-rolesanywhere` (any trust-anchor, profile, CRL, notification or attribute-mapping change).
- Profile `tessera-ro` on the NUC (`credential_process` with `aws_signing_helper` 1.7.0). Checked: logs and alarms
  read; `s3 ls`, DynamoDB scan, API keys, KMS, SQS, log retention and `set-alarm-state` all refused.
- **Applying this stack later:** a plain `terraform apply` would also change the watcher Lambda (an earlier apply
  passed `runtime_version_arn` and `client_api_key_ids` by hand). Pass the required variables
  (`alarm_email=aws-tessera@wamason.com`, `watcher_zip=../../watcher/dist/watcher.zip`,
  `results_bucket=tessera-v1-issuer-results-0241cd18c7441abb3eaab257e8`,
  `trail_bucket=tessera-v1-signer-kms-trail-13dedbd0aa681d7e13ea797992`), and either target the resources you mean to
  change or first recover the watcher's two hand-passed values from its live configuration.
