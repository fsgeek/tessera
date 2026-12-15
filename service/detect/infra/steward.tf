# The steward's read-only monitoring identity, and a missing-receipt alarm
# (docs/decisions/2026-12-03-steward-read-only-identity.md; the read-only half of DEPLOY.md gate 1).
#
# The NUC authenticates with an X.509 certificate through IAM Roles Anywhere and receives one-hour credentials for a
# role that can read Tessera's logs, metrics and alarm states, and nothing else. Deliberately no apigateway:GET: on
# /apikeys it also allows ?includeValues=true, which returns client key secrets, and IAM cannot separate the two.
# Key names come from Terraform state; a key made outside Terraform raises D7 (CreateApiKey).
# The CA certificate is made locally (scripts/steward-ca.sh); only its public certificate is given here, read in place.

variable "steward_ca_cert_path" {
  description = "PEM of the steward CA certificate (public part only). *.pem is git-ignored, so it is read in place."
  type        = string
  default     = "~/.config/tessera-steward/ca.pem"
}

locals {
  steward_log_groups = [
    "/aws/lambda/tessera-v1-issuer-api",
    "/aws/lambda/tessera-v1-issuer-poller",
    "/aws/lambda/tessera-v1-signer-kms",
    "/aws/lambda/tessera-v1-watcher",
    "/aws/apigateway/tessera-v1-issuer-access",
  ]
  steward_cn = "tessera-steward-nuc"
}

resource "aws_rolesanywhere_trust_anchor" "steward" {
  name    = "${var.name}-steward"
  enabled = true
  source {
    source_type = "CERTIFICATE_BUNDLE"
    source_data {
      x509_certificate_data = file(pathexpand(var.steward_ca_cert_path))
    }
  }
}

data "aws_iam_policy_document" "steward_trust" {
  statement {
    actions = ["sts:AssumeRole", "sts:TagSession", "sts:SetSourceIdentity"]
    principals {
      type        = "Service"
      identifiers = ["rolesanywhere.amazonaws.com"]
    }
    condition {
      test     = "ArnEquals"
      variable = "aws:SourceArn"
      values   = [aws_rolesanywhere_trust_anchor.steward.arn]
    }
    condition {
      test     = "StringEquals"
      variable = "aws:PrincipalTag/x509Subject/CN"
      values   = [local.steward_cn]
    }
  }
}

resource "aws_iam_role" "steward_readonly" {
  name                 = "${var.name}-steward-readonly"
  assume_role_policy   = data.aws_iam_policy_document.steward_trust.json
  max_session_duration = 3600
}

data "aws_iam_policy_document" "steward_read" {
  statement {
    sid       = "ReadTesseraLogs"
    actions   = ["logs:FilterLogEvents", "logs:GetLogEvents"]
    resources = [for g in local.steward_log_groups : "arn:aws:logs:${var.region}:${local.account}:log-group:${g}:*"]
  }
  statement {
    sid       = "ListLogGroups"
    actions   = ["logs:DescribeLogGroups"]
    resources = ["*"]
  }
  statement {
    sid       = "ReadAlarmsAndMetrics"
    actions   = ["cloudwatch:DescribeAlarms", "cloudwatch:DescribeAlarmHistory", "cloudwatch:GetMetricStatistics"]
    resources = ["*"]
  }
  # Issued receipts only (docs/decisions/2026-12-14-steward-receipt-read.md): the result/ prefix, never content/.
  # SSE-S3, so no KMS permission is involved.
  statement {
    sid       = "ReadIssuedReceipts"
    actions   = ["s3:GetObject"]
    resources = ["arn:aws:s3:::${var.results_bucket}/result/*"]
  }
  # Who did it: CloudTrail management-event lookup, so the steward can trace D7 alarms itself (read only).
  statement {
    sid       = "LookupCloudTrailEvents"
    actions   = ["cloudtrail:LookupEvents"]
    resources = ["*"]
  }
  # The detection configuration behind an alarm (already public in this repository's Terraform).
  statement {
    sid       = "DescribeMetricFilters"
    actions   = ["logs:DescribeMetricFilters"]
    resources = ["*"]
  }
  statement {
    sid       = "ListIssuedReceipts"
    actions   = ["s3:ListBucket"]
    resources = ["arn:aws:s3:::${var.results_bucket}"]
    condition {
      test     = "StringLike"
      variable = "s3:prefix"
      values   = ["result/*"]
    }
  }
}

resource "aws_iam_role_policy" "steward_read" {
  name   = "read-only-monitoring"
  role   = aws_iam_role.steward_readonly.id
  policy = data.aws_iam_policy_document.steward_read.json
}

resource "aws_rolesanywhere_profile" "steward" {
  name             = "${var.name}-steward"
  enabled          = true
  role_arns        = [aws_iam_role.steward_readonly.arn]
  duration_seconds = 3600
}

# ------------------------------------------------------------------------------------- missing-receipt alarm

resource "aws_cloudwatch_log_metric_filter" "requests_terminal" {
  name           = "${var.name}-requests-terminal"
  log_group_name = "/aws/lambda/tessera-v1-watcher"
  pattern        = "{ $.event = \"watch_summary\" }"
  metric_transformation {
    name          = "RequestsTerminal"
    namespace     = "Tessera/Watcher"
    value         = "$.terminal_new"
    default_value = "0"
  }
}

resource "aws_cloudwatch_metric_alarm" "no_receipt" {
  alarm_name          = "${var.name}-no-receipt-48h"
  alarm_description   = "No request reached a terminal state in two consecutive days. Today the only regular client is Yanantin's nightly pilot: this can mean the client did not submit, not that Tessera failed. Check the poller first."
  namespace           = "Tessera/Watcher"
  metric_name         = "RequestsTerminal"
  statistic           = "Sum"
  period              = 86400
  evaluation_periods  = 2
  datapoints_to_alarm = 2
  threshold           = 1
  comparison_operator = "LessThanThreshold"
  treat_missing_data  = "missing" # the watcher emits a value every run; no data means the watcher is down, which is D9's
  alarm_actions       = [aws_sns_topic.alarms.arn]
}

output "steward_rolesanywhere" {
  value = {
    trust_anchor_arn = aws_rolesanywhere_trust_anchor.steward.arn
    profile_arn      = aws_rolesanywhere_profile.steward.arn
    role_arn         = aws_iam_role.steward_readonly.arn
  }
}
