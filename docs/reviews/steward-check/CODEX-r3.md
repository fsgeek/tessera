All five r2 items marked Fixed are **ANSWERED**. One new HIGH finding blocks installation.

| r2 item | Verdict | Code evidence |
|---|---|---|
| Graph cutoff recomputed after `FROM` | **ANSWERED** | The checker computes `since=$(date -u -d @"$FROM" +%FT%TZ)` and passes `alarms "$since"`. Graph parses that UTC timestamp and uses `receivedDateTime%20ge%20{since}`. [Checker](scripts/steward-daily-check.sh:70) · [Graph](scripts/steward-graph.py:24) |
| Manual run overwrites scheduled report | **ANSWERED** | The argument branch writes `OUT="$STATE/manual-$(date -u +%FT%H%M%SZ).txt"`. The `else` branch owns the dated report and `latest.txt`, and `[ -z "${1:-}" ]` guards the `last-ok` update. [Checker](scripts/steward-daily-check.sh:77) |
| 14-day cap clips silently | **ANSWERED** | The cap sets `CLIPPED=1`. The report prints `WINDOW CLIPPED to 14 days: the last good run is older; earlier events unchecked`, sets `bad=1`, and the script returns it with `exit $bad`. [Cap](scripts/steward-daily-check.sh:28) · [Report](scripts/steward-daily-check.sh:35) · [Exit](scripts/steward-daily-check.sh:85) |
| Whitespace before the colon | **ANSWERED** | `grep -E '"event"[[:space:]]*:[[:space:]]*"finding"'` accepts whitespace on both sides of the colon. [Checker](scripts/steward-daily-check.sh:50) |
| Matcher error on `hits` | **ANSWERED** | The matcher group ends with `[ $? -le 1 ]`, and the assignment ends with `|| bad=1`. I verified locally that a match and a no-match return success while a matcher error fails the group. [Checker](scripts/steward-daily-check.sh:50) |

**NEW HIGH — A clipped checkpoint cannot recover through scheduled runs.** Clipping sets `bad=1` even when all queries succeed, but `[ $bad = 0 ] && [ -z "${1:-}" ]` gates the `last-ok` write. Every subsequent scheduled run reads the same aging checkpoint and clips again, so the timer keeps reporting `NEEDS-STEWARD` after the scan itself is healthy. Add an explicit recovery path that preserves the record of the unchecked interval and lets scheduled scans resume. [Clip failure](scripts/steward-daily-check.sh:35) · [Checkpoint update](scripts/steward-daily-check.sh:84)

install after fixes (add clipped-checkpoint recovery that preserves the recorded coverage gap)