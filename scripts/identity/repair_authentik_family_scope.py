"""Remove unintended Family launcher access while preserving approved SSO.

Run through ``ak shell`` in the Authentik server container. The script removes
the Family binding from Cameras, hides infrastructure-only OAuth applications,
and limits Workspace to verified Midwest24 or MIDWESTGuard business emails.
"""

from datetime import datetime, timezone
import json
from pathlib import Path

from django.db import transaction

from authentik.core.models import Application, Group, User
from authentik.policies.engine import PolicyEngine
from authentik.policies.expression.models import ExpressionPolicy
from authentik.policies.models import PolicyBinding


FAMILY_GROUP = "Midwest24 Core Family"
FAMILY_USERS = {
    "sheila.russow",
    "wyatt.russow",
    "raymond.russow",
    "franklin.russow",
}
OWNER = "jesse@midwest24.com"
CAMERAS = ("mwg-office-cameras", "Cameras")
WORKSPACE = ("m24-core-workspace", "Workspace")
HIDDEN_SUPPORT = {
    "edge-access": "Edge",
    "coaching-edge-access": "Midwest24 Core Coaching Access",
}
WORKSPACE_POLICY = "Midwest24 Core Workspace business identities"
WORKSPACE_EXPRESSION = """email = (request.user.email or '').lower()
return email.endswith('@midwest24.com') or email.endswith('@midwestguard.net')
"""
BACKUP_DIR = Path("/templates")


def one_application(slug, name):
    matches = Application.objects.filter(slug=slug, name=name)
    if matches.count() != 1:
        raise RuntimeError(f"Expected one application {slug!r} named {name!r}; found {matches.count()}.")
    return matches.get()


def passes(application, user):
    engine = PolicyEngine(application, user)
    engine.use_cache = False
    engine.build()
    return engine.result.passing


family = Group.objects.get(name=FAMILY_GROUP, is_superuser=False)
actual_family = set(family.users.values_list("username", flat=True))
if actual_family != FAMILY_USERS:
    raise RuntimeError(f"Unexpected Family membership: {sorted(actual_family)}")
family_users = list(User.objects.filter(username__in=FAMILY_USERS, is_active=True))
if len(family_users) != len(FAMILY_USERS):
    raise RuntimeError("One or more Family identities are missing or inactive.")
owner = User.objects.get(username=OWNER, is_active=True)

cameras = one_application(*CAMERAS)
workspace = one_application(*WORKSPACE)
hidden = {slug: one_application(slug, name) for slug, name in HIDDEN_SUPPORT.items()}

camera_family_bindings = list(PolicyBinding.objects.filter(target=cameras, group=family))
if len(camera_family_bindings) > 1:
    raise RuntimeError("Cameras has duplicate Family bindings.")

workspace_bindings = list(PolicyBinding.objects.filter(target=workspace))
allowed_workspace_policy_ids = set(
    ExpressionPolicy.objects.filter(name=WORKSPACE_POLICY).values_list("pk", flat=True)
)
unexpected_workspace_bindings = [
    binding for binding in workspace_bindings
    if binding.policy_id not in allowed_workspace_policy_ids
]
if unexpected_workspace_bindings:
    raise RuntimeError("Workspace has an unexpected existing policy binding; refusing to replace it.")

stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
backup_path = BACKUP_DIR / f"family-scope.before-{stamp}.json"
backup_path.write_text(json.dumps({
    "cameras": {
        "policy_engine_mode": cameras.policy_engine_mode,
        "family_binding_ids": [str(binding.pk) for binding in camera_family_bindings],
    },
    "workspace": {
        "policy_engine_mode": workspace.policy_engine_mode,
        "bindings": [str(binding.pk) for binding in workspace_bindings],
    },
    "hidden_support": {
        slug: app.meta_launch_url for slug, app in hidden.items()
    },
}, indent=2, sort_keys=True) + "\n")

with transaction.atomic():
    for binding in camera_family_bindings:
        binding.delete()

    for app in hidden.values():
        if app.meta_launch_url != "blank://blank":
            app.meta_launch_url = "blank://blank"
            app.save(update_fields=["meta_launch_url"])

    policy, created = ExpressionPolicy.objects.get_or_create(
        name=WORKSPACE_POLICY,
        defaults={"expression": WORKSPACE_EXPRESSION},
    )
    if not created and policy.expression.strip() != WORKSPACE_EXPRESSION.strip():
        raise RuntimeError("The existing Workspace business-identity policy has different logic.")
    if workspace.policy_engine_mode != "any":
        workspace.policy_engine_mode = "any"
        workspace.save(update_fields=["policy_engine_mode"])
    binding, _ = PolicyBinding.objects.get_or_create(
        target=workspace,
        policy=policy,
        defaults={"order": 0, "enabled": True},
    )
    if not binding.enabled or binding.negate:
        raise RuntimeError("The Workspace business-identity binding is disabled or negated.")

    if PolicyBinding.objects.filter(target=cameras, group=family).exists():
        raise RuntimeError("The Cameras Family binding was not removed.")
    for app in hidden.values():
        app.refresh_from_db()
        if app.meta_launch_url != "blank://blank":
            raise RuntimeError(f"{app.slug} is still visible in the application library.")
    for user in family_users:
        if passes(cameras, user):
            raise RuntimeError(f"{user.username} still passes Cameras authorization.")
        if passes(workspace, user):
            raise RuntimeError(f"{user.username} still passes Workspace authorization.")
    if not passes(cameras, owner):
        raise RuntimeError("The existing Cameras owner no longer passes authorization.")
    if not passes(workspace, owner):
        raise RuntimeError("The Workspace owner no longer passes authorization.")

print(json.dumps({
    "backup": str(backup_path),
    "camera_family_binding_removed": bool(camera_family_bindings),
    "family_denied": ["Cameras", "Workspace"],
    "hidden_support_applications": sorted(hidden),
    "moodle_links_changed": False,
    "owner_access_preserved": ["Cameras", "Workspace"],
    "verification": "PASS",
}, indent=2, sort_keys=True))
