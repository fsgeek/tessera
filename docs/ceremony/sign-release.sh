#!/usr/bin/env bash
# Release 2 signing session, offline on Tails (Amendment 14). Read it before running it: your reading, not its
# checksum, is what protects you against a bad script. Release 1's version is at commit 88c0b4ff.
#
# Part 1 (networked Tails, from the clone):  bash docs/ceremony/sign-release.sh platform RELEASE_TOOL
# Part 2 (offline Tails, typed by hand), one step per line, in this order:
#   bash /tmp/s.sh start sign            (the dry run types: start dryrun)
#   bash /tmp/s.sh keygen SLH            bash /tmp/s.sh copy SLH-1      bash /tmp/s.sh copy SLH-2
#   bash /tmp/s.sh restore SLH-1         bash /tmp/s.sh restore SLH-2
#   bash /tmp/s.sh keygen NEXT           bash /tmp/s.sh copy NEXT-1     bash /tmp/s.sh copy NEXT-2
#   bash /tmp/s.sh restore NEXT-1        bash /tmp/s.sh restore NEXT-2
#   bash /tmp/s.sh statement             bash /tmp/s.sh sign            bash /tmp/s.sh out
#   bash /tmp/s.sh status                (any time: what has been done)
#
# Keys. YubiKey B: the P-256 release key CADC...035E (serial 39975596). SLH key: the new SLH-DSA-SHA2-256s release
# key (second leg, A14 R3a). NEXT key: the pre-committed next SLH-DSA release key; only its fingerprint leaves.
# A key's fingerprint is the lowercase hex SHA-256 of its DER SubjectPublicKeyInfo (A14 R5a).
# Where secrets live. Each private key exists in this session's RAM (/tmp, tmpfs) and on two LUKS2 sticks of its
# own (SLH-1, SLH-2; NEXT-1, NEXT-2), nowhere else. NEXT leaves RAM after its second restore test; SLH after
# signing, before OUT is inserted. OUT receives public files only, and the script refuses any file holding
# "PRIVATE KEY". A14.2 item 5: while the SLH key is in RAM, this host can read it, and while YubiKey B is inserted
# and unlocked it can have the card sign bytes of its choosing. A compromised host could therefore take both
# signatures at one sitting. Accepted for V1; mitigated by the live boot and the offline session, not eliminated.
# Dry run (start dryrun): the same steps with throwaway keys. Every stick label starts DRY- and every file written
# to DRY-OUT starts DRYRUN-; a throwaway P-256 key made in memory replaces YubiKey B.
set -u
export LC_ALL=C LANG=C
umask 077
REL_FPR=CADC96CF002355F8E83FE97FAFF80961D825035E
REL_SERIAL=39975596
NAME=tessera-verifier-v1-2.parts
ALG=SLH-DSA-SHA2-256s
SLH_LEN=29792
SPKI_PREFIX=3050300b0609608648016503040318034100
M=/media/amnesia
W=/tmp/rel
STATE=$W/state
INFILES="$NAME release_tool.py release.pub.asc reanchor.txt"

fail() { printf '\n==> FAIL: %s\n    Nothing has left this session. [PHOTO] this screen.\n\n' "$*"; exit 1; }
quarantine() { printf '\n==> FAIL: %s\n==> OUT IS QUARANTINED: write QUARANTINE on it; nothing on it is used.\n\n' "$*"
               exit 1; }
pass() { printf '\n==> PASS: %s\n\n' "$*"; exit 0; }
say()  { printf '\n%s\n' "$*"; }
ask()  { printf '\n%s Type yes: ' "$1"; read -r ok; [ "$ok" = yes ] || fail "not confirmed"; }
g8()   { printf '%s' "$1" | sed 's/.\{8\}/& /g; s/ $//'; }
sha()  { sha256sum "$1" | cut -d' ' -f1; }
var()  { printf '%s' "$1" | tr -- '-' '_'; }
tails_version() { head -1 /etc/amnesia/version 2>/dev/null || echo "not Tails"; }
mounted_at() { [ "$(findmnt -n -o TARGET --target "$1" 2>/dev/null)" = "$1" ]; }
mount_id() { awk -v t="$1" '$5==t{print $1}' /proc/self/mountinfo | tail -1; }
disk_of() { lsblk -nrso NAME,TYPE "$1" 2>/dev/null | awk '$2=="disk"{print $1; exit}'; }
vol() { lsblk -ndo LABEL,UUID,FSTYPE "$(findmnt -n -o SOURCE --target "$1")" 2>/dev/null; }
vol_uuid() { lsblk -ndo UUID "$(findmnt -n -o SOURCE --target "$1")" 2>/dev/null; }
# The LUKS UUID of the encrypted stick mounted at $1 (the first non-crypt device under its mapper).
luks_uuid() { lsblk -nrso NAME,TYPE,UUID "$(findmnt -n -o SOURCE --target "$1")" | awk '$2!="crypt"{print $3; exit}'; }
is_crypt() { [ "$(lsblk -ndo TYPE "$(findmnt -n -o SOURCE --target "$1")")" = crypt ]; }
luks_status() { sudo cryptsetup status "$(findmnt -n -o SOURCE --target "$1")"; }
rt() { python3 -I -B - "$W/release_tool.py" "$@"; }   # runs a heredoc with release_tool imported as rt

save() {
  local k
  { for k in MODE T0 INPUT_UUID ARCH_SHA SLH_FP NEXT_FP STMT_SHA SIGNER SIGNED OUTDONE \
             C_SLH_1 C_SLH_2 C_NEXT_1 C_NEXT_2 MID_SLH_1 MID_SLH_2 MID_NEXT_1 MID_NEXT_2 \
             R_SLH_1 R_SLH_2 R_NEXT_1 R_NEXT_2; do printf '%s=%q\n' "$k" "${!k:-}"; done; } > "$STATE.new" \
    && mv "$STATE.new" "$STATE" || fail "could not save state to $STATE"
}
load() {
  [ -f "$STATE" ] || fail "no session: run 'start' first"
  . "$STATE"; paths; session_checks
  export GNUPGHOME=$W/gnupg
}
paths() {
  if [ "$MODE" = dryrun ]; then P=DRY-; F=DRYRUN-; IN=$M/DRY-INPUT; OUT=$M/DRY-OUT
  else P=; F=; IN=$M/INPUT; OUT=$M/OUT; fi
}
session_checks() {
  local i src d
  for i in /sys/class/net/*; do
    [ -e "$i/device" ] || continue
    [ "$(cat "$i/operstate")" = down ] || fail "network interface $(basename "$i") is not down: Offline Mode?"
  done
  [ -z "$(ip route show default)$(ip -6 route show default)" ] || fail "a default route exists"
  [ "$(awk 'NR>1 && $1 !~ /^\/dev\/zram/' /proc/swaps | wc -l)" -eq 0 ] || fail "non-zram swap is active"
  for src in $(findmnt -rn -o SOURCE | sed 's/\[.*//' | grep '^/dev/' | sort -u); do
    d=$(disk_of "$src"); [ -n "$d" ] || continue
    [ "$(lsblk -ndo TRAN "/dev/$d")" = usb ] || fail "$src is mounted and is not a USB stick (internal disk?)"
  done
  [ ! -e "$W" ] || [ "$(findmnt -n -o FSTYPE --target "$W")" = tmpfs ] || fail "$W is not in memory"
}
need_key_label() {   # $1 as typed (SLH-1 ...) -> K (SLH|NEXT), L (label on the stick), X (state suffix)
  case "${1:-}" in SLH-1|SLH-2) K=SLH;; NEXT-1|NEXT-2) K=NEXT;; *) fail "say SLH-1, SLH-2, NEXT-1 or NEXT-2";; esac
  L=$P$1; X=$(var "$1"); D=$M/$L
}
# The fingerprint of an SLH-DSA-SHA2-256s DER public key file; returns 1 if it is not one (callers then fail).
fp_of() { local h; h=$(od -An -v -tx1 "$1" | tr -d ' \n'); [ "${#h}" -eq 164 ] && [ "${h#"$SPKI_PREFIX"}" != "$h" ] \
            && sha "$1"; }
slh_sign()   { openssl pkeyutl -sign -rawin -inkey "$1" -in "$2" -out "$3" || fail "SLH-DSA signing failed"; }
slh_verify() { openssl pkeyutl -verify -pubin -keyform DER -inkey "$1" -rawin -in "$2" -sigfile "$3"; }

# ---- platform: the image's tools (Part 1 on the networked boot; again inside 'start') ----
platform_checks() {   # $1: release_tool.py to take the OpenSSL known-answer check from
  local t v
  echo "  Tails:   $(tails_version)"
  echo "  kernel:  $(uname -r)"
  echo "  python:  $(python3 --version 2>&1)"
  echo "  gpg:     $(gpg --version | head -1)"
  echo "  gpgv:    $(command -v gpgv || echo 'none (expected on Tails; the qualified gpgv runs on the NUC)')"
  v=$(openssl version) || fail "openssl does not run"; echo "  openssl: $v"
  timeout 10 head -c 1 /dev/random > /dev/null || fail "the kernel's random generator is not ready (10 s)"
  echo "  random:  the kernel's generator is ready"
  openssl list -signature-algorithms | grep -q "$ALG" || fail "this OpenSSL has no $ALG"
  python3 -I -B - "$1" <<'EOF' || fail "OpenSSL failed the release tool's SLH-DSA check (needs 3.5 or later)"
import importlib.util, sys
s = importlib.util.spec_from_file_location('rt', sys.argv[1]); rt = importlib.util.module_from_spec(s); s.loader.exec_module(rt)
rt.qualify_openssl('openssl'); print('  openssl: 3.5 or later; the built-in SLH-DSA-SHA2-256s signature verifies, a changed one is refused')
EOF
  t=$(mktemp -d /tmp/plat.XXXXXX) || fail "mktemp"
  openssl genpkey -algorithm "$ALG" -out "$t/k.pem" 2>/dev/null && openssl pkey -in "$t/k.pem" -pubout -outform DER -out "$t/k.der" \
    && echo test > "$t/m" && slh_sign "$t/k.pem" "$t/m" "$t/m.sig" && [ "$(wc -c < "$t/m.sig")" -eq $SLH_LEN ] \
    && [ "$(slh_verify "$t/k.der" "$t/m" "$t/m.sig")" = "Signature Verified Successfully" ] \
    || { rm -rf "$t"; fail "a throwaway $ALG key could not generate, sign ($SLH_LEN bytes) and verify"; }
  echo x >> "$t/m"; slh_verify "$t/k.der" "$t/m" "$t/m.sig" >/dev/null 2>&1 && { rm -rf "$t"; fail "a changed message verified"; }
  rm -rf "$t"
  echo "  $ALG: a throwaway key generated, signed ($SLH_LEN bytes), verified, refused a changed message; destroyed"
}
step_platform() {
  [ -s "${1:-}" ] || fail "say: platform PATH-TO-release_tool.py"
  say "Platform check (nothing is kept):"; platform_checks "$1"
  pass "platform. Compare the Tails line with your sheet."
}

# ---- start: INPUT into memory, checks, INPUT out ----
step_start() {
  case "${1:-}" in sign|dryrun) MODE=$1;; *) fail "say: start sign   (the dry run: start dryrun)";; esac
  [ -e "$W" ] && fail "$W exists: this is not a fresh session; shut down and start again"
  paths; session_checks
  mounted_at "$IN" || fail "$IN is not mounted: open the stick named ${IN##*/} in Files"
  for f in $INFILES; do [ -s "$IN/$f" ] || fail "${IN##*/} must hold $INFILES"; done
  INPUT_UUID=$(vol_uuid "$IN"); [ -n "$INPUT_UUID" ] || fail "cannot read ${IN##*/}'s UUID"
  mkdir "$W" && chmod 700 "$W" || fail "mkdir $W"
  [ "$(findmnt -n -o FSTYPE --target "$W")" = tmpfs ] || fail "/tmp is not in memory"
  for f in $INFILES; do cp "$IN/$f" "$W/$f" && chmod 400 "$W/$f" || fail "copy $f from ${IN##*/}"; done
  mkdir -m 700 "$W/gnupg"; export GNUPGHOME=$W/gnupg
  T0=$(date -u +%Y-%m-%dT%H:%M:%SZ); save
  say "1. The files now in memory. Compare each with the value printed at this step on your sheet:"
  for f in $INFILES; do printf '  %s\n    %s\n' "$f" "$(g8 "$(sha "$W/$f")")"; done
  ask "Every value equals the sheet's?"
  say "2. The stick:"; echo "  ${IN##*/}: $(vol "$IN")"
  ask "Its UUID is the one you wrote in Part 1?"
  say "Eject ${IN##*/} in Files and remove it now. Then press Enter."; read -r _
  mounted_at "$IN" && fail "${IN##*/} is still mounted: eject it, shut down, start again"
  say "3. The archive (read only; nothing in it is run):"
  rt "$W/$NAME" <<'EOF' || fail "the archive is not PRODUCTION release 2 with no successor: DO NOT SIGN"
import importlib.util, sys
s = importlib.util.spec_from_file_location('rt', sys.argv[1]); rt = importlib.util.module_from_spec(s); s.loader.exec_module(rt)
d = open(sys.argv[2], 'rb').read(); m, _, _ = rt.check_bindings(rt.parse_archive(d))
assert m['namespace'] == 'PRODUCTION' and m['release'] == '2' and m['release_key_successor'] is None, m['release']
print('  INSPECT PASS: PRODUCTION release 2, %d parts, successor None, R2 bindings hold.' % (len(m['parts']) + 1))
EOF
  say "4. The P-256 release key file:"
  rt "$W/release.pub.asc" "$REL_FPR" <<'EOF' || fail "release.pub.asc is not exactly the key CADC...035E"
import importlib.util, sys
s = importlib.util.spec_from_file_location('rt', sys.argv[1]); rt = importlib.util.module_from_spec(s); s.loader.exec_module(rt)
rt.release_key(sys.argv[2], sys.argv[3]); print('  key file holds exactly the key', rt.groups(sys.argv[3]))
EOF
  say "5. The re-anchoring statement template:"
  python3 -I -B - "$W/reanchor.txt" <<'EOF' || fail "reanchor.txt is not a valid template"
import sys
t = open(sys.argv[1], 'rb').read()
assert t.endswith(b'\n') and all(c == 10 or 32 <= c < 127 for c in t) and len(t) < 8192, 'ASCII lines, LF, < 8 KiB'
for p in (b'@KIND@', b'@SLH@', b'@NEXT@'):
    assert t.count(p) == 1, p
assert b'<FILL' not in t, 'a value is still to be filled in'
print('  ASCII, %d lines, each of @KIND@ @SLH@ @NEXT@ exactly once' % t.count(b'\n'))
EOF
  say "6. Platform:"; platform_checks "$W/release_tool.py"
  ARCH_SHA=$(sha "$W/$NAME"); save
  pass "start ($MODE). Archive $(g8 "$ARCH_SHA")"
}

# ---- keys ----
step_keygen() {
  load; K=${1:-}
  case "$K" in
    SLH)  [ -z "$SLH_FP" ] || fail "the SLH key was already generated in this session";;
    NEXT) [ -z "$NEXT_FP" ] || fail "the NEXT key was already generated in this session"
          [ -n "$R_SLH_1" ] && [ -n "$R_SLH_2" ] || fail "restore SLH-1 and SLH-2 first";;
    *) fail "say: keygen SLH   or: keygen NEXT";;
  esac
  [ -n "$ARCH_SHA" ] || fail "run start first"
  say "Generating the $K key ($ALG) in memory:"
  openssl genpkey -algorithm "$ALG" -out "$W/$K.key.pem" || fail "key generation"
  openssl pkey -in "$W/$K.key.pem" -pubout -outform DER -out "$W/$K.pub.der" || fail "public key"
  fp=$(fp_of "$W/$K.pub.der") || fail "the new public key is not an $ALG key"
  echo "$K key self-test" > "$W/$K.t"; slh_sign "$W/$K.key.pem" "$W/$K.t" "$W/$K.t.sig"
  [ "$(slh_verify "$W/$K.pub.der" "$W/$K.t" "$W/$K.t.sig")" = "Signature Verified Successfully" ] \
    && [ "$(wc -c < "$W/$K.t.sig")" -eq $SLH_LEN ] || fail "the new key's self-test failed"
  rm -f "$W/$K.t" "$W/$K.t.sig"
  if [ "$K" = SLH ]; then SLH_FP=$fp; else NEXT_FP=$fp; fi; save
  say "$K key fingerprint, SHA-256 of its DER public key ([PHOTO]; write the first and last 8 on the sheet):"
  echo "  $(g8 "$fp")"
  pass "keygen $K. Next: copy ${K}-1"
}

step_copy() {
  load; need_key_label "${1:-}"
  [ -s "$W/$K.key.pem" ] || fail "no $K key in memory: run 'keygen $K' first"
  c=C_$X; [ -z "${!c}" ] || fail "$L was already written in this session"
  mounted_at "$D" || fail "$D is not mounted. In Disks: Format Disk, then +, Ext4, Password protect volume (LUKS), name $L"
  is_crypt "$D" || fail "$L is not an encrypted (LUKS) volume"
  say "LUKS ([PHOTO]; sudo asks the administration password):"
  st=$(luks_status "$D") || fail "cryptsetup status"
  echo "$st" | grep -E ' type:| cipher:| device:'
  echo "$st" | grep -q 'type: *LUKS2' || fail "$L is not LUKS2"
  u=$(luks_uuid "$D"); [ -n "$u" ] || fail "cannot read $L's LUKS UUID"
  [ -z "$(ls -A "$D" | grep -vx lost+found)" ] || fail "$L is not empty: format it again"
  cp "$W/$K.key.pem" "$D/key.pem" && cp "$W/$K.pub.der" "$D/key.pub.der" || fail "could not write to $L"
  fp=$([ "$K" = SLH ] && echo "$SLH_FP" || echo "$NEXT_FP")
  printf 'Tessera %s key (%s), written %s\nfingerprint (SHA-256 of key.pub.der) %s\n' \
    "$K" "$ALG" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$fp" > "$D/fingerprint.txt" || fail "write fingerprint.txt"
  sync || fail "sync"
  cmp -s "$D/key.pem" "$W/$K.key.pem" && cmp -s "$D/key.pub.der" "$W/$K.pub.der" || fail "$L does not read back equal"
  printf -v "$c" '%s' "$u"; printf -v "MID_$X" '%s' "$(mount_id "$D")"; save
  ls -l "$D"
  echo "  $L LUKS UUID: $u"
  pass "copy $L. Eject $L in Files and remove it."
}

step_restore() {
  load; need_key_label "${1:-}"
  c=C_$X; m=MID_$X; r=R_$X
  [ -n "${!c}" ] || fail "$L has not been written in this session: run 'copy ${L#"$P"}' first"
  [ -z "${!r}" ] || fail "$L has already passed its restore test"
  mounted_at "$D" || fail "$D is not mounted: insert it and unlock it in Files (its passphrase)"
  is_crypt "$D" || fail "$L is not a LUKS volume"
  [ "$(luks_uuid "$D")" = "${!c}" ] || fail "this is not the stick written as $L (LUKS UUID differs)"
  [ "$(mount_id "$D")" != "${!m}" ] || fail "$L has not been ejected since it was written: eject it, then unlock it again"
  want=$([ "$K" = SLH ] && echo "$SLH_FP" || echo "$NEXT_FP")
  T=$(mktemp -d "$W/restore.XXXXXX") || fail "mktemp"
  cp "$D/key.pem" "$T/key.pem" || fail "read key.pem from $L"
  openssl pkey -in "$T/key.pem" -pubout -outform DER -out "$T/pub.der" 2>/dev/null || fail "$L's key.pem does not load"
  got=$(fp_of "$T/pub.der") || fail "$L's key is not an $ALG key"
  [ "$got" = "$want" ] && [ "$(sha "$D/key.pub.der")" = "$want" ] || fail "$L does not reproduce the $K fingerprint"
  echo "restore test $L $(date -u +%Y-%m-%dT%H:%M:%SZ)" > "$T/m"
  slh_sign "$T/key.pem" "$T/m" "$T/m.sig"
  v=$(slh_verify "$T/pub.der" "$T/m" "$T/m.sig")
  [ "$v" = "Signature Verified Successfully" ] && [ "$(wc -c < "$T/m.sig")" -eq $SLH_LEN ] || fail "test signature"
  rm -rf "$T"
  printf -v "$r" 1; save
  say "Restored from $L ([PHOTO]):"
  echo "  fingerprint $(g8 "$got")"
  echo "  test signature: $SLH_LEN bytes, openssl: $v"
  if [ "$K" = NEXT ] && [ -n "$R_NEXT_1" ] && [ -n "$R_NEXT_2" ]; then
    shred -u "$W/NEXT.key.pem" 2>/dev/null || rm -f "$W/NEXT.key.pem"; rm -f "$W/NEXT.pub.der"
    [ ! -e "$W/NEXT.key.pem" ] || fail "could not remove the NEXT key from memory"
    echo "  The NEXT key has left memory: only NEXT-1, NEXT-2 hold it; only its fingerprint goes further."
  fi
  pass "restore $L. Eject $L in Files and remove it."
}

# ---- the re-anchoring statement, signed by the SLH key ----
step_statement() {
  load
  for x in R_SLH_1 R_SLH_2 R_NEXT_1 R_NEXT_2; do [ -n "${!x}" ] || fail "all four restore tests come first"; done
  [ -z "$STMT_SHA" ] || fail "the statement was already signed in this session"
  kind=PRODUCTION; [ "$MODE" = dryrun ] && kind="DRY RUN, THROWAWAY KEYS, NOT A TESSERA STATEMENT"
  python3 -I -B - "$W/reanchor.txt" "$W/statement.txt" "$kind" "$SLH_FP" "$NEXT_FP" <<'EOF' || fail "statement"
import sys
t = open(sys.argv[1], 'rb').read()
for p, v in ((b'@KIND@', sys.argv[3]), (b'@SLH@', sys.argv[4]), (b'@NEXT@', sys.argv[5])):
    assert t.count(p) == 1; t = t.replace(p, v.encode('ascii'))
open(sys.argv[2], 'xb').write(t)
EOF
  say "The statement, exactly the bytes signed ([PHOTO] the whole screen; scroll if needed):"
  echo "------------------------------------------------------------------------"; cat "$W/statement.txt"
  echo "------------------------------------------------------------------------"
  STMT=$(sha "$W/statement.txt"); echo "  sha256 $(g8 "$STMT")"
  ask "It reads as the template you read in Part 1, with the SLH and NEXT fingerprints you photographed?"
  slh_sign "$W/SLH.key.pem" "$W/statement.txt" "$W/statement.txt.slhdsa.sig"
  v=$(slh_verify "$W/SLH.pub.der" "$W/statement.txt" "$W/statement.txt.slhdsa.sig")
  [ "$v" = "Signature Verified Successfully" ] && [ "$(wc -c < "$W/statement.txt.slhdsa.sig")" -eq $SLH_LEN ] \
    || fail "the statement's signature does not verify"
  STMT_SHA=$STMT; save
  say "Signed by the SLH key ([PHOTO]):"
  echo "  statement sha256 $(g8 "$STMT")"
  echo "  signature sha256 $(g8 "$(sha "$W/statement.txt.slhdsa.sig")")"
  echo "  signature $SLH_LEN bytes; openssl: $v"
  pass "statement"
}

# ---- both release signatures over the one in-memory copy of the archive ----
step_sign() {
  load
  [ -n "$STMT_SHA" ] || fail "run 'statement' first"
  [ -z "$SIGNED" ] || fail "already signed in this session"
  [ "$(sha "$W/$NAME")" = "$ARCH_SHA" ] || fail "the archive in memory changed since start"
  A=$W/$NAME
  if [ "$MODE" = sign ]; then
    ask "Paper, ORCID and screen all read CADC 96CF 0023 55F8 E83F E97F AFF8 0961 D825 035E?"
    gpg --import "$W/release.pub.asc" 2>/dev/null || fail "import release.pub.asc"
    say "Insert YubiKey B now, then press Enter."; read -r _
    for t in 1 2 3; do gpg --card-status >/dev/null 2>&1 && break; sleep 2; done
    gpg --card-status | grep -E 'Serial|Signature key'
    serial=$(gpg --card-status 2>/dev/null | sed -n 's/^Serial number[ .]*: *//p')
    card=$(gpg --with-colons --card-status 2>/dev/null | awk -F: '$1=="fpr"{print toupper($2)}')
    [ "$serial" = "$REL_SERIAL" ] && [ "$card" = "$REL_FPR" ] || fail "the card is not YubiKey B (serial '$serial', key '$card'): remove it"
    SIGNER=$REL_FPR; cp "$W/release.pub.asc" "$W/p256.pub"
  else
    say "Dry run: a throwaway P-256 key in memory stands in for YubiKey B."
    gpg --batch --pinentry-mode loopback --passphrase '' --quick-generate-key \
      "DRY RUN THROWAWAY P-256 key, $T0 <throwaway@invalid>" nistp256 sign never 2>/dev/null || fail "throwaway key"
    SIGNER=$(gpg --with-colons --list-secret-keys 2>/dev/null | awk -F: '$1=="fpr"{print toupper($10); exit}')
    [ -n "$SIGNER" ] && [ "$SIGNER" != "$REL_FPR" ] || fail "throwaway key"
    gpg --export "$SIGNER" > "$W/p256.pub" 2>/dev/null || fail "throwaway key export"
    echo "  throwaway key $SIGNER"
  fi
  say "The archive you are signing, in memory since start:"
  echo "  $(g8 "$ARCH_SHA")"
  ask "This equals the archive value printed at this step on your sheet? This signs with both keys."
  if [ "$MODE" = sign ]; then
    say "Enter the user PIN, then touch YubiKey B when it blinks."
    gpg --local-user "$REL_FPR!" --digest-algo SHA256 --output "$A.sig" --detach-sign "$A" || fail "P-256 signing failed: remove YubiKey B"
    say "Remove YubiKey B now, then press Enter."; read -r _
    gpg --card-status >/dev/null 2>&1 && fail "YubiKey B is still inserted: remove it"
  else
    gpg --batch --pinentry-mode loopback --passphrase '' --local-user "$SIGNER!" --digest-algo SHA256 \
      --output "$A.sig" --detach-sign "$A" 2>/dev/null || fail "throwaway P-256 signing failed"
  fi
  say "SLH-DSA signing (a few seconds):"
  slh_sign "$W/SLH.key.pem" "$A" "$A.slhdsa.sig"
  say "Checking both signatures over the same bytes:"
  rt "$A.sig" "$SIGNER" <<'EOF' || fail "the P-256 signature fails rule O or does not name its signer"
import importlib.util, sys
s = importlib.util.spec_from_file_location('rt', sys.argv[1]); rt = importlib.util.module_from_spec(s); s.loader.exec_module(rt)
i = rt.rule_o(open(sys.argv[2], 'rb').read()); assert i == sys.argv[3], i
print('  P-256 RULE O PASS, signer', rt.groups(i))
EOF
  H=$(mktemp -d "$W/verify.XXXXXX") || fail "mktemp"
  gpg --homedir "$H" --import "$W/p256.pub" 2>/dev/null || fail "verification keyring"
  vs=$(gpg --homedir "$H" --status-fd 1 --verify "$A.sig" "$A" 2>/dev/null | awk '$2=="VALIDSIG"{print $3, $12}')
  gpgconf --homedir "$H" --kill all 2>/dev/null; rm -rf "$H"
  [ "$vs" = "$SIGNER $SIGNER" ] || fail "gpg does not verify the P-256 signature with only that key ($vs)"
  echo "  P-256 VERIFIED by gpg with a keyring holding only $(echo "$SIGNER" | sed 's/.\{4\}/& /g')"
  v=$(slh_verify "$W/SLH.pub.der" "$A" "$A.slhdsa.sig"); echo "  SLH-DSA openssl: $v"
  [ "$v" = "Signature Verified Successfully" ] || fail "the SLH-DSA signature does not verify"
  rt "$A" "$A.slhdsa.sig" "$W/SLH.pub.der" "$SLH_FP" <<'EOF' || fail "the SLH-DSA signature fails R3a"
import importlib.util, sys
s = importlib.util.spec_from_file_location('rt', sys.argv[1]); rt = importlib.util.module_from_spec(s); s.loader.exec_module(rt)
r = lambda p: open(p, 'rb').read()
rt.verify_slh(r(sys.argv[2]), r(sys.argv[3]), r(sys.argv[4]), sys.argv[5])
print('  SLH-DSA R3a PASS: %d bytes, key hashes to the fingerprint, verified' % len(r(sys.argv[3])))
EOF
  [ "$(sha "$A")" = "$ARCH_SHA" ] || fail "the archive changed during signing"
  shred -u "$W/SLH.key.pem" 2>/dev/null || rm -f "$W/SLH.key.pem"
  [ ! -e "$W/SLH.key.pem" ] || fail "could not remove the SLH key from memory"
  SIGNED=1; save
  say "Both signatures, over archive $(g8 "$ARCH_SHA") ([PHOTO]):"
  echo "  P-256 .sig          $(g8 "$(sha "$A.sig")")"
  echo "  SLH-DSA .slhdsa.sig $(g8 "$(sha "$A.slhdsa.sig")")  ($(wc -c < "$A.slhdsa.sig") bytes)"
  echo "  The SLH key has left memory: only SLH-1, SLH-2 hold it."
  pass "sign. Next: format OUT, then: out"
}

# ---- OUT: public files only, read back ----
step_out() {
  load
  [ -n "$SIGNED" ] || fail "run 'sign' first"
  [ -z "$OUTDONE" ] || fail "OUT was already written"
  [ ! -e "$W/SLH.key.pem" ] && [ ! -e "$W/NEXT.key.pem" ] || fail "a private key is still in memory"
  mounted_at "$OUT" || fail "$OUT is not mounted: format the stick FAT, volume name ${OUT##*/}, open it in Files"
  [ -z "$(ls -A "$OUT")" ] || fail "${OUT##*/} is not empty: format it again"
  u=$(vol_uuid "$OUT"); [ -n "$u" ] && [ "$u" != "$INPUT_UUID" ] || fail "OUT's UUID is empty or equals INPUT's"
  say "The stick:"; echo "  ${OUT##*/}: $(vol "$OUT")"
  ask "This is the stick you just formatted as ${OUT##*/}?"
  S=$W/out; mkdir "$S" || fail "mkdir"
  A=$W/$NAME; SLHPUB=${F}release-slhdsa-$SLH_FP.pub.der
  cp "$A.sig" "$S/$F$NAME.sig" && cp "$A.slhdsa.sig" "$S/$F$NAME.slhdsa.sig" && cp "$W/SLH.pub.der" "$S/$SLHPUB" \
    && cp "$W/statement.txt" "$S/${F}reanchor-statement.txt" \
    && cp "$W/statement.txt.slhdsa.sig" "$S/${F}reanchor-statement.txt.slhdsa.sig" || fail "staging"
  [ "$MODE" = dryrun ] && { cp "$W/p256.pub" "$S/${F}p256.pub.pgp" || fail "staging"; }
  { [ "$MODE" = dryrun ] && echo "DRY RUN: THROWAWAY KEYS. NOTHING HERE IS A TESSERA RELEASE OR STATEMENT."
    echo "mode $MODE"; echo "tails $(tails_version)"; echo "started $T0"; echo "finished $(date -u +%Y-%m-%dT%H:%M:%SZ)"
    gpg --version | head -1; openssl version
    echo "p256 signer $SIGNER"
    echo "slh key $ALG sha256(DER SPKI) $SLH_FP"
    echo "next key $ALG sha256(DER SPKI) $NEXT_FP"
    for x in SLH_1 SLH_2 NEXT_1 NEXT_2; do c=C_$x; echo "copy $P$(echo "$x" | tr _ -) LUKS2 UUID ${!c}"; done
    echo "$ARCH_SHA  $NAME"
    (cd "$S" && sha256sum -- *); } > "$W/record.tmp" && mv "$W/record.tmp" "$S/${F}record.txt" || fail "record.txt"
  grep -l 'PRIVATE KEY' "$S"/* && fail "a staged file holds a private key: nothing written to OUT"
  FILES=$(cd "$S" && ls -A | sort)
  for f in $FILES; do cp "$S/$f" "$OUT/$f" || quarantine "could not write $f"; done
  sync || quarantine "sync failed"
  for f in $FILES; do cmp -s "$OUT/$f" "$S/$f" || quarantine "OUT's $f does not read back equal"; done
  [ "$(ls -A "$OUT" | sort)" = "$FILES" ] || quarantine "OUT holds other files"
  OUTDONE=1; save
  say "OUT ([PHOTO]):"; (cd "$OUT" && sha256sum $FILES) || quarantine "could not hash OUT"
  pass "out ($MODE). Shut down; remove ${OUT##*/} once the screen is dark."
}

step_status() {
  [ -f "$STATE" ] || { echo "no session yet"; exit 0; }
  . "$STATE"; paths
  echo "mode $MODE, started $T0; archive ${ARCH_SHA:0:8}...${ARCH_SHA:56:8}"
  echo "SLH ${SLH_FP:-not generated}"; echo "NEXT ${NEXT_FP:-not generated}"
  for x in SLH_1 SLH_2 NEXT_1 NEXT_2; do c=C_$x; r=R_$x
    echo "  $P$(echo "$x" | tr _ -): written ${!c:-no}, restored ${!r:+yes}"; done
  echo "statement ${STMT_SHA:-not signed}; release signed ${SIGNED:+yes}; OUT written ${OUTDONE:+yes}"
}

# ---- dispatch ----
case "${1:-}" in
  platform) step_platform "${2:-}";; start) step_start "${2:-}";; keygen) step_keygen "${2:-}";;
  copy) step_copy "${2:-}";; restore) step_restore "${2:-}";; statement) step_statement;;
  sign) step_sign;; out) step_out;; status) step_status;;
  *) echo "steps: platform RT | start sign|dryrun | keygen SLH|NEXT | copy L | restore L | statement | sign | out | status"
     exit 2;;
esac
