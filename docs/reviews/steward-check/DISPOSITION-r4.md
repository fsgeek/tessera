# Disposition of Codex r4 (steward, 2026-12-13)

Codex r4 reviewed the blind-spot fix (`CODEX-r4.md`) and returned "install after fixes". All seven findings are
accepted.

| # | Finding | Disposition |
|---|---|---|
| H1 | The installer omits `steward-requests.py` | **Fixed.** `install-steward-timer.sh` now installs it. |
| H2 | A request stalled before any poller event is invisible | **Fixed.** The lifecycle query also reads the API's log group (`tessera-v1-issuer-api`). The API logs `upload -> frames` when a request is accepted, so a request is in view from acceptance. (The request table would be the better source, but the read-only role has no DynamoDB access; checked 2026-12-13.) |
| H3 | The 33 h lookback forgets a request once its events age out, and misses the first alert after an outage | **Fixed.** Requests open at the last good scan are carried in `open-requests.json`, which moves forward with the checkpoint and only with it. A carried request stays in view, and stays STUCK while it is open. That is deliberate: a stuck request is an ongoing condition, not a one-time finding. Tested with a 49 h gap and no events. |
| M1 | A malformed FAILED row disappears silently | **Fixed.** Every damaged lifecycle line is reported, counted by reason, and fails the run: an unparseable line, a timestamp outside 2020..2100, a bad rid, or a transition without `to_state`. It is a finding, reported once, not a failed scan. If a scan failure held the checkpoint, every later run would fail on the same line. Separately, poll summaries that mention `FAILED` now fail the run, which catches a FAILED request whose lifecycle line was lost. |
| M2 | A parser exception shares an exit code with a finding | **Fixed.** Findings exit 3. A bad state file or a parser error exits 2, and anything uncaught exits 1; both are failed scans that hold the checkpoint. A pipe failure upstream of the parser (exit 1) is now also a failed scan. |
| M3 | Arbitrary uppercase state words reach the report | **Fixed.** Only ACCEPTED, COMPLETE, REFUSED and FAILED are printed. Anything else prints `UNKNOWN`, flagged `UNKNOWN-STATE`, and fails the run. |
| L1 | A frozen `NOW` and a strict `>` defer an alert at the 7 h boundary | **Fixed.** The parser uses the later of `NOW` and its own clock, and the test is `>=`. |

Tests: synthetic inputs for every row above (including the 49 h no-event carry and a malformed state file), plus
live manual runs over 30 h (OK; 3 requests, each seen from acceptance in the API log) and 110 h (NEEDS-STEWARD for
the 12-09 D6 window and its alarm mails).

## r5 and r6 (2026-12-13)

Codex r5 (`CODEX-r5.md`): four of the seven r4 findings ANSWERED, three PARTIAL, and three new findings.
- **New HIGH, the staging file shared by manual and scheduled runs:** fixed with a per-run `mktemp`, used only by
  scheduled runs.
- **New MEDIUM, the open set and checkpoint committing separately:** each is now installed by an atomic rename, the open
  set first. A failed commit is appended to the report and fails the run.
- **New MEDIUM, a carried UNKNOWN state reloading as ACCEPTED:** fixed. The state file stores `[first-seen, state]`.
- **H3, the first run with no state file:** fixed with a 14-day lookback on that run.

Codex r6 (`CODEX-r6.md`): "keep installed". No new HIGH or MEDIUM findings.

**Residuals, accepted and documented:**
1. A run interrupted between the two renames leaves the new open set with the old checkpoint, and the published report
   may already say OK. The next run rescans from the old checkpoint, so nothing is lost.
2. A request left in `upload`, or whose only lifecycle line was lost or damaged, has no request-level row. A day with
   no completion still fails the run, and a damaged line is reported as a finding.
3. A request opened more than 14 days before the first run is not covered.

The first scheduled run (2026-12-13T18:21Z) reported OK: 20 requests in 14 days, all complete, the slowest 5.6 h
(12-07).
