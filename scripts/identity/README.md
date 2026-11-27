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

`configure_authentik_notes_access.py` creates the initial **Notes** launcher
for Jesse and the existing `Midwest24 Core Family` group.

`configure_authentik_notes_saml.py` upgrades that governed launcher to Joplin
Server's supported SAML sign-in. It creates the two literal attributes Joplin
requires (`email` and `displayName`), attaches the reviewed SAML provider, and
sets the launcher URL to Joplin's service-provider initiated SAML route. Run it
through `ak shell` in the Authentik server container. It writes a dated rollback
record under the mounted `/templates` directory and verifies that exactly
Jesse, Sheila, Wyatt, Raymond, and Franklin pass launcher authorization.

`configure_joplin_saml.py` runs as root on TrueNAS after Authentik metadata has
been downloaded. It verifies the running Joplin application, creates a ZFS
snapshot and a root-only configuration backup, writes the IdP and service
provider metadata under `/mnt/FastPool/AppData/joplin-saml`, mounts that
directory read-only at `/saml`, and enables Joplin SAML. Local authentication
remains enabled for administrator recovery until interactive acceptance is
complete. Do not put IdP metadata, application configuration backups, or
credentials in Git.

`run_cloudflare_notes_access.py` reads the approved Access-scoped Cloudflare
credential from the mwg-pc OS credential store and passes it in memory to
`configure_cloudflare_notes_access.py`. The guarded configuration creates one
exact-host application for `notes.midwest24.com`, permits the same five exact
identity emails, requires the existing `Midwest24 Core Identity` provider, and
preserves the wildcard application and all unrelated policies. The Cloudflare
application stays hidden from the Cloudflare launcher because Authentik owns
the user-facing Notes tile.

Joplin creates an external application account on the first successful SAML
sign-in. The browser flow and each person's first account creation must still
be tested. Native desktop or mobile clients must use the **Joplin Server
(SAML)** synchronization target and require a separate acceptance test before
being described as operational.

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

## TrueNAS administration access

`configure_authentik_truenas_access.py` creates the **TrueNAS** launcher in the
Authentik **Private** group. It is visible only to Jesse and opens TrueNAS
Connect because the direct TrueNAS Web UI loses its authenticated WebSocket
when Android suspends Chrome. The launcher creates no provider and grants no
TrueNAS role. The script verifies the canonical Systems icon, refuses a
duplicate launch URL, retains a dated rollback record under `/templates`, and
tests every active Authentik identity before completing.

## Diagrams access

`configure_authentik_diagrams_access.py` creates the **Diagrams** launcher in
the Authentik **Private** group. It is visible only to Jesse and opens the
Cloudflare-protected `diagrams.midwest24.com` Draw.io service. The launcher
creates no provider and grants no Draw.io account or file-storage permission.
The script verifies the canonical Diagrams icon, refuses a duplicate launch
URL, retains a dated rollback record under `/templates`, and tests every active
Authentik identity before completing.
