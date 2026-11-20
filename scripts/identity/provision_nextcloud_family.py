"""Provision the approved Family accounts in Midwest24 Core Drive.

Run this on the TrueNAS host. It creates only missing, empty Nextcloud accounts
whose IDs match the governed Authentik ``nextcloud_uid`` claims. Generated
local passwords are never printed or stored; normal sign-in uses Authentik.
"""

from datetime import datetime, timezone
import json
from pathlib import Path
import secrets
import subprocess


CONTAINER = "ix-nextcloud-nextcloud-1"
GROUP = "Midwest24 Family"
BACKUP_DIR = Path("/mnt/FastPool/AppData/nextcloud-config")
USERS = {
    "sheila-russow": {"display_name": "Sheila Russow", "email": "sheilasb15@gmail.com"},
    "wyatt-russow": {"display_name": "Wyatt Russow", "email": "arceusthegod27@gmail.com"},
    "raymond-russow": {"display_name": "Raymond Russow", "email": "rayraptor27@gmail.com"},
    "franklin-russow": {"display_name": "Franky Russow", "email": "lucariothegod100@gmail.com"},
}


def occ(*arguments, input_text=None):
    result = subprocess.run(
        [
            "sudo", "-n", "docker", "exec", "-i", "-u", "www-data",
            CONTAINER, "php", "occ", *arguments,
        ],
        input=None if input_text is None else input_text.encode(),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=True,
    )
    return result.stdout.decode()


def user_info(uid):
    return json.loads(occ("user:info", uid, "--output=json"))


before_users = json.loads(occ("user:list", "--output=json"))
before_groups = json.loads(occ("group:list", "--output=json"))
unexpected = set(USERS) & set(before_users)
for uid in unexpected:
    info = user_info(uid)
    if (
        info.get("display_name") != USERS[uid]["display_name"]
        or info.get("email") not in ("", USERS[uid]["email"])
        or info.get("enabled") is not True
    ):
        raise RuntimeError(f"Existing Drive account {uid!r} differs from the governed Family account.")

stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
backup_path = BACKUP_DIR / f"family-access.before-{stamp}.json"
backup_path.write_text(json.dumps({
    "users": before_users,
    "groups": before_groups,
}, indent=2, sort_keys=True) + "\n")
backup_path.chmod(0o600)

created = []
if GROUP not in before_groups:
    occ("group:add", GROUP)
for uid, spec in USERS.items():
    if uid not in before_users:
        password = secrets.token_urlsafe(48)
        command = (
            'read -r NC_PASS; export NC_PASS; '
            'exec php occ user:add --password-from-env --no-interaction '
            '--display-name "$1" "$2"'
        )
        try:
            subprocess.run(
                [
                    "sudo", "-n", "docker", "exec", "-i", "-u", "www-data",
                    CONTAINER, "sh", "-c", command, "m24-family-provision",
                    spec["display_name"], uid,
                ],
                input=(password + "\n").encode(),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                check=True,
            )
        except subprocess.CalledProcessError as error:
            stdout = error.stdout.decode()
            # Nextcloud 35 can create the account and then return nonzero when
            # its optional avatar cache folder cannot be initialized. Accept
            # only the explicit success message and verify the account below.
            if f'The account "{uid}" was created successfully' not in stdout:
                raise RuntimeError(
                    f"Nextcloud could not create {uid}: "
                    f"stdout={stdout!r}, stderr={error.stderr.decode()!r}"
                ) from error
        created.append(uid)
    occ("user:setting", uid, "settings", "email", spec["email"])
    info = user_info(uid)
    if GROUP not in info.get("groups", []):
        occ("group:adduser", GROUP, uid)

verified = {}
for uid, spec in USERS.items():
    info = user_info(uid)
    actual = {
        "display_name": info.get("display_name"),
        "email": info.get("email"),
        "groups": info.get("groups", []),
        "enabled": info.get("enabled"),
    }
    if (
        actual["display_name"] != spec["display_name"]
        or actual["email"] != spec["email"]
        or GROUP not in actual["groups"]
        or actual["enabled"] is not True
    ):
        raise RuntimeError(f"Drive verification failed for {uid}: {actual}")
    verified[uid] = actual

print(json.dumps({
    "backup": str(backup_path),
    "created": sorted(created),
    "group": GROUP,
    "users": verified,
    "local_passwords": "generated, not printed or stored; Authentik is the normal sign-in path",
}, indent=2, sort_keys=True))
