#!/usr/bin/env python3
"""Apply the TrueNAS 25.10 NAS-143940 Web UI timeout repair.

TrueNAS 25.10 starts the session timer before the saved user preference is
loaded. The shipped client leaves that first five-minute timer running even
when the account is configured for a longer lifetime. This exact-match patch
cancels and re-arms the timer when the saved lifetime arrives.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path


WEBUI_ROOT = Path("/usr/share/truenas/webui")
BACKUP_ROOT = Path("/data/midwest24-backups/truenas-webui-session-timeout")

OLD = (
    "let e=i.lifetime||this.defaultLifetime;if(this.currentLifetime!==e){"
    "let n=this.currentLifetime!==null;this.currentLifetime=e,"
    "this.tokenLastUsedService.updateTokenLifetime(e),n&&this.resume()}"
)

NEW = (
    "let e=i.lifetime||this.defaultLifetime;"
    "this.tokenLastUsedService.updateTokenLifetime(e);"
    "if(this.currentLifetime===e)return;"
    "this.currentLifetime=e,this.pause(),this.resume()"
)


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def locate() -> tuple[str, Path | None]:
    old_matches: list[Path] = []
    new_matches: list[Path] = []
    for path in WEBUI_ROOT.glob("*.js"):
        text = path.read_text(errors="strict")
        if OLD in text:
            old_matches.append(path)
        if NEW in text:
            new_matches.append(path)

    if len(new_matches) == 1 and not old_matches:
        return "PATCHED", new_matches[0]
    if len(old_matches) == 1 and not new_matches:
        return "PATCH_REQUIRED", old_matches[0]
    if not old_matches and not new_matches:
        return "NOT_APPLICABLE", None
    raise RuntimeError(
        f"Refusing ambiguous patch state: old={old_matches}, new={new_matches}"
    )


def apply_patch() -> dict[str, str]:
    status, target = locate()
    if status == "PATCHED":
        data = target.read_bytes()
        return {
            "status": status,
            "target": str(target),
            "sha256": sha256(data),
        }
    if status != "PATCH_REQUIRED" or target is None:
        return {"status": status}

    original = target.read_bytes()
    text = original.decode()
    if text.count(OLD) != 1:
        raise RuntimeError("Expected exactly one vulnerable session-timeout block")

    patched = text.replace(OLD, NEW, 1).encode()
    if patched.count(NEW.encode()) != 1 or OLD.encode() in patched:
        raise RuntimeError("Patched content failed exact replacement checks")

    BACKUP_ROOT.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    backup = BACKUP_ROOT / f"{target.name}.{sha256(original)}.{stamp}.bak"
    shutil.copy2(target, backup)

    patched_path = BACKUP_ROOT / f"{target.name}.{sha256(original)}.patched"
    fd, temporary_name = tempfile.mkstemp(prefix=f".{target.name}.", dir=BACKUP_ROOT)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(patched)
            handle.flush()
            os.fsync(handle.fileno())
        temporary = Path(temporary_name)
        shutil.copymode(target, temporary)
        os.replace(temporary, patched_path)
    finally:
        if os.path.exists(temporary_name):
            os.unlink(temporary_name)

    subprocess.run(["mount", "--bind", str(patched_path), str(target)], check=True)

    installed = target.read_bytes()
    if installed != patched:
        subprocess.run(["umount", str(target)], check=False)
        raise RuntimeError("Bind-mounted asset does not match the patched content")

    return {
        "status": "PATCHED_NOW",
        "target": str(target),
        "backup": str(backup),
        "patched_copy": str(patched_path),
        "before_sha256": sha256(original),
        "after_sha256": sha256(installed),
    }


def unmount_patch() -> dict[str, str]:
    status, target = locate()
    if status != "PATCHED" or target is None:
        return {"status": "NOT_MOUNTED"}
    subprocess.run(["umount", str(target)], check=True)
    restored_status, restored_target = locate()
    return {
        "status": "UNMOUNTED",
        "target": str(target),
        "restored_state": restored_status,
        "restored_target": str(restored_target) if restored_target else "",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--unmount", action="store_true")
    args = parser.parse_args()

    if args.check and args.unmount:
        parser.error("--check and --unmount are mutually exclusive")

    if args.unmount:
        result = unmount_patch()
    elif args.check:
        status, target = locate()
        result = {"status": status}
        if target:
            result["target"] = str(target)
            result["sha256"] = sha256(target.read_bytes())
    else:
        result = apply_patch()

    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
