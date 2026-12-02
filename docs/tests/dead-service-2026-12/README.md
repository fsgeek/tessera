# V1 dead-service test: pre-registration (steward, 2026-12-02)

Registered before the run. Definition (`docs/decisions/2026-10-27-v1-signer-placement.md` item 4): "A clean VM outside
AWS verifies receipts with the Tessera endpoint switched off." Met here without interrupting production, and more
strictly: the VM (Azure `pippin`, Ubuntu 24.04, created 2026-12-01 by the author, shares nothing with Tessera's
operations) downloads the public release and the receipts, then **all outbound traffic is dropped** except the
steward's established SSH session, and verification runs with no Tessera and no network.

The run follows the service page draft (wamason.com branch `tessera-service-page`) step by step as written; any step
that does not work as written is a finding against the page.

| Receipt | Why | Expected |
|---|---|---|
| `2252a577…` (issued 2026-11-23) | covered by release 1's pins | `VALID_STRICT / OK` |
| the same with one byte changed | tamper | `INVALID` |
| `735f58e2…` (issued 2026-12-02) | anchors not pinned by release 1 | `UNVERIFIABLE / HEADERS_NOT_COVERED` |

Pass: all three as expected, from the published release alone, offline.
