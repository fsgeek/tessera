#!/usr/bin/env bash
# First acceptance of a dual-signed Tessera verifier release (release 2 and later), with independent tools only.
# Amendment 14, A14.2(2), last bullet: the relying party accepts release 2 with its own tools and the out-of-band
# fingerprints BEFORE running any code from the archive, applying the full R3 and R3a predicates. Nothing here comes
# from the archive. Needs only bash 4.3+, coreutils (od, dd, sha256sum, sha1sum, base64, stat, mktemp, cp),
# the pinned upstream GnuPG 2.4.4 gpgv, OpenSSL 3.5 or later, and gpg only to dearmor an ASCII-armored key file.
# Every rule-O, key, manifest and archive predicate is checked here on the raw bytes; no tool's listing is parsed.
# Read it before running it: its trust comes from your reading, not from where you got it.
#
# Usage (docs/release-2-FIRST-ACCEPTANCE.md):
#   first-accept.sh --archive A --sig A.sig --key RELEASE-KEY --slh-sig A.slhdsa.sig --slh-key SLH.pub.der \
#     --p256-orcid F --p256-zenodo F --p256-bootstrap F --slh-orcid H --slh-zenodo H --slh-bootstrap H \
#     [--gpgv PATH] [--openssl PATH] [--out NEWDIR]
# Exit: 0 ACCEPTED; 1 REFUSED (signature, key and rule-O failures say RELEASE_SIG); 2 ERROR (usage, tools);
#       3 STOP (the channels disagree).
set -uo pipefail
export LC_ALL=C
N_HEX=FFFFFFFF00000000FFFFFFFFFFFFFFFFBCE6FAADA7179E84F3B9CAC2FC632551   # the order of P-256
P256_OID="42 134 72 206 61 3 1 7"                                       # 1.2.840.10045.3.1.7, decimal octets
SLH_PREFIX=3050300b0609608648016503040318034100                       # DER SPKI prefix, SLH-DSA-SHA2-256s
SLH_LEN=29792

refuse() { echo "REFUSED: $*" >&2; exit 1; }
sigfail() { refuse "RELEASE_SIG: $*"; }
stop() { echo "STOP: $*" >&2; exit 3; }
die() { echo "ERROR: $*" >&2; exit 2; }
hex64() { [[ $1 =~ ^[0-9a-f]{64}$ ]]; }
be() { local v=$1 k=$2 i s=; for ((i = k - 1; i >= 0; i--)); do s+="\\x$(printf %02x $(( (v >> (8 * i)) & 255 )))"; done; printf "$s"; }

# ---- arguments ----
declare -A A=([gpgv]=gpgv [openssl]=openssl) SEEN=()
NAMES=" archive sig key slh-sig slh-key p256-orcid p256-zenodo p256-bootstrap slh-orcid slh-zenodo slh-bootstrap gpgv openssl out "
while [ $# -gt 0 ]; do
  o=${1#--}; [[ $1 == --* && $NAMES == *" $o "* ]] || die "unknown option $1"
  [ $# -ge 2 ] || die "missing value for $1"; [ -z "${SEEN[$o]:-}" ] || die "$1 given twice"
  SEEN[$o]=1; A[$o]=$2; shift 2
done
for o in archive sig key slh-sig slh-key p256-orcid p256-zenodo p256-bootstrap slh-orcid slh-zenodo slh-bootstrap; do
  [ -n "${A[$o]:-}" ] || die "--$o is required"
done
out=${A[out]:-}
[ -z "$out" ] || { [ ! -e "$out" ] && [ ! -L "$out" ]; } || die "the output directory must not exist: $out"

# ---- 1. The fingerprints from the two qualifying channels and the bootstrap record must all agree (A14.2(2)) ----
norm_p() { printf '%s' "$1" | tr -d ' ' | tr a-f A-F; }
norm_s() { printf '%s' "$1" | tr A-F a-f; }
for c in orcid zenodo bootstrap; do
  [[ $(norm_p "${A[p256-$c]}") =~ ^[0-9A-F]{40}$ ]] || die "the $c P-256 fingerprint is not 40 hex digits"
  hex64 "$(norm_s "${A[slh-$c]}")" || die "the $c SLH-DSA fingerprint is not 64 hex digits"
done
F=$(norm_p "${A[p256-orcid]}"); SF=$(norm_s "${A[slh-orcid]}")
for c in zenodo bootstrap; do
  [ "$(norm_p "${A[p256-$c]}")" = "$F" ] || stop "the P-256 fingerprints disagree (orcid vs $c)"
  [ "$(norm_s "${A[slh-$c]}")" = "$SF" ] || stop "the SLH-DSA fingerprints disagree (orcid vs $c)"
done

# ---- 2. One private directory; the tools; one private copy of every input ----
umask 077
P=$(mktemp -d) || die "mktemp failed"; trap 'rm -rf -- "$P"' EXIT
mkdir -m 700 "$P/home" "$P/kat" || die "mkdir failed"
gp=$(command -v -- "${A[gpgv]}") || die "gpgv not found"
cp -- "$gp" "$P/gpgv" || die "cannot copy gpgv"; GPGV=$P/gpgv          # the private copy is qualified and run
v=$("$GPGV" --version 2>/dev/null) && [ "${v%%$'\n'*}" = "gpgv (GnuPG) 2.4.4" ] || die "gpgv is not the pinned upstream 2.4.4"
OPENSSL=$(command -v -- "${A[openssl]}") || die "openssl not found"
ov=$("$OPENSSL" version 2>/dev/null) || die "openssl does not run"
[[ $ov =~ ^OpenSSL\ ([0-9]+)\.([0-9]+)\. ]] && { [ "${BASH_REMATCH[1]}" -gt 3 ] || { [ "${BASH_REMATCH[1]}" -eq 3 ] && [ "${BASH_REMATCH[2]}" -ge 5 ]; }; } \
  || die "openssl is not 3.5 or later: $ov"
# gpgv known-answer check (R3: a distribution build must reproduce upstream's exit status on the release-format
# vectors; the full set is service/release-vectors): cases 01 valid -> 0, 03 wrong key -> 2, 07 corrupted -> 1.
kat() { base64 -d > "$P/kat/$1" <<<"$2" || die "base64 failed"; }
kat ring 'mFIEat684hMIKoZIzj0DAQcCAwR8fp/PsT9LKQk+B6ryWePIjGm+kX5xT1cvlQBh7Xs3ClEjPcNQ3Wsm4f+gULnIxF7iYlf4DlaVdKGidOET+6JGtE5USFJPV0FXQVkgc3RhbmQtaW4gUFJPRFVDVElPTiBrZXkgKG5vdCBhIHJlbGVhc2Uga2V5KSA8dGhyb3dhd2F5LXByb2RAaW52YWxpZD6IkwQTEwgAOxYhBKJyVtgHKwBRk5oS6d5+c2WKsFUdBQJq3rziAhsDBQsJCAcCAiICBhUKCQgLAgQWAgMBAh4HAheAAAoJEN5+c2WKsFUdamsBAIdE+HbDRKT8ny7VwOG4cPTVGn+eP5IzAb7Q834YNT+bAQDu9T3cJH6Rr6257AN1PJYMipR3cs7o6a1vwu/a7Jjxrw=='
kat archive 'dGVzc2VyYS12MS1wYXJ0IFJFTEVBU0UuanNvbiAxMjU3CnsiY2F0YWxvZ19zaGEyNTYiOiIyZTU3YmY2ODkyOGIzNWI2ZWFiYzkwNzBkZTc4MmQzM2VhM2MxZjBkNWQxOGRmMGM2ZDY4NGEyOTY1YTVmMDFlIiwiZm9ybWF0IjoidGVzc2VyYS12MS1yZWxlYXNlLzEiLCJmcmVlemVfcmVjb3JkX3NoYTI1NiI6IjAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAiLCJuYW1lc3BhY2UiOiJQUk9EVUNUSU9OIiwicGFydHMiOnsiUkVMWUlORy1QQVJUWS50eHQiOiJhZjY5NTgwYzhiNmI4ZWYxNTA0NTcxMjIyNDk4YWFkYzM1MGM4YjdmNDYzZGExZTI2NWUwYzAzMDVmZTkyMmQzIiwiY2F0YWxvZy5qc29uIjoiMmU1N2JmNjg5MjhiMzViNmVhYmM5MDcwZGU3ODJkMzNlYTNjMWYwZDVkMThkZjBjNmQ2ODRhMjk2NWE1ZjAxZSIsImluc3RhbGwuc2giOiJlN2JlNTU2MzljYzFkYzUwMTU3NGVhZDJjZWVmNWE0MWJkMTM3NmRhNzk1MzVjOTAwNWU4YWExMjhmMzM4OTJhIiwicmVsZWFzZV9jb25zdGFudHMucHkiOiJhYmJiODIxYzU3OWM0YmRmNGIyOGRkNzA3MmNlMDk4MTQwZGZhYzU0YzRlNTRjOTU1ZDE1NDAxZGMwMjM3ODFlIiwicmVxdWlyZW1lbnRzLmxvY2siOiI0MTY5MzE3ZDcyMzcyZTQ1MTBlYWU5OTU4MjQ5ZmQyZmFmYjRjOTA2NGQwYTNhNmQxNGQ0OGMzMTY1OWM4YTc2Iiwic2hhMWRjL1NIQTFEQy1QSU4ubWQiOiI1ZTFmYTExZGU2MTFmNGE2ZmVlZjYwN2MxMGU5OWU3YTY0YTZkZWRjOTg1NTE4YWNkMzUyMjNjOGJiMTZjZjRjIiwic2hhMWRjL3NoYTEuYyI6IjQ2Njg1YWE4NWNmNmQxNDJlNTE1YjAzZjkyMmQyMjU0ZDcyYTI3MWI5MWYxMzYyNWJkOTcyY2UxNmRjMTcxNDkiLCJ0cnVzdC5qc29uIjoiYzViMjZkMGZiNDIxZjg5N2Q0MmM2MGQ3NGYxMjFjYzAwYjE2ZWM5N2JjM2IwNmYxM2UzNzNjMGU0NDQ4ZDhlMCIsInZlcmlmaWVyL3ZlcmlmeS5weSI6ImEyYjBjYzRkNzBjM2ZjOWVhYzJiZTVhODM5MmU4MTg5NzkyMTQ1OWY1OWFjZGEwZjg1YjBjMGYwYjI4MzU0MjIifSwicHJvZmlsZSI6InRlc3NlcmEtdjEtc3RyaWN0IiwicmVsZWFzZSI6IjEiLCJyZWxlYXNlX2tleV9zdWNjZXNzb3IiOm51bGwsInNvdXJjZV9jb21taXQiOiIwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwIiwidHJ1c3RfY29uZmlnX3NoYTI1NiI6ImM1YjI2ZDBmYjQyMWY4OTdkNDJjNjBkNzRmMTIxY2MwMGIxNmVjOTdiYzNiMDZmMTNlMzczYzBlNDQ0OGQ4ZTAiLCJ0cnVzdF9jb25maWdfdmVyc2lvbiI6IjAifQp0ZXNzZXJhLXYxLXBhcnQgUkVMWUlORy1QQVJUWS50eHQgMzgKVEhST1dBV0FZIHN0YW5kLWluIHJlbHlpbmctcGFydHkgdGV4dAoKdGVzc2VyYS12MS1wYXJ0IGNhdGFsb2cuanNvbiAzMwp7IlRIUk9XQVdBWSI6InN0YW5kLWluIGNhdGFsb2cifQoKdGVzc2VyYS12MS1wYXJ0IGluc3RhbGwuc2ggNDQKIyEvYmluL3NoCmVjaG8gVEhST1dBV0FZIHN0YW5kLWluIGluc3RhbGxlcgoKdGVzc2VyYS12MS1wYXJ0IHJlbGVhc2VfY29uc3RhbnRzLnB5IDI3MgpOQU1FU1BBQ0UgPSAiUFJPRFVDVElPTiIKVFJVU1RfU0hBMjU2ID0gImM1YjI2ZDBmYjQyMWY4OTdkNDJjNjBkNzRmMTIxY2MwMGIxNmVjOTdiYzNiMDZmMTNlMzczYzBlNDQ0OGQ4ZTAiCkNBVEFMT0dfU0hBMjU2ID0gIjJlNTdiZjY4OTI4YjM1YjZlYWJjOTA3MGRlNzgyZDMzZWEzYzFmMGQ1ZDE4ZGYwYzZkNjg0YTI5NjVhNWYwMWUiCkNBVEFMT0dfQllURVMgPSBiJ3siVEhST1dBV0FZIjoic3RhbmQtaW4gY2F0YWxvZyJ9XG4nClVOSUNPREVfVkVSU0lPTiA9ICIxNi4wLjAiCgp0ZXNzZXJhLXYxLXBhcnQgcmVxdWlyZW1lbnRzLmxvY2sgMjgKIyBUSFJPV0FXQVkgZGVwZW5kZW5jeSBsb2NrCgp0ZXNzZXJhLXYxLXBhcnQgc2hhMWRjL1NIQTFEQy1QSU4ubWQgMjMKVEhST1dBV0FZIHN0YW5kLWluIHBpbgoKdGVzc2VyYS12MS1wYXJ0IHNoYTFkYy9zaGExLmMgNDEKLyogVEhST1dBV0FZIHN0YW5kLWluIHZlbmRvcmVkIHNvdXJjZSAqLwoKdGVzc2VyYS12MS1wYXJ0IHRydXN0Lmpzb24gNTIKeyJUSFJPV0FXQVkiOiJzdGFuZC1pbiB0cnVzdCBjb25maWciLCJ2ZXJzaW9uIjoiMCJ9Cgp0ZXNzZXJhLXYxLXBhcnQgdmVyaWZpZXIvdmVyaWZ5LnB5IDQyCnByaW50KCdUSFJPV0FXQVkgc3RhbmQtaW4gdmVyaWZpZXIgY29kZScpCgo='
kat valid 'iHUEABMIAB0WIQSiclbYBysAUZOaEunefnNlirBVHQUCat684wAKCRDefnNlirBVHfUBAP9GGiZ420MYDgesmlNJuebrLEJvMrcZVuMq3NcpvqjzwAEA32xRywfgmXDIO6b1jkrZnXH2pT/JFDhHx4s9wkkkzlY='
kat wrongkey 'iHUEABMIAB0WIQTCPlPryHS4evFbULBTZigj6vAZPwUCat684wAKCRBTZigj6vAZP2saAP9sJaMqyqB/EharTuURpVsu0qfnDrqCW/ESFV+9sT7zrQD9FYuVRhObL4qr6emTGUDJhQXGOhpGAl2c9YEQCxn0tHg='
kat corrupt 'iHUEABMIAB0WIQSiclbYBysAUZOaEunefnNlirBVHQUCat684wAKCRDefnNlirBVHfUBAP9GGiZ420MYDgesmlNJuebrLEJvMrcZVuMq3NcpvqjzwAEA32xRywfgmXDIO6b1jkrZnXH2pT/JFDhHx4s9wkkkzlc='
for x in "valid 0" "wrongkey 2" "corrupt 1"; do read -r kn want <<<"$x"
  cp -- "$P/kat/$kn" "$P/kat/archive.sig" || die "cp failed"
  "$GPGV" --homedir "$P/home" --keyring "$P/kat/ring" "$P/kat/archive.sig" "$P/kat/archive" >/dev/null 2>&1; rc=$?
  [ "$rc" -eq "$want" ] || die "gpgv failed its known-answer check ($kn: exit $rc, upstream gives $want)"
done
cp_once() { cat -- "$1" > "$P/$2" 2>/dev/null || sigfail "$3 is missing or unreadable"; }
cp_once "${A[archive]}" archive "the archive"
cp_once "${A[sig]}" archive.sig "the OpenPGP signature"
cp_once "${A[slh-sig]}" archive.slhdsa.sig "the SLH-DSA signature"
cp_once "${A[key]}" release-key "the release key file"
cp_once "${A[slh-key]}" slh.pub.der "the SLH-DSA key file"
sha() { local h; h=$(sha256sum < "$1") || die "sha256sum failed"; h=${h%% *}; hex64 "$h" || die "sha256sum failed"; printf '%s' "$h"; }
H=$(sha "$P/archive")
echo "archive SHA-256 (private copy): $H"

# Bytes as decimal octets, the count checked against the file size so a failed od cannot pass as a short file.
octets() { local -n _o=$2; mapfile -t _o < <(od -An -v -tu1 -- "$1" | tr -s ' ' '\n' | sed '/^$/d')
  [ "${#_o[@]}" -eq "$(stat -c %s -- "$1")" ] || die "od failed on $1"; }
slice() { dd if="$1" bs=64K iflag=skip_bytes,count_bytes skip="$2" count="$3" status=none; }   # bytes [skip, skip+count)
hexat() { local -n _h=$1; local i s=; for ((i = $2; i < $2 + $3; i++)); do s+=$(printf '%02X' "${_h[i]}"); done; printf '%s' "$s"; }

# Subpackets of an area (RFC 4880 5.2.3.1), shortest-form lengths, as release_tool.subpackets.
# subpackets ARRAY START END -> SUBS: one "type critical offset length" per subpacket.
subpackets() { local -n _b=$1; local pos=$2 end=$3 o n; SUBS=()
  while [ "$pos" -lt "$end" ]; do
    o=${_b[pos]}
    if [ "$o" -lt 192 ]; then n=$o; pos=$((pos + 1))
    elif [ "$o" -lt 255 ]; then [ $((pos + 2)) -le "$end" ] || sigfail "rule O: subpacket length"
      n=$(( ((o - 192) << 8) + _b[pos+1] + 192 )); pos=$((pos + 2))
    else [ $((pos + 5)) -le "$end" ] || sigfail "rule O: subpacket length"
      n=$(( (_b[pos+1] << 24) + (_b[pos+2] << 16) + (_b[pos+3] << 8) + _b[pos+4] )); pos=$((pos + 5))
      [ "$n" -ge 16320 ] || sigfail "rule O: subpacket length (not the shortest form)"
    fi
    [ "$n" -ge 1 ] && [ $((pos + n)) -le "$end" ] || sigfail "rule O: subpacket length"
    SUBS+=("$(( _b[pos] & 127 )) $(( _b[pos] >> 7 )) $((pos + 1)) $((n - 1))"); pos=$((pos + n))
  done; }

# ---- 3. The P-256 key file (release_tool.release_key): exactly one v4 ECDSA P-256 primary key, first; no subkey or
#         secret key; otherwise only packets 2, 12, 13; fingerprint F ----
if [ "$(od -An -N1 -tu1 -- "$P/release-key" | tr -d ' ')" -lt 128 ]; then
  command -v gpg >/dev/null || sigfail "the key file is armored and gpg (to dearmor it) is not available"
  gpg --homedir "$P/home" --batch --quiet --dearmor < "$P/release-key" > "$P/ring.pgp" 2>/dev/null || sigfail "the key file does not dearmor"
else cp -- "$P/release-key" "$P/ring.pgp" || die "cp failed"; fi
octets "$P/ring.pgp" K; KL=${#K[@]}
pos=0 first=1 nprim=0 kstart=0 klen=0
while [ "$pos" -lt "$KL" ]; do
  b=${K[pos]}; [ $((b & 128)) -ne 0 ] || sigfail "the key file is not OpenPGP packets"
  if [ $((b & 64)) -ne 0 ]; then tag=$((b & 63)); [ $((pos + 1)) -lt "$KL" ] || sigfail "truncated key packet"; o=${K[pos+1]}
    if [ "$o" -lt 192 ]; then n=$o; h=2
    elif [ "$o" -lt 224 ]; then [ $((pos + 2)) -lt "$KL" ] || sigfail "truncated key packet"; n=$(( ((o - 192) << 8) + K[pos+2] + 192 )); h=3
    else [ "$o" -eq 255 ] || sigfail "partial lengths are not allowed"; [ $((pos + 5)) -lt "$KL" ] || sigfail "truncated key packet"
      n=$(( (K[pos+2] << 24) + (K[pos+3] << 16) + (K[pos+4] << 8) + K[pos+5] )); h=6; fi
  else tag=$(( (b >> 2) & 15 )); lt=$((b & 3)); [ "$lt" -ne 3 ] || sigfail "indeterminate length"
    k=$((1 << lt)); [ $((pos + k)) -lt "$KL" ] || sigfail "truncated key packet"; n=0
    for ((i = 1; i <= k; i++)); do n=$(( (n << 8) + K[pos+i] )); done; h=$((1 + k)); fi
  [ $((pos + h + n)) -le "$KL" ] || sigfail "truncated key packet"
  case $tag in
    6) nprim=$((nprim + 1)); [ "$first" = 1 ] || sigfail "the key file must hold exactly one primary key, first"
       kstart=$((pos + h)); klen=$n ;;
    5|7|14) sigfail "the key file holds a subkey or a secret key" ;;
    2|12|13) [ "$first" = 0 ] || sigfail "the key file must hold exactly one primary key, first" ;;
    *) sigfail "the key file holds an unexpected packet" ;;
  esac
  first=0; pos=$((pos + h + n))
done
[ "$nprim" = 1 ] || sigfail "the key file must hold exactly one primary key"
[ "$klen" -ge 15 ] && [ "${K[kstart]}" = 4 ] && [ "${K[kstart+5]}" = 19 ] && [ "${K[kstart+6]}" = 8 ] \
  && [ "${K[*]:kstart+7:8}" = "$P256_OID" ] || sigfail "not a v4 ECDSA P-256 key"
kf=$( { printf '\x99'; be "$klen" 2; slice "$P/ring.pgp" "$kstart" "$klen"; } | sha1sum ) || die "sha1sum failed"
kf=${kf%% *}; kf=${kf^^}
[ "$kf" = "$F" ] || sigfail "the key file's fingerprint $kf is not the authenticated $F"

# ---- 4. Rule O (profile section 8; release_tool.rule_o), on the bytes ----
octets "$P/archive.sig" B; L=${#B[@]}
[ "$L" -ge 2 ] && [ "$L" -le 1024 ] || sigfail "rule O: not one unarmored old-format signature packet"
case ${B[0]} in
  136) n=${B[1]}; h=2 ;;
  137) [ "$L" -ge 3 ] || sigfail "rule O: truncated"; n=$(( B[1]*256 + B[2] )); h=3; [ "$n" -gt 255 ] || sigfail "rule O: non-minimal length" ;;
  *) sigfail "rule O: not one unarmored old-format signature packet" ;;
esac
[ $((h + n)) -eq "$L" ] || sigfail "rule O: trailing bytes or a second signature"
[ "$n" -ge 10 ] || sigfail "rule O: truncated signature body"
[ "${B[*]:h:4}" = "4 0 19 8" ] || sigfail "rule O: not v4, type 0x00, ECDSA, SHA-256"
hl=$(( B[h+4]*256 + B[h+5] )); hs=$((h + 6)); u=$((hs + hl))
[ $((u + 2)) -le "$L" ] || sigfail "rule O: hashed area length"
subpackets B "$hs" "$u"; HASHED=("${SUBS[@]}")
ul=$(( B[u]*256 + B[u+1] )); [ $((u + 2 + ul + 2)) -le "$L" ] || sigfail "rule O: unhashed area length"
subpackets B $((u + 2)) $((u + 2 + ul))
pfx=$((u + 2 + ul)); p=$((pfx + 2))
mpi() { local q=$1 bits k top tb; [ $((q + 2)) -le "$L" ] || sigfail "rule O: MPI header"
  bits=$(( B[q]*256 + B[q+1] )); [ "$bits" -ge 1 ] && [ "$bits" -le 256 ] || sigfail "rule O: MPI size"
  k=$(( (bits + 7) / 8 )); [ $((q + 2 + k)) -le "$L" ] || sigfail "rule O: MPI past the end"
  top=${B[q+2]}; tb=0; while [ "$top" -gt 0 ]; do top=$((top >> 1)); tb=$((tb + 1)); done
  [ $(( tb + 8*(k-1) )) -eq "$bits" ] || sigfail "rule O: non-minimal MPI"
  MPI_HEX=$(hexat B $((q + 2)) "$k"); MPI_HEX=$(printf '%64s' "$MPI_HEX" | tr ' ' 0); MPI_END=$((q + 2 + k)); }
mpi "$p"; r=$MPI_HEX; mpi "$MPI_END"; s=$MPI_HEX
[ "$MPI_END" -eq "$L" ] || sigfail "rule O: trailing bytes in the signature body"
for x in "$r" "$s"; do [[ $x < $N_HEX ]] || sigfail "rule O: r or s out of range"; done   # >= 1: a minimal MPI is nonzero
ncre=0 nid=0 nfp=0 id= fp=
for e in "${HASHED[@]}"; do read -r t c off len <<<"$e"
  case $t in
    2) ncre=$((ncre + 1)); [ "$len" = 4 ] || sigfail "rule O: creation time" ;;
    16) nid=$((nid + 1)); [ "$len" = 8 ] || sigfail "rule O: issuer id"; id=$(hexat B "$off" 8) ;;
    33) nfp=$((nfp + 1)); [ "$len" = 21 ] && [ "${B[off]}" = 4 ] || sigfail "rule O: issuer fingerprint subpacket"; fp=$(hexat B $((off + 1)) 20) ;;
    3) sigfail "rule O: signature policy (expiry)" ;;
    *) [ "$c" = 0 ] || sigfail "rule O: unknown critical subpacket $t" ;;
  esac
done
[ "$ncre" = 1 ] || sigfail "rule O: creation time"
[ "$nid" -le 1 ] || sigfail "rule O: issuer id"; [ "$nfp" -le 1 ] || sigfail "rule O: issuer fingerprint subpacket"
[ -z "$id" ] || [ -z "$fp" ] || [ "$id" = "${fp:24}" ] || sigfail "rule O: issuer id and fingerprint disagree"
[ -z "$fp" ] || [ "$fp" = "$F" ] || sigfail "signed by $fp, not by the authenticated key $F"
# The left 16 bits of the signed hash (profile section 8): SHA-256(archive || hashed part || 04 FF || be32 length).
tl=$((6 + hl))
dg=$( { cat -- "$P/archive"; slice "$P/archive.sig" "$h" "$tl"; printf '\x04\xff'; be "$tl" 4; } | sha256sum ) \
  || die "sha256sum failed"
[ "${dg:0:4}" = "$(printf '%02x%02x' "${B[pfx]}" "${B[pfx+1]}")" ] || sigfail "rule O: the hash prefix does not match"

# ---- 5. R3: the qualified gpgv copy, a keyring holding only the authenticated key, over the private copy ----
"$GPGV" --homedir "$P/home" --keyring "$P/ring.pgp" "$P/archive.sig" "$P/archive" >/dev/null 2>&1 \
  || sigfail "gpgv refused the P-256 signature"

# ---- 6. R3a: exactly 29,792 bytes of SLH-DSA-SHA2-256s (pure, empty context) under the key hashing to SF ----
[ "$(stat -c %s -- "$P/archive.slhdsa.sig")" -eq "$SLH_LEN" ] || sigfail "the SLH-DSA signature is not exactly $SLH_LEN bytes"
[ "$(sha "$P/slh.pub.der")" = "$SF" ] || sigfail "the SLH-DSA key bytes do not hash to the authenticated fingerprint"
[ "$(stat -c %s -- "$P/slh.pub.der")" -eq 82 ] && [ "$(od -An -v -tx1 -N18 -- "$P/slh.pub.der" | tr -d ' \n')" = "$SLH_PREFIX" ] \
  || sigfail "the SLH-DSA key is not an SLH-DSA-SHA2-256s public key"
ores=$("$OPENSSL" pkeyutl -verify -pubin -keyform DER -inkey "$P/slh.pub.der" -rawin -in "$P/archive" \
        -sigfile "$P/archive.slhdsa.sig" 2>/dev/null) && [ "$ores" = "Signature Verified Successfully" ] \
  || sigfail "OpenSSL refused the SLH-DSA signature"

# ---- 7. The archive (release_tool.parse_archive): the whole stream, exact headers and delimiters; paths with no
#         empty, "." or ".." component, strictly sorted, none both a file and a directory; then RELEASE.json ----
octets "$P/archive" Z; ZL=${#Z[@]}
declare -A FILES=(); PARTS=(); pos=0 last=
while [ "$pos" -lt "$ZL" ]; do
  e=$pos; while [ "$e" -lt "$ZL" ] && [ "${Z[e]}" != 10 ] && [ $((e - pos)) -le 4096 ]; do e=$((e + 1)); done
  [ "$e" -lt "$ZL" ] && [ "${Z[e]}" = 10 ] || refuse "bad part header at byte $pos"
  for ((i = pos; i < e; i++)); do [ "${Z[i]}" -ge 32 ] && [ "${Z[i]}" -le 126 ] || refuse "bad part header at byte $pos"; done
  hdr=$(slice "$P/archive" "$pos" $((e - pos)))                    # printable ASCII only, so nothing is lost
  [[ $hdr =~ ^tessera-v1-part\ ([A-Za-z0-9._/-]+)\ (0|[1-9][0-9]{0,11})$ ]] || refuse "bad part header at byte $pos"
  path=${BASH_REMATCH[1]} len=${BASH_REMATCH[2]}
  case "/$path/" in *//*|*/./*|*/../*) refuse "bad path $path" ;; esac
  [ -z "$last" ] || [[ $path > $last ]] || refuse "paths not strictly sorted at $path"
  start=$((e + 1)); [ $((start + len)) -lt "$ZL" ] && [ "${Z[start+len]}" = 10 ] || refuse "bad part length $path"
  d=$path; while [[ $d == */* ]]; do d=${d%/*}; [ -z "${FILES[$d]:-}" ] || refuse "$d is both a file and a directory"; done
  FILES[$path]=1; PARTS+=("$path $start $len"); pos=$((start + len + 1)) last=$path
done
[ "${#PARTS[@]}" -gt 0 ] || refuse "empty archive"
part() { local e pp ps pl; for e in "${PARTS[@]}"; do read -r pp ps pl <<<"$e"
  [ "$pp" = "$1" ] && { slice "$P/archive" "$ps" "$pl"; return 0; }; done; return 1; }

# RELEASE.json: the closed canonical object (release_tool.check_bindings' key set), read as text. "parts" holds only
# path and hash strings (no braces), so replacing it leaves a flat object whose every key and value is then checked.
man=$(part RELEASE.json) || refuse "no RELEASE.json"
[[ $man =~ \"parts\":\{[^{}]*\} ]] || refuse "RELEASE.json: parts"
flat=${man/"${BASH_REMATCH[0]}"/\"parts\":\"\"}
[[ $flat =~ ^\{\"[a-z0-9_]+\":(\"[^\"\\]*\"|null)(,\"[a-z0-9_]+\":(\"[^\"\\]*\"|null))*\}$ ]] || refuse "RELEASE.json is not the closed canonical object"
declare -A M=(); keys=; rest=${flat#\{}
while [[ $rest =~ ^\"([a-z0-9_]+)\":(\"([^\"\\]*)\"|null)[,}](.*)$ ]]; do
  k=${BASH_REMATCH[1]}; [ -z "${M[$k]+x}" ] || refuse "RELEASE.json: duplicate key $k"
  if [ "${BASH_REMATCH[2]}" = null ]; then M[$k]=null; else M[$k]=s:${BASH_REMATCH[3]}; fi
  keys+="$k "; rest=${BASH_REMATCH[4]}
done
[ -z "$rest" ] || refuse "RELEASE.json is not the closed canonical object"
[ "$keys" = "catalog_sha256 format freeze_record_sha256 namespace parts profile release release_key_successor source_commit trust_config_sha256 trust_config_version " ] \
  || refuse "RELEASE.json: not the closed key set in canonical order"
[ "${M[format]}" = "s:tessera-v1-release/1" ] && [ "${M[profile]}" = "s:tessera-v1-strict" ] || refuse "RELEASE.json: format or profile"
[[ ${M[release]} =~ ^s:([1-9][0-9]*)$ ]] || refuse "RELEASE.json: release number"
[ "${BASH_REMATCH[1]}" != 1 ] || sigfail "release 1 is not accepted on the dual-signature path (A14.1(c))"
[ "${M[release_key_successor]}" = null ] || refuse "RELEASE.json: release_key_successor must be null from release 2 (A14.1(d))"
[ "${M[namespace]}" = "s:PRODUCTION" ] || refuse "RELEASE.json: not a PRODUCTION release"

# ---- 8. The private copy is unchanged; then ACCEPTED ----
[ "$(sha "$P/archive")" = "$H" ] || refuse "the private copy changed during the checks"
echo "ACCEPTED: both signatures verify over $H (P-256 $F, SLH-DSA $SF)"
[ -z "$out" ] && exit 0

# ---- 9. Optional: unpack the accepted private copy into a NEW directory. Nothing is executed. ----
mkdir -- "$out" 2>/dev/null || die "the output directory must not exist: $out"
for e in "${PARTS[@]}"; do read -r pp ps pl <<<"$e"
  mkdir -p -- "$out/$(dirname -- "$pp")" 2>/dev/null || refuse "cannot create the directory for $pp"
  [ ! -e "$out/$pp" ] && [ ! -L "$out/$pp" ] || refuse "$pp already exists"
  slice "$P/archive" "$ps" "$pl" > "$out/$pp" || refuse "cannot write $pp"
  [ "$(stat -c %s -- "$out/$pp")" -eq "$pl" ] || refuse "short write of $pp"
done
echo "UNPACKED into $out (nothing executed)"
