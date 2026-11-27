"""Create the governed Jesse-only Authentik launcher for Core Diagrams.

Run through ``ak shell`` in the Authentik server container. Cloudflare Access
enforces the public edge policy. Draw.io keeps its own browser/file boundary;
this launcher grants no application account or storage permission.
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
SLUG = "m24-core-diagrams"
NAME = "Diagrams"
LAUNCH_URL = "https://diagrams.midwest24.com/library/"
ICON_URL = "https://midwest24.com/assets/branding/logos/midwest24-core-diagrams-icon.png"
ICON_SHA256 = "4302e279eb6043100bf3eef3b88740aeeccd1c1e9cf3c65ff9b2b619ed6f7584"
BACKUP_DIR = Path("/templates")


response = requests.get(ICON_URL, timeout=30)
response.raise_for_status()
if hashlib.sha256(response.content).hexdigest() != ICON_SHA256:
    raise RuntimeError("The live Diagrams icon differs from the reviewed canonical asset.")

owner = User.objects.get(username=OWNER, email=OWNER, is_active=True)
existing = list(Application.objects.filter(slug=SLUG))
if len(existing) > 1:
    raise RuntimeError(f"More than one Authentik application uses slug {SLUG!r}.")
conflicts = Application.objects.filter(meta_launch_url=LAUNCH_URL).exclude(slug=SLUG)
if conflicts.exists():
    raise RuntimeError(f"Another application already launches Diagrams: {list(conflicts.values_list('slug', flat=True))}")

stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
backup_path = BACKUP_DIR / f"diagrams-access.before-{stamp}.json"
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
            "meta_description": "Jesse-only protected diagram library with the Draw.io editor.",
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
    previous = {**expected, "meta_launch_url": "https://diagrams.midwest24.com/"}
    if actual not in (expected, previous):
        raise RuntimeError(f"Existing Diagrams launcher differs from the reviewed configuration: {actual}")
    if actual == previous:
        application.meta_launch_url = LAUNCH_URL
        application.meta_description = "Jesse-only protected diagram library with the Draw.io editor."
        application.save(update_fields=["meta_launch_url", "meta_description"])

    binding, _ = PolicyBinding.objects.get_or_create(
        target=application,
        user=owner,
        defaults={"order": 0, "enabled": True},
    )
    if not binding.enabled or binding.negate or binding.policy_id or binding.group_id:
        raise RuntimeError("The Diagrams owner binding is disabled, negated, policy-based, or group-based.")
    unexpected = PolicyBinding.objects.filter(target=application).exclude(pk=binding.pk)
    if unexpected.exists():
        raise RuntimeError(f"Diagrams has unexpected bindings: {[str(item.pk) for item in unexpected]}")

application.refresh_from_db()
results = {}
for user in User.objects.filter(is_active=True).order_by("username"):
    engine = PolicyEngine(application, user)
    engine.use_cache = False
    engine.build()
    results[user.username] = engine.result.passing

authorized = {username for username, passing in results.items() if passing}
if authorized != {OWNER}:
    raise RuntimeError(f"Unexpected Diagrams authorization result: {sorted(authorized)}")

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
