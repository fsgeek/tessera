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
#   bash /tmp/s.sh inventory             (all four sticks once more, one at a time)
#   bash /tmp/s.sh statement             bash /tmp/s.sh sign            bash /tmp/s.sh out
#   bash /tmp/s.sh status                (any time: what has been done)
# There is no re-signing mode: after publication of the SLH fingerprint has begun, a failure halts releases until a
# separate re-signing ceremony is written, reviewed and rehearsed (steward's decision after Codex sheets r3).
#
# Keys. YubiKey B: the P-256 release key CADC...035E (serial 39975596). SLH key: the SLH-DSA-SHA2-256s release key
# (second leg, A14 R3a). NEXT key: the pre-committed next SLH-DSA release key; only its fingerprint leaves.
# A key's fingerprint is the lowercase hex SHA-256 of its DER SubjectPublicKeyInfo (A14 R5a).
# Where secrets live. Each private key is written to this session's working directory /tmp/rel (RAM, tmpfs) and to
# two LUKS2 sticks of its own (SLH-1, SLH-2; NEXT-1, NEXT-2). The NEXT key's file is removed from /tmp/rel after its
# second restore, the SLH key's after signing, before OUT is inserted; removal is checked. Freed RAM is not
# overwritten until shutdown, which is what ends the session's copies. OUT receives a fixed list of public files.
# Observations fail closed: a storage enumeration (lsblk, findmnt, cryptsetup) that fails or returns nothing is a
# failure of the step, never read as "locked", "absent" or "nothing mounted".
# What a restore establishes: the stick with the recorded LUKS UUID was present with NO open mapping (locked), then
# was unlocked during the step, and its key reproduces the fingerprint and makes a signature that verifies. It
# cannot establish that a person typed the passphrase rather than a saved one being used: the sheet says to choose
# "Forget password immediately". 'inventory' repeats this for all four sticks just before signing, so a stick that
# was reformatted after its restore is caught (its old LUKS UUID is gone).
# A14.2 item 5: while the SLH key is in RAM, this host can read it, and while YubiKey B is inserted and unlocked it
# can have the card sign bytes of its choosing. A compromised host could therefore take both signatures at one
# sitting. Accepted for V1; mitigated by the live boot and the offline session, not eliminated.
# Dry run (start dryrun): the same steps with throwaway keys. Every stick label starts DRY- and
# every file written to DRY-OUT starts DRYRUN-; a throwaway P-256 key made in memory replaces YubiKey B.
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
LIVE=/usr/lib/live/mount/medium/live                # the Tails image's files: kernel, initrd, root filesystem
OSREL=/etc/os-release                               # both paths as seen on Tails 7.16 (dry run, 2026-12-23)
LABELS="SLH-1 SLH-2 NEXT-1 NEXT-2"
WRITING=

quarantine() { printf '\n==> FAIL: %s\n==> OUT IS QUARANTINED: write QUARANTINE on it; nothing on it is used.\n\n' "$*"
               exit 1; }
fail() { [ -n "$WRITING" ] && quarantine "$*"
         printf '\n==> FAIL: %s\n    Nothing has left this session. [PHOTO] this screen.\n\n' "$*"; exit 1; }
pass() { printf '\n==> PASS: %s\n\n' "$*"; exit 0; }
say()  { printf '\n%s\n' "$*"; }
ask()  { printf '\n%s Type yes: ' "$1"; read -r ok; [ "$ok" = yes ] || fail "not confirmed"; }
g8()   { printf '%s' "$1" | sed 's/.\{8\}/& /g; s/ $//'; }
sha()  { local h; h=$(sha256sum < "$1") || return 1; h=${h%% *}; [[ $h =~ ^[0-9a-f]{64}$ ]] && printf '%s' "$h"; }
# hash_to VAR FILE: the checked assignment is here, in the calling shell, so a failed hash ends the step (a `fail` inside
# $(...) would end only the subshell; Codex tails-paths r1 M5).
hash_to() { local _h; _h=$(sha "$2") || fail "cannot hash $2"; printf -v "$1" '%s' "$_h"; }
var()  { printf '%s' "$1" | tr -- '-' '_'; }
# "VERSION, commit TAILS_GIT_COMMIT" from os-release (read, never sourced). Returns 1 unless ID is tails, the version is
# numeric, the commit is 40 hex characters, and each appears exactly once, bare or in one pair of double quotes.
tails_version() {
  local o l a k x id= v= c= seen=
  o=$(cat "$OSREL") && to_lines a "$o" || return 1
  for l in "${a[@]}"; do
    [[ $l =~ ^(ID|VERSION|TAILS_GIT_COMMIT)=(.*)$ ]] || continue
    k=${BASH_REMATCH[1]}; x=${BASH_REMATCH[2]}
    [[ $x =~ ^\"([^\"]*)\"$ ]] && x=${BASH_REMATCH[1]}
    [[ " $seen " != *" $k "* ]] || return 1; seen+=" $k"
    case "$k" in ID) id=$x;; VERSION) v=$x;; *) c=$x;; esac
  done
  [ "$id" = tails ] && [[ $v =~ ^[0-9]+(\.[0-9]+)+$ ]] && [[ $c =~ ^[0-9a-f]{40}$ ]] || return 1
  printf '%s, commit %s' "$v" "$c"
}

# ---- storage observations. Each returns nonzero when it cannot observe; callers fail on that. Filtering is done
# in bash itself, so no filter stage can fail silently and turn a failed observation into "nothing" (Codex r3).
lsb()  { sudo lsblk "$@"; }                         # PROTOCOL-ISSUES 1: lsblk needs sudo on Tails
# to_lines ARRAY TEXT: split an observation already captured (its producer's status checked) into lines. A sentinel
# is appended and must come back as the last element, so a failed or short read can never pass for "no more lines"
# (Codex r4 N20). Callers iterate over the array and split each line into words (lsblk -r escapes every special
# character, so fields hold no blanks or glob characters); no `read` decides what was observed.
EOT='-- end of observation --'
to_lines() { local -n _a=$1; mapfile -t _a <<< "$2"$'\n'"$EOT" || return 1
             [ "${#_a[@]}" -ge 1 ] && [ "${_a[-1]}" = "$EOT" ] || return 1; unset '_a[-1]'; }
mounts() { local o; o=$(findmnt -rn -o TARGET) && [ -n "$o" ] && printf '%s\n' "$o"; }
# mounted_at DIR: 0 mounted, 1 not mounted; a failed observation fails the step (never "not mounted").
mounted_at() { local o l a; o=$(mounts) || fail "cannot list mounts (findmnt)"
               to_lines a "$o" || fail "cannot read the mount list"
               for l in "${a[@]}"; do [ "$l" = "$1" ] && return 0; done; return 1; }
src_of() { local s; s=$(findmnt -n -o SOURCE --target "$1") && [ -n "$s" ] && printf '%s' "$s"; }
media_mounts() { local o l a r=(); o=$(mounts) && to_lines a "$o" || return 1
                 for l in "${a[@]}"; do [[ $l == "$M"/* ]] && r+=("$l"); done
                 [ ${#r[@]} -eq 0 ] || (set -o pipefail; printf '%s\n' "${r[@]}" | sort); }
all_blk() { local o; o=$(lsb -nrpo NAME,TYPE,FSTYPE,UUID) && [ -n "$o" ] && printf '%s\n' "$o"; }
open_crypts() { local o l a n t r=(); o=$(all_blk) && to_lines a "$o" || return 1
                for l in "${a[@]}"; do w=($l); n=${w[0]:-}; t=${w[1]:-}; [ "$t" = crypt ] && r+=("$n"); done
                [ ${#r[@]} -eq 0 ] || (set -o pipefail; printf '%s\n' "${r[@]}" | sort -u); }
luks_devs() { local o l a n t f u; o=$(all_blk) && to_lines a "$o" || return 1
              for l in "${a[@]}"; do w=($l); n=${w[0]:-}; t=${w[1]:-}; f=${w[2]:-}; u=${w[3]:-}; if [ "$f" = crypto_LUKS ]; then printf '%s %s\n' "$n" "$u" || return 1; fi; done; return 0; }
luks_dev() { local o l a n u; o=$(luks_devs) && to_lines a "$o" || return 1
             for l in "${a[@]}"; do w=($l); n=${w[0]:-}; u=${w[1]:-}; if [ -n "$n" ] && [ "$u" = "$1" ]; then printf '%s' "$n"; return; fi; done; return 0; }
crypt_over() { local o l a n t; o=$(lsb -nrpo NAME,TYPE "$1") && [ -n "$o" ] && to_lines a "$o" || return 1
               for l in "${a[@]}"; do w=($l); n=${w[0]:-}; t=${w[1]:-}; if [ "$t" = crypt ]; then printf '%s\n' "$n" || return 1; fi; done; return 0; }
blk_type() { local s t; s=$(src_of "$1") || return 1; t=$(lsb -ndo TYPE "$s") && [ -n "$t" ] && printf '%s' "$t"; }
vol() { local s o; s=$(src_of "$1") || return 1; o=$(lsb -ndo LABEL,UUID,FSTYPE "$s") && [ -n "$o" ] && printf '%s' "$o"; }
vol_uuid() { local s o; s=$(src_of "$1") || return 1; o=$(lsb -ndo UUID "$s") && [ -n "$o" ] && printf '%s' "$o"; }
luks_status() { local s; s=$(src_of "$1") || return 1; sudo cryptsetup status "$s"; }
# The LUKS UUID of the encrypted stick mounted at $1 (the first non-crypt device under its mapper).
luks_uuid() { local s o l a n t u; s=$(src_of "$1") || return 1; o=$(lsb -nrso NAME,TYPE,UUID "$s") && [ -n "$o" ] && to_lines a "$o" || return 1
              for l in "${a[@]}"; do w=($l); n=${w[0]:-}; t=${w[1]:-}; u=${w[2]:-}; if [ "$t" != crypt ]; then [ -n "$u" ] && printf '%s' "$u"; return; fi; done; return 1; }
remount_ro() { local o; sudo mount -o remount,ro "$1" && o=$(findmnt -n -o OPTIONS --target "$1") && [[ $o == ro || $o == ro,* ]]; }
# The image (Codex r3 N12): every file in $LIVE, listed with find (its status checked), at least a kernel
# (vmlinuz*), an initrd (initrd*) and filesystem.squashfs among them, each hashed with its status checked; the ID is
# the SHA-256 of the "hash  ./name" lines in byte order. Any failure, or a missing expected file, gives no ID.
image_id() {
  local l f h a out= n=0 k=0 i=0 q=0
  [ -d "$LIVE" ] || return 1
  l=$(cd "$LIVE" && find . -type f) && [ -n "$l" ] || return 1
  l=$(LC_ALL=C sort <<< "$l") && [ -n "$l" ] && to_lines a "$l" || return 1
  for f in "${a[@]}"; do
    h=$(sha "$LIVE/${f#./}") || return 1
    out+="$h  $f"$'\n'; n=$((n + 1))
    case "$f" in ./vmlinuz*) k=1;; ./initrd*) i=1;; ./filesystem.squashfs) q=1;; esac
  done
  [ "$k$i$q" = 111 ] && [ "$n" -eq "${#a[@]}" ] || return 1
  h=$(set -o pipefail; printf '%s' "$out" | sha256sum) || return 1; h=${h%% *}; [[ $h =~ ^[0-9a-f]{64}$ ]] || return 1
  printf '%s %s' "$h" "$n"
}
rt() { python3 -I -B - "$W/release_tool.py" "$@"; }   # runs a heredoc with release_tool imported as rt

save() {
  local k
  { for k in MODE T0 INPUT_UUID ARCH_SHA IMAGE SLH_FP NEXT_FP STMT_SHA SIGNER SIGNED OUTDONE INV \
             C_SLH_1 C_SLH_2 C_NEXT_1 C_NEXT_2 R_SLH_1 R_SLH_2 R_NEXT_1 R_NEXT_2; do
      printf '%s=%q\n' "$k" "${!k:-}"; done; } > "$STATE.new" && mv "$STATE.new" "$STATE" \
    || fail "could not save state to $STATE"
}
load() {
  [ -f "$STATE" ] || fail "no session: run 'start' first"
  . "$STATE"; paths; sudo -v || fail "sudo (the administration password) is needed"; session_checks
  export GNUPGHOME=$W/gnupg
}
paths() {
  case "$MODE" in dryrun*) P=DRY-; F=DRYRUN-; IN=$M/DRY-INPUT; OUT=$M/DRY-OUT;; *) P=; F=; IN=$M/INPUT; OUT=$M/OUT;; esac
  INFILES="$NAME release_tool.py release.pub.asc reanchor.txt"
}
offline_checks() {   # needs no sudo: 'start' runs it before it changes any sudo setting
  local i ifs r4 r6
  ifs=$(ls /sys/class/net) && [ -n "$ifs" ] || fail "cannot list network interfaces"
  for i in $ifs; do
    [ -e "/sys/class/net/$i/device" ] || continue
    [ "$(cat "/sys/class/net/$i/operstate")" = down ] || fail "network interface $i is not down: Offline Mode?"
  done
  r4=$(ip route show default) && r6=$(ip -6 route show default) || fail "cannot read the routing table"
  [ -z "$r4$r6" ] || fail "a default route exists"
}
session_checks() {
  local i src d t srcs o l a b
  offline_checks
  o=$(cat /proc/swaps) && [ -n "$o" ] || fail "cannot read /proc/swaps"
  to_lines a "$o" || fail "cannot read /proc/swaps"
  for l in "${a[@]}"; do w=($l); i=${w[0]:-}; [ "$i" = Filename ] || [[ $i == /dev/zram* ]] || fail "non-zram swap is active ($i)"; done
  srcs=$(findmnt -rn -o SOURCE) && [ -n "$srcs" ] || fail "cannot list mounts"
  declare -A seen=()
  to_lines a "$srcs" || fail "cannot read the mount list"
  for src in "${a[@]}"; do src=${src%%\[*}; [[ $src == /dev/* ]] && seen[$src]=1; done
  for src in "${!seen[@]}"; do
    t=$(lsb -ndo TYPE "$src") && [ -n "$t" ] || fail "cannot read the type of $src (sudo lsblk)"
    [ "$t" = loop ] && continue                      # Tails' own image, on the Tails stick
    o=$(lsb -nrso NAME,TYPE "$src") && [ -n "$o" ] || fail "cannot read the devices under $src"
    to_lines b "$o" || fail "cannot read the devices under $src"
    d=; for l in "${b[@]}"; do w=($l); i=${w[0]:-}; t=${w[1]:-}; [ "$t" = disk ] && { d=$i; break; }; done
    [ -n "$d" ] || fail "cannot find the disk under mounted $src"
    t=$(lsb -ndo TRAN "/dev/$d") || fail "cannot read the transport of /dev/$d"
    [ "$t" = usb ] || fail "$src is mounted and is not a USB stick (internal disk?)"
  done
  [ ! -e "$W" ] || [ "$(findmnt -n -o FSTYPE --target "$W")" = tmpfs ] || fail "$W is not in memory"
}
# expect_media [MOUNTPOINT]: exactly that mount (or none) under /media/amnesia, and open encrypted mappings only
# under it: no forgotten unlocked key stick, no extra stick.
expect_media() {
  local want="${1:-}" got oc t s
  got=$(media_mounts) || fail "cannot list mounts (findmnt)"
  [ "$got" = "$want" ] || fail "mounted under $M: '${got//$'\n'/ }'; expected '${want:-nothing}'. Eject the others"
  oc=$(open_crypts) || fail "cannot list encrypted mappings (sudo lsblk)"
  if [ -n "$want" ]; then t=$(blk_type "$want") || fail "cannot read the type of $want"; else t=; fi
  if [ "$t" = crypt ]; then
    s=$(src_of "$want") || fail "cannot read the device of $want"
    [ "$oc" = "$s" ] || fail "another encrypted volume is unlocked: lock it in Disks"
  else
    [ -z "$oc" ] || fail "an encrypted volume is unlocked ($oc): lock it in Disks"
  fi
}
need_key_label() {   # $1 as typed (SLH-1 ...) -> K (SLH|NEXT), L (label on the stick), X (state suffix), D (mount)
  case "${1:-}" in SLH-1|SLH-2) K=SLH;; NEXT-1|NEXT-2) K=NEXT;; *) fail "say SLH-1, SLH-2, NEXT-1 or NEXT-2";; esac
  L=$P$1; X=$(var "$1"); D=$M/$L
}
# The fingerprint of an SLH-DSA-SHA2-256s DER public key file; returns 1 if it is not one (callers then fail).
fp_of() { local h; h=$(od -An -v -tx1 "$1" | tr -d ' \n') || return 1
          [ "${#h}" -eq 164 ] && [ "${h#"$SPKI_PREFIX"}" != "$h" ] && sha "$1"; }
slh_sign()   { openssl pkeyutl -sign -rawin -inkey "$1" -in "$2" -out "$3" || fail "SLH-DSA signing failed"; }
slh_verify() { openssl pkeyutl -verify -pubin -keyform DER -inkey "$1" -rawin -in "$2" -sigfile "$3"; }
gone() { shred -u "$1" 2>/dev/null || rm -f "$1"; [ ! -e "$1" ] || fail "could not remove $1"; }

# unlock_fresh L D UUID: the stick must be present and LOCKED, then the operator unlocks it; it ends mounted
# read-only at D, its LUKS UUID equal to UUID.
unlock_fresh() {
  local l=$1 d=$2 u=$3 dev co
  expect_media
  dev=$(luks_dev "$u") || fail "cannot list block devices (sudo lsblk)"
  [ -n "$dev" ] || fail "the stick written as $l (LUKS UUID $u) is not inserted. Insert it; do NOT unlock it yet"
  co=$(crypt_over "$dev") || fail "cannot inspect $dev (sudo lsblk): its locked state is unknown"
  [ -z "$co" ] || fail "$l is already unlocked: in Disks, select it and press the lock button; run this step again"
  say "$l is inserted and LOCKED (LUKS UUID $u)."
  say "Now unlock it in Files: type its passphrase, choose 'Forget password immediately'. Then press Enter."
  read -r _
  co=$(crypt_over "$dev") || fail "cannot inspect $dev (sudo lsblk)"
  [ -n "$co" ] && mounted_at "$d" || fail "$l is not unlocked and open in Files at $d"
  [ "$(luks_uuid "$d")" = "$u" ] || fail "the volume open at $d is not the stick written as $l"
  expect_media "$d"
  remount_ro "$d" || fail "could not make $l read-only"
  echo "  $l unlocked by you just now, mounted read-only"
}
# check_copy K D: the key on the open stick at D reproduces K's fingerprint and signs; prints the fingerprint.
check_copy() {
  local k=$1 d=$2 want t got v pk
  want=$([ "$k" = SLH ] && echo "$SLH_FP" || echo "$NEXT_FP")
  t=$(mktemp -d "$W/restore.XXXXXX") || fail "mktemp"
  cp "$d/key.pem" "$t/key.pem" || fail "read key.pem"
  openssl pkey -in "$t/key.pem" -pubout -outform DER -out "$t/pub.der" 2>/dev/null || fail "key.pem does not load"
  got=$(fp_of "$t/pub.der") || fail "the stick's key is not an $ALG key"
  hash_to pk "$d/key.pub.der"
  [ "$got" = "$want" ] && [ "$pk" = "$want" ] || fail "the stick does not reproduce the $k fingerprint"
  echo "check $(date -u +%Y-%m-%dT%H:%M:%SZ)" > "$t/m"
  slh_sign "$t/key.pem" "$t/m" "$t/m.sig"
  v=$(slh_verify "$t/pub.der" "$t/m" "$t/m.sig")
  [ "$v" = "Signature Verified Successfully" ] && [ "$(wc -c < "$t/m.sig")" -eq $SLH_LEN ] || fail "test signature"
  gone "$t/key.pem"; rm -rf "$t"; [ ! -e "$t" ] || fail "could not remove $t"
  echo "  fingerprint $(g8 "$got")"
  echo "  test signature: $SLH_LEN bytes, openssl: $v"
}
wait_removed() {   # $1 label, $2 LUKS UUID: the operator ejects and removes the stick
  local d
  say "Eject $1 in Files, remove it, put it in the DONE place. Then press Enter."; read -r _
  d=$(luks_dev "$2") || fail "cannot list block devices (sudo lsblk): is $1 removed?"
  [ -z "$d" ] || fail "$1 is still inserted"
}

# ---- platform: the image's tools (Part 1 on the networked boot; again inside 'start') ----
platform_checks() {   # $1: release_tool.py to take the OpenSSL known-answer check from
  local t v
  v=$(tails_version) || fail "$OSREL does not identify Tails and its version: not a Tails boot?"
  echo "  Tails:   $v"
  v=$(image_id) || fail "cannot identify the image ($LIVE): not a Tails live boot?"
  IMAGE=${v% *}; echo "  image:   sha256 $(g8 "$IMAGE")"; echo "           (every file in $LIVE: ${v#* } files)"
  echo "  kernel:  $(uname -r)"
  echo "  python:  $(python3 --version 2>&1)"
  echo "  gpg:     $(gpg --version | head -1)"
  echo "  gpgv:    $(command -v gpgv || echo 'none (expected on Tails; the qualified gpgv runs on the NUC)')"
  v=$(openssl version) || fail "openssl does not run"; echo "  openssl: $v"
  timeout 10 head -c 1 /dev/random > /dev/null || fail "the kernel's random generator is not ready (10 s)"
  echo "  random:  the kernel's generator is ready"
  v=$(openssl list -signature-algorithms) || fail "openssl list failed"
  grep -q "$ALG" <<< "$v" || fail "this OpenSSL has no $ALG"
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
  pass "platform. Compare the Tails line and all 64 characters of the image with your sheet."
}

# Tails asks for the administration password at every sudo (/etc/sudoers.d/always-ask-password), which would be well over a
# hundred times in this session. This lets sudo remember it, per terminal, until four hours pass without a sudo, or
# shutdown (Tails keeps nothing). Only on Tails: never change another machine's sudoers.
SUDOERS=/etc/sudoers.d/zz-tessera
remember_sudo() {
  tails_version > /dev/null || fail "$OSREL does not identify Tails and its version: not a Tails boot?"
  say "The administration password, twice; then sudo remembers it in this terminal tab:"
  echo 'Defaults:amnesia timestamp_timeout=240' | sudo tee "$SUDOERS" > /dev/null || fail "could not write $SUDOERS"
  sudo -v && sudo -n true || fail "sudo does not remember the password: tell the owner"
}

# ---- start: INPUT into memory, checks, INPUT out ----
step_start() {
  local f h
  case "${1:-}" in sign|dryrun) MODE=$1;; *) fail "say: start sign   (the dry run: start dryrun)";; esac
  [ -e "$W" ] && fail "$W exists: this is not a fresh session; shut down and start again"
  paths; offline_checks; remember_sudo; session_checks
  mounted_at "$IN" || fail "$IN is not mounted: open the stick named ${IN##*/} in Files"
  expect_media "$IN"
  for f in $INFILES; do [ -s "$IN/$f" ] || fail "${IN##*/} must hold $INFILES"; done
  INPUT_UUID=$(vol_uuid "$IN") || fail "cannot read ${IN##*/}'s UUID"
  mkdir "$W" && chmod 700 "$W" || fail "mkdir $W"
  [ "$(findmnt -n -o FSTYPE --target "$W")" = tmpfs ] || fail "/tmp is not in memory"
  for f in $INFILES; do cp "$IN/$f" "$W/$f" && chmod 400 "$W/$f" || fail "copy $f from ${IN##*/}"; done
  mkdir -m 700 "$W/gnupg"; export GNUPGHOME=$W/gnupg
  T0=$(date -u +%Y-%m-%dT%H:%M:%SZ); save
  say "1. The files now in memory. Compare each with the value printed at this step on your sheet:"
  for f in $INFILES; do hash_to h "$W/$f"; printf '  %s\n    %s\n' "$f" "$(g8 "$h")"; done
  ask "Every value equals the sheet's?"
  say "2. The stick:"; f=$(vol "$IN") || fail "cannot read ${IN##*/}"; echo "  ${IN##*/}: $f"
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
  hash_to ARCH_SHA "$W/$NAME"; save
  pass "start ($MODE). Archive $(g8 "$ARCH_SHA")"
}

# ---- keys ----
step_keygen() {
  local fp
  load; K=${1:-}
  case "$K" in
    SLH)  [ -z "$SLH_FP" ] || fail "the SLH key was already generated in this session";;
    NEXT) [ -z "$NEXT_FP" ] || fail "the NEXT key was already generated in this session"
          [ -n "$R_SLH_1" ] && [ -n "$R_SLH_2" ] || fail "restore SLH-1 and SLH-2 first";;
    *) fail "say: keygen SLH   or: keygen NEXT";;
  esac
  [ -n "$ARCH_SHA" ] || fail "run start first"
  expect_media
  say "Generating the $K key ($ALG) in memory:"
  openssl genpkey -algorithm "$ALG" -out "$W/$K.key.pem" || fail "key generation"
  openssl pkey -in "$W/$K.key.pem" -pubout -outform DER -out "$W/$K.pub.der" || fail "public key"
  fp=$(fp_of "$W/$K.pub.der") || fail "the new public key is not an $ALG key"
  echo "$K key self-test" > "$W/$K.t"; slh_sign "$W/$K.key.pem" "$W/$K.t" "$W/$K.t.sig"
  [ "$(slh_verify "$W/$K.pub.der" "$W/$K.t" "$W/$K.t.sig")" = "Signature Verified Successfully" ] \
    && [ "$(wc -c < "$W/$K.t.sig")" -eq $SLH_LEN ] || fail "the new key's self-test failed"
  rm -f "$W/$K.t" "$W/$K.t.sig"
  if [ "$K" = SLH ]; then SLH_FP=$fp; else NEXT_FP=$fp; fi; save
  say "$K key fingerprint, SHA-256 of its DER public key ([PHOTO]):"
  echo "  $(g8 "$fp")"
  pass "keygen $K. Next: copy ${K}-1"
}

step_copy() {
  local c u fp st f x a
  load; need_key_label "${1:-}"
  [ -s "$W/$K.key.pem" ] || fail "no $K key in memory: run 'keygen $K' first"
  c=C_$X; [ -z "${!c}" ] || fail "$L was already written in this session"
  mounted_at "$D" || fail "$D is not mounted. In Disks: Format Disk, then +, Ext4, Password protect volume (LUKS), name $L"
  expect_media "$D"
  f=$(blk_type "$D") || fail "cannot read the type of $L"; [ "$f" = crypt ] || fail "$L is not an encrypted (LUKS) volume"
  say "LUKS ([PHOTO]):"
  st=$(luks_status "$D") && [ -n "$st" ] || fail "cryptsetup status"
  grep -E ' type:| cipher:| device:' <<< "$st"
  grep -q 'type: *LUKS2' <<< "$st" || fail "$L is not LUKS2"
  u=$(luks_uuid "$D") || fail "cannot read $L's LUKS UUID"
  for x in $LABELS; do x=C_$(var "$x"); [ "${!x}" != "$u" ] || fail "this LUKS UUID was already recorded for another stick"; done
  f=$(ls -A "$D") || fail "cannot list $L"
  to_lines a "$f" || fail "cannot read $L's listing"
  for x in "${a[@]}"; do [ -z "$x" ] || [ "$x" = lost+found ] || fail "$L is not empty: format it again"; done
  cp "$W/$K.key.pem" "$D/key.pem" && cp "$W/$K.pub.der" "$D/key.pub.der" || fail "could not write to $L"
  fp=$([ "$K" = SLH ] && echo "$SLH_FP" || echo "$NEXT_FP")
  printf 'Tessera %s key (%s), written %s\nfingerprint (SHA-256 of key.pub.der) %s\n' \
    "$K" "$ALG" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$fp" > "$D/fingerprint.txt" || fail "write fingerprint.txt"
  sync || fail "sync"
  cmp -s "$D/key.pem" "$W/$K.key.pem" && cmp -s "$D/key.pub.der" "$W/$K.pub.der" || fail "$L does not read back equal"
  printf -v "$c" '%s' "$u"; save
  ls -l "$D" || fail "cannot list $L"
  echo "  $L LUKS UUID: $u"
  pass "copy $L. Eject $L in Files, remove it, put it in the DONE place."
}

step_restore() {
  local c r
  load; need_key_label "${1:-}"
  c=C_$X; r=R_$X
  [ -n "${!c}" ] || fail "$L has not been written in this session: run 'copy ${L#"$P"}' first"
  [ -z "${!r}" ] || fail "$L has already passed its restore test"
  unlock_fresh "$L" "$D" "${!c}"
  say "Restoring from $L ([PHOTO]):"
  check_copy "$K" "$D"
  printf -v "$r" '%s' "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
  if [ "$K" = NEXT ] && [ -n "$R_NEXT_1" ] && [ -n "$R_NEXT_2" ]; then
    gone "$W/NEXT.key.pem"; gone "$W/NEXT.pub.der"
    echo "  The NEXT key's file is removed from this session's working directory."
  fi
  save
  wait_removed "$L" "${!c}"
  pass "restore $L"
}

# ---- inventory: all four copies once more, just before anything is signed (Codex r1 H2) ----
step_inventory() {
  local x l k d u
  load
  for x in R_SLH_1 R_SLH_2 R_NEXT_1 R_NEXT_2; do [ -n "${!x}" ] || fail "all four restore tests come first"; done
  [ -z "$INV" ] || fail "the inventory was already done"
  [ ! -e "$W/NEXT.key.pem" ] || fail "the NEXT key is still in memory"
  for l in $LABELS; do
    case "$l" in SLH*) k=SLH;; *) k=NEXT;; esac
    x=C_$(var "$l"); u=${!x}; d=$M/$P$l
    say "=== $P$l: take it from the DONE place and insert it (do not unlock it yet). Then press Enter."; read -r _
    unlock_fresh "$P$l" "$d" "$u"
    check_copy "$k" "$d"
    wait_removed "$P$l" "$u"
  done
  INV=$(date -u +%Y-%m-%dT%H:%M:%SZ); save
  say "All four copies are present, each with its recorded LUKS UUID, each reproducing its fingerprint ([PHOTO])."
  pass "inventory"
}

# ---- the re-anchoring statement, signed by the SLH key ----
step_statement() {
  local kind STMT v h
  load
  [ -n "$INV" ] || fail "run 'inventory' first"
  [ -z "$STMT_SHA" ] || fail "the statement was already signed in this session"
  expect_media
  kind=PRODUCTION; [ "$MODE" = dryrun ] && kind="DRY RUN, THROWAWAY KEYS, NOT A TESSERA STATEMENT"
  rm -f "$W/statement.txt"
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
  hash_to STMT "$W/statement.txt"; echo "  sha256 $(g8 "$STMT")"
  ask "It reads as the template you read in Part 1, with the SLH and NEXT fingerprints you photographed?"
  slh_sign "$W/SLH.key.pem" "$W/statement.txt" "$W/statement.txt.slhdsa.sig"
  v=$(slh_verify "$W/SLH.pub.der" "$W/statement.txt" "$W/statement.txt.slhdsa.sig")
  [ "$v" = "Signature Verified Successfully" ] && [ "$(wc -c < "$W/statement.txt.slhdsa.sig")" -eq $SLH_LEN ] \
    || fail "the statement's signature does not verify"
  hash_to h "$W/statement.txt.slhdsa.sig"
  STMT_SHA=$STMT; save
  say "Signed by the SLH key ([PHOTO]):"
  echo "  statement sha256 $(g8 "$STMT")"
  echo "  signature sha256 $(g8 "$h")"
  echo "  signature $SLH_LEN bytes; openssl: $v"
  pass "statement"
}

# ---- both release signatures over the one in-memory copy of the archive ----
step_sign() {
  local A serial card t H vs rc v h h1 h2
  load
  [ -n "$STMT_SHA" ] || fail "run 'statement' first"
  [ -z "$SIGNED" ] || fail "already signed in this session"
  expect_media
  hash_to h "$W/$NAME"; [ "$h" = "$ARCH_SHA" ] || fail "the archive in memory changed since start"
  A=$W/$NAME
  case "$MODE" in
  sign)
    ask "Paper, ORCID and screen all read CADC 96CF 0023 55F8 E83F E97F AFF8 0961 D825 035E?"
    gpg --import "$W/release.pub.asc" 2>/dev/null || fail "import release.pub.asc"
    say "Insert YubiKey B now, then press Enter."; read -r _
    for t in 1 2 3; do gpg --card-status >/dev/null 2>&1 && break; sleep 2; done
    gpg --card-status | grep -E 'Serial|Signature key'
    serial=$(gpg --card-status 2>/dev/null | sed -n 's/^Serial number[ .]*: *//p')
    card=$(gpg --with-colons --card-status 2>/dev/null | awk -F: '$1=="fpr"{print toupper($2)}')
    [ "$serial" = "$REL_SERIAL" ] && [ "$card" = "$REL_FPR" ] || fail "the card is not YubiKey B (serial '$serial', key '$card'): remove it"
    SIGNER=$REL_FPR; cp "$W/release.pub.asc" "$W/p256.pub" || fail "copy";;
  *)
    say "Dry run: a throwaway P-256 key in memory stands in for YubiKey B."
    gpg --batch --pinentry-mode loopback --passphrase '' --quick-generate-key \
      "DRY RUN THROWAWAY P-256 key, $T0 <throwaway@invalid>" nistp256 sign never 2>/dev/null || fail "throwaway key"
    SIGNER=$(gpg --with-colons --list-secret-keys 2>/dev/null | awk -F: '$1=="fpr"{print toupper($10); exit}')
    [ -n "$SIGNER" ] && [ "$SIGNER" != "$REL_FPR" ] || fail "throwaway key"
    gpg --export "$SIGNER" > "$W/p256.pub" 2>/dev/null && [ -s "$W/p256.pub" ] || fail "throwaway key export"
    echo "  throwaway key $SIGNER";;
  esac
  say "The archive you are signing, in memory since start:"
  echo "  $(g8 "$ARCH_SHA")"
  ask "This equals the archive value printed at this step on your sheet? This signs with both keys."
  case "$MODE" in
  sign)
    say "Enter the user PIN, then touch YubiKey B when it blinks."
    gpg --local-user "$REL_FPR!" --digest-algo SHA256 --output "$A.sig" --detach-sign "$A" || fail "P-256 signing failed: remove YubiKey B"
    say "Remove YubiKey B now, then press Enter."; read -r _
    gpg --card-status >/dev/null 2>&1 && fail "YubiKey B is still inserted: remove it";;
  *)
    gpg --batch --pinentry-mode loopback --passphrase '' --local-user "$SIGNER!" --digest-algo SHA256 \
      --output "$A.sig" --detach-sign "$A" 2>/dev/null || fail "throwaway P-256 signing failed";;
  esac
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
  gpg --homedir "$H" --status-file "$H/status" --verify "$A.sig" "$A" 2>/dev/null; rc=$?
  vs=$(awk '$2=="VALIDSIG"{print $3, $12}' "$H/status") || fail "cannot read gpg's status"
  gpgconf --homedir "$H" --kill all 2>/dev/null; rm -rf "$H"
  [ "$rc" -eq 0 ] && [ "$vs" = "$SIGNER $SIGNER" ] || fail "gpg does not verify the P-256 signature with only that key (exit $rc, $vs)"
  echo "  P-256 VERIFIED by gpg (exit 0) with a keyring holding only that key"
  v=$(slh_verify "$W/SLH.pub.der" "$A" "$A.slhdsa.sig"); echo "  SLH-DSA openssl: $v"
  [ "$v" = "Signature Verified Successfully" ] || fail "the SLH-DSA signature does not verify"
  rt "$A" "$A.slhdsa.sig" "$W/SLH.pub.der" "$SLH_FP" <<'EOF' || fail "the SLH-DSA signature fails R3a"
import importlib.util, sys
s = importlib.util.spec_from_file_location('rt', sys.argv[1]); rt = importlib.util.module_from_spec(s); s.loader.exec_module(rt)
r = lambda p: open(p, 'rb').read()
rt.verify_slh(r(sys.argv[2]), r(sys.argv[3]), r(sys.argv[4]), sys.argv[5])
print('  SLH-DSA R3a PASS: %d bytes, key hashes to the fingerprint, verified' % len(r(sys.argv[3])))
EOF
  hash_to h "$A"; [ "$h" = "$ARCH_SHA" ] || fail "the archive changed during signing"
  hash_to h1 "$A.sig"; hash_to h2 "$A.slhdsa.sig"
  gone "$W/SLH.key.pem"
  SIGNED=1; save
  say "Both signatures ([PHOTO]), over the archive"
  echo "  $(g8 "$ARCH_SHA")"
  echo "  P-256 .sig          $(g8 "$h1")"
  echo "  SLH-DSA .slhdsa.sig $(g8 "$h2")  ($(wc -c < "$A.slhdsa.sig") bytes)"
  echo "  The SLH key's file is removed from this session's working directory."
  pass "sign. Next: format OUT, then: out"
}

# ---- OUT: public files only, read back ----
step_out() {
  local u S A SLHPUB FILES f g x c r pems inc tv
  load
  [ -n "$SIGNED" ] || fail "run 'sign' first"
  [ -z "$OUTDONE" ] || fail "OUT was already written"
  [[ $IMAGE =~ ^[0-9a-f]{64}$ ]] || fail "this session holds no image identifier from 'start'"
  tv=$(tails_version) || fail "$OSREL does not identify Tails and its version"
  pems=$(find "$W" -name '*.pem') || fail "cannot search $W"
  [ -z "$pems" ] || fail "a private key file is still in $W"
  mounted_at "$OUT" || fail "$OUT is not mounted: format the stick FAT, volume name ${OUT##*/}, open it in Files"
  expect_media "$OUT"
  f=$(ls -A "$OUT") || fail "cannot list ${OUT##*/}"; [ -z "$f" ] || fail "${OUT##*/} is not empty: format it again"
  u=$(vol_uuid "$OUT") || fail "cannot read OUT's UUID"; [ "$u" != "$INPUT_UUID" ] || fail "OUT's UUID equals INPUT's"
  say "The stick:"; f=$(vol "$OUT") || fail "cannot read OUT"; echo "  ${OUT##*/}: $f"
  ask "This is the stick you just formatted as ${OUT##*/}?"
  S=$W/out; rm -rf "$S"; mkdir "$S" || fail "mkdir"
  A=$W/$NAME; SLHPUB=${F}release-slhdsa-$SLH_FP.pub.der
  cp "$A.sig" "$S/$F$NAME.sig" && cp "$A.slhdsa.sig" "$S/$F$NAME.slhdsa.sig" && cp "$W/SLH.pub.der" "$S/$SLHPUB" \
    || fail "staging"
  cp "$W/statement.txt" "$S/${F}reanchor-statement.txt" \
    && cp "$W/statement.txt.slhdsa.sig" "$S/${F}reanchor-statement.txt.slhdsa.sig" || fail "staging"
  case "$MODE" in dryrun*) cp "$W/p256.pub" "$S/${F}p256.pub.pgp" || fail "staging";; esac
  { case "$MODE" in dryrun*) echo "DRY RUN: THROWAWAY KEYS. NOTHING HERE IS A TESSERA RELEASE OR STATEMENT.";; esac
    echo "mode $MODE"; echo "tails $tv"; echo "image $IMAGE"
    echo "started $T0"; echo "finished $(date -u +%Y-%m-%dT%H:%M:%SZ)"
    gpg --version | head -1; openssl version
    echo "p256 signer $SIGNER"
    echo "slh key $ALG sha256(DER SPKI) $SLH_FP"
    echo "next key $ALG sha256(DER SPKI) $NEXT_FP"
    for x in SLH_1 SLH_2 NEXT_1 NEXT_2; do c=C_$x; r=R_$x
      echo "copy $P$(echo "$x" | tr _ -) LUKS2 UUID ${!c} restore PASS ${!r} inventory PASS $INV"; done
    echo "$ARCH_SHA  $NAME"
    (cd "$S" && sha256sum -- *); } > "$W/record.tmp" && mv "$W/record.tmp" "$S/${F}record.txt" || fail "record.txt"
  grep -l 'PRIVATE KEY' "$S"/*; g=$?
  [ "$g" -eq 1 ] || fail "a staged file holds a private key, or grep failed (exit $g): nothing written to OUT"
  FILES=$(cd "$S" && ls -A) && [ -n "$FILES" ] || fail "cannot list the staging"
  FILES=$(sort <<< "$FILES") && [ -n "$FILES" ] || fail "cannot sort the staging list"
  inc=${F}INCOMPLETE
  WRITING=1; trap 'quarantine "interrupted while writing OUT"' INT TERM HUP
  # A marker first: if the session dies before the end, OUT carries INCOMPLETE and is quarantined (M6).
  echo "OUT was not completed: QUARANTINED" > "$OUT/$inc" && sync || quarantine "could not write the INCOMPLETE marker"
  for f in $FILES; do cp "$S/$f" "$OUT/$f" || quarantine "could not write $f"; done
  sync || quarantine "sync failed"
  for f in $FILES; do cmp -s "$OUT/$f" "$S/$f" || quarantine "OUT's $f does not read back equal"; done
  rm -f "$OUT/$inc" && sync && [ ! -e "$OUT/$inc" ] || quarantine "could not remove the INCOMPLETE marker"
  g=$(ls -A "$OUT") || quarantine "could not list OUT"
  g=$(sort <<< "$g") || quarantine "could not sort OUT's listing"
  [ "$g" = "$FILES" ] || quarantine "OUT holds other files"
  OUTDONE=1; save
  say "OUT ([PHOTO]):"; (cd "$OUT" && sha256sum $FILES) || quarantine "could not hash OUT"
  trap - INT TERM HUP
  pass "out ($MODE). Now your own check of ${OUT##*/} (the sheet's next step); only then shut down."
}

step_status() {
  local x c r
  [ -f "$STATE" ] || { echo "no session yet"; exit 0; }
  . "$STATE"; paths
  echo "mode $MODE, started $T0; archive ${ARCH_SHA:0:8}...${ARCH_SHA:56:8}"
  echo "SLH ${SLH_FP:-not generated}"; echo "NEXT ${NEXT_FP:-not generated}"
  for x in SLH_1 SLH_2 NEXT_1 NEXT_2; do c=C_$x; r=R_$x
    echo "  $P$(echo "$x" | tr _ -): written ${!c:-no}, restored ${!r:-no}"; done
  echo "inventory ${INV:-no}; statement ${STMT_SHA:-not signed}; release signed ${SIGNED:-no}; OUT written ${OUTDONE:-no}"
}

# ---- dispatch ----
case "${1:-}" in
  platform) step_platform "${2:-}";; start) step_start "${2:-}";; keygen) step_keygen "${2:-}";;
  copy) step_copy "${2:-}";; restore) step_restore "${2:-}";; inventory) step_inventory;;
  statement) step_statement;; sign) step_sign;; out) step_out;; status) step_status;;
  *) echo "steps: platform RT | start sign|dryrun | keygen SLH|NEXT | copy L | restore L | inventory |"
     echo "       statement | sign | out | status"
     exit 2;;
esac
