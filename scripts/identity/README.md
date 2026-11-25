# Midwest24 Core identity maintenance

These scripts apply narrowly reviewed identity changes to the live Midwest24
Core services. They fail when the expected user or application inventory has
drifted and retain a dated rollback record before changing live state.

## Family access

`apply_authentik_family_access.py` creates the non-administrator Authentik
group `Midwest24 Core Family`, assigns Sheila, Wyatt, Raymond, and Franky, and
adds that group to Coaching, Curriculum, Drive, Board, and Photos. It
also adds the group to the hidden Coaching Access application used by
Cloudflare for Coaching and Curriculum. Existing authorized users remain
authorized. The support application uses Authentik's `blank://blank` launch
URL so it participates in OAuth authorization without appearing as a user
launcher tile.

Run it through `ak shell` in the Authentik server container. The script writes
its rollback JSON under the mounted `/templates` directory and verifies the
authorization result for every active identity before completing.

`provision_nextcloud_family.py` runs on the TrueNAS host. It pre-creates the
four corresponding Drive accounts because Nextcloud OIDC account creation is
disabled. It gives those accounts only the `Midwest24 Family` Nextcloud group.
Generated local passwords are neither printed nor stored; Authentik is the
normal sign-in route.

Neither script grants an administrator role, changes application content
permissions, or sends credentials.

`repair_authentik_family_scope.py` enforces the excluded scope. It removes the
Family binding from Cameras, denies the four Family identities access to Files
and Workspace, and hides the Edge and Coaching Access OAuth support applications
from the user library. Edge remains authentication infrastructure for approved
Board and Photos access; it is not a user application. The script preserves
the existing Cameras, Files, and Workspace owner access. Do not create Frigate
local Family accounts.

The public Cloudflare Access policies for Board and Photos are
recorded in `cloudflare-family-access.json`. Each application preserves its
existing owner access and has one separate `Midwest24 Core Family` allow
policy. The policy matches the four exact approved emails and requires the
existing `Midwest24 Core Identity` Cloudflare provider. Cloudflare does not
consume the Authentik application binding as an authorization group, so both
controls are required. Cameras is explicitly excluded and has no Family
Cloudflare policy.

Use the connected Cloudflare plugin to read the live applications and policies
before any repair. Refuse unexpected application IDs, domains, duplicate
Family policies, identity-provider IDs, or policy bodies. Never infer or
replace a policy from its display name alone.

## Notes access

`configure_authentik_notes_access.py` creates the **Notes** launcher for Jesse
and the existing `Midwest24 Core Family` group. It creates no provider, no
administrator group, and no Joplin account. Run it through `ak shell` in the
Authentik server container. It writes a dated rollback record under the
mounted `/templates` directory and verifies that exactly Jesse, Sheila, Wyatt,
Raymond, and Franklin pass launcher authorization.

`run_cloudflare_notes_access.py` reads the approved Access-scoped Cloudflare
credential from the mwg-pc OS credential store and passes it in memory to
`configure_cloudflare_notes_access.py`. The guarded configuration creates one
exact-host application for `notes.midwest24.com`, permits the same five exact
identity emails, requires the existing `Midwest24 Core Identity` provider, and
preserves the wildcard application and all unrelated policies. The Cloudflare
application stays hidden from the Cloudflare launcher because Authentik owns
the user-facing Notes tile.

Cloudflare and Authentik admission do not create local Joplin users. Native
Joplin desktop or mobile synchronization also cannot be declared operational
from a successful browser redirect; test the installed client path separately
before documenting it as supported.

## Manual access

`configure_authentik_manual_access.py` creates the **Manual** launcher for the
existing `manual.midwest24.com` service. Its scope mirrors the exact-host
Cloudflare Access policy: Jesse is the only authorized identity. The script
creates no provider and changes no Cloudflare policy. It verifies the public
canonical icon before changing Authentik, writes a dated rollback record under
the mounted `/templates` directory, and tests the resulting policy engine for
every active identity.

`configure_cloudflare_manual_access.py` renames the existing exact-host Access
application to **Midwest24 Core Manual** while requiring its application ID,
hostname, identity provider, session duration, and Jesse-only policy to match
the reviewed live state. It writes a permission-restricted rollback file before
the name-only update and receives the saved scoped token on standard input.
