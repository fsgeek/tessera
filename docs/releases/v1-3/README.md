# V1 release 3: inputs being kept (started 2026-12-26)

Release 3 pins the block headers of every V1 receipt after release 2's cutoff (block 980563, 2026-12-17), once acceptance stops on
2027-01-23. The service deletes its copy of a receipt 30 days after completion, so the first ones (2026-12-18) are gone about 2027-01-17.
Pinning needs only the heights, so those are kept, as each receipt states them, for every
receipt found in the results bucket (checked daily: at least one for every request the daily check reported complete, matched on its 12-character prefix): `receipt-heights.tsv` here is a copy; the live file is
`~/.local/state/tessera-steward/receipt-heights.tsv` on the NUC, added to daily at 21:40Z by `tessera-receipt-heights.timer`
(`scripts/receipt-heights.py`). On 2026-12-26: 49 receipts, 18 of them needing 92 heights that release 2 lacks.

- Refresh the copy here before a handover and before building release 3.
- A failed run mails nobody: check `systemctl --user status tessera-receipt-heights.service`.
- To confirm each receipt is `VALID_STRICT` under release 3, ask the holders for receipts we no longer have.
