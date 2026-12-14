#!/usr/bin/env bash
# Installs the steward's daily check as a user systemd timer on the NUC (linger is on).
# Copies the check and the mail guard out of the repository so the timer doesn't depend on the checked-out branch;
# rerun after any of them changes. Expects the venv at ~/.local/share/tessera-steward/venv (msal, cryptography).
set -euo pipefail
SRC="$(cd "$(dirname "$0")" && pwd)"
SHARE="$HOME/.local/share/tessera-steward"; UNIT="$HOME/.config/systemd/user"
mkdir -p "$SHARE" "$UNIT"
install -m 0755 "$SRC/steward-daily-check.sh" "$SHARE/steward-daily-check.sh"
install -m 0644 "$SRC/steward-graph.py" "$SHARE/steward-graph.py"
install -m 0644 "$SRC/steward-requests.py" "$SHARE/steward-requests.py"
install -m 0644 "$SRC/alarm-senders.txt" "$SHARE/alarm-senders.txt"
cat > "$UNIT/tessera-steward-check.service" <<EOF
[Unit]
Description=Tessera steward daily check (read-only)
[Service]
Type=oneshot
ExecStart=$SHARE/steward-daily-check.sh --scheduled
EOF
cat > "$UNIT/tessera-steward-check.timer" <<EOF
[Unit]
Description=Tessera steward daily check
[Timer]
OnCalendar=*-*-* 21:17:00 UTC
Persistent=true
[Install]
WantedBy=timers.target
EOF
systemctl --user daemon-reload
systemctl --user enable --now tessera-steward-check.timer
systemctl --user list-timers tessera-steward-check.timer --no-pager
