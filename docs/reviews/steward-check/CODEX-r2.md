## r1 confirmation

| r1 finding | Status | Code evidence |
|---|---|---|
| Report-open failure exits `0` | **ANSWERED** | `TMP=$(mktemp "$STATE/.check.XXXXXX") \|\| exit 2` catches creation failure, and `} > "$TMP" 2>&1 \|\| bad=1` catches failure to open the report for the query block. |
| Graph reads one page | **ANSWERED** | `while url` follows `url = page.get("@odata.nextLink")` through the last page, and a fetch exception exits the helper nonzero. |
| AWS identity is printed without validation | **PARTIAL** | `case "$arn" in "$WANT_ARN_PREFIX"*)` checks the production role and `unset AWS_ENDPOINT_URL ...` clears environment overrides, but the selected `tessera-ro` profile can still configure separate service endpoints. |
| Fixed lookback loses events | **PARTIAL** | `FROM=$(( last - 3600 ))` recovers missed runs within the window, but `[ "$FROM" -lt "$max" ] && FROM=$max` silently clips gaps beyond 14 days, and late arrivals outside the overlap can still be missed. |
| Composite alarms omitted and history ignored | **ANSWERED** | `--alarm-types MetricAlarm CompositeAlarm` covers both requested types, and `grep -q 'to ALARM' && bad=1` makes matching history fail the check. |
| Watcher count depends on exact JSON spacing | **PARTIAL** | `grep -E '"event": *"finding"'` handles ordinary spaces after the colon but still misses valid JSON with whitespace before it. |
| Inherited `CHECK_HOURS` shrinks scheduled scans | **ANSWERED** | `if [ -n "${1:-}" ]` makes the override positional, and `ExecStart=$SHARE/steward-daily-check.sh` passes no argument. |
| Failed report write or link update leaves stale `latest.txt` | **PARTIAL** | `ln -sfn ... \|\| exit 2` detects link-update failure, but the existing link can still show yesterday’s OK and `} > "$TMP" 2>&1 \|\| bad=1` checks the block’s final status rather than each write. |
| Output-processing failures masked by `\|\| true` | **PARTIAL** | `grep -v '^None$'; [ $? -le 1 ]` fixes `msgs`, but `hits=$(... \| grep -E ...)` still ignores a matcher error that can leave zero findings. |
| Daily report symlink can redirect truncation | **ANSWERED** | `mktemp "$STATE/.check.XXXXXX"` and `mv -f "$TMP" "$OUT"` replace a planted symlink to a regular file without opening its target for writing. |
| Runner executes local code as the steward | **PARTIAL** | `export PATH="/usr/bin:/bin"` and `AWS="$HOME/.local/bin/aws"` narrow executable resolution, while the installed helper and configured credential process still run as the steward under the accepted trust assumption. |
| Installer changes local state | **ANSWERED** | `install -m ...` replaces installed files and `systemctl --user enable --now tessera-steward-check.timer` activates the timer, as accepted in the disposition. |

## New HIGH findings

- **Graph can skip mail inside the reported window.** The checker passes a rounded duration with `hours=$(( (NOW - FROM + 3599) / 3600 ))`, then Graph subtracts it from a fresh `datetime.datetime.now(...)` after the AWS queries. When the window is exactly 26 hours or capped at 14 days, any delay moves the Graph cutoff past `FROM`. A withheld message in that gap can yield zero withheld and exit `0`. Pass the absolute `FROM` timestamp to Graph. [Checker](/home/tony/projects/tessera/.claude/worktrees/steward-2026-12-11/scripts/steward-daily-check.sh:68) · [Graph helper](/home/tony/projects/tessera/.claude/worktrees/steward-2026-12-11/scripts/steward-graph.py:25)
- **A short manual scan can overwrite the scheduled report with OK.** The new positional override can scan just one hour, but the manual run still publishes to the same UTC-date file and updates `latest.txt`. It can erase a scheduled `NEEDS-STEWARD` report for a watcher finding or poller error outside that hour. Publish manual scans separately and reserve `latest.txt` for scheduled scans. [Window override](/home/tony/projects/tessera/.claude/worktrees/steward-2026-12-11/scripts/steward-daily-check.sh:24) · [Report publication](/home/tony/projects/tessera/.claude/worktrees/steward-2026-12-11/scripts/steward-daily-check.sh:75)

install after fixes (share the absolute Graph cutoff and separate manual report publication).