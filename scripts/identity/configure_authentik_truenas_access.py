"""Create the governed Jesse-only Authentik launcher for TrueNAS Connect.

Run through ``ak shell`` in the Authentik server container. This launcher opens
the phone-reliable TrueNAS Connect path. It does not grant a TrueNAS role or
replace the separate TrueNAS Connect and local administrator controls.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

import requests
from django.db import transaction
from authentik.core.models import Application, User
from authentik.policies.engine import PolicyEngine
from authentik.policies.models import PolicyBinding


OWNER = "jesse@midwest24.com"
SLUG = "m24-core-truenas"
NAME = "TrueNAS"
LAUNCH_URL = "https://web.truenasconnect.net/"
ICON_URL = "https://midwest24.com/assets/branding/logos/midwest24-core-systems-icon.png"
ICON_SHA256 = "3286397c9001988dcd5a8a3fc3cf01cd5e2228fb4b519bb01230e9b9a2705162"
BACKUP_DIR = Path("/templates")


response = requests.get(ICON_URL, timeout=30)
response.raise_for_status()
if hashlib.sha256(response.content).hexdigest() != ICON_SHA256:
    raise RuntimeError("The live Systems icon differs from the reviewed canonical asset.")

owner = User.objects.get(username=OWNER, email=OWNER, is_active=True)
existing = list(Application.objects.filter(slug=SLUG))
if len(existing) > 1:
    raise RuntimeError(f"More than one Authentik application uses slug {SLUG!r}.")
conflicts = Application.objects.filter(meta_launch_url=LAUNCH_URL).exclude(slug=SLUG)
if conflicts.exists():
    raise RuntimeError(f"Another application already launches TrueNAS Connect: {list(conflicts.values_list('slug', flat=True))}")

stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
backup_path = BACKUP_DIR / f"truenas-access.before-{stamp}.json"
backup_path.write_text(json.dumps({
    "application_exists": bool(existing),
    "application": None if not existing else {
        "pk": str(existing[0].pk),
        "name": existing[0].name,
        "slug": existing[0].slug,
        "group": existing[0].group,
        "provider": str(existing[0].provider_id) if existing[0].provider_id else None,
        "policy_engine_mode": existing[0].policy_engine_mode,
        "meta_launch_url": existing[0].meta_launch_url,
        "meta_icon": str(existing[0].meta_icon),
        "bindings": [str(binding.pk) for binding in PolicyBinding.objects.filter(target=existing[0])],
    },
}, indent=2, sort_keys=True) + "\n")

with transaction.atomic():
    application, created = Application.objects.get_or_create(
        slug=SLUG,
        defaults={
            "name": NAME,
            "provider": None,
            "group": "Private",
            "policy_engine_mode": "any",
            "meta_launch_url": LAUNCH_URL,
            "meta_icon": ICON_URL,
            "meta_description": "Jesse-only TrueNAS Goldeye administration through TrueNAS Connect.",
        },
    )
    expected = {
        "name": NAME,
        "provider_id": None,
        "group": "Private",
        "policy_engine_mode": "any",
        "meta_launch_url": LAUNCH_URL,
        "meta_icon": ICON_URL,
    }
    actual = {key: getattr(application, key) for key in expected}
    actual["meta_icon"] = str(actual["meta_icon"])
    if actual != expected:
        raise RuntimeError(f"Existing TrueNAS launcher differs from the reviewed configuration: {actual}")

    binding, _ = PolicyBinding.objects.get_or_create(
        target=application,
        user=owner,
        defaults={"order": 0, "enabled": True},
    )
    if not binding.enabled or binding.negate or binding.policy_id or binding.group_id:
        raise RuntimeError("The TrueNAS owner binding is disabled, negated, policy-based, or group-based.")
    unexpected = PolicyBinding.objects.filter(target=application).exclude(pk=binding.pk)
    if unexpected.exists():
        raise RuntimeError(f"TrueNAS has unexpected bindings: {[str(item.pk) for item in unexpected]}")

application.refresh_from_db()
results = {}
for user in User.objects.filter(is_active=True).order_by("username"):
    engine = PolicyEngine(application, user)
    engine.use_cache = False
    engine.build()
    results[user.username] = engine.result.passing

authorized = {username for username, passing in results.items() if passing}
if authorized != {OWNER}:
    raise RuntimeError(f"Unexpected TrueNAS authorization result: {sorted(authorized)}")

print(json.dumps({
    "application_id": str(application.pk),
    "application": application.slug,
    "name": application.name,
    "created": created,
    "backup": str(backup_path),
    "launch_url": application.meta_launch_url,
    "icon_url": str(application.meta_icon),
    "icon_sha256": ICON_SHA256,
    "authorized_users": sorted(authorized),
    "provider_created": False,
    "verification": "PASS",
}, indent=2, sort_keys=True))
