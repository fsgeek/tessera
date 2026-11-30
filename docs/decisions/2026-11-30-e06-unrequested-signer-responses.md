# Policy: signer responses the issuer did not ask for (E-06) — OWNER DECISION, 2026-11-30

Release gate (`formal/freeze-v1/FREEZE-RECORD.md`, "Before the first public verifier release": "a policy for
responses the signer was not asked for (E-06)"). Origin: `prototype/e2e/FINDINGS.md` E-06 (2026-10-20), where a
slot-2 response from an earlier run sat in the queue unrequested: "a rule for responses it did not request (record,
then delete), so that no signature leaves the issuer unlogged."

## The policy

1. **Never used.** A response is used only if it names a signer request this issuer made, for the same slot, for the
   request's current attempt, while that attempt waits for it. Anything else fills nothing.
2. **Recorded first.** Every response, used or not, is written durably as a `SIGLOG#` item before anything else
   happens, with its disposition (`unrequested`, `not-waiting`, `other-attempt`, `duplicate`, `malformed`, `refused`,
   `used`, …), the slot, the request id (or a hash of an invalid one), the frame and signature hashes, and the
   attempt. A response that cannot be recorded is not acknowledged.
3. **Then removed.** After it is recorded, the response is acknowledged and leaves the queue; it is never retried
   into a request.
4. **Seen.** `unrequested` (and `malformed`, `bad-signature`, and the refusal reasons only an attacker or a fault
   produces) is detection D5: an alarm to the author's mailbox.

## Where it is implemented (deployed since 2026-11-22)

- `service/issuer/tessera_issue/pipeline.py` `_take` (routing and dispositions) and `_siglog` (durable record, then
  the `signer_response` log line).
- `service/issuer/LOGGING.md` (the `signer_response` event; metric filter on `disposition = "unrequested"`).
- `docs/V1-DETECTION-CONTRACT.md` D5 (the alarm); `service/watcher` reads `SIGLOG#` for D5.

## Limits

A principal able to write the issuer's table can suppress the record (the detection contract states this for D5 and
D8). The policy makes every response visible to an honest issuer; it does not make the issuer's own records
tamper-proof.
