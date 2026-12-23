#!/usr/bin/env bash
# Does sign-release.sh see an encrypted stick on Tails the way it expects to? (Codex tails-paths r1, remaining checks.)
# It runs the script's OWN functions on one LUKS stick: locked, unlocked, read-only, removed. It makes no key and needs
# no session. It writes only when every check on the stick has passed: one empty file with a fresh name, then removed. Usage: bash tails-probe.sh SIGN_RELEASE_SH LABEL
set -uo pipefail
S=${1:?sign-release.sh}; L=${2:?the stick\'s volume name, e.g. DRY-SLH-1}
case "$L" in DRY-SLH-1|DRY-SLH-2|DRY-NEXT-1|DRY-NEXT-2) ;; *) echo "only a DRY- key stick"; exit 2;; esac
T=$(mktemp) || exit 2; trap 'rm -f "$T"' EXIT
sed '/^# ---- dispatch ----$/,$d' "$S" > "$T" && grep -q '^unlock_fresh()' "$T" || { echo "not sign-release.sh"; exit 2; }
. "$T"
D=$M/$L; bad=0
ok()  { echo "  ok    $*"; }
no()  { echo "  WRONG $*"; bad=$((bad + 1)); }
stop() { [ "$bad" -eq "$1" ] || { printf '\n==> PROBE: stopped, %s WRONG above; nothing was written to a stick\n\n' "$bad"; exit 1; }; }
try() { local n=$1 o; shift; if o=$("$@" 2>&1); then ok "$n"; else no "$n: $(tr '\n' ' ' <<< "$o")"; fi; }
sudo -v || exit 2
echo "Tails probe, stick $L at $D"
say "1. This boot"
v=$(tails_version) && ok "Tails $v" || no "Tails not identified"
v=$(image_id) && ok "image ${v% *}, ${v#* } files" || no "image not identified"
v=$(findmnt -n -o FSTYPE --target /tmp); [ "$v" = tmpfs ] && ok "/tmp is tmpfs" || no "/tmp is '$v', not tmpfs"
# The session's own checks, told that the network is down (this probe may run online).
sess() { ip() { :; }; cat() { case "$1" in */operstate) echo down;; *) command cat "$@";; esac; }; session_checks; }
try "session checks (mounts, swap)" sess
try "no stick open, nothing unlocked" expect_media
b0=$bad
o0=$(luks_devs) || no "cannot list encrypted devices"   # the internal disk may hold some
say "2. Insert $L and do NOT unlock it (Cancel any passphrase window). Then press Enter."; read -r _
o=$(luks_devs) || no "cannot list encrypted devices"; stop "$b0"
o=$(while read -r x; do grep -qxF -- "$x" <<< "$o0" || printf '%s\n' "$x"; done <<< "$o")
n=$(grep -c . <<< "$o")
[ "$n" -eq 1 ] && ok "one new encrypted device: $o" || no "$n new encrypted devices: $o"
stop "$b0"
dev=${o%% *}; u=${o#* }
v=$(crypt_over "$dev") && [ -z "$v" ] && ok "it is locked" || no "it is not seen as locked"
try "nothing open while locked" expect_media
say "3. Unlock $L in Files (choose 'Forget password immediately'). Then press Enter."; read -r _
stop "$b0"
( mounted_at "$D" ) && ok "mounted at $D" || no "not mounted at $D; mounts there: $(media_mounts)"
v=$(crypt_over "$dev") && [ -n "$v" ] && ok "seen as unlocked" || no "not seen as unlocked"
v=$(blk_type "$D"); [ "$v" = crypt ] && ok "type crypt" || no "type '$v', not crypt"
v=$(luks_uuid "$D") && [ "$v" = "$u" ] && ok "same LUKS UUID, $u" || no "LUKS UUID '$v', was '$u'"
v=$(luks_status "$D") && grep -q 'type: *LUKS2' <<< "$v" && ok "LUKS2" || no "cryptsetup status: $v"
try "only this stick is open" expect_media "$D"
v=$(ls -A "$D") && { [ -z "$v" ] || [ "$v" = lost+found ]; } && ok "empty apart from lost+found" || no "not empty, or unreadable: $v"
v=$(lsb -nrso NAME,TYPE "$dev" | sed -n 's/ disk$//p') && [ -n "$v" ] && v=$(lsb -ndo TRAN "/dev/$v") && [ "$v" = usb ] \
  && ok "on a USB stick" || no "not seen as a USB stick ('$v')"
stop "$b0"                                       # nothing below runs unless all of the above identified the stick
f=$(mktemp "$D/probe.XXXXXX") && rm "$f" && ok "you can write to it" || no "you cannot write to it"
remount_ro "$D" && ok "made read-only" || no "not read-only: $(findmnt -n -o OPTIONS --target "$D")"
say "4. Eject $L in Files and remove it. Then press Enter."; read -r _
v=$(luks_dev "$u") && [ -z "$v" ] && ok "seen as removed" || no "still seen: $v"
try "nothing open afterwards" expect_media
[ "$bad" -eq 0 ] && printf '\n==> PROBE: all as expected\n\n' || { printf '\n==> PROBE: %s WRONG, see above\n\n' "$bad"; exit 1; }
