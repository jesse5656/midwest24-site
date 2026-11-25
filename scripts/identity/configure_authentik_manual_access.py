"""Create the governed Authentik launcher for Midwest24 Core Manual.

Run through ``ak shell`` in the Authentik server container. Cloudflare Access
enforces the public edge policy; this launcher mirrors its current Jesse-only
scope and provides the user-facing Midwest24 Core Identity tile.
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
SLUG = "m24-core-manual"
NAME = "Manual"
LAUNCH_URL = "https://manual.midwest24.com/"
ICON_URL = "https://midwest24.com/assets/branding/logos/midwest24-core-manual-icon.png"
ICON_SHA256 = "b7baa0bbe8879e0de33d2deb429279bc4c68d73030d1b02182ea73dc7166b2cc"
BACKUP_DIR = Path("/templates")


response = requests.get(ICON_URL, timeout=30)
response.raise_for_status()
if hashlib.sha256(response.content).hexdigest() != ICON_SHA256:
    raise RuntimeError("The live Manual launcher icon differs from the reviewed canonical asset.")

owner = User.objects.get(username=OWNER, email=OWNER, is_active=True)
existing = list(Application.objects.filter(slug=SLUG))
if len(existing) > 1:
    raise RuntimeError(f"More than one Authentik application uses slug {SLUG!r}.")

stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
backup_path = BACKUP_DIR / f"manual-access.before-{stamp}.json"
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
            "group": "Internal",
            "policy_engine_mode": "any",
            "meta_launch_url": LAUNCH_URL,
            "meta_icon": ICON_URL,
            "meta_description": "Protected Midwest24 Core operating and administration manual.",
        },
    )
    expected = {
        "name": NAME,
        "provider_id": None,
        "group": "Internal",
        "policy_engine_mode": "any",
        "meta_launch_url": LAUNCH_URL,
        "meta_icon": ICON_URL,
    }
    actual = {key: getattr(application, key) for key in expected}
    actual["meta_icon"] = str(actual["meta_icon"])
    if actual != expected:
        raise RuntimeError(f"Existing Manual launcher differs from the reviewed configuration: {actual}")

    binding, _ = PolicyBinding.objects.get_or_create(
        target=application,
        user=owner,
        defaults={"order": 0, "enabled": True},
    )
    if not binding.enabled or binding.negate or binding.policy_id or binding.group_id:
        raise RuntimeError("The Manual owner binding is disabled, negated, policy-based, or group-based.")
    unexpected = PolicyBinding.objects.filter(target=application).exclude(pk=binding.pk)
    if unexpected.exists():
        raise RuntimeError(f"Manual has unexpected bindings: {[str(item.pk) for item in unexpected]}")

application.refresh_from_db()
results = {}
for user in User.objects.filter(is_active=True).order_by("username"):
    engine = PolicyEngine(application, user)
    engine.use_cache = False
    engine.build()
    results[user.username] = engine.result.passing

authorized = {username for username, passing in results.items() if passing}
if authorized != {OWNER}:
    raise RuntimeError(f"Unexpected Manual authorization result: {sorted(authorized)}")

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
