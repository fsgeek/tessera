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
