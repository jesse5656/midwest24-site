# Midwest24 System Registry

> Generated from `automation/midwest24-system-registry.json`. Edit the JSON and rerun
> `python3 scripts/system/render_system_registry.py`; do not edit this page directly.

Live reconciliation: **2026-11-27T20:06:43Z**

This registry covers active, configured, degraded, retired, and reserved
`midwest24.com` hostnames. It records topology and authority without storing
credentials, tokens, private evidence, or application data.
An active row means the route exists and the recorded runtime was running at
reconciliation time; it does not replace a signed-in acceptance test.

| Hostname | Product or service | Role | Lifecycle | Publication | Runtime | Access | Repository | Manual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `admin.midwest24.com` | TrueNAS Goldeye Administration | owner-only storage and application administration | active | cloudflare_tunnel → `https://192.168.86.150:443` | truenas-webui (RUNNING) | exact: TrueNAS; app: local administrator account via TrueNAS | midwest24-site / `scripts/system` | `02-Infrastructure/truenas-goldeye.md` |
| `api-coaching.midwest24.com` | Midwest24 Core Coaching API | mobile API | active | cloudflare_tunnel → `http://192.168.86.150:30280` | midwest24-coaching-api (RUNNING) | exact: Midwest24 Coaching Companion Mobile API | midwest24-site / `midwest24-coaching` | `05-Applications/midwest24-core-coaching.md` |
| `api.coaching.midwest24.com` | Midwest24 Core Coaching API compatibility alias | API alias | active | cloudflare_tunnel → `http://192.168.86.150:30280` | midwest24-coaching-api (RUNNING) | wildcard: MIDWEST24 Master Protection | midwest24-site / `midwest24-coaching` | `05-Applications/midwest24-core-coaching.md` |
| `app.midwest24.com` | Midwest24 Core Workspace | internal application | active | cloudflare_tunnel → `http://midwest24-pwa-origin:8080` | midwest24-pwa (RUNNING) | exact: MIDWESTGuard Internal PWA | mwg-ofbiz | `05-Applications/midwestguard-pwa-workspace.md` |
| `auth.midwest24.com` | Midwest24 Core Identity | identity provider | active | cloudflare_tunnel → `http://192.168.86.150:30140` | authentik (RUNNING) | exact: Authentik Bypass | midwest24-site / `scripts/identity` | `04-Identity/authentik.md` |
| `board.midwest24.com` | Midwest24 Core Board | collaborative whiteboard | active | cloudflare_tunnel → `http://192.168.86.150:30140` | excalidraw (RUNNING) | exact: Midwest24 Core Board | midwest24-site | `04-Identity/sso.md` |
| `coaching.midwest24.com` | Midwest24 Core Coaching | learning application | active | cloudflare_tunnel → `http://midwest24-moodle-origin:8080` | midwest24-moodle (RUNNING) | exact: Midwest24 Core Coaching | midwest24-site / `midwest24-coaching` | `05-Applications/midwest24-core-coaching.md` |
| `command.midwest24.com` | Midwest24 Core Command | retired CRM | retired | none | espocrm (STOPPED) | exact: Midwest24 Core Command | mwg-espocrm-customizations | `04-Identity/sso.md` |
| `convert.midwest24.com` | Midwest24 Core Convert | file conversion | active | cloudflare_tunnel → `http://192.168.86.150:30140` | convertx (RUNNING) | wildcard: MIDWEST24 Master Protection | midwest24-site / `midwest24-core-convert` | unassigned |
| `curriculum.midwest24.com` | Midwest24 Core Curriculum | published curriculum | active | cloudflare_tunnel → `http://midwest24-coaching-origin:8080` | midwest24-coaching (RUNNING) | exact: Midwest24 Curriculum Share | midwest24-site / `midwest24-coaching` | `05-Applications/midwest24-core-coaching.md` |
| `diagrams.midwest24.com` | Midwest24 Core Diagrams | private diagram library and self-hosted Draw.io editor | active | cloudflare_tunnel → `http://192.168.86.150:30091` | midwest24-diagrams-library + midwest24-diagrams (RUNNING) | exact: Midwest24 Core Diagrams | midwest24-diagrams | `05-Applications/midwest24-core-diagrams.md` |
| `documents.midwest24.com` | Legacy Documents alias | retired hostname | retired | none | none (retired) | none | mwg-ofbiz | `04-Identity/sso.md` |
| `drive.midwest24.com` | Midwest24 Core Drive | file collaboration | active | cloudflare_tunnel → `http://192.168.86.150:30027` | nextcloud (RUNNING) | exact: Midwest24 Core Drive Bypass | midwest24-site / `scripts/identity` | `05-Applications/nextcloud.md` |
| `enterprise.midwest24.com` | Midwest24 Core Enterprise | ERP | active | cloudflare_tunnel → `http://192.168.86.150:30140` | mwg-ofbiz-poc (RUNNING) | exact: Midwest24 Core Enterprise | mwg-ofbiz | `10-Business/enterprise-user-manual/README.md` |
| `files.midwest24.com` | Midwest24 Core Files | file browser | active | cloudflare_tunnel → `http://192.168.86.150:30334` | filebrowser-quantum (RUNNING) | wildcard: MIDWEST24 Master Protection | midwest24-site | `04-Identity/sso.md` |
| `git.midwest24.com` | Midwest24 Core Code | source control | active | cloudflare_tunnel → `http://192.168.86.150:30142` | forgejo (RUNNING) | wildcard: MIDWEST24 Master Protection | midwest24-site | unassigned |
| `help-coaching.midwest24.com` | Midwest24 Coaching Help | participant app instructions only | active | cloudflare_tunnel → `http://midwest24-coaching-help-origin:8080` | midwest24-coaching-help (RUNNING) | exact: Midwest24 Coaching Help; app: Cloudflare Access with Coaching participant identity provider via Midwest24 Core Identity | midwest24-coaching / `docs/help/app-user-guide.md` | `05-Applications/midwest24-core-coaching.md` |
| `institute.midwest24.com` | Midwest24 Core Institute | knowledge base | active | cloudflare_tunnel → `http://192.168.86.150:30380` | russow-institute-wiki (RUNNING) | exact: Russow Institute — Internal | midwest24-site | unassigned |
| `manual.midwest24.com` | Midwest24 Core Manual | staff documentation | active | cloudflare_worker | midwest24-staff-manual (active) | exact: Midwest24 Core Manual | mwg-ops-manual | `README.md` |
| `midwest24.com` | Midwest24 public site | public website | active | cloudflare_worker | midwest24-site-worker (active) | public | midwest24-site | unassigned |
| `nexus.midwest24.com` | Midwest24 Core Nexus | reserved product identity | reserved | none | none (reserved) | none | mwg-platform | unassigned |
| `notes.midwest24.com` | Midwest24 Core Notes | notes server | active | cloudflare_tunnel → `http://192.168.86.150:30106` | joplin (RUNNING) | exact: Midwest24 Core Notes; app: SAML via Midwest24 Core Identity | midwest24-site / `scripts/identity` | `05-Applications/joplin.md` |
| `office.midwest24.com` | Midwest24 Core Office editor | document editing backend | active | cloudflare_tunnel → `http://192.168.86.150:30134` | onlyoffice-document-server (RUNNING) | wildcard: MIDWEST24 Master Protection | midwest24-site | `05-Applications/onlyoffice.md` |
| `operations.midwest24.com` | Midwest24 Operations | reserved product identity | reserved | none | none (reserved) | none | mwg-ops-manual | unassigned |
| `photos.midwest24.com` | Midwest24 Core Photos | photo library | active | cloudflare_tunnel → `http://192.168.86.150:30041` | immich (RUNNING) | exact: Midwest24 Core Photos | midwest24-site / `mwg-immich` | `05-Applications/immich.md` |
| `records.midwest24.com` | Midwest24 Core Records | records management | active | cloudflare_tunnel → `http://192.168.86.150:30070` | paperless-ngx (RUNNING) | wildcard: MIDWEST24 Master Protection | financial-records | `05-Applications/midwest24-core-records.md` |
| `restic.midwest24.com` | Restic backup endpoint | backup API | active | cloudflare_tunnel → `https://192.168.86.150:30248` | restic-rest-server (RUNNING) | wildcard: MIDWEST24 Master Protection | mwg-ops-manual | `12-Disaster-Recovery/truenas-recovery.md` |
| `sign.midwest24.com` | Midwest24 Core Documents | electronic signature | degraded | cloudflare_tunnel → `http://documenso:3000` | midwest24-document-services (CRASHED) | wildcard: MIDWEST24 Master Protection | mwg-ofbiz | `05-Applications/documenso.md` |
| `sync-drive.midwest24.com` | Midwest24 Core Drive native sync | client endpoint | active | cloudflare_tunnel → `http://192.168.86.150:30027` | nextcloud (RUNNING) | exact: Midwest24 Core Drive Native Sync | midwest24-site / `scripts/identity` | `05-Applications/nextcloud.md` |
| `sync-records.midwest24.com` | Midwest24 Core Records mobile intake | client endpoint | active | cloudflare_tunnel → `http://m24-paperless-mobile-intake:8080` | paperless-ngx (RUNNING) | exact: Midwest24 Core Records Mobile Intake | financial-records | `05-Applications/midwest24-core-records.md` |
| `systems.midwest24.com` | Midwest24 Core Systems | owner-only systems administration | active | cloudflare_tunnel → `http://192.168.86.150:30258` | arcane (RUNNING) | exact: Midwest24 Core Systems; app: local administrator account via Midwest24 Core Systems | midwest24-site / `scripts/system` | `05-Applications/midwest24-core-coaching.md` |
| `vault.midwest24.com` | Midwest24 Core Vault | password manager | active | cloudflare_tunnel → `http://192.168.86.150:30032` | vaultwarden (RUNNING) | wildcard: MIDWEST24 Master Protection | midwest24-site | `04-Identity/vaultwarden.md` |
| `www.midwest24.com` | Midwest24 public site alias | public website alias | active | cloudflare_worker | midwest24-site-worker (active) | public | midwest24-site | unassigned |

## Shared and path-specific edge controls

- `*.midwest24.com` — MIDWEST24 Master Protection (`bcbd22e1-df3f-4268-aa7d-6ab063a68e4d`): default Cloudflare Access boundary when no more-specific hostname or path application applies
- `command.midwest24.com/api/v1/Lead*` — Midwest24 Core Command — Website Lead API (`ced8d6e2-90ee-4eb5-b078-48873f4489b4`), lifecycle: retired
- `enterprise.midwest24.com/enterprise-poc/control/website-lead*` — Midwest24 Core Enterprise — Website Intake (`fc49c852-8076-4566-b17b-5abf7c41652d`), lifecycle: active
- `photos.midwest24.com/api/*` — Immich Mobile API (`b9646c96-441e-4383-aef4-c64f35affd77`), lifecycle: active

## Private administration routes

- `https://truenas.tail6ad495.ts.net:8443` — TrueNAS Goldeye Administration; network: Midwest24 Tailscale tailnet; origin: `https://192.168.86.150:443`; access: approved tailnet membership plus the TrueNAS local administrator account; state: active; verification: HTTP 302 to /ui/, browser-trusted certificate, and WebSocket 101 on 2026-11-26; the shared TrueNAS 25.10 Web UI received the reversible NAS-143940 session repair on 2026-11-27; direct Android background-and-return acceptance remains pending

## Internal infrastructure services

- **Forgejo Actions runner** — platform: TrueNAS SCALE community application; runtime: `forgejo-runner`; scope: global Forgejo instance; all current and future repositories; security boundary: trusted Midwest24 workflows only; approved Docker socket access; no host network or published ports; state: RUNNING; verification: global runner online; completed governance, validation, and enterprise release-gate jobs passed on 2026-11-26; manual: `100-Release-Management/forgejo-actions-runner.md`
- **TrueNAS Connect** — platform: TrueNAS hosted management with local Goldeye agent; runtime: `tn_connect`; scope: owner administration and monitoring for TrueNAS Goldeye; security boundary: existing TrueNAS Connect account plus Midwest24 Tailscale for full local management; remote access without VPN is limited; state: CONFIGURED; verification: service enabled, heartbeat configured, local address 192.168.86.150 advertised, and Tailscale subnet 192.168.86.0/24 advertised, approved, and present in both AllowedIPs and PrimaryRoutes on 2026-11-26; physical-phone keyring reported ONLINE after approval; background-return acceptance pending; manual: `02-Infrastructure/truenas-goldeye.md`
- **Authentik TrueNAS launcher** — platform: Midwest24 Core Identity; runtime: `m24-core-truenas`; scope: Jesse-only discovery of the phone-reliable TrueNAS management route; security boundary: direct user binding for jesse@midwest24.com; no group binding, provider, or TrueNAS role; state: ACTIVE; verification: live Authentik policy evaluation authorized exactly jesse@midwest24.com; canonical Systems icon hash matched; launch URL is https://web.truenasconnect.net/ on 2026-11-27; manual: `04-Identity/authentik.md`

## Domain-level services

- **email** — Zoho Mail: MX records at the zone apex; SPF, DKIM, and provider verification records are present (live DNS readback)

## Reconciliation findings

- **HIGH:** sign.midwest24.com is still published, but TrueNAS reports midwest24-document-services CRASHED. Test and repair the origin before describing Documents as operational.
- **MEDIUM:** command.midwest24.com has no DNS or tunnel route, but stale Cloudflare Access applications remain.
- **MEDIUM:** The old branding registry covers eight products and is not a system topology authority. It remains the artwork authority and now points to this registry for deployment state.
- **LOW:** api.coaching.midwest24.com duplicates api-coaching.midwest24.com and relies only on wildcard Access; decide whether to retire the compatibility alias.
- **LOW:** Several active services have no dedicated implementation repository; their current governance home is midwest24-site and the operating manual.

## Evidence sources

- Cloudflare zone DNS API readback for midwest24.com
- Cloudflare remotely managed tunnel 04104db5-d375-4fc3-8ac6-7d57e63e46a9 ingress configuration
- Cloudflare Access application API inventory
- TrueNAS SCALE application inventory from middleware
- Canonical repository and operating-manual files; unverified mappings are called out explicitly
