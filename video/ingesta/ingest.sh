#!/usr/bin/env bash
# Ingest NEW items of the iCloud album "Bujia" -> Drive (bujiaprojectmusic) 00 Entrada/"AAAA-MM-DD - titulo".
# Usage: ingest.sh [options] "titulo"
#   --dry-run            only print what iCloud would download + what is pending locally; changes nothing
#   --date YYYY-MM-DD    date for the folder name (default: today, America/Mexico_City)
#   --since YYYY-MM-DD   only consider assets created on/after this date (use on the FIRST run to skip old clips)
#   --expect N           warn if fewer than N new items are found (clip may not have finished uploading to iCloud)
#   --videos-only        skip photos (live-photo videos are still downloaded unless --skip-live-photos)
#   --skip-live-photos   skip the .MOV part of Live Photos
#   --upload MODE        auto (default: rclone if configured, else manifest) | rclone | manifest | none
#   --no-download        skip the iCloud step, just (re)stage/upload what is already in the mirror
# Other commands:
#   ingest.sh --mark-uploaded MANIFEST [--only NAME...] [--drive-id NAME=ID...]   record items uploaded by the assistant
#   ingest.sh --baseline         mark everything already in the local mirror as handled (no upload)
#   ingest.sh --list-state       show what has been uploaded
set -uo pipefail
BASE=/home/box/icloud-bujia
MIRROR=$BASE/mirror            # persistent copy of the album, flat (originals)
STATE=$BASE/state/uploaded.json
STAGE_ROOT=/workspace/icloud-bujia-staging   # must be under /workspace for the UploadFile tool
ENTRADA_ID=1rck2vxd_SO0b_HgzHoL8ORd3X3Mp53NZ # Drive: 00 Entrada (bujiaprojectmusic@gmail.com)
ALBUM=${ALBUM:-Bujia}
ICLOUDPD_BIN=${ICLOUDPD_BIN:-/home/box/tools/icloudpd/bin/icloudpd}
RCLONE=/home/box/tools/rclone
export RCLONE_CONFIG=$BASE/rclone.conf
RCLONE_REMOTE=${RCLONE_REMOTE:-bujiadrive}
TOOL="python3 $BASE/ingest_tool.py"
umask 077
export TZ=America/Mexico_City
mkdir -p "$MIRROR" "$BASE/state" "$STAGE_ROOT" "$BASE/logs"

DRY=0; DATE=$(date +%F); SINCE=""; EXPECT=""; VIDEOS_ONLY=0; NOLIVE=0; UPLOAD=auto; NODL=0; TITLE=""
case "${1:-}" in
  --mark-uploaded) shift; man=${1:?manifest}; shift
    only=(); ids=(); mode=""
    while [ $# -gt 0 ]; do case "$1" in --only) mode=only;; --drive-id) mode=ids;; *) [ "$mode" = only ] && only+=("$1"); [ "$mode" = ids ] && ids+=("$1");; esac; shift; done
    args=(--state "$STATE" --manifest "$man"); [ ${#only[@]} -gt 0 ] && args+=(--only "${only[@]}"); [ ${#ids[@]} -gt 0 ] && args+=(--drive-id "${ids[@]}")
    exec $TOOL mark "${args[@]}";;
  --baseline) exec $TOOL baseline --mirror "$MIRROR" --state "$STATE";;
  --list-state) exec $TOOL list --state "$STATE";;
esac
while [ $# -gt 0 ]; do case "$1" in
  --dry-run) DRY=1;; --date) DATE=$2; shift;; --since) SINCE=$2; shift;; --expect) EXPECT=$2; shift;;
  --videos-only) VIDEOS_ONLY=1;; --skip-live-photos) NOLIVE=1;; --upload) UPLOAD=$2; shift;; --no-download) NODL=1;;
  -h|--help) sed -n '2,20p' "$0"; exit 0;;
  -*) echo "unknown option $1" >&2; exit 2;; *) TITLE=$1;; esac; shift; done
[ -n "$TITLE" ] || { echo 'falta el título: ingest.sh "titulo"' >&2; exit 2; }
# folder-name safe title: no slashes/control chars
SAFE_TITLE=$(printf '%s' "$TITLE" | tr '/\\' '--' | tr -d '\000-\037' | sed 's/^ *//;s/ *$//')
FOLDER="$DATE - $SAFE_TITLE"
STAGING="$STAGE_ROOT/$FOLDER"
MANIFEST="$STAGE_ROOT/$FOLDER/manifest.json"

echo "== Bujia ingest =="; echo "album: $ALBUM | folder: $FOLDER | dry-run: $DRY"
[ -f "$BASE/config.env" ] && source "$BASE/config.env"
IC=(--cookie-directory "$BASE/cookies" --password-provider console --mfa-provider console --log-level info --no-progress-bar)

if [ "$NODL" = 0 ]; then
  : "${ICLOUD_USER:?no hay sesión: corre login.sh start primero}"
  # 1) the album must exist (never fall back to the whole library)
  albums=$(timeout 180 "$ICLOUDPD_BIN" --username "$ICLOUD_USER" --list-albums "${IC[@]}" </dev/null 2>&1) || {
    echo "ERROR: sesión de iCloud inválida o expirada -> corre login.sh start de nuevo"; echo "$albums" | grep -iE 'error|password|code' | head -3; exit 10; }
  if ! printf '%s\n' "$albums" | grep -qxF "$ALBUM"; then
    echo "ERROR: no encuentro el álbum '$ALBUM'. Álbumes visibles:"; printf '%s\n' "$albums" | sed 's/^/   /'; exit 11; fi
  OPTS=(--username "$ICLOUD_USER" --album "$ALBUM" --directory "$MIRROR" --folder-structure none --size original
        --live-photo-size original --live-photo-mov-filename-policy suffix "${IC[@]}")
  [ -n "$SINCE" ] && OPTS+=(--skip-created-before "$SINCE")
  [ "$VIDEOS_ONLY" = 1 ] && OPTS+=(--skip-photos)
  [ "$NOLIVE" = 1 ] && OPTS+=(--skip-live-photos)
  # (no --auto-delete / --delete-* / --keep-icloud-* : this script never modifies iCloud)
  if [ "$DRY" = 1 ]; then
    echo "-- iCloud: items that WOULD be downloaded (not yet in the local mirror):"
    new_icloud=$(timeout 600 "$ICLOUDPD_BIN" "${OPTS[@]}" --only-print-filenames </dev/null 2>&1 | grep -iE '\.(mov|mp4|m4v|heic|heif|jpe?g|png|dng)\b' | sed 's/^/   /')
    [ -n "$new_icloud" ] && echo "$new_icloud" || echo "   (none)"
    [ -n "$EXPECT" ] && echo "   (esperabas $EXPECT; contados: $(printf '%s' "$new_icloud" | grep -c . || true))"
  else
    before=$(ls "$MIRROR" | wc -l)
    echo "-- downloading new items from iCloud album '$ALBUM' (originals)..."
    timeout 14400 "$ICLOUDPD_BIN" "${OPTS[@]}" </dev/null 2>&1 | tee "$BASE/logs/last-download.log" | grep -vE '^\s*$' | tail -n 40
    rc=${PIPESTATUS[0]}
    [ "$rc" = 0 ] || { echo "ERROR: icloudpd salió con código $rc (ver logs/last-download.log)"; exit 12; }
    echo "   mirror: $before -> $(ls "$MIRROR" | wc -l) files"
  fi
fi

# 2) what is pending (in the mirror but never uploaded)
pend=$($TOOL pending --mirror "$MIRROR" --state "$STATE")
n=$(echo "$pend" | jq length)
echo "-- pending upload: $n item(s)"
echo "$pend" | jq -r '.[] | "   \(.name)  (\(.size/1048576|floor) MB)"'
if [ -n "$EXPECT" ] && [ "$n" -lt "$EXPECT" ]; then
  echo "WARNING: esperabas $EXPECT y solo hay $n. Los que falten probablemente aún no terminan de subir a iCloud desde el iPhone (Fotos > abajo 'Subiendo...'). Reintenta en unos minutos."; fi
if [ "$n" = 0 ]; then echo "Nada nuevo en el álbum '$ALBUM'."; exit 0; fi
if [ "$DRY" = 1 ]; then echo "(dry-run: no se prepara carpeta ni se sube nada)"; exit 0; fi

# 3) stage (hardlinks, no copy) + manifest
mkdir -p "$STAGING"
$TOOL stage --mirror "$MIRROR" --state "$STATE" --staging "$STAGING" --folder "$FOLDER" --parent "$ENTRADA_ID" --out "$MANIFEST" || exit 13
cp "$MANIFEST" "$BASE/last-manifest.json"
echo "-- staged in $STAGING ; manifest: $MANIFEST"

# 4) upload
method=$UPLOAD
if [ "$method" = auto ]; then
  if [ -x "$RCLONE" ] && "$RCLONE" listremotes 2>/dev/null | grep -qx "$RCLONE_REMOTE:"; then method=rclone; else method=manifest; fi; fi
case "$method" in
  rclone)
    echo "-- uploading with rclone to Drive: 00 Entrada/$FOLDER ..."
    # remote root_folder_id = 00 Entrada, so the destination is just the subfolder name
    "$RCLONE" copy "$STAGING" "$RCLONE_REMOTE:$FOLDER" --exclude manifest.json --transfers 2 --drive-chunk-size 128M \
        --retries 3 --stats 30s --stats-one-line -v 2>&1 | tail -n 15
    [ "${PIPESTATUS[0]}" = 0 ] || { echo "ERROR: rclone copy falló; nada marcado como subido"; exit 14; }
    if "$RCLONE" check "$STAGING" "$RCLONE_REMOTE:$FOLDER" --exclude manifest.json --size-only 2>&1 | tail -3 | grep -q '0 differences found'; then
      $TOOL mark --state "$STATE" --manifest "$MANIFEST" --include-over-limit
      echo "UPLOADED OK -> Drive: 00 Entrada / $FOLDER"
    else echo "ERROR: verificación rclone falló; no marqué nada"; exit 15; fi ;;
  manifest)
    over=$(jq '[.items[]|select(.over_limit)]|length' "$MANIFEST")
    echo "-- upload method: MANIFEST (el asistente sube con la herramienta UploadFile; límite 100 MB por archivo)"
    echo "   Drive parent (00 Entrada): $ENTRADA_ID ; crear subcarpeta: '$FOLDER'"
    jq -r '.items[] | "   \(if .over_limit then "TOO BIG " else "upload  " end) \(.path)"' "$MANIFEST"
    [ "$over" -gt 0 ] && echo "   WARNING: $over archivo(s) >95 MB no se pueden subir con UploadFile. Configura rclone (README, sección 'Subidas grandes') y vuelve a correr con --no-download."
    echo "   Después de subir: ingest.sh --mark-uploaded $MANIFEST [--only NAME...] [--drive-id NAME=ID...]" ;;
  none) echo "-- upload skipped (--upload none)";;
  *) echo "unknown upload mode $method"; exit 2;;
esac
