"""Create the governed Authentik launcher for Midwest24 Core Notes.

Run through ``ak shell`` in the Authentik server container. Cloudflare Access
enforces the public edge policy; this launcher provides discoverability for
Jesse and the existing non-administrator Family group.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

import requests
from django.db import transaction
from authentik.core.models import Application, Group, User
from authentik.policies.engine import PolicyEngine
from authentik.policies.models import PolicyBinding


GROUP = "Midwest24 Core Family"
OWNER = "jesse@midwest24.com"
FAMILY_USERS = {
    "sheila.russow",
    "wyatt.russow",
    "raymond.russow",
    "franklin.russow",
}
SLUG = "m24-core-notes"
NAME = "Notes"
LAUNCH_URL = "https://notes.midwest24.com/"
ICON_URL = "https://midwest24.com/assets/branding/logos/midwest24-core-documents-icon.png"
ICON_SHA256 = "eac0ab0dcce4d6d06d5dd474f16b4fdd72bc7d0725a8c5677a38e155d02f40b3"
BACKUP_DIR = Path("/templates")


response = requests.get(ICON_URL, timeout=30)
response.raise_for_status()
if hashlib.sha256(response.content).hexdigest() != ICON_SHA256:
    raise RuntimeError("The live Notes launcher icon differs from the reviewed canonical asset.")

family = Group.objects.get(name=GROUP, is_superuser=False)
actual_family = set(family.users.values_list("username", flat=True))
if actual_family != FAMILY_USERS:
    raise RuntimeError(f"Unexpected Family membership: {sorted(actual_family)}")
owner = User.objects.get(username=OWNER, email=OWNER, is_active=True)

existing = list(Application.objects.filter(slug=SLUG))
if len(existing) > 1:
    raise RuntimeError(f"More than one Authentik application uses slug {SLUG!r}.")

stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
backup_path = BACKUP_DIR / f"notes-access.before-{stamp}.json"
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
            "meta_description": "Private Joplin notes service for approved Midwest24 family identities.",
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
        raise RuntimeError(f"Existing Notes launcher differs from the reviewed configuration: {actual}")

    bindings = list(PolicyBinding.objects.filter(target=application).order_by("order", "pk"))
    allowed_binding_ids = set()
    family_binding, _ = PolicyBinding.objects.get_or_create(
        target=application,
        group=family,
        defaults={"order": 0, "enabled": True},
    )
    owner_binding, _ = PolicyBinding.objects.get_or_create(
        target=application,
        user=owner,
        defaults={"order": 1, "enabled": True},
    )
    for binding in (family_binding, owner_binding):
        if not binding.enabled or binding.negate or binding.policy_id:
            raise RuntimeError("A Notes access binding is disabled, negated, or policy-based.")
        allowed_binding_ids.add(binding.pk)
    unexpected = [str(binding.pk) for binding in bindings if binding.pk not in allowed_binding_ids]
    if unexpected:
        raise RuntimeError(f"Notes has unexpected pre-existing bindings: {unexpected}")

application.refresh_from_db()
results = {}
for user in User.objects.filter(is_active=True).order_by("username"):
    engine = PolicyEngine(application, user)
    engine.use_cache = False
    engine.build()
    results[user.username] = engine.result.passing

expected_users = FAMILY_USERS | {OWNER}
actual_users = {username for username, passing in results.items() if passing}
if actual_users != expected_users:
    raise RuntimeError(
        f"Unexpected Notes authorization result: expected={sorted(expected_users)}, "
        f"actual={sorted(actual_users)}"
    )

print(json.dumps({
    "application_id": str(application.pk),
    "application": application.slug,
    "name": application.name,
    "created": created,
    "backup": str(backup_path),
    "launch_url": application.meta_launch_url,
    "icon_url": str(application.meta_icon),
    "icon_sha256": ICON_SHA256,
    "authorized_users": sorted(actual_users),
    "provider_created": False,
    "verification": "PASS",
}, indent=2, sort_keys=True))
