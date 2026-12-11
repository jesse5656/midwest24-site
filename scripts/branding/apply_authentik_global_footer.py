"""Apply the reviewed global Midwest24 Identity flow footer in Authentik 2026.11.

Copy assets/branding/authentik-custom.css to /tmp/m24-authentik-custom.css
in the server container, then run this script with ``ak shell``. It changes
only the default Brand CSS and the global SystemSettings.footer_links field.
"""

from __future__ import annotations

import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path

from django.db import transaction

from authentik.admin.models import SystemSettings
from authentik.brands.models import Brand


SOURCE = Path("/tmp/m24-authentik-custom.css")
EXPECTED_PREVIOUS_CSS_SHA256 = "fc9b15de1d5214443b17eb3efbb383563b415a6856e86b91fde5069bebd32050"
EXPECTED_REVIEWED_CSS_SHA256 = "25b9c7e756ca3bf2e12b4d0f96ebdff324e70228fbe3a830151eddbf1e61ee5c"
EXPECTED_BRAND_DOMAIN = "authentik-default"
DESIRED_FOOTER_LINKS = [{"name": "Midwest24 Core Identity", "href": ""}]

reviewed_css = SOURCE.read_text(encoding="utf-8")
if hashlib.sha256(reviewed_css.encode()).hexdigest() != EXPECTED_REVIEWED_CSS_SHA256:
    raise RuntimeError("Staged Identity CSS does not match the reviewed source.")
if 'ak-brand-links[name="flow-links"] li[data-track-name="end"][data-kind="text"]' not in reviewed_css:
    raise RuntimeError("Reviewed CSS lacks the global built-in-credit selector.")
if "ak-page-navbar" not in reviewed_css:
    raise RuntimeError("Reviewed CSS lacks the existing navigation logo rule.")

with transaction.atomic():
    brands = list(Brand.objects.select_for_update())
    settings_rows = list(SystemSettings.objects.select_for_update())
    if len(brands) != 1 or brands[0].domain != EXPECTED_BRAND_DOMAIN:
        raise RuntimeError("Expected one existing default Identity brand.")
    if len(settings_rows) != 1:
        raise RuntimeError("Expected one global Authentik settings record.")

    brand = brands[0]
    settings = settings_rows[0]
    previous_css = brand.branding_custom_css or ""
    previous_links = settings.footer_links or []
    if previous_css == reviewed_css and previous_links == DESIRED_FOOTER_LINKS:
        print({"status": "already_applied", "brand": brand.domain})
    else:
        previous_hash = hashlib.sha256(previous_css.encode()).hexdigest()
        if previous_hash != EXPECTED_PREVIOUS_CSS_SHA256 or previous_links != []:
            raise RuntimeError("Live brand CSS or footer links changed since review; no update made.")

        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        backup = Path("/templates") / f"identity-global-footer.before-{stamp}.json"
        payload = json.dumps(
            {"branding_custom_css": previous_css, "footer_links": previous_links},
            ensure_ascii=False,
        ).encode()
        descriptor = os.open(backup, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(payload)

        brand.branding_custom_css = reviewed_css
        brand.save(update_fields=["branding_custom_css"])
        settings.footer_links = DESIRED_FOOTER_LINKS
        settings.save(update_fields=["footer_links"])
        brand.refresh_from_db(fields=["branding_custom_css"])
        settings.refresh_from_db(fields=["footer_links"])
        if brand.branding_custom_css != reviewed_css or settings.footer_links != DESIRED_FOOTER_LINKS:
            raise RuntimeError("Saved Identity branding does not match reviewed values.")
        print(
            {
                "status": "applied",
                "brand": brand.domain,
                "backup": str(backup),
                "previous_css_sha256": previous_hash,
                "current_css_sha256": hashlib.sha256(reviewed_css.encode()).hexdigest(),
                "footer_label": DESIRED_FOOTER_LINKS[0]["name"],
            }
        )
