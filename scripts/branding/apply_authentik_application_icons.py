"""Standardize Authentik application icons on the canonical Midwest24 logo URLs.

Run this file through ``ak shell`` in the Authentik server container. The script
backs up every current application icon value before making narrowly mapped
updates, then verifies the saved values.
"""

from datetime import datetime, timezone
import json
from pathlib import Path

from django.db import transaction

from authentik.core.models import Application


BASE_URL = "https://midwest24.com/assets/branding/logos"
BACKUP_DIR = Path("/templates")
ICON_BY_SLUG = {
    "coaching-edge-access": "midwest24-core-coaching-icon.png",
    "edge-access": "midwest24-core-edge-icon.png",
    "forgejo": "midwest24-core-code-icon.png",
    "m24-core-documents": "midwest24-core-documents-icon.png",
    "m24-core-drive": "midwest24-core-drive-icon.png",
    "m24-core-enterprise": "midwest24-core-enterprise-icon.png",
    "m24-core-institute": "midwest24-core-institute-icon.png",
    "m24-core-manual": "midwest24-core-manual-icon.png",
    "m24-core-photos": "midwest24-core-photos-icon.png",
    "m24-core-sign": "midwest24-core-sign-icon.png",
    "m24-core-vault": "midwest24-core-vault-icon.png",
    "m24-core-workspace": "midwest24-core-workspace-icon.png",
    "midwest24-coaching": "midwest24-core-coaching-icon.png",
    "midwest24-core-records": "midwest24-core-records-icon.png",
    "midwest24-curriculum": "midwest24-core-curriculum-icon.png",
    "midwest24-files": "midwest24-files-icon.png",
    "mwg-automation": "midwest24-core-automation-icon.png",
    "mwg-office-cameras": "midwest24-core-cameras-icon.png",
    "mwg-staff-board": "midwest24-core-board-icon.png",
    "mwg-staff-convertx": "midwest24-core-convert-icon.png",
    "mwg-staff-homepage": "midwest24-core-dashboard-icon.png",
}


applications = list(Application.objects.order_by("name", "slug"))
actual_slugs = {app.slug for app in applications}
expected_slugs = set(ICON_BY_SLUG)
if actual_slugs != expected_slugs:
    raise RuntimeError(
        "Application inventory differs from the governed map: "
        f"missing={sorted(expected_slugs - actual_slugs)}, "
        f"unexpected={sorted(actual_slugs - expected_slugs)}"
    )

before = [
    {
        "pk": str(app.pk),
        "name": app.name,
        "slug": app.slug,
        "meta_icon": str(app.meta_icon or ""),
    }
    for app in applications
]
stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
backup_path = BACKUP_DIR / f"application-icons.before-canonical-paths-{stamp}.json"
backup_path.write_text(json.dumps(before, indent=2, sort_keys=True) + "\n")

changed = []
with transaction.atomic():
    for app in applications:
        desired = f"{BASE_URL}/{ICON_BY_SLUG[app.slug]}"
        current = str(app.meta_icon or "")
        if current == desired:
            continue
        app.meta_icon = desired
        app.save(update_fields=["meta_icon"])
        changed.append({"slug": app.slug, "before": current, "after": desired})

for slug, filename in ICON_BY_SLUG.items():
    saved = str(Application.objects.get(slug=slug).meta_icon)
    expected = f"{BASE_URL}/{filename}"
    if saved != expected:
        raise RuntimeError(f"Verification failed for {slug}: {saved!r} != {expected!r}")

print(
    json.dumps(
        {
            "backup": str(backup_path),
            "application_count": len(applications),
            "changed_count": len(changed),
            "changes": changed,
        },
        indent=2,
        sort_keys=True,
    )
)
