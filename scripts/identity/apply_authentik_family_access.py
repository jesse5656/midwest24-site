"""Create the Midwest24 Core Family group and grant its approved applications.

Run this file through ``ak shell`` in the Authentik server container. The
script refuses account or application inventory drift, backs up the current
authorization state, preserves every existing successful authorization, and
adds only the four approved family identities.
"""

from datetime import datetime, timezone
import json
from pathlib import Path

from django.db import transaction

from authentik.core.models import Application, Group, User
from authentik.policies.engine import PolicyEngine
from authentik.policies.models import PolicyBinding


GROUP = "Midwest24 Core Family"
USERS = {
    "sheila.russow": {
        "email": "sheilasb15@gmail.com",
        "nextcloud_uid": "sheila-russow",
    },
    "wyatt.russow": {
        "email": "arceusthegod27@gmail.com",
        "nextcloud_uid": "wyatt-russow",
    },
    "raymond.russow": {
        "email": "rayraptor27@gmail.com",
        "nextcloud_uid": "raymond-russow",
    },
    "franklin.russow": {
        "email": "lucariothegod100@gmail.com",
        "nextcloud_uid": "franklin-russow",
    },
}
VISIBLE_APPLICATIONS = {
    "midwest24-coaching": "Coaching",
    "midwest24-curriculum": "Curriculum",
    "m24-core-drive": "Drive",
    "mwg-staff-board": "Board",
    "m24-core-photos": "Photos",
}
# This hidden application is the dedicated Authentik provider used by
# Cloudflare Access for both Coaching and Curriculum.
SUPPORT_APPLICATIONS = {
    "coaching-edge-access": "Midwest24 Core Coaching Access",
}
SUPPORT_HIDDEN_LAUNCH_URLS = {
    "coaching-edge-access": "blank://blank",
}
APPLICATIONS = VISIBLE_APPLICATIONS | SUPPORT_APPLICATIONS
BACKUP_DIR = Path("/templates")


def policy_result(application, user):
    engine = PolicyEngine(application, user)
    engine.use_cache = False
    engine.build()
    return engine.result.passing


users = {}
for username, spec in USERS.items():
    matches = User.objects.filter(username=username, email=spec["email"], is_active=True)
    if matches.count() != 1:
        raise RuntimeError(
            f"Expected one active existing identity for {username} / {spec['email']}; "
            f"found {matches.count()}."
        )
    user = matches.get()
    current_drive_uid = user.attributes.get("nextcloud_uid")
    if current_drive_uid not in (None, spec["nextcloud_uid"]):
        raise RuntimeError(
            f"{username} already has a different Drive UID: {current_drive_uid!r}"
        )
    users[username] = user

applications = {}
for slug, name in APPLICATIONS.items():
    matches = Application.objects.filter(slug=slug, name=name)
    if matches.count() != 1:
        raise RuntimeError(
            f"Expected one application {slug!r} named {name!r}; found {matches.count()}."
        )
    applications[slug] = matches.get()

existing_groups = list(Group.objects.filter(name=GROUP))
if len(existing_groups) > 1:
    raise RuntimeError(f"More than one {GROUP!r} group exists.")
if existing_groups:
    existing_members = set(existing_groups[0].users.values_list("username", flat=True))
    unexpected = existing_members - set(USERS)
    if unexpected:
        raise RuntimeError(f"The existing Family group has unexpected members: {sorted(unexpected)}")

active_users = list(User.objects.filter(is_active=True).order_by("pk"))
before_results = {
    slug: {user.username: policy_result(app, user) for user in active_users}
    for slug, app in applications.items()
}
backup = {
    "group": {
        "exists": bool(existing_groups),
        "members": sorted(
            existing_groups[0].users.values_list("username", flat=True)
        ) if existing_groups else [],
    },
    "applications": {},
    "drive_uids": {
        username: user.attributes.get("nextcloud_uid")
        for username, user in users.items()
    },
}
for slug, app in applications.items():
    backup["applications"][slug] = {
        "policy_engine_mode": app.policy_engine_mode,
        "meta_launch_url": app.meta_launch_url,
        "bindings": [
            {
                "pk": str(binding.pk),
                "enabled": binding.enabled,
                "order": binding.order,
                "group": binding.group.name if binding.group_id else None,
                "user": binding.user.username if binding.user_id else None,
                "policy": str(binding.policy_id) if binding.policy_id else None,
                "negate": binding.negate,
                "timeout": binding.timeout,
            }
            for binding in PolicyBinding.objects.filter(target=app).order_by("order", "pk")
        ],
        "passing_active_users": sorted(
            username for username, passing in before_results[slug].items() if passing
        ),
    }

stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
backup_path = BACKUP_DIR / f"family-access.before-{stamp}.json"
backup_path.write_text(json.dumps(backup, indent=2, sort_keys=True) + "\n")

created_group = False
created_bindings = []
changed_modes = []
hidden_support_applications = []
with transaction.atomic():
    group, created_group = Group.objects.get_or_create(
        name=GROUP,
        defaults={"is_superuser": False},
    )
    if group.is_superuser:
        raise RuntimeError("The Family group must not be a superuser group.")
    for user in users.values():
        group.users.add(user)
    for username, user in users.items():
        attributes = dict(user.attributes)
        attributes["nextcloud_uid"] = USERS[username]["nextcloud_uid"]
        user.attributes = attributes
        user.save(update_fields=["attributes"])

    for slug, app in applications.items():
        hidden_launch_url = SUPPORT_HIDDEN_LAUNCH_URLS.get(slug)
        if hidden_launch_url and app.meta_launch_url != hidden_launch_url:
            app.meta_launch_url = hidden_launch_url
            app.save(update_fields=["meta_launch_url"])
            hidden_support_applications.append(slug)
        if app.policy_engine_mode != "any":
            app.policy_engine_mode = "any"
            app.save(update_fields=["policy_engine_mode"])
            changed_modes.append(slug)
        binding, created = PolicyBinding.objects.get_or_create(
            target=app,
            group=group,
            defaults={"order": 0, "enabled": True},
        )
        if not binding.enabled or binding.negate:
            raise RuntimeError(f"Existing Family binding for {slug} is disabled or negated.")
        if created:
            created_bindings.append(slug)

    actual_members = set(group.users.values_list("username", flat=True))
    if actual_members != set(USERS):
        raise RuntimeError(
            f"Family membership verification failed: {sorted(actual_members)}"
        )
    for username, user in users.items():
        user.refresh_from_db()
        if user.attributes.get("nextcloud_uid") != USERS[username]["nextcloud_uid"]:
            raise RuntimeError(f"Drive UID verification failed for {username}.")

    for slug, app in applications.items():
        app.refresh_from_db()
        hidden_launch_url = SUPPORT_HIDDEN_LAUNCH_URLS.get(slug)
        if hidden_launch_url and app.meta_launch_url != hidden_launch_url:
            raise RuntimeError(f"{slug} is not hidden from the application library.")
        if app.policy_engine_mode != "any":
            raise RuntimeError(f"{slug} did not retain any-binding evaluation.")
        family_bindings = PolicyBinding.objects.filter(
            target=app,
            group=group,
            enabled=True,
            negate=False,
        )
        if family_bindings.count() != 1:
            raise RuntimeError(f"{slug} does not have exactly one Family binding.")
        after = {user.username: policy_result(app, user) for user in active_users}
        expected_passing = {
            username for username, passing in before_results[slug].items() if passing
        } | set(USERS)
        actual_passing = {username for username, passing in after.items() if passing}
        if actual_passing != expected_passing:
            raise RuntimeError(
                f"Unexpected authorization result for {slug}: "
                f"expected={sorted(expected_passing)}, actual={sorted(actual_passing)}"
            )

print(json.dumps({
    "backup": str(backup_path),
    "group": GROUP,
    "created_group": created_group,
    "members": sorted(USERS),
    "drive_uids": {
        username: spec["nextcloud_uid"] for username, spec in USERS.items()
    },
    "visible_applications": sorted(VISIBLE_APPLICATIONS),
    "support_applications": sorted(SUPPORT_APPLICATIONS),
    "created_bindings": sorted(created_bindings),
    "changed_policy_engine_modes": sorted(changed_modes),
    "hidden_support_applications": sorted(hidden_support_applications),
    "verification": "existing passers preserved; only Family members added",
}, indent=2, sort_keys=True))
