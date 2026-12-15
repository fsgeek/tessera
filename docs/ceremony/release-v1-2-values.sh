#!/usr/bin/env bash
# Compute every value the release 2 sheets print, from a fresh clone at the source commit, and check that each one
# appears verbatim in each sheet given (PROTOCOL-ISSUES items 8 and 9: values are computed, never copied, and the
# check runs on every sheet change). Run on the NUC by the steward before each printing. It signs nothing, reads
# GitHub (the clone) and, with --network, the two Bitcoin explorers (baseline). It writes only into a temp dir.
#   bash docs/ceremony/release-v1-2-values.sh SOURCE_COMMIT [--network] [SHEET.md ...]
# REPO=<path or URL> overrides the clone source (default: GitHub). Exit 0 only if every value is in every sheet.
set -uo pipefail
export LC_ALL=C
REPO=${REPO:-https://github.com/fsgeek/tessera.git}
BASE=88c0b4ff4a60c338d261231550530e494b2fe05b          # release 1's source commit: release 2's diff baseline
S=${1:-}; shift || true
[[ $S =~ ^[0-9a-f]{40}$ ]] || { echo "usage: $0 SOURCE_COMMIT(40 hex) [--network] [SHEET.md ...]"; exit 2; }
NET=0; [ "${1:-}" = --network ] && { NET=1; shift; }
SHEETS=(); for f in "$@"; do SHEETS+=("$(realpath "$f")") || exit 2; done
g8() { printf '%s' "$1" | sed 's/.\{8\}/& /g; s/ $//'; }
sha() { sha256sum "$1" | cut -d' ' -f1; }
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
git clone -q "$REPO" "$T/t" && cd "$T/t" && git checkout -q "$S" || { echo "clone or checkout failed"; exit 1; }
[ "$(git rev-parse HEAD)" = "$S" ] || { echo "HEAD is not $S"; exit 1; }
RT=service/verifier/release/release_tool.py
TPL=docs/releases/v1-2/reanchor-template.txt
KEY=docs/ceremony/keys/release-CADC96CF002355F8E83FE97FAFF80961D825035E.pub.asc
for f in $RT docs/ceremony/sign-release.sh $TPL $KEY; do [ -f "$f" ] || { echo "missing at $S: $f"; exit 1; }; done
grep -q '<FILL' $TPL && echo "WARNING: $TPL still has <FILL ...> markers: the session will refuse it"
V=$T/values; : > "$V"
val() { printf '%-28s %s\n' "$1" "$2"; printf '%s\n' "$2" >> "$V"; }
val "source commit" "$(g8 "$S")"
val "baseline commit" "$(g8 "$BASE")"
val "release_tool.py" "$(g8 "$(sha $RT)")"
val "sign-release.sh" "$(g8 "$(sha docs/ceremony/sign-release.sh)")"
val "reanchor template" "$(g8 "$(sha $TPL)")"
val "template line" "ASCII, $(wc -l < $TPL) lines, each of @KIND@ @SLH@ @NEXT@ exactly once"
val "release public key file" "$(g8 "$(sha $KEY)")"
B=$(python3 -I $RT build --repo . --commit HEAD --release 2 --out "$T/out") || { echo "build failed"; exit 1; }
val "build line" "$B"
A=$T/out/tessera-verifier-v1-2.parts
val "archive" "$(g8 "$(sha "$A")")"
D=$(python3 -I $RT diff --repo . --base $BASE --commit HEAD --release 2 --out "$T/diff.txt") || { echo "diff failed"; exit 1; }
val "change list, last line" "$D"
val "change list, whole file" "$(g8 "$(sha "$T/diff.txt")")"
echo; echo "check output (every line is compared):"
python3 -I $RT check "$A" --repo . > "$T/check.txt" || { echo "check failed"; exit 1; }
sed 's/^ *//' "$T/check.txt" | tee -a "$V"
echo; echo "freeze assemble (every line is compared):"
python3 -I formal/freeze-v1/assemble.py --repo . --commit 270ca49 --out "$T/fz" > "$T/fz.txt" || { echo "assemble failed"; exit 1; }
tee -a "$V" < "$T/fz.txt"
if [ $NET = 1 ]; then
  echo; echo "baseline (network):"
  python3 -I $RT baseline --repo . --commit $BASE --source HEAD > "$T/bl.txt" || { cat "$T/bl.txt"; echo "baseline FAILED"; exit 1; }
  grep -q '^BASELINE PASS: ' "$T/bl.txt" || { cat "$T/bl.txt"; echo "baseline printed no BASELINE PASS line"; exit 1; }
  tee -a "$V" < "$T/bl.txt"
fi
rc=0
for sheet in "${SHEETS[@]}"; do
  miss=0
  while IFS= read -r line; do
    [ -n "$line" ] || continue
    grep -qF -- "$line" "$sheet" || { echo "MISSING in $sheet: $line"; miss=$((miss + 1)); }
  done < "$V"
  fill=$(grep -c '<FILL' "$sheet")
  echo "$sheet: $(wc -l < "$V") values checked, $miss missing, $fill <FILL> marks left"
  [ $miss = 0 ] && [ "$fill" = 0 ] || rc=1
done
exit $rc
