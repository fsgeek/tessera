# GCP VPC Service Controls: dry-run result (steward, 2026-11-30)

**Set up 2026-11-30** (author and steward): `tessera-slot2` moved into the organization `wamason.com`
(156797901414); organization access policy `98844051434`; perimeter `tessera_slot2_kms`, **dry-run only**
(`useExplicitDryRunSpec: true`, no enforced `status`), resources `projects/990386490765`, restricted services
`cloudkms.googleapis.com`, no access levels, no ingress or egress rules.

**Finding: enforcing it as configured would stop slot-2 signing.** Every routine run of the Cloud Run job
`tessera-signer-gpg` calls `GetPublicKey` on its key; the dry-run log marks each call `NO_MATCHING_ACCESS_LEVEL`
(below). The job reaches Cloud KMS over Google's public API endpoints, not from a VPC network inside the project, so
the perimeter sees the calls as coming from outside. The runs themselves succeeded (dry-run blocks nothing).

**Do not enforce** until the signer's KMS calls come from inside the perimeter. The way that keeps the perimeter's
purpose (a stolen signer credential cannot be used from elsewhere) is the runbook's original design: give the job a
VPC network in `tessera-slot2` with Direct VPC egress for all traffic and Private Google Access (the restricted VIP),
then confirm in dry-run that the violations stop before enforcing. Not acceptable: an ingress rule admitting the
signer's service account from any source, which is the stolen-credential case the perimeter exists to stop.

## Log (read with the project owner's account)

```
== dry-run VPC-SC log entries since 19:55Z
TIMESTAMP                       METHOD_NAME                                            DRY_RUN  VIOLATION_REASON          PRINCIPAL_EMAIL
2026-11-30T20:10:28.481667867Z  google.cloud.kms.v1.KeyManagementService.GetPublicKey  True     NO_MATCHING_ACCESS_LEVEL  tessera-signer-gpg@tessera-slot2.iam.gserviceaccount.com
2026-11-30T20:00:27.261565374Z  google.cloud.kms.v1.KeyManagementService.GetPublicKey  True     NO_MATCHING_ACCESS_LEVEL  tessera-signer-gpg@tessera-slot2.iam.gserviceaccount.com
== KMS calls since 19:55Z
TIMESTAMP                       METHOD_NAME                                            PRINCIPAL_EMAIL
2026-11-30T20:10:28.481667867Z  google.cloud.kms.v1.KeyManagementService.GetPublicKey  tessera-signer-gpg@tessera-slot2.iam.gserviceaccount.com
2026-11-30T20:00:27.261565374Z  google.cloud.kms.v1.KeyManagementService.GetPublicKey  tessera-signer-gpg@tessera-slot2.iam.gserviceaccount.com
== signer runs
NAME                      COMPLETION_TIME              SUCCEEDED_COUNT  FAILED_COUNT
tessera-signer-gpg-k9xcb  2026-11-30T20:10:39.828689Z  1
tessera-signer-gpg-vqgbs  2026-11-30T20:00:37.835138Z  1
tessera-signer-gpg-fqb4c  2026-11-30T19:50:35.172843Z  1

[exited with code 0]
```

## Built the same evening (steward, as project owner; the signer job not yet changed)

- Compute Engine and Cloud DNS APIs enabled. Enabling Compute created a `default` network with rules opening SSH, RDP
  and ICMP to 0.0.0.0/0 (nothing ran on it); the rules and the network were deleted.
- `signer-vpc` (custom mode, **no firewall rules**), subnet `signer-us-east1` 10.10.0.0/26 in us-east1 with Private
  Google Access.
- Private DNS zone `googleapis-restricted` on `signer-vpc`: `*.googleapis.com` CNAME `restricted.googleapis.com`,
  A 199.36.153.4-7 (the VPC-SC VIP).
- Cloud Router `signer-router` and Cloud NAT `signer-nat` (auto-allocated IPs, all subnet ranges): outbound only, for
  the signer's traffic to the AWS queue.

## Next

1. After the 2026-12-01 receipt: `gcloud run jobs update tessera-signer-gpg --region us-east1 --network=signer-vpc
   --subnet=signer-us-east1 --vpc-egress=all-traffic`. Watch the next runs: they must succeed (AWS reachable through
   NAT), and the dry-run `GetPublicKey` violations must stop. Undo: `--clear-network`.
2. Enforce only after a clean log that includes a real slot-2 signature.

## First switch, 2026-11-30 20:29Z: failed safely, reverted

The job was switched to `signer-vpc` (all-traffic egress) at 20:29:29Z. The 20:30 run failed at its first step,
loading the public key: Cloud KMS answered `HTTP 503 "VPC network mapping unavailable"` through the restricted VIP.
The signer loads its key before any AWS credential or message (`tessera_signer/main.py:93`), so nothing was consumed.
The steward's watch reverted the network at 20:31:07Z (`--clear-network`); the 20:40 run succeeded. Hypothesis, not
yet confirmed: VPC-SC had not yet mapped the ten-minute-old network to the project. Retry with the same automatic
revert at 22:30Z; if it fails the same way, the hypothesis is wrong and the perimeter's network configuration is
examined instead of retrying again.

## Second switch, 2026-11-30 22:30:22Z: holds

The job was switched to `signer-vpc` again at 22:30:22Z. The 22:40 and 22:50 runs succeeded (each loads the public
key from Cloud KMS before anything else), and the dry-run log shows **no violations since the switch**, where every
earlier run produced one. The hypothesis stands: VPC-SC needed time (here under two hours) to map the new network.
Successful KMS reads are not themselves logged (Data Access audit logs are off), so the evidence is the runs'
success plus the absence of violations.

Remaining before enforcement: a real slot-2 `AsymmetricSign` through the VPC with no dry-run violation (the next
receipt, about 2026-12-01 15:00Z). Then enforce, and confirm on the following receipt.
