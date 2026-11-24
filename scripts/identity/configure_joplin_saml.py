#!/usr/bin/env python3
"""Enable Joplin Server's supported SAML authentication on TrueNAS.

Run as root on TrueNAS after copying Authentik's IdP metadata to the first
command argument. The script preserves local authentication for administrator
recovery until interactive SAML acceptance is complete.
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
import shutil
import subprocess
import sys
import time
import xml.etree.ElementTree as ET


APP = "joplin"
BASE_URL = "https://notes.midwest24.com/"
SAML_DIR = Path("/mnt/FastPool/AppData/joplin-saml")
RECOVERY_DIR = SAML_DIR / "recovery"
IDP_FILE = SAML_DIR / "authentik-idp.xml"
SP_FILE = SAML_DIR / "joplin-sp.xml"
DATASET = "FastPool/AppData/joplin"
MOUNT_PATH = "/saml"
EXPECTED_ENVS = {
    "SAML_ENABLED": "true",
    "SAML_IDP_CONFIG_FILE": f"{MOUNT_PATH}/authentik-idp.xml",
    "SAML_SP_CONFIG_FILE": f"{MOUNT_PATH}/joplin-sp.xml",
    "SAML_ORGANIZATION_DISPLAY_NAME": "Midwest24 Core Identity",
    "API_BASE_URL": BASE_URL,
    "DELETE_EXPIRED_SESSIONS_SCHEDULE": "",
    "LOCAL_AUTH_ENABLED": "true",
}
SP_XML = """<?xml version="1.0" encoding="UTF-8"?>
<md:EntityDescriptor xmlns:md="urn:oasis:names:tc:SAML:2.0:metadata"
                     entityID="https://notes.midwest24.com/saml/metadata">
  <md:SPSSODescriptor AuthnRequestsSigned="false"
                      WantAssertionsSigned="true"
                      protocolSupportEnumeration="urn:oasis:names:tc:SAML:2.0:protocol">
    <md:NameIDFormat>urn:oasis:names:tc:SAML:1.1:nameid-format:emailAddress</md:NameIDFormat>
    <md:AssertionConsumerService Binding="urn:oasis:names:tc:SAML:2.0:bindings:HTTP-POST"
                                 Location="https://notes.midwest24.com/api/saml"
                                 index="1" />
  </md:SPSSODescriptor>
</md:EntityDescriptor>
"""


def midclt(method: str, *args: object) -> object:
    command = ["midclt", "call", method]
    command.extend(json.dumps(arg) if isinstance(arg, (dict, list)) else str(arg) for arg in args)
    return json.loads(subprocess.check_output(command, text=True))


def wait_for_job(job_id: int) -> dict:
    deadline = time.monotonic() + 300
    while time.monotonic() < deadline:
        jobs = midclt("core.get_jobs", [["id", "=", job_id]])
        if len(jobs) != 1:
            raise RuntimeError(f"TrueNAS update job {job_id} disappeared")
        job = jobs[0]
        if job["state"] == "SUCCESS":
            return job
        if job["state"] in {"FAILED", "ABORTED"}:
            raise RuntimeError(f"TrueNAS update job failed: {job.get('error')}")
        time.sleep(2)
    raise RuntimeError(f"Timed out waiting for TrueNAS update job {job_id}")


def wait_for_running() -> dict:
    deadline = time.monotonic() + 180
    while time.monotonic() < deadline:
        apps = midclt("app.query", [["name", "=", APP]])
        if len(apps) == 1 and apps[0]["state"] == "RUNNING":
            return apps[0]
        time.sleep(2)
    raise RuntimeError("Joplin did not return to RUNNING after the SAML update.")


if len(sys.argv) != 2:
    raise SystemExit("Usage: configure_joplin_saml.py AUTHENTIK_IDP_METADATA.xml")
source_metadata = Path(sys.argv[1]).resolve()
if not source_metadata.is_file():
    raise SystemExit(f"Missing Authentik IdP metadata: {source_metadata}")
metadata_root = ET.parse(source_metadata).getroot()
if not metadata_root.tag.endswith("EntityDescriptor"):
    raise RuntimeError("The supplied Authentik metadata is not a SAML EntityDescriptor.")

apps = midclt("app.query", [["name", "=", APP]])
if len(apps) != 1 or apps[0]["state"] != "RUNNING":
    raise RuntimeError("Expected one running Joplin application before the update.")
config = midclt("app.config", APP)
if config["joplin"]["base_url"] != BASE_URL:
    raise RuntimeError(f"Unexpected Joplin base URL: {config['joplin']['base_url']}")
existing_envs = {item["name"]: item.get("value", "") for item in config["joplin"]["additional_envs"]}
unexpected = set(existing_envs) - set(EXPECTED_ENVS)
if unexpected:
    raise RuntimeError(f"Unexpected pre-existing Joplin environment variables: {sorted(unexpected)}")
for name, value in existing_envs.items():
    if EXPECTED_ENVS[name] != value:
        raise RuntimeError(f"Existing Joplin SAML variable has drifted: {name}")

stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
SAML_DIR.mkdir(mode=0o755, parents=True, exist_ok=True)
RECOVERY_DIR.mkdir(mode=0o700, exist_ok=True)
backup = RECOVERY_DIR / f"app-config.before-{stamp}.json"
backup.write_text(json.dumps(config, indent=2, sort_keys=True) + "\n")
backup.chmod(0o600)

snapshot = f"{DATASET}@pre-saml-{stamp}"
subprocess.run(["zfs", "list", DATASET], check=True, stdout=subprocess.DEVNULL)
subprocess.run(["zfs", "snapshot", snapshot], check=True)

shutil.copyfile(source_metadata, IDP_FILE)
IDP_FILE.chmod(0o444)
SP_FILE.write_text(SP_XML)
SP_FILE.chmod(0o444)
ET.parse(IDP_FILE)
ET.parse(SP_FILE)

editable_config = {
    key: config[key]
    for key in ("joplin", "labels", "network", "resources", "storage")
}
editable_config["joplin"]["additional_envs"] = [
    {"name": name, "value": value} for name, value in sorted(EXPECTED_ENVS.items())
]
mount = {
    "type": "host_path",
    "read_only": True,
    "mount_path": MOUNT_PATH,
    "host_path_config": {"acl_enable": False, "path": str(SAML_DIR)},
}
existing_storage = editable_config["storage"]["additional_storage"]
if existing_storage and existing_storage != [mount]:
    raise RuntimeError("Unexpected pre-existing Joplin additional storage; refusing replacement.")
editable_config["storage"]["additional_storage"] = [mount]

job_id = midclt("app.update", APP, {"values": editable_config})
wait_for_job(job_id)

updated = midclt("app.config", APP)
actual_envs = {item["name"]: item.get("value", "") for item in updated["joplin"]["additional_envs"]}
if actual_envs != EXPECTED_ENVS:
    raise RuntimeError(f"Joplin environment readback failed: {actual_envs}")
if updated["storage"]["additional_storage"] != [mount]:
    raise RuntimeError("Joplin SAML mount readback failed.")
app = wait_for_running()

print(json.dumps({
    "application": APP,
    "state": app["state"],
    "saml_enabled": True,
    "local_admin_recovery_enabled": True,
    "metadata_mount": f"{SAML_DIR}:{MOUNT_PATH}:ro",
    "config_backup": str(backup),
    "zfs_snapshot": snapshot,
    "verification": "PASS",
}, indent=2, sort_keys=True))
