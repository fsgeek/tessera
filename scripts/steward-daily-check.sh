#!/usr/bin/env bash
# Tessera steward's daily check, read-only (thread 5 of docs/handoff-2026-12-09-owner.md).
# Installed as a copy by scripts/install-steward-timer.sh; this file in the repository is the source.
# Writes ~/.local/state/tessera-steward/<UTC date>.txt and exits 1 if anything needs the steward:
# a D6 notice, an error or traceback in the poller, an alarm in ALARM, or withheld (unauthenticated) mail.
# No receipt in 26 h is reported but is not a failure by itself: it can mean no client submitted.
# Mail is listed only through steward-graph.py's guard (subjects only for authenticated allowlisted senders).
set -uo pipefail
export PATH="$HOME/.local/bin:/usr/bin:/bin"
export AWS_PROFILE=tessera-ro AWS_REGION=us-east-2
SHARE="$HOME/.local/share/tessera-steward"
STATE="$HOME/.local/state/tessera-steward"
mkdir -p "$STATE"
cd "$STATE" || exit 2                      # a directory with no pyproject
OUT="$STATE/$(date -u +%F).txt"
HOURS="${CHECK_HOURS:-26}"   # override only to test the check against a past window
START=$(( ($(date +%s) - HOURS*3600) * 1000 ))
bad=0
{
  echo "Tessera daily check $(date -u +%FT%TZ)"
  echo "== identity"; aws sts get-caller-identity --query Arn --output text || bad=1
  # Paged text output: --query runs per page and empty pages print "None"; fetch, then count locally.
  msgs() { aws logs filter-log-events --log-group-name "/aws/lambda/tessera-v1-$1" --start-time "$START" \
      --filter-pattern "$2" --query 'events[].message' --output text | tr '\t' '\n' | { grep -v '^None$' || true; }; }
  echo "== completions (26 h)"
  if c=$(msgs issuer-poller '"poll_summary" "COMPLETE"'); then
    echo "COMPLETE poll summaries: $(printf '%s\n' "$c" | grep -c poll_summary)"
  else echo "poller query FAILED"; bad=1; fi
  echo "== watcher findings, D1-D7 (26 h)"          # D6 and the other detections are logged by the watcher
  if f=$(msgs watcher '"finding"'); then
    n=$(printf '%s\n' "$f" | grep -c '"event":"finding"'); echo "findings: $n"
    printf '%s\n' "$f" | grep '"event":"finding"' | grep -o '"code":"[A-Z_0-9]*","detection":"D[0-9]*"' | sort | uniq -c
    [ "$n" = 0 ] || bad=1
  else echo "watcher query FAILED"; bad=1; fi
  echo "== poller errors (26 h)"
  if e=$(msgs issuer-poller '?ERROR ?Traceback'); then
    n=$(printf '%s\n' "$e" | grep -c .); echo "error lines: $n"; [ "$n" = 0 ] || bad=1
  else echo "poller error query FAILED"; bad=1; fi
  echo "== alarms in ALARM"
  alarms=$(aws cloudwatch describe-alarms --state-value ALARM --query 'MetricAlarms[].AlarmName' --output text) || bad=1
  echo "${alarms:-none}"; [ -z "$alarms" ] || bad=1
  echo "== alarm history (26 h)"
  aws cloudwatch describe-alarm-history --history-item-type StateUpdate --start-date "$(date -u -d '-26 hours' +%FT%TZ)" \
      --query 'AlarmHistoryItems[].[Timestamp,AlarmName,HistorySummary]' --output text || bad=1
  echo "== alarm mail (26 h, guarded)"
  mail=$("$SHARE/venv/bin/python" -I "$SHARE/steward-graph.py" alarms 26 2>&1) || bad=1
  echo "$mail"
  echo "$mail" | grep -Eq '^[0-9]+ messages, 0 withheld$' || bad=1
  echo "== result: $([ $bad = 0 ] && echo OK || echo NEEDS-STEWARD)"
} > "$OUT" 2>&1
ln -sf "$OUT" "$STATE/latest.txt"
exit $bad
