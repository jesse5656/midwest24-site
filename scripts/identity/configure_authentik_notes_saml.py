"""Attach a native SAML provider to the governed Notes application.

Run through ``ak shell`` in the Authentik server container. The existing Jesse
and Family policy bindings remain the authorization boundary.
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path

from django.db import transaction

from authentik.core.models import Application, User
from authentik.crypto.models import CertificateKeyPair
from authentik.flows.models import Flow
from authentik.policies.engine import PolicyEngine
from authentik.policies.models import PolicyBinding
from authentik.providers.saml.models import SAMLPropertyMapping, SAMLProvider


SLUG = "m24-core-notes"
PROVIDER_NAME = "Midwest24 Core Notes SAML"
ACS_URL = "https://notes.midwest24.com/api/saml"
AUDIENCE = "https://notes.midwest24.com/saml/metadata"
LAUNCH_URL = "https://notes.midwest24.com/login/sso-saml"
CERTIFICATE = "authentik Self-signed Certificate"
EMAIL_MAPPING = "Midwest24 Core Notes SAML: email"
DISPLAY_NAME_MAPPING = "Midwest24 Core Notes SAML: displayName"
AUTHORIZED_USERS = {
    "jesse@midwest24.com",
    "sheila.russow",
    "wyatt.russow",
    "raymond.russow",
    "franklin.russow",
}
BACKUP_DIR = Path("/templates")


application = Application.objects.get(slug=SLUG)
providers = list(SAMLProvider.objects.filter(name=PROVIDER_NAME))
if len(providers) > 1:
    raise RuntimeError(f"Multiple SAML providers use name {PROVIDER_NAME!r}.")
if application.provider_id and (not providers or application.provider_id != providers[0].pk):
    raise RuntimeError("Notes already uses an unexpected provider; refusing mutation.")

bindings = list(PolicyBinding.objects.filter(target=application))
if len(bindings) != 2 or not all(binding.enabled and not binding.negate for binding in bindings):
    raise RuntimeError("Notes does not have the reviewed Jesse and Family bindings.")

stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
backup_path = BACKUP_DIR / f"notes-saml.before-{stamp}.json"
backup_path.write_text(json.dumps({
    "application": {
        "id": str(application.pk),
        "provider": str(application.provider_id) if application.provider_id else None,
        "meta_launch_url": application.meta_launch_url,
        "bindings": [str(binding.pk) for binding in bindings],
    },
    "provider_exists": bool(providers),
    "provider": None if not providers else {
        "id": str(providers[0].pk),
        "name": providers[0].name,
        "acs_url": providers[0].acs_url,
        "audience": providers[0].audience,
    },
}, indent=2, sort_keys=True) + "\n")

authentication_flow = Flow.objects.get(slug="default-authentication-flow")
authorization_flow = Flow.objects.get(slug="default-provider-authorization-implicit-consent")
invalidation_flow = Flow.objects.get(slug="default-provider-invalidation-flow")
certificate = CertificateKeyPair.objects.get(name=CERTIFICATE)

with transaction.atomic():
    email_mapping, _ = SAMLPropertyMapping.objects.get_or_create(
        name=EMAIL_MAPPING,
        defaults={
            "saml_name": "email",
            "friendly_name": "Email",
            "expression": "return request.user.email",
        },
    )
    display_mapping, _ = SAMLPropertyMapping.objects.get_or_create(
        name=DISPLAY_NAME_MAPPING,
        defaults={
            "saml_name": "displayName",
            "friendly_name": "Display Name",
            "expression": "return request.user.name or request.user.username",
        },
    )
    expected_mappings = {
        EMAIL_MAPPING: ("email", "return request.user.email"),
        DISPLAY_NAME_MAPPING: ("displayName", "return request.user.name or request.user.username"),
    }
    for mapping in (email_mapping, display_mapping):
        expected_name, expected_expression = expected_mappings[mapping.name]
        if mapping.saml_name != expected_name or mapping.expression != expected_expression:
            raise RuntimeError(f"Existing property mapping has drifted: {mapping.name}")

    provider, created = SAMLProvider.objects.get_or_create(
        name=PROVIDER_NAME,
        defaults={
            "authentication_flow": authentication_flow,
            "authorization_flow": authorization_flow,
            "invalidation_flow": invalidation_flow,
            "acs_url": ACS_URL,
            "sp_binding": "post",
            "audience": AUDIENCE,
            "signing_kp": certificate,
            "default_name_id_policy": "urn:oasis:names:tc:SAML:1.1:nameid-format:emailAddress",
            "sign_assertion": True,
            "sign_response": False,
        },
    )
    expected = {
        "authentication_flow_id": authentication_flow.pk,
        "authorization_flow_id": authorization_flow.pk,
        "invalidation_flow_id": invalidation_flow.pk,
        "acs_url": ACS_URL,
        "sp_binding": "post",
        "audience": AUDIENCE,
        "signing_kp_id": certificate.pk,
        "default_name_id_policy": "urn:oasis:names:tc:SAML:1.1:nameid-format:emailAddress",
        "sign_assertion": True,
        "sign_response": False,
    }
    actual = {key: getattr(provider, key) for key in expected}
    if actual != expected:
        raise RuntimeError(f"Existing Notes SAML provider differs from reviewed configuration: {actual}")
    provider.property_mappings.set([email_mapping, display_mapping])

    application.provider = provider
    application.meta_launch_url = LAUNCH_URL
    application.save()

application.refresh_from_db()
results = {}
for user in User.objects.filter(is_active=True).order_by("username"):
    engine = PolicyEngine(application, user)
    engine.use_cache = False
    engine.build()
    results[user.username] = engine.result.passing
actual_users = {username for username, passing in results.items() if passing}
if actual_users != AUTHORIZED_USERS:
    raise RuntimeError(f"Unexpected Notes authorization result: {sorted(actual_users)}")

print(json.dumps({
    "application_id": str(application.pk),
    "application_slug": application.slug,
    "provider_id": str(provider.pk),
    "provider_created": created,
    "acs_url": provider.acs_url,
    "audience": provider.audience,
    "metadata_url": f"https://auth.midwest24.com/application/saml/{SLUG}/metadata/",
    "launch_url": application.meta_launch_url,
    "authorized_users": sorted(actual_users),
    "backup": str(backup_path),
    "verification": "PASS",
}, indent=2, sort_keys=True))
