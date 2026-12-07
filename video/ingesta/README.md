# Bujia: iCloud album "Bujia" -> Drive (bujiaprojectmusic) ingest

La copia de este repositorio está en `video/ingesta/`. En la computadora del asistente los scripts corren desde `/home/box/icloud-bujia/`; las rutas absolutas de abajo son de esa máquina, no del repositorio. El destino en Drive es **00 Entrada** (id `1rck2vxd_SO0b_HgzHoL8ORd3X3Mp53NZ`; antes Bujia Video > Entrada). No se versionan `config.env`, `rclone.conf`, `cookies/`, `mirror/`, `state/`, `logs/` ni `mfa_code`.

On-demand pipeline. Ricardo says: **"sube los clips de Bujia, título: X"** -> assistant runs `ingest.sh "X"`.
Only the album **Bujia** is read (`--album Bujia`). Nothing is ever deleted/changed in iCloud
(no --auto-delete / --delete-* / --keep-icloud-* flags are used). No secrets are stored in this file.

## Layout
- `/home/box/tools/icloudpd/` icloudpd 1.35.0 (uv venv; `bin/icloudpd`, plus pexpect for the login driver)
- `/home/box/tools/rclone` rclone v1.76.0 (static; for big uploads, see below)
- `cookies/` (700) iCloud session/trust cookies, valid ~2 months. **Treat as a credential.**
- `mirror/` flat local copy of the album originals (needed so icloudpd skips what it already downloaded; keep it)
- `state/uploaded.json` which files (name|size) were already sent to Drive
- `/workspace/icloud-bujia-staging/<AAAA-MM-DD - titulo>/` hardlinks + `manifest.json` for the upload step
- `config.env` Apple ID (not secret), written by `login.sh start`; `logs/`

## A. Login (once, then only when Apple expires the session, ~every 2 months)
Prerequisites on the iPhone: Settings > [name] > iCloud > **Access iCloud Data on the Web = ON**;
**Advanced Data Protection = OFF** (or keep it ON and use `ICLOUD_ADP=1`, which also needs an approval tap on the iPhone).
The password comes from a secure prompt as env vars; it is never in argv, logs or this repo.

1. Start (secret env only for this command):
   `ICLOUD_USER='<apple id>' ICLOUD_PASSWORD='<from secret form>' /home/box/icloud-bujia/login.sh start`
   (add `ICLOUD_ADP=1` for ADP accounts). It runs icloudpd in a pty in the background and waits for the code (up to 10 min).
2. Apple pushes a 6-digit code to Ricardo's iPhone/trusted devices. Status should read `WAITING_MFA`
   (`login.sh status`). If no code arrives: `login.sh code a` makes icloudpd send an SMS to the first trusted number, then send the SMS code as in step 3.
3. Write the code (from a secret form, not chat history): `ICLOUD_MFA_CODE='<code>' /home/box/icloud-bujia/login.sh code`
   -> prints `status: OK` or `FAILED:<reason>`.
4. Verify: `/home/box/icloud-bujia/login.sh verify` -> lists albums using the saved session (no password) and must print
   `SESSION_OK: album 'Bujia' found`.
Status values: STARTING, PASSWORD_SENT, WAITING_MFA, MFA_SENT, OK, FAILED:<reason>.
Delete a bad session with `rm -f /home/box/icloud-bujia/cookies/*` and repeat.

## B. Ingest (each time Ricardo asks)
```
/home/box/icloud-bujia/ingest.sh --dry-run --expect 3 "setup jazz bass"   # optional preview: what iCloud would download
/home/box/icloud-bujia/ingest.sh --expect 3 "setup jazz bass"             # real run
```
Options: `--date YYYY-MM-DD` (default today CDMX), `--since YYYY-MM-DD`, `--expect N`, `--videos-only`,
`--skip-live-photos`, `--upload auto|rclone|manifest|none`, `--no-download`.
**First run:** the album already has ~61 old clips and the mirror is empty, so everything counts as "new". Either pass
`--since <date of the first new recording>` or decide to upload them all. Run `--dry-run` first to see the list.

What it does: checks album "Bujia" exists -> `icloudpd --album Bujia --size original --folder-structure none` into `mirror/`
(only files not already in the mirror are downloaded) -> computes pending = mirror files not in `state/uploaded.json`
-> hardlinks them to the staging folder named `AAAA-MM-DD - titulo` + `manifest.json` -> uploads -> marks uploaded -> prints the report.
Nothing is converted; originals are kept. Duplicates/names: `IMG_1234.MOV`; Live Photos give `IMG_1234.HEIC` + `IMG_1234_HEVC.MOV`
(plain `.MOV` if the still is a JPG). Same name with different size gets a `-<bytes>` suffix.
`--expect N`: if fewer than N items are pending it warns that the rest probably haven't finished uploading from the phone to iCloud
(this is not otherwise detectable; ask Ricardo to open Photos and wait for "Subiendo / Up to date").

### Upload methods
1. **rclone (recommended, no size limit, fully scripted).** Used automatically if remote `bujiadrive:` exists in `rclone.conf`.
   Setup once: on a computer with a browser run `rclone authorize "drive" --drive-scope drive` logging in as
   **bujiaprojectmusic@gmail.com**; Ricardo gives the printed token JSON through a secret form as env `RCLONE_DRIVE_TOKEN`; then
   `RCLONE_DRIVE_TOKEN='...' /home/box/icloud-bujia/rclone_setup.sh`. The remote is rooted at 00 Entrada (folder id 1rck2vxd_SO0b_HgzHoL8ORd3X3Mp53NZ).
   Note: scope `drive` is full-Drive access for that account (the drive.file scope can't see folders created by the Cursor connector).
2. **Manifest + assistant tools (works today, no extra login).** Without rclone, ingest.sh stages files and prints the manifest.
   The assistant then: `create_folder` (connector `user-Google-drive`, parentId = 00 Entrada id, title = the folder name), then
   `UploadFile` (connection `user-Google-drive`, destination.folderId = new folder id) per file under `/workspace/icloud-bujia-staging/...`,
   then `ingest.sh --mark-uploaded <manifest> [--only NAME...] [--drive-id NAME=ID...]`.
   **UploadFile has a hard 100 MB limit per file** (tested: 2.9 MB OK, 600 MB refused), so 4K clips will be flagged `TOO BIG`
   and stay pending (not marked). Do not split videos unless Ricardo agrees.
Re-running without marking creates another staging folder; delete old ones in `/workspace/icloud-bujia-staging/` when done.

## C. Other commands
`ingest.sh --list-state` (what was uploaded) | `ingest.sh --baseline` (mark everything in the mirror as handled without uploading).

## D. Known limits
- Login can't be fully verified until real credentials are used; prompts were checked against icloudpd 1.35.0 and a stub.
- Albums that are iCloud *Shared Albums* may not appear in `--list-albums`; "Bujia" must be a normal album (the script aborts and prints the visible albums otherwise).
- The session lasts ~2 months; then `ingest.sh` exits with code 10 ("sesión inválida") and login must be repeated.
- FIDO security keys on the Apple ID are not supported without the key on this machine.
