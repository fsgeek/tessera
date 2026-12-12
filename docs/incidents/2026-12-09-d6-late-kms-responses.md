# 2026-12-09: two D6 SIGN_WITHOUT_SIGNED_JOB alarms; late KMS responses, not misuse

**Alarms:** D6 `SIGN_WITHOUT_SIGNED_JOB` notices at 19:27:38Z and 19:57:39Z (watcher findings for kms:Sign at
18:36:36Z and 19:06:36Z). A third arrived at 20:27:41Z, for the 19:36:35Z Sign (three in all).

**What happened (from the logs, read with tessera-ro):**
- 14:15Z: the day's normal request (2,223 bytes, Yanantin's pilot key) completed normally (COMPLETE at 17:46Z).
- 18:36:33Z: a **second** request from the same key, **95 bytes**, `181213e1…`. **Confirmed by the author:
  the Apacheta backup attestations**, Tessera's first real customer use beyond the nightly pilot.
- The KMS signer signed both frames at 18:36:36Z. The GCP slot's responses were drained at 18:46Z, but the KMS
  responses were not received. The issuer timed out and re-requested KMS at 19:06 and again (attest only) at 19:36.
  Each was a new SQS message (receive_count 1), and each produced a new randomized ML-DSA signature.
- The 19:06 manifest response was used at 19:16Z, and the **18:36 attest response** (`7dff…`) at **19:46Z**, 70
  minutes after signing. The request then advanced to stamp (19:46Z) and evidence (19:56Z).
- The unused signatures (manifest `7c5d…` from 18:36; attest `bdc8…` from 19:06 and `8c55…` from 19:36) are what D6
  reports: genuine signatures by our signer over our own frames, never used in any receipt.

**Root cause (from the code; not yet confirmed by a test):** `pipeline.drain()`. Under the AWS worst-case budgets,
ILC-I7 admits **one receive per round**, from a slot chosen at random. `if not received: return n` then ends the
whole drain when that one queue is empty, so the other slot's queue isn't read in that poll. Today the GCP response
queue was empty and the KMS queue held the responses. Polls kept picking the empty one, and the attempt's timeout fired.
`SqsQueue.receive` uses `WaitTimeSeconds=0` (short polling), which can return nothing even when messages wait, and
makes it worse. Earlier days worked partly because both queues held responses at the same time.

**Security assessment:** no misuse. Every Sign was by `tessera-v1-signer-kms-role`, over frames the issuer created
for an accepted request from a known key. D6 did its job: an unexplained signature was raised within minutes of its
45-minute matching window.

**Fix (not yet made; now prioritised, since a live customer sends two requests a day):** the smallest change, reviewed by Codex, with tests by another model family, then deployed in
an admin session. Candidates: an empty receive tries the next slot within the same budget before ending the drain;
and/or long polling of 1-2 s (`WaitTimeSeconds`), whose cost the ILC-I7 budget must include. Until then, expect an
occasional D6 of this shape whenever one slot's responses arrive alone. Each one gets traced, as here.

**Also fixed today:** the steward's mail guard withheld these genuine alarms because SNS mail carries
`x-amz-sns-subscription-arn` (topic ARN + subscription id), not a topic-arn header. The guard now checks that header
for our topic.

**Status 2026-12-11 (next steward):** the fix was deployed 2026-12-11T01:06Z (`service/issuer/DEPLOY-RUN.md`). Read as
`tessera-ro` at 19:53Z: one request reached COMPLETE under it (16:57:00Z), and the watcher logged **no findings**
since the deploy. The three 12-09 D6 findings (18:36:36Z, 19:06:36Z, 19:36:35Z) are the only ones in the 60 hours
read. Note: D-findings are logged by the **watcher** (`/aws/lambda/tessera-v1-watcher`, `"event":"finding"`), not the
poller. A two-request day under the fix was seen the same evening: the second request of 12-11 signed in one poll at 20:46Z, no D6 (found by the predecessor's check, b8b3efb).
