#!/home/box/tools/icloudpd/bin/python
"""Driver for `icloudpd --auth-only` that works without a human TTY.

- Apple ID from env ICLOUD_USER, password from env ICLOUD_PASSWORD (never argv, never logged).
- Runs icloudpd inside a pseudo-terminal, types the password when asked.
- When Apple asks for the 2FA code, writes status WAITING_MFA and waits for a file
  /home/box/icloud-bujia/mfa_code (written by `login.sh code`), types it, deletes the file.
- Final state is written to /home/box/icloud-bujia/login.status (OK | FAILED:<reason> | ...).
"""
import os, re, sys, time, pexpect

BASE = "/home/box/icloud-bujia"
COOKIES = f"{BASE}/cookies"
STATUS = f"{BASE}/login.status"
MFA_FILE = f"{BASE}/mfa_code"
LOG = f"{BASE}/logs/login.log"
ICLOUDPD = os.environ.get("ICLOUDPD_BIN", "/home/box/tools/icloudpd/bin/icloudpd")
MFA_TIMEOUT = int(os.environ.get("MFA_TIMEOUT", "600"))

def status(s):
    with open(STATUS, "w") as f:
        f.write(f"{s}\n{time.strftime('%Y-%m-%d %H:%M:%S %Z')}\n")
    os.chmod(STATUS, 0o600)

def main():
    user = os.environ.get("ICLOUD_USER", "").strip()
    pw = os.environ.pop("ICLOUD_PASSWORD", "")
    if not user or not pw:
        status("FAILED:missing ICLOUD_USER or ICLOUD_PASSWORD")
        return 2
    os.makedirs(COOKIES, mode=0o700, exist_ok=True)
    try: os.remove(MFA_FILE)
    except FileNotFoundError: pass
    status("STARTING")
    args = ["--username", user, "--auth-only", "--cookie-directory", COOKIES,
            "--password-provider", "console", "--mfa-provider", "console",
            "--log-level", "info", "--no-progress-bar"]
    if os.environ.get("ICLOUD_ADP") == "1":
        args.append("--adp-web-access")
    logf = open(LOG, "w"); os.chmod(LOG, 0o600)
    child = pexpect.spawn(ICLOUDPD, args, encoding="utf-8", timeout=120)
    child.logfile_read = logf   # only program output; the typed password is never echoed
    pats = [r"(?i)password for", r"(?i)(two-factor|2fa|verification|security) code|device index", pexpect.EOF, pexpect.TIMEOUT]
    sent_pw = False
    mfa_deadline = None
    while True:
        i = child.expect(pats, timeout=120)
        if i == 0:
            if sent_pw:           # asked twice => wrong password
                child.close(force=True); status("FAILED:wrong password (Apple asked again)"); return 1
            child.sendline(pw); sent_pw = True; status("PASSWORD_SENT")
        elif i == 1:
            status("WAITING_MFA")
            deadline = time.time() + MFA_TIMEOUT
            code = None
            while time.time() < deadline:
                if os.path.exists(MFA_FILE):
                    time.sleep(0.5)
                    code = open(MFA_FILE).read().strip()
                    os.remove(MFA_FILE)
                    if code: break
                time.sleep(1)
            if not code:
                child.close(force=True); status("FAILED:timeout waiting for mfa_code"); return 1
            child.sendline(code); status("MFA_SENT")
        elif i == 2:
            child.close()
            out = open(LOG).read()
            if child.exitstatus == 0:
                status("OK"); return 0
            if "ACCESS_DENIED" in out:
                status("FAILED:ACCESS_DENIED (ADP on or 'Access iCloud Data on the Web' off; retry with ICLOUD_ADP=1)")
            elif re.search(r"(?i)invalid email/password|-20101", out):
                status("FAILED:invalid Apple ID or password")
            else:
                status(f"FAILED:icloudpd exit {child.exitstatus} (see logs/login.log)")
            return 1
        else:
            child.close(force=True); status("FAILED:timeout waiting for icloudpd"); return 1

if __name__ == "__main__":
    sys.exit(main())
