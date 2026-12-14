#!/usr/bin/env bash
# First acceptance of a dual-signed Tessera verifier release (release 2 and later), with independent tools only.
# Amendment 14, A14.2(2), last bullet: the relying party accepts release 2 with its own tools and the out-of-band
# fingerprints BEFORE running any code from the archive, applying the full R3 and R3a predicates. Nothing here comes
# from the archive. Needs only: bash, coreutils (od, sha256sum, stat, mktemp, cat), gpg (for --list-packets and key
# inspection, no keyring is touched), the pinned upstream GnuPG 2.4.4 gpgv, and OpenSSL 3.5 or later.
# Read it before running it: it is short on purpose, and its trust comes from your reading, not from where you got it.
#
# Usage:
#   first-accept.sh --archive A --sig A.sig --key RELEASE-KEY --slh-sig A.slhdsa.sig --slh-key SLH.pub.der \
#       --p256-fp FPR --p256-fp FPR [--p256-fp FPR ...] --slh-fp HEX --slh-fp HEX [--slh-fp HEX ...] \
#       [--gpgv PATH] [--gpgv-sha256 HEX] [--openssl PATH] [--out NEWDIR]
# Give each fingerprint once per channel you read it from (ORCID, Zenodo, the bootstrap record; at least two each).
# Exit: 0 ACCEPTED; 1 REFUSED (signature failures say RELEASE_SIG); 3 STOP (channels disagree); 2 usage or tool error.
set -uo pipefail
export LC_ALL=C
N_HEX=FFFFFFFF00000000FFFFFFFFFFFFFFFFBCE6FAADA7179E84F3B9CAC2FC632551   # the order of P-256
SLH_PREFIX=3050300b0609608648016503040318034100                       # DER SPKI prefix, SLH-DSA-SHA2-256s
SLH_LEN=29792

refuse() { echo "REFUSED: $*" >&2; exit 1; }
sigfail() { refuse "RELEASE_SIG: $*"; }
stop() { echo "STOP: $*" >&2; exit 3; }
die() { echo "ERROR: $*" >&2; exit 2; }

archive= sig= key= slhsig= slhkey= out= gpgv=gpgv gpgv_sha= openssl=openssl; p256=() slh=()
while [ $# -gt 0 ]; do
  [ $# -ge 2 ] || die "missing value for $1"
  case $1 in
    --archive) archive=$2 ;; --sig) sig=$2 ;; --key) key=$2 ;; --slh-sig) slhsig=$2 ;; --slh-key) slhkey=$2 ;;
    --p256-fp) p256+=("$2") ;; --slh-fp) slh+=("$2") ;; --gpgv) gpgv=$2 ;; --gpgv-sha256) gpgv_sha=$2 ;;
    --openssl) openssl=$2 ;; --out) out=$2 ;; *) die "unknown option $1" ;;
  esac; shift 2
done
for v in archive sig key slhsig slhkey; do [ -n "${!v}" ] || die "--${v/slh/slh-} is required"; done
[ ${#p256[@]} -ge 2 ] && [ ${#slh[@]} -ge 2 ] || die "give each fingerprint from at least two channels"
[ -z "$out" ] || [ ! -e "$out" ] || die "the output directory must not exist: $out"

# 1. The out-of-band fingerprints: every channel must agree, or stop (A14.2(2): disagreement stops acquisition).
F=$(printf '%s' "${p256[0]}" | tr -d ' ' | tr a-f A-F)
for x in "${p256[@]}"; do [[ $(printf '%s' "$x" | tr -d ' ' | tr a-f A-F) =~ ^[0-9A-F]{40}$ ]] || die "a P-256 fingerprint is not 40 hex digits"; done
for x in "${p256[@]}"; do [ "$(printf '%s' "$x" | tr -d ' ' | tr a-f A-F)" = "$F" ] || stop "P-256 fingerprints disagree across channels"; done
SF=$(printf '%s' "${slh[0]}" | tr A-F a-f)
for x in "${slh[@]}"; do [[ $(printf '%s' "$x" | tr A-F a-f) =~ ^[0-9a-f]{64}$ ]] || die "an SLH-DSA fingerprint is not 64 hex digits"; done
for x in "${slh[@]}"; do [ "$(printf '%s' "$x" | tr A-F a-f)" = "$SF" ] || stop "SLH-DSA fingerprints disagree across channels"; done

# 2. The tools: the pinned gpgv (optionally by the hash of the binary you qualified), OpenSSL 3.5 or later.
gpgv=$(command -v "$gpgv") || die "gpgv not found"
[ "$("$gpgv" --version 2>/dev/null | head -n1)" = "gpgv (GnuPG) 2.4.4" ] || die "gpgv is not the pinned upstream 2.4.4"
[ -z "$gpgv_sha" ] || [ "$(sha256sum < "$gpgv" | cut -d' ' -f1)" = "$gpgv_sha" ] || die "gpgv's SHA-256 is not the qualified binary's"
openssl=$(command -v "$openssl") || die "openssl not found"
ov=$("$openssl" version 2>/dev/null) || die "openssl does not run"
[[ $ov =~ ^OpenSSL\ ([0-9]+)\.([0-9]+)\. ]] && { [ "${BASH_REMATCH[1]}" -gt 3 ] || { [ "${BASH_REMATCH[1]}" -eq 3 ] && [ "${BASH_REMATCH[2]}" -ge 5 ]; }; } \
  || die "openssl is not 3.5 or later: $ov"
command -v gpg >/dev/null || die "gpg (for --list-packets) not found"

# 3. One private copy of everything, written once into a directory only you can write. Nothing is re-read from the
#    download paths after this point.
umask 077
P=$(mktemp -d) || die "mktemp failed"; trap 'rm -rf "$P"' EXIT
cat -- "$archive" > "$P/archive" 2>/dev/null || sigfail "the archive is missing or unreadable"
cat -- "$sig" > "$P/archive.sig" 2>/dev/null || sigfail "the OpenPGP signature is missing or unreadable"
cat -- "$slhsig" > "$P/archive.slhdsa.sig" 2>/dev/null || sigfail "the SLH-DSA signature is missing or unreadable"
cat -- "$key" > "$P/release-key" 2>/dev/null || sigfail "the release key file is missing or unreadable"
cat -- "$slhkey" > "$P/slh.pub.der" 2>/dev/null || sigfail "the SLH-DSA key file is missing or unreadable"
H=$(sha256sum < "$P/archive" | cut -d' ' -f1)
echo "archive SHA-256 (private copy): $H"
GH="gpg --homedir $P/gnupg --batch --no-tty --quiet"; mkdir -m 700 "$P/gnupg"

# 4. The P-256 release key: exactly one v4 ECDSA P-256 primary key, no subkeys, no secret key, fingerprint F.
kp=$($GH --list-packets "$P/release-key" 2>/dev/null) || sigfail "the release key file does not parse"
[ "$(grep -c '^:public key packet:' <<<"$kp")" = 1 ] || sigfail "the key file must hold exactly one primary key"
grep -qE '^:(public sub key|secret key|secret sub key) packet:' <<<"$kp" && sigfail "the key file holds a subkey or a secret key"
grep -E '^# off=' <<<"$kp" | grep -vqE ' tag=(2|6|12|13) ' && sigfail "the key file holds an unexpected packet"
grep -A1 '^:public key packet:' <<<"$kp" | grep -qE '^\s+version 4, algo 19,' || sigfail "not a v4 ECDSA key"
grep -A2 '^:public key packet:' <<<"$kp" | grep -q ' nistp256 (1.2.840.10045.3.1.7)' || sigfail "not a P-256 key"
kf=$($GH --with-colons --import-options show-only --import "$P/release-key" 2>/dev/null | awk -F: '$1=="fpr"{print $10; exit}')
[ "$kf" = "$F" ] || sigfail "the key file's fingerprint $kf is not the authenticated $F"

# 5. Rule O (profile section 8): exactly one unarmored, old-format, minimal-length v4 signature packet, type 0x00,
#    ECDSA, SHA-256; creation time exactly once; no expiry; no unknown critical subpacket; issuer (if named) is F;
#    two minimal MPIs with 1 <= r, s < n; nothing after them.
mapfile -t B < <(od -An -v -tu1 "$P/archive.sig" | tr -s ' ' '\n' | sed '/^$/d')
L=${#B[@]}
[ "$L" -ge 2 ] && [ "$L" -le 1024 ] || sigfail "rule O: signature size"
case ${B[0]} in
  136) n=${B[1]}; h=2 ;;                                        # 0x88: one-octet length
  137) n=$(( B[1]*256 + B[2] )); h=3; [ "$n" -gt 255 ] || sigfail "rule O: non-minimal length" ;;   # 0x89
  *) sigfail "rule O: not one unarmored old-format signature packet" ;;
esac
[ $((h + n)) -eq "$L" ] || sigfail "rule O: trailing bytes or a second signature"
[ "${B[h]} ${B[h+1]} ${B[h+2]} ${B[h+3]}" = "4 0 19 8" ] || sigfail "rule O: not v4, type 0x00, ECDSA, SHA-256"
hl=$(( B[h+4]*256 + B[h+5] )); u=$(( h + 6 + hl )); [ $((u + 2)) -le "$L" ] || sigfail "rule O: hashed area length"
ul=$(( B[u]*256 + B[u+1] )); p=$(( u + 2 + ul + 2 )); [ "$p" -le "$L" ] || sigfail "rule O: unhashed area length"
mpi() {  # MPI at offset $1 -> sets MPI_HEX and MPI_END; refuses unless 1..256 bits, minimal, and inside the packet
  local q=$1 bits k top tb i; [ $((q + 2)) -le "$L" ] || sigfail "rule O: MPI header"
  bits=$(( B[q]*256 + B[q+1] )); [ "$bits" -ge 1 ] && [ "$bits" -le 256 ] || sigfail "rule O: MPI size"
  k=$(( (bits + 7) / 8 )); [ $((q + 2 + k)) -le "$L" ] || sigfail "rule O: MPI past the end"
  top=${B[q+2]}; tb=0; while [ "$top" -gt 0 ]; do top=$((top >> 1)); tb=$((tb + 1)); done
  [ $(( tb + 8*(k-1) )) -eq "$bits" ] || sigfail "rule O: non-minimal MPI"
  MPI_HEX=; for ((i = q + 2; i < q + 2 + k; i++)); do MPI_HEX+=$(printf '%02X' "${B[i]}"); done
  MPI_HEX=$(printf '%64s' "$MPI_HEX" | tr ' ' 0); MPI_END=$(( q + 2 + k ))
}
mpi "$p"; r=$MPI_HEX; mpi "$MPI_END"; s=$MPI_HEX
[ "$MPI_END" -eq "$L" ] || sigfail "rule O: trailing bytes in the signature body"
for v in "$r" "$s"; do [[ $v < $N_HEX ]] || sigfail "rule O: r or s out of range"; done   # nonzero: minimal MPI of >= 1 bit
lp=$($GH --list-packets "$P/archive.sig" 2>&1 | grep -v '^gpg: enabled compatibility') || sigfail "rule O: gpg cannot parse the signature"
[ "$($GH --list-packets --verbose "$P/archive.sig" 2>/dev/null | grep -c '^# off=')" = 1 ] || sigfail "rule O: not exactly one packet"
grep -qE '^\s+version 4, created [0-9]+, md5len 0, sigclass 0x00$' <<<"$lp" || sigfail "rule O: not a v4 type 0x00 signature"
grep -qE '^\s+digest algo 8,' <<<"$lp" || sigfail "rule O: not SHA-256"
[ "$(grep -cE '^\s+(critical )?hashed subpkt 2 len 4 ' <<<"$lp")" = 1 ] || sigfail "rule O: creation time"
grep -qE '^\s+(critical )?hashed subpkt 3 ' <<<"$lp" && sigfail "rule O: signature policy (expiry)"
grep -E '^\s+critical hashed subpkt ' <<<"$lp" | grep -vqE 'subpkt (2|16|33) ' && sigfail "rule O: unknown critical subpacket"
n16=$(grep -cE '^\s+(critical )?hashed subpkt 16 ' <<<"$lp")
[ "$n16" -le 1 ] || sigfail "rule O: issuer id"
[ "$n16" = 0 ] || grep -qE '^\s+(critical )?hashed subpkt 16 len 8 ' <<<"$lp" || sigfail "rule O: issuer id"
fp33=$(grep -cE '^\s+(critical )?hashed subpkt 33 ' <<<"$lp")
[ "$fp33" -le 1 ] || sigfail "rule O: issuer fingerprint subpacket"
if [ "$fp33" = 1 ]; then
  grep -E '^\s+(critical )?hashed subpkt 33 len 21 \(issuer fpr v4 [0-9A-F]{40}\)' <<<"$lp" >/dev/null || sigfail "rule O: issuer fingerprint subpacket"
  iss=$(grep -oE 'issuer fpr v4 [0-9A-F]{40}' <<<"$lp" | head -n1 | awk '{print $4}')
  [ "$iss" = "$F" ] || sigfail "signed by $iss, not by the authenticated key $F"
  id16=$(grep -oE 'hashed subpkt 16 len 8 \(issuer key ID [0-9A-F]{16}\)' <<<"$lp" | grep -oE '[0-9A-F]{16}' || true)
  [ -z "$id16" ] || [ "$id16" = "${F:24}" ] || sigfail "rule O: issuer id and fingerprint disagree"
fi

# 6. R3: the pinned gpgv, with a keyring holding only the authenticated key, over the private copy.
if [ "$(od -An -N1 -tu1 "$P/release-key" | tr -d ' ')" -ge 128 ]; then cp "$P/release-key" "$P/ring.pgp"   # binary
else $GH --dearmor < "$P/release-key" > "$P/ring.pgp" 2>/dev/null || sigfail "the release key does not dearmor"; fi
"$gpgv" --homedir "$P/gnupg" --keyring "$P/ring.pgp" "$P/archive.sig" "$P/archive" >/dev/null 2>&1 \
  || sigfail "gpgv refused the P-256 signature"

# 7. R3a: exactly 29,792 bytes of SLH-DSA-SHA2-256s (pure, empty context) under the key whose DER SPKI hashes to SF.
[ "$(stat -c %s "$P/archive.slhdsa.sig")" -eq "$SLH_LEN" ] || sigfail "the SLH-DSA signature is not exactly $SLH_LEN bytes"
[ "$(sha256sum < "$P/slh.pub.der" | cut -d' ' -f1)" = "$SF" ] || sigfail "the SLH-DSA key bytes do not hash to the authenticated fingerprint"
[ "$(stat -c %s "$P/slh.pub.der")" -eq 82 ] && [ "$(od -An -v -tx1 -N18 "$P/slh.pub.der" | tr -d ' \n')" = "$SLH_PREFIX" ] \
  || sigfail "the SLH-DSA key is not an SLH-DSA-SHA2-256s public key"
ores=$("$openssl" pkeyutl -verify -pubin -keyform DER -inkey "$P/slh.pub.der" -rawin -in "$P/archive" \
        -sigfile "$P/archive.slhdsa.sig" 2>/dev/null); orc=$?
[ "$orc" -eq 0 ] && grep -q '^Signature Verified Successfully$' <<<"$ores" || sigfail "OpenSSL refused the SLH-DSA signature"

# The archive format: parts in strictly sorted order, each "tessera-v1-part <path> <len>\n" <len bytes> "\n".
# walk_parts DIR unpacks every part into DIR; walk_parts "" NAME prints that one part to stdout.
walk_parts() {
  local dest=$1 want=${2:-} pos=0 size last= hdr path len start
  size=$(stat -c %s "$P/archive")
  while [ "$pos" -lt "$size" ]; do
    hdr=$(tail -c +$((pos + 1)) "$P/archive" | head -c 600 | head -n1)
    [[ $hdr =~ ^tessera-v1-part\ ([A-Za-z0-9._/-]+)\ (0|[1-9][0-9]*)$ ]] || refuse "bad part header at byte $pos"
    path=${BASH_REMATCH[1]} len=${BASH_REMATCH[2]}
    case "/$path/" in */../*|*/./*|//*) refuse "bad path $path" ;; esac
    [ -z "$last" ] || [[ $path > $last ]] || refuse "paths not strictly sorted at $path"
    start=$(( pos + ${#hdr} + 1 )); [ $((start + len + 1)) -le "$size" ] || refuse "bad part length $path"
    [ "$(tail -c +$((start + len + 1)) "$P/archive" | head -c1 | od -An -tu1 | tr -d ' ')" = 10 ] || refuse "bad part length $path"
    if [ -n "$dest" ]; then
      mkdir -p -- "$dest/$(dirname -- "$path")"; tail -c +$((start + 1)) "$P/archive" | head -c "$len" > "$dest/$path"
    elif [ "$path" = "$want" ]; then
      tail -c +$((start + 1)) "$P/archive" | head -c "$len"; return 0
    fi
    pos=$(( start + len + 1 )) last=$path
  done
  [ -n "$dest" ] || refuse "no $want in the archive"
}

# 7a. Not release 1, which is accepted only under its own procedure (A14.1(c)); release 2 names no successor key
#     (A14.1(d)); a PRODUCTION release. RELEASE.json is canonical JSON (RFC 8785), so each key appears once, unspaced.
man=$(walk_parts "" RELEASE.json) || exit 1
rel=$(grep -oE '"release":"[0-9]+"' <<<"$man")
[ "$(grep -c . <<<"$rel")" = 1 ] || refuse "RELEASE.json: no single release number"
[ "$rel" != '"release":"1"' ] || sigfail "release 1 is not accepted on the dual-signature path (A14.1(c))"
grep -q '"release_key_successor":null' <<<"$man" || refuse "RELEASE.json: release_key_successor must be null from release 2 (A14.1(d))"
grep -q '"namespace":"PRODUCTION"' <<<"$man" || refuse "RELEASE.json: not a PRODUCTION release"

# 8. Both signatures hold over the private copy. Its hash is compared again before anything is unpacked.
[ "$(sha256sum < "$P/archive" | cut -d' ' -f1)" = "$H" ] || refuse "the private copy changed during the checks"
echo "ACCEPTED: both signatures verify over $H (P-256 $F, SLH-DSA $SF)"
[ -z "$out" ] && exit 0

# 9. Optional: unpack the accepted private copy into a NEW directory. Nothing is executed. The release tool inside
#    is trusted from here on only because this archive passed.
mkdir -- "$out" 2>/dev/null || die "the output directory must not exist: $out"
walk_parts "$out"
echo "UNPACKED into $out (nothing executed)"
