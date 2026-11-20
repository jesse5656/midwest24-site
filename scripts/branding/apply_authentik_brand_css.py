"""Apply the reviewed Midwest24 Core Identity CSS inside an Authentik shell.

Copy assets/branding/authentik-custom.css to
/tmp/m24-authentik-custom.css in the Authentik server container, then pipe this
script to ``ak shell``. The script changes only the single brand CSS field and
prints hashes rather than CSS content.
"""

from __future__ import annotations

import hashlib
from pathlib import Path

from authentik.brands.models import Brand


source = Path("/tmp/m24-authentik-custom.css")
reviewed_css = source.read_text(encoding="utf-8")

if "ak-page-navbar" not in reviewed_css:
    raise RuntimeError("Reviewed CSS lacks the main-header logo-size rule.")

brands = list(Brand.objects.all())
if len(brands) != 1:
    raise RuntimeError("Expected exactly one Authentik brand.")

brand = brands[0]
previous = brand.branding_custom_css or ""
brand.branding_custom_css = reviewed_css
brand.save(update_fields=["branding_custom_css"])
brand.refresh_from_db(fields=["branding_custom_css"])

if brand.branding_custom_css != reviewed_css:
    raise RuntimeError("Saved brand CSS does not match the reviewed source.")

print(
    {
        "brand": brand.domain,
        "previous_sha256": hashlib.sha256(previous.encode()).hexdigest(),
        "current_sha256": hashlib.sha256(reviewed_css.encode()).hexdigest(),
        "main_header_logo_height": "4.5rem",
    }
)
