#!/usr/bin/env bash
# One-time: configure rclone remote "bujiadrive" -> Drive bujiaprojectmusic, rooted at 00 Entrada.
# The OAuth token comes from env RCLONE_DRIVE_TOKEN (JSON printed by `rclone authorize "drive" --drive-scope drive`
# on a computer with a browser, logged in as bujiaprojectmusic@gmail.com). Never put it in chat/argv.
set -euo pipefail
: "${RCLONE_DRIVE_TOKEN:?set RCLONE_DRIVE_TOKEN}"
umask 077
BASE=/home/box/icloud-bujia
cat > "$BASE/rclone.conf" <<CONF
[bujiadrive]
type = drive
scope = drive
root_folder_id = 1rck2vxd_SO0b_HgzHoL8ORd3X3Mp53NZ
token = $RCLONE_DRIVE_TOKEN
CONF
chmod 600 "$BASE/rclone.conf"
export RCLONE_CONFIG="$BASE/rclone.conf"
echo "testing: listing 00 Entrada (top level only)"
/home/box/tools/rclone lsf bujiadrive: --max-depth 1 | head -20
/home/box/tools/rclone about bujiadrive: 2>&1 | head -4 || true
echo "rclone remote OK"
