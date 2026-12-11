# Steward daily check: disposition of Codex r1 (2026-12-11)

Script: `scripts/steward-daily-check.sh`, `scripts/steward-graph.py` (paging), `scripts/install-steward-timer.sh`.
Each finding answered with the smallest change; none adds a service or a credential.

| r1 finding | Disposition |
|---|---|
| HIGH report-open failure exits 0 | Fixed: the report is written to `mktemp` in the state directory; a failed block, `mv` or link update exits nonzero. |
| HIGH mail reads one Graph page | Fixed: `steward-graph.py alarms` follows `@odata.nextLink` to the end. |
| HIGH identity printed, not validated | Fixed: AWS credential, config-file and endpoint variables are unset; the caller ARN must start with `arn:aws:sts::477139661040:assumed-role/tessera-v1-steward-readonly/`. |
| HIGH fixed lookback loses events | Fixed: the window starts 1 h before the last successful run (`last-ok`), at least 26 h, at most 14 days (a 14-day scan took ~8 minutes on 12-11). |
| MEDIUM composite alarms omitted; history ignored | Fixed: both alarm types queried; any `to ALARM` transition in the window fails the check. |
| MEDIUM finding match depends on JSON spacing | Fixed: `"event": *"finding"`. |
| MEDIUM inherited `CHECK_HOURS` | Fixed: removed; a past window can be tested only by a positional argument, which the timer never passes, and such a run never advances the checkpoint. |
| MEDIUM stale `latest.txt` | Fixed: the link is updated after the rename and its failure exits nonzero. |
| LOW `grep` errors hidden by `|| true` | Fixed: only grep's "no lines" status (1) is tolerated. |
| MEDIUM report path symlink followed | Fixed: `mv` replaces a planted link (tested with a canary: untouched). |
| MEDIUM runs local code as the steward user | Accepted, narrowed: `PATH=/usr/bin:/bin`, `aws` by absolute path. A same-user compromise that replaces `aws` or the credential helper is outside what this check can defend. |
| LOW installer changes local state | Accepted by design. |

Also (from the steward's own test, 12-11): the body is wrapped in `main()` so an edit to the installed copy during a
run can't shift bash's read offset; tested by inserting 500 bytes mid-run (unaffected). Validated against history:
the 60 h window holding the 12-09 D6 findings fails; a 14-day window finds all ten findings of that period (3 D6,
6 D7 from the 12-04 identity build, 1 transient `W` explorer warning, 11-29, later verified: no D8).

## Codex r2 (same day): "install after fixes"

| r2 item | Disposition |
|---|---|
| NEW HIGH Graph cutoff recomputed later than `FROM` | Fixed: the check passes its absolute window start; `steward-graph.py alarms` accepts `YYYY-MM-DDTHH:MM:SSZ`. |
| NEW HIGH manual run overwrites the scheduled report | Fixed: a run with an hours argument writes `manual-<time>.txt` and never touches the dated report, `latest.txt` or `last-ok`. |
| PARTIAL 14-day cap clips silently | Fixed: a clipped window prints `WINDOW CLIPPED` and fails (tested with a 20-day-old checkpoint). |
| PARTIAL whitespace before the colon | Fixed: `"event"[[:space:]]*:[[:space:]]*"finding"`. |
| PARTIAL matcher error on `hits` | Fixed: only grep's status 1 is tolerated. |
| PARTIAL profile-configured endpoints | Accepted: `~/.aws/config` is the steward's own file; the ARN check still binds account and role. |
| PARTIAL late log arrival beyond the 1 h overlap | Accepted: CloudWatch ingestion delay is normally minutes. |
| PARTIAL per-write failures inside the block | Accepted: a write failure inside the block leaves a short report in a temp file; any query failure already fails. |
| PARTIAL local code as the steward | Accepted, as in r1. |
