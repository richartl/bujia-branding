#!/usr/bin/env bash
# Login helper for the Bujia iCloud ingest. Never prints or logs secrets.
#   ICLOUD_USER=... ICLOUD_PASSWORD=... login.sh start     # starts background login (Apple pushes 2FA code to the iPhone)
#   login.sh code <6 digits>   (or ICLOUD_MFA_CODE=... login.sh code | echo 123456 | login.sh code)
#   login.sh status            # prints state: STARTING|PASSWORD_SENT|WAITING_MFA|MFA_SENT|OK|FAILED:...
#   login.sh verify            # proves the saved session works and that album "Bujia" exists (no password needed)
set -euo pipefail
BASE=/home/box/icloud-bujia
ICLOUDPD_BIN=${ICLOUDPD_BIN:-/home/box/tools/icloudpd/bin/icloudpd}
umask 077
cmd=${1:-}
case "$cmd" in
  start)
    : "${ICLOUD_USER:?set ICLOUD_USER}"; : "${ICLOUD_PASSWORD:?set ICLOUD_PASSWORD}"
    printf 'ICLOUD_USER=%q\n' "$ICLOUD_USER" > "$BASE/config.env"   # not secret; ingest.sh reads it
    rm -f "$BASE/mfa_code"; echo "STARTING" > "$BASE/login.status"
    nohup "$BASE/login.py" >/dev/null 2>&1 &
    echo "login started (pid $!). Apple should push a code to the iPhone; then run: login.sh code <code>"
    for _ in $(seq 1 45); do
      s=$(head -1 "$BASE/login.status" 2>/dev/null || true)
      case "$s" in WAITING_MFA|OK|FAILED*) break;; esac; sleep 1
    done
    echo "status: $(head -1 "$BASE/login.status")" ;;
  code)
    code=${2:-${ICLOUD_MFA_CODE:-}}
    [ -n "$code" ] || read -r code
    [ -n "$code" ] || { echo "no code given" >&2; exit 2; }
    printf '%s\n' "$code" > "$BASE/mfa_code"
    for _ in $(seq 1 90); do
      s=$(head -1 "$BASE/login.status" 2>/dev/null || true)
      case "$s" in OK|FAILED*) break;; WAITING_MFA) [ -e "$BASE/mfa_code" ] || true;; esac; sleep 1
    done
    echo "status: $(head -1 "$BASE/login.status")" ;;
  status) cat "$BASE/login.status" 2>/dev/null || echo "NO_LOGIN_YET" ;;
  verify)
    # shellcheck disable=SC1091
    source "$BASE/config.env"
    out=$(timeout 120 "$ICLOUDPD_BIN" --username "$ICLOUD_USER" --list-albums --cookie-directory "$BASE/cookies" \
          --password-provider console --mfa-provider console --log-level info --no-progress-bar </dev/null 2>&1) || {
      echo "SESSION_INVALID: login needed again (run login.sh start)"; echo "$out" | grep -iE 'error|password|code' | head -3; exit 1; }
    echo "$out" | sed -n '1,60p'
    if echo "$out" | grep -qix 'bujia'; then echo "SESSION_OK: album 'Bujia' found"; else echo "SESSION_OK but album 'Bujia' NOT found in the list above"; exit 3; fi ;;
  *) sed -n '2,6p' "$0"; exit 2;;
esac
