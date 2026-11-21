# Midwest24 Core identity maintenance

These scripts apply narrowly reviewed identity changes to the live Midwest24
Core services. They fail when the expected user or application inventory has
drifted and retain a dated rollback record before changing live state.

## Family access

`apply_authentik_family_access.py` creates the non-administrator Authentik
group `Midwest24 Core Family`, assigns Sheila, Wyatt, Raymond, and Franky, and
adds that group to Coaching, Curriculum, Drive, Cameras, Board, and Photos. It
also adds the group to the hidden Coaching Access application used by
Cloudflare for Coaching and Curriculum. Existing authorized users remain
authorized.

Run it through `ak shell` in the Authentik server container. The script writes
its rollback JSON under the mounted `/templates` directory and verifies the
authorization result for every active identity before completing.

`provision_nextcloud_family.py` runs on the TrueNAS host. It pre-creates the
four corresponding Drive accounts because Nextcloud OIDC account creation is
disabled. It gives those accounts only the `Midwest24 Family` Nextcloud group.
Generated local passwords are neither printed nor stored; Authentik is the
normal sign-in route.

Neither script grants an administrator role, changes application content
permissions, or sends credentials. Cameras uses Cloudflare Access as its
authorization boundary because Frigate local authentication is disabled. Do
not create Frigate local Family accounts.

The public Cloudflare Access policies for Board, Cameras, and Photos are
recorded in `cloudflare-family-access.json`. Each application preserves its
existing owner access and has one separate `Midwest24 Core Family` allow
policy. The policy matches the four exact approved emails and requires the
existing `Midwest24 Core Identity` Cloudflare provider. Cloudflare does not
consume the Authentik application binding as an authorization group, so both
controls are required.

Use the connected Cloudflare plugin to read the live applications and policies
before any repair. Refuse unexpected application IDs, domains, duplicate
Family policies, identity-provider IDs, or policy bodies. Never infer or
replace a policy from its display name alone.
