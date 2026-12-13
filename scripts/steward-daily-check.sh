#!/usr/bin/env bash
# Tessera steward's daily check, read-only (thread 5 of docs/handoff-2026-12-09-owner.md).
# Installed as a copy by scripts/install-steward-timer.sh; this file in the repository is the source.
# Writes ~/.local/state/tessera-steward/<UTC date>.txt (atomically; latest.txt points to it) and exits nonzero if
# anything needs the steward: a watcher finding (D1-D7), a poller ERROR/Traceback, an alarm (metric or composite) in
# ALARM, any alarm mail at all (withheld or authenticated: D7 Lambda control-plane events reach SNS without passing the
# watcher, so an authenticated mail is the only sign of them), no completed request in the window, a request open longer
# than 7 h or FAILED, a wrong AWS identity, or any failed query or write. (Fixes the blind spots the 12-12 biographer
# found. A day with no completion can mean no client submitted; the nightly client makes that rare, and it is worth
# the steward's look either way. An expected deploy pair of D7 mails also fails the run: explain it, don't ignore it.)
# Window: from 1 h before the start of the last successfully scanned run (checkpoint), at least 26 h, at most 14 days, so a
# missed run loses nothing. A manual run may pass hours as $1 to test against a past window; the timer passes none.
# Reviewed by Codex 2026-12-11 (docs/reviews/steward-check/CODEX-r1.md).
# The body is a function, called on the last line, so bash parses the whole file before running anything: an
# edit to the installed copy while a run is in progress can't shift the offset bash reads from.
main() {
set -uo pipefail
unset AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY AWS_SESSION_TOKEN AWS_DEFAULT_PROFILE AWS_ENDPOINT_URL \
      AWS_ENDPOINT_URL_LOGS AWS_ENDPOINT_URL_CLOUDWATCH AWS_ENDPOINT_URL_STS AWS_CONFIG_FILE AWS_SHARED_CREDENTIALS_FILE
export PATH="/usr/bin:/bin" AWS_PROFILE=tessera-ro AWS_REGION=us-east-2
AWS="$HOME/.local/bin/aws"
WANT_ARN_PREFIX="arn:aws:sts::477139661040:assumed-role/tessera-v1-steward-readonly/"
SHARE="$HOME/.local/share/tessera-steward"
STATE="$HOME/.local/state/tessera-steward"
mkdir -p "$STATE" && cd "$STATE" || exit 2              # a directory with no pyproject
NOW=$(date +%s)
if [ -n "${1:-}" ]; then FROM=$(( NOW - $1*3600 ))
else
  last=$(cat "$STATE/last-ok" 2>/dev/null || echo "$NOW")   # no checkpoint yet: the 26 h minimum
  FROM=$(( last - 3600 )); min=$(( NOW - 26*3600 )); max=$(( NOW - 14*86400 ))
  CLIPPED=0; [ "$FROM" -gt "$min" ] && FROM=$min; [ "$FROM" -lt "$max" ] && { FROM=$max; CLIPPED=1; }
fi
START=$(( FROM * 1000 ))
RFROM=$(( NOW - 33*3600 )); [ "$FROM" -lt "$RFROM" ] && RFROM=$FROM   # request lookback: the window, at least 33 h
# First scheduled run with no carried open set: look back the full 14 days, so nothing open before the window is lost.
[ -z "${1:-}" ] && [ ! -e "$STATE/open-requests.json" ] && RFROM=$(( NOW - 14*86400 ))
TMP=$(mktemp "$STATE/.check.XXXXXX") || exit 2
OPEN_NEW=""                                         # per-run staging for the open set; scheduled runs only (Codex r5)
[ -z "${1:-}" ] && { OPEN_NEW=$(mktemp "$STATE/.open.XXXXXX") || exit 2; }
bad=0; qfail=0
{
  echo "Tessera daily check $(date -u +%FT%TZ), window from $(date -u -d @"$FROM" +%FT%TZ)"
  # A clipped window fails this run (and this dated report keeps the gap on record) but does not block the
  # checkpoint, so the next scheduled run recovers (Codex r3).
  [ "${CLIPPED:-0}" = 1 ] && echo "WINDOW CLIPPED to 14 days: the last good run is older; earlier events unchecked"
  echo "== identity"
  arn=$("$AWS" sts get-caller-identity --query Arn --output text) || qfail=1
  echo "$arn"; case "$arn" in "$WANT_ARN_PREFIX"*) ;; *) echo "WRONG IDENTITY"; qfail=1 ;; esac
  # Paged text output: --query runs per page and empty pages print "None"; fetch, then count locally.
  # grep exit 1 means "no lines" and is fine; 2 is an error and fails the pipeline.
  msgs() { "$AWS" logs filter-log-events --log-group-name "/aws/lambda/tessera-v1-$1" --start-time "$START" \
      --filter-pattern "$2" --query 'events[].message' --output text | tr '\t' '\n' \
      | { grep -v '^None$'; [ $? -le 1 ]; }; }
  echo "== completions"
  if c=$(msgs issuer-poller '"poll_summary" "COMPLETE"'); then
    nc=$(printf '%s\n' "$c" | grep -c poll_summary); echo "COMPLETE poll summaries: $nc"
    [ "$nc" -gt 0 ] || { echo "NO COMPLETED REQUEST in the window"; bad=1; }
  else echo "poller query FAILED"; qfail=1; fi
  if c=$(msgs issuer-poller '"poll_summary" "FAILED"'); then   # a FAILED request whose lifecycle line was lost
    nf=$(printf '%s\n' "$c" | grep -c poll_summary); echo "poll summaries mentioning FAILED: $nf"
    [ "$nf" = 0 ] || bad=1
  else echo "poller query FAILED"; qfail=1; fi
  # Requests: looked back at least 33 h, from the API's log group (acceptance: upload -> frames) and the poller's
  # (every later stage). Requests open at the last good scan are carried in open-requests.json, so one stays in
  # view, and stays STUCK, after its events age out. Only rids, times and known state names are printed.
  echo "== requests (lifecycle since $(date -u -d @"$RFROM" +%FT%TZ), plus those open at the last scan; open 7 h or more is STUCK)"
  lc() { "$AWS" logs filter-log-events --log-group-name "/aws/lambda/tessera-v1-$1" --start-time "$(( RFROM * 1000 ))" \
      --filter-pattern '?"request_stage" ?"request_transition"' --query 'events[].[timestamp,message]' --output text; }
  if ra=$(lc issuer-api) && rp=$(lc issuer-poller); then
    printf '%s\n%s\n' "$ra" "$rp" | "$SHARE/venv/bin/python" -I "$SHARE/steward-requests.py" "$NOW" 7 \
        --state "$STATE/open-requests.json" ${OPEN_NEW:+--out "$OPEN_NEW"}; rc=$?
    case $rc in 0) ;; 3) bad=1 ;; *) echo "request lifecycle parse FAILED (exit $rc)"; qfail=1 ;; esac
  else echo "request lifecycle query FAILED"; qfail=1; fi
  echo "== watcher findings, D1-D7"                 # D6 and the other detections are logged by the watcher
  if f=$(msgs watcher '"finding"'); then
    hits=$(printf '%s\n' "$f" | { grep -E '"event"[[:space:]]*:[[:space:]]*"finding"'; [ $? -le 1 ]; }) || qfail=1
    n=$(printf '%s' "$hits" | grep -c .)
    echo "findings: $n"; printf '%s\n' "$hits" | grep -oE '"code": *"[A-Z_0-9]*"' | sort | uniq -c
    [ "$n" = 0 ] || bad=1
  else echo "watcher query FAILED"; qfail=1; fi
  echo "== poller errors"
  if e=$(msgs issuer-poller '?ERROR ?Traceback'); then
    n=$(printf '%s' "$e" | grep -c .); echo "error lines: $n"; [ "$n" = 0 ] || bad=1
  else echo "poller error query FAILED"; qfail=1; fi
  echo "== alarms in ALARM (metric and composite)"
  if alarms=$("$AWS" cloudwatch describe-alarms --state-value ALARM --alarm-types MetricAlarm CompositeAlarm \
        --query '[MetricAlarms[].AlarmName, CompositeAlarms[].AlarmName][]' --output text); then
    echo "${alarms:-none}"; [ -z "$alarms" ] || bad=1
  else echo "alarm query FAILED"; qfail=1; fi
  echo "== alarm history (window; shown, and any transition to ALARM fails the check)"
  if h=$("$AWS" cloudwatch describe-alarm-history --history-item-type StateUpdate \
        --start-date "$(date -u -d @"$FROM" +%FT%TZ)" --alarm-types MetricAlarm CompositeAlarm \
        --query 'AlarmHistoryItems[].[Timestamp,AlarmName,HistorySummary]' --output text); then
    printf '%s\n' "$h"; printf '%s' "$h" | grep -q 'to ALARM' && bad=1
  else echo "alarm history query FAILED"; qfail=1; fi
  since=$(date -u -d @"$FROM" +%FT%TZ)                 # the same absolute start as the AWS queries
  echo "== alarm mail (since $since, guarded)"
  if mail=$("$SHARE/venv/bin/python" -I "$SHARE/steward-graph.py" alarms "$since" 2>&1); then
    echo "$mail"; echo "$mail" | grep -Eq '^0 messages, 0 withheld$' || { echo "ALARM MAIL in the window: explain each"; bad=1; }
  else echo "$mail" | tail -3; echo "mail query FAILED"; qfail=1; fi
  echo "== result: $([ $bad = 0 ] && [ $qfail = 0 ] && [ "${CLIPPED:-0}" = 0 ] && echo OK || echo NEEDS-STEWARD)"
  [ $qfail = 0 ] || echo "(a query or identity check failed: the checkpoint is not advanced; the next run rescans)"
} > "$TMP" 2>&1 || qfail=1
if [ -n "${1:-}" ]; then                            # a manual test run never touches the scheduled reports
  OUT="$STATE/manual-$(date -u +%FT%H%M%SZ).txt"; mv -f "$TMP" "$OUT" || exit 2
else
  OUT="$STATE/$(date -u +%F).txt"
  mv -f "$TMP" "$OUT" || exit 2                     # rename replaces a planted symlink rather than following it
  ln -sfn "$(basename "$OUT")" "$STATE/latest.txt" || exit 2
fi
# The checkpoint means "scanned successfully up to here", not "clean": a finding is reported once, in this dated
# report, and does not make every later run fail. Only a failed query, identity check or write holds it back.
# The open-request set moves forward with the checkpoint, and only with it. Each is installed by an atomic rename, the
# open set first: if the run stops between the two, the next run rescans from the old checkpoint with the newer open
# set, and every request in it that has since finished shows its terminal event in that rescan (benign). A failed
# commit is appended to the published report and fails the run, so the report never says OK over a lost checkpoint.
if [ $qfail = 0 ] && [ -z "${1:-}" ]; then
  CK=$(mktemp "$STATE/.ck.XXXXXX") && echo "$NOW" > "$CK" && [ -s "$OPEN_NEW" ] \
    && mv -f "$OPEN_NEW" "$STATE/open-requests.json" && mv -f "$CK" "$STATE/last-ok" \
    || { echo "== COMMIT FAILED: checkpoint or open set not saved; result is NEEDS-STEWARD" >> "$OUT"; rm -f "$CK"; qfail=1; }
fi
[ -n "$OPEN_NEW" ] && rm -f "$OPEN_NEW"
[ $bad = 0 ] && [ $qfail = 0 ] && [ "${CLIPPED:-0}" = 0 ] && exit 0
exit 1
}
main "$@"
