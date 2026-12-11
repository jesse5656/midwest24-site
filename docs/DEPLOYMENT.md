# Midwest24 website deployment

## Scope

The root website is deployed by the Cloudflare Worker named
`midwest24-site-worker`. It serves `midwest24.com` and `www.midwest24.com` from
the repository checkout using the static-assets binding configured in
`wrangler.toml`.

`worker.js`, `wrangler.toml`, and `.assetsignore` are required release files.
Do not deploy from this repository without them.
Keep `assets.run_worker_first = true`; otherwise static responses bypass the
Worker and its redirects, method restrictions, and security headers.

## Public asset boundary

`.assetsignore` excludes governance, documentation, tests, scripts, editable
brand sources, approval evidence, archives, nested application repositories,
and local Wrangler state. Public website files include `index.html`, `css/`,
`js/`, `legal/`, `pages/`, approved delivery assets under `assets/branding/`,
and published diagram exports.

Review `.assetsignore` whenever a new top-level directory is added. A successful
upload does not prove that the public asset boundary is safe.

## Coaching Companion homepage boundary

The root `index.html` remains the Midwest24 Core public homepage. The
`coaching-companion/index.html` page is the public Midwest24 Coaching Companion
overview, available at `https://midwest24.com/coaching-companion/`. It describes
the intended athlete-owned practice loop, competition preparation,
offline-first direction, privacy boundary, and audience roles. It is not a
sign-in screen, app specification, or enrollment workflow.

The page intentionally does not claim that coach delivery, background-check
integration, remote video storage, AI analysis, medical guidance, rankings, or
injury clearance are live. It also has no sign-up or interest form. Verify any
future product behavior in the Coaching Companion implementation and its
canonical operations manual before changing this language.

When reviewing a homepage change, check both the root homepage and the Coaching
Companion route at phone and desktop widths. Confirm that the Coaching
Companion availability section still distinguishes planned or unverified
behavior from live behavior, and confirm that legal links remain reachable. A
local preview or a saved source file is not a hosted publication.

## Pre-deployment validation

From the repository root:

```bash
python3 scripts/branding/validate_core_product_branding.py
git diff --check
git status --short
```

Confirm that the intended release commit is on Forgejo `main`. Uncommitted
application or content changes must not be included accidentally.

## Deploy

Use the saved Cloudflare authentication on the release workstation:

```bash
npx --yes wrangler deploy
```

Record the Worker version identifier returned by Wrangler.

## Live verification

Verify all of the following after deployment:

- `https://midwest24.com/` returns the intended HTML.
- `https://midwest24.com/coaching-companion` redirects to the canonical
  `https://midwest24.com/coaching-companion/` route.
- `https://midwest24.com/coaching-companion/` returns the Coaching Companion
  page and uses that URL as its canonical URL.
- `https://midwest24.com/blog/` returns the Midwest24 Journal index, and
  `https://midwest24.com/blog/healthy-sleep-and-bedtime-calculator/` returns
  the published article with its canonical URL, source links, and calculator
  script.
- `https://midwest24.com/b/sleep` returns a permanent 301 to the article's
  canonical path and preserves campaign query parameters.
- The Coaching Companion route accepts `GET` and `HEAD`; confirm an unsupported
  method receives `405` with `Allow: GET, HEAD` before treating the connection
  as hardened.
- The Coaching Companion response includes the documented security headers:
  Content-Security-Policy, X-Content-Type-Options, X-Frame-Options,
  Referrer-Policy, and Permissions-Policy.
- Every changed public asset returns successfully and matches its local
  SHA-256 digest.
- Replaced paths return `404` after all consumers use the new canonical path.
- Compatibility redirects for renamed public brand assets return `301` to the
  documented canonical path.
- Representative excluded paths from `docs/`, `scripts/`, nested application
  repositories, and `assets/branding/source/` return `404`.
- `www.midwest24.com` follows the intended redirect or access policy. Cloudflare
  Access may respond before the Worker, so report that state separately rather
  than claiming the Worker redirect was observed.

Do not describe the release as verified live until these checks pass.


## Tailscale WebFinger release check

Run `node tests/webfinger.mjs` in addition to the existing branding and diff checks.
The only accepted resource is `acct:jesse@midwest24.com`; unknown resources return
404, missing/duplicate resources return 400, and unsupported methods return 405.
GET and HEAD are supported. The public response contains no credential and uses
`application/jrd+json`, no-store and CORS discovery headers. Optional rel filtering
is honored. The existing website asset and redirect paths must still pass.

Verify the public query at
`https://midwest24.com/.well-known/webfinger?resource=acct%3Ajesse%40midwest24.com`.
Compare its issuer exactly to the live Authentik discovery `issuer` at
`https://auth.midwest24.com/application/o/midwest24-core-vpn/.well-known/openid-configuration`.
Record Worker version, source SHA-256, commit and HTTP evidence. This server-only
change has no installed-device artifact; device migration testing occurs after
Tailscale Support's cutover. No browser visual change is involved.

Rollback: redeploy the previous verified Worker version recorded before release.
This removes discovery but does not undo Tailscale's identity-provider migration;
after cutover coordinate identity rollback with Support rather than deleting keys.
The canonical operator procedure is `mwg-ops-manual/04-Identity/authentik.md`.


### WebFinger publication evidence — 2026-12-11

- Implementation commit: c7ddcdd, pushed to Forgejo main.
- Worker version: 7aa55205-5153-4bdc-a5a2-ad11a9ffe584; deployed and public HTTP verified.
- worker.js SHA-256: 12d5e9cfbc4a0fcb7f9dcb21e6556f7cdd7d14c5f523035f459b3f042da2ef16.
- Previous version for rollback: 7e9a1499-01b0-4277-9cef-b0b03c34d2ad.
- Unit/regression checks, branding preflight, governance, diff checks and Wrangler dry run passed.
- Public GET returned 200 with application/jrd+json and exact live Authentik issuer match; missing resource 400, unknown resource 404, POST 405.
- Root, Coaching, Journal and sleep article bytes match release source and preserve security headers. Existing redirects, method restrictions, www redirect and representative private-path 404 checks passed.
- Wrangler reported no static asset updates. Device checks not applicable to this server-only endpoint. Tailscale support submission and end-to-end migration login remain pending.
