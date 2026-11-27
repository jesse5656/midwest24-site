# Midwest24 Brand Asset Standards

## Purpose

This directory contains the canonical brand sources, current exports, production assets, product wordmarks, application marks, browser derivatives, release records, and archived branding materials for Midwest24 and its approved product brands.

This structure exists to:

- Preserve authoritative editable sources.
- Separate editable sources from generated exports.
- Identify assets currently used in production.
- Retain superseded assets without confusing them with current assets.
- Define the required process for future brand changes.

---

## Directory Structure

```text
assets/branding/
├── archive/
│   ├── legacy-exports-2026-06/
│   ├── retired-products/
│   └── site-backups-2026-07/
├── exports/
│   └── current/
│       ├── midwest24-logo.svg
│       ├── midwest24-logo.pdf
│       └── png/
│           ├── midwest24-logo-1024.png
│           ├── midwest24-logo-512.png
│           └── midwest24-logo-256.png
├── favicons/
│   ├── midwest24/
│   └── <application>/
├── logos/
├── backgrounds/
├── products/
├── reference/
├── source/
│   ├── midwest24-logo-master.svg
│   └── editable XCF source files
├── website/
├── authentik-custom.css
└── README.md
```

---

## Canonical Midwest24 Logo Source

The authoritative editable source for the primary Midwest24 logo is:

```text
assets/branding/source/midwest24-logo-master.svg
```

All future changes to the primary Midwest24 logo must begin with this file.

Do not modify an exported PNG, PDF, or publication SVG and treat that modified file as the new master.

Editable XCF files under `source/` remain source files for the specific legacy or product assets they represent, but they do not supersede the primary Midwest24 master SVG.

---

## Current Export Set

Approved exports generated from the canonical master are stored in:

```text
assets/branding/exports/current/
```

The approved current export set is:

```text
assets/branding/exports/current/midwest24-logo.svg
assets/branding/exports/current/midwest24-logo.pdf
assets/branding/exports/current/png/midwest24-logo-1024.png
assets/branding/exports/current/png/midwest24-logo-512.png
assets/branding/exports/current/png/midwest24-logo-256.png
```

These files are publication and distribution artifacts.

The `exports/current/` directory must contain only the presently approved export set.

---

## Production Website Asset

The current production logo used by the Midwest24 website is:

```text
assets/branding/website/midwest24-logo-light.png
```

This production asset is a deployed copy of an approved export. It is not the canonical editable source.

Changing the master SVG or the files under `exports/current/` does not automatically update the production website.

The approved export must be copied deliberately into the production path and then verified on desktop and mobile.

---

## Product wordmarks

Actively used product assets are stored in:

```text
assets/branding/products/
```

This directory contains horizontal product-specific wordmarks and the public
product registry. It must not contain general website artwork, backgrounds,
standalone launcher icons, favicons, editable source files, approval sheets,
or dated release copies.
The word `logo` in these filenames means a full wordmark or lockup; the
standalone application marks belong in `logos/`.

The Identity application uses two distinct assets:

- `logos/midwest24-core-identity-icon.png` is the canonical 1024 × 1024
  application icon.
- `products/midwest24-core-identity-login-logo.svg` is the wide, white-backed
  Authentik login-brand lockup. It is not an application icon.

## Backgrounds

Approved application backgrounds are stored in:

```text
assets/branding/backgrounds/
```

`backgrounds/midwest24-core-identity-background.png` is the canonical Identity
background supplied on November 20, 2026. It is a 1672 × 941 RGB PNG with
SHA-256
`40ff2c007e7dc948d2c538c58544c73d8873c1d34760d0294dde19b69afd4b93`.
Filing this asset does not mean it has been deployed to Authentik.

## Website artwork

General Midwest24 website graphics are stored in:

```text
assets/branding/website/
```

This folder contains the header, hero, social-preview, and footer graphics used
by `index.html`. These are active website assets, not product wordmarks or
editable masters.

### Midwest24 Core Coaching

The Coaching product lockups use the dedicated Coaching whistle mark; it is a
coaching symbol, not a person/learner pictogram. The editable icon source is
`source/midwest24-core-coaching-icon.svg`. The editable light-background
lockup source is `source/midwest24-core-coaching-logo.svg`, with the matching
production export at `products/midwest24-core-coaching-logo.png`. A transparent
light-on-dark export is retained at
`products/midwest24-core-coaching-logo-light.png`. Use the light-background
logo in email and documents; use the light-on-dark export only on a navy or
dark-blue surface. The product lockup intentionally has no fine horizontal
rule: thin lines do not render reliably in mobile email clients.

Assets that are no longer approved or actively used must be moved to the appropriate archive directory.

---

## Logos and application marks

Usable application, service, and product artwork is stored in one folder:

```text
assets/branding/logos/
```

This folder contains the approved Core application marks used as launcher icons
or product logos. Browser-size derivatives remain under `assets/branding/favicons/`.
These application marks must not be treated as substitutes for the canonical
primary Midwest24 logo.

Each application has one canonical mark in `logos/`. The files under
`favicons/<application>/` are generated browser derivatives at required sizes,
not alternate masters. A browser package may legitimately contain 16, 32, 180,
192, and 512 pixel PNG files, an ICO file, and a web manifest.

`reference/release-register.md` records approved release dates, canonical
paths, hashes, and review evidence. The active tree does not retain
byte-identical release copies of canonical images. Git history preserves the
previously published binaries.

### Internal application launcher icons

The Authentik application library also has ten internal application marks:

- Automation — connected workflow nodes
- Cameras — camera lens
- Code — code brackets
- Dashboard — reporting chart
- Sign — signed document
- Photos — camera shutter
- Edge — strength training
- Coaching — coach and learner
- Workspace — four coordinated work tiles; used by the internal unified PWA at
  `app.midwest24.com`
- Curriculum — open book, three-stage learning path, and advancement arrow;
  used by the protected Moodle-mirrored reading site at
  `curriculum.midwest24.com`
- Manual — closed bound handbook; used by the protected operations manual at
  `manual.midwest24.com`
- Systems — three managed server controls; used by the owner-only
  **Midwest24 Core Systems** administration console at
  `systems.midwest24.com`
- Diagrams — three connected flowchart boxes with a directional connector;
  used by the protected Draw.io application at `diagrams.midwest24.com`

They live in `assets/branding/logos/` as `midwest24-core-<name>-icon.png` and
use the approved Core-family shield construction: dimensional navy edge, smooth
white inset, shaded royal-blue/navy field with an upper-left cyan highlight,
and a distinct white pictogram. They are launcher artwork
only: they do not create public product identities, hostnames, wordmarks, or
registry entries. Do not use the Identity or Enterprise mark as a placeholder
for any of them.

The Systems console uses `logos/midwest24-core-systems-icon.png` as its
canonical launcher mark, `source/midwest24-core-systems-icon.svg` as its
editable source, and the matching `products/midwest24-core-systems-logo*.png`
lockups inside the application. The underlying open-source software name is
retained only in technical and recovery documentation; the operator-facing
application name is **Midwest24 Core Systems**.

The Diagrams application uses
`logos/midwest24-core-diagrams-icon.png` as its canonical launcher mark. The
reviewed generation input and provenance are retained under `source/`, and its
browser derivatives are generated under `favicons/diagrams/`. Its flowchart
pictogram is distinct from Board's columns and Automation's node network.

The latest approved launcher appearance is the
[15-icon sheet approved October 29, 2026](reference/midwest24-core-launcher-family-approved-2026-10-29.png).
Read its [approval and reuse record](reference/launcher-family-approval-2026-10-29.md)
before preparing individual assets. This sheet supersedes the flat-cyan
launcher treatment, not the primary wordmark or historical product identities.

`scripts/branding/build_launcher_icons.py` is retained for provenance but its
flat-cyan output is not approved for a new release. It does not reproduce the
newly approved sheet. Do not run it as the current production rebuild process.
Individual production exports and live application remapping remain separate
work; filing the sheet does not replace the live icons.

## Midwest24 Core Workspace icon

The internal PWA at `app.midwest24.com` is named **Midwest24 Core Workspace**.
Its distinct shield-and-four-tile icon is stored at
`assets/branding/logos/midwest24-core-workspace-icon.png`. The generation
record and review contact sheet are stored with the branding sources. This
asset is not an Enterprise icon, a MIDWESTGuard public-site mark, or an
Authentik application mapping. It must be deliberately added to the PWA build
and verified at the served hostname before it is described as live.

Governed branding instructions are maintained in the dedicated
`mwg-ai-skills` repository at
`/home/jesse/Downloads/Documents/Projects/mwg-ai-skills/skills/`.
Use `midwest24-midwestguard-branding/SKILL.md` for shared branding and
`midwest24-core-icon-design/SKILL.md` for Core launcher work. Both skills point
back to this repository's single `assets/branding/logos/` folder. Copies under
this website repository or `/home/jesse/.codex/skills/` are deployment copies,
not the maintained skill source.

---

## Approved Midwest24 Core Product Family Visual Reference

The approved visual reference for the current Midwest24 Core product family is:

```text
assets/branding/reference/midwest24-core-product-family-approved-reference.png
```

This reference governs the visual appearance of the current product-specific
icons and logo lockups for:

- Midwest24 Core Drive
- Midwest24 Core Board
- Midwest24 Core Identity
- Midwest24 Core Documents
- Midwest24 Core Vault
- Midwest24 Core Institute
- Midwest24 Core Command
- Midwest24 Core Convert

Production exports must visually correspond to this approved reference.
Filename, dimension, registry, and hash validation do not replace visual
comparison against the approved reference.

The reference image is an approval artifact, not an editable master source.

---

## Governed Product Identities

[ACP-011](https://github.com/jesse5656/jryanrussow-site/blob/main/docs/architecture/acp/ACP-011-MIDWEST24-CORE-PRODUCT-IDENTITY-AND-SYSTEM-NAMING.md), approved 2026-09-11, defines durable product identities
independently of implementation software.

| Product identity | Functional boundary | Implementation / adoption state | Hostname |
| --- | --- | --- | --- |
| Midwest24 Core Command | CRM and front office | EspoCRM; bounded by ACP-005 | `command.midwest24.com` |
| Midwest24 Core Enterprise | ERP and enterprise execution | Apache OFBiz candidate; no final selection | `enterprise.midwest24.com` |
| Midwest24 Core Nexus | Future Midwest24-owned custom platform | Reserved for future adoption; repository reconciliation required | `nexus.midwest24.com` |
| Midwest24 Operations | Potential SOP, training, and operating knowledge | Reserved, not adopted | `operations.midwest24.com` |

The naming decision does not activate hostnames or authorize deployment.
`mwg-platform` is not automatically Nexus, and `mwg-ops-manual` is not renamed
Operations. The public-product registry below remains limited to current public
applications; approved identities and reserved names do not automatically enter it.

---

## Public Midwest24 Core Product Branding

The canonical registry for currently published `midwest24.com` Core
products is:

```text
assets/branding/products/midwest24-core-products.json
```

The registry maps each public hostname to its official Midwest24 Core
product identity, approved logo, approved icon, and generated favicon
directory.

This is an artwork registry, not the deployment or service-topology authority.
The complete active, configured, degraded, retired, and reserved hostname map
is maintained in `automation/midwest24-system-registry.json`; its generated
human view is `docs/MIDWEST24-SYSTEM-REGISTRY.md`.

Current public product scope:

```text
drive.midwest24.com      -> Midwest24 Core Drive
board.midwest24.com      -> Midwest24 Core Board
auth.midwest24.com       -> Midwest24 Core Identity
office.midwest24.com     -> Midwest24 Core Documents
vault.midwest24.com      -> Midwest24 Core Vault
institute.midwest24.com  -> Midwest24 Core Institute
command.midwest24.com    -> Midwest24 Core Command
convert.midwest24.com    -> Midwest24 Core Convert
```

This registry intentionally excludes `midwestguard.net` services.

A Core product may inherit the canonical Midwest24 Core logo or icon
until distinct product artwork has been explicitly approved. Shared
artwork must be recorded as `shared-core`; product-specific artwork must
be recorded as `product-specific`. Do not fabricate distinct artwork
merely to create unique filenames.

Each registered product must have a generated favicon set containing:

```text
favicon.ico
favicon-16x16.png
favicon-32x32.png
apple-touch-icon.png
android-chrome-192x192.png
android-chrome-512x512.png
site.webmanifest
```

Rebuild and validate these assets with:

```bash
python3 scripts/branding/build_core_product_favicons.py
python3 scripts/branding/validate_core_product_branding.py
```

---

## Archive Structure

### Legacy Exports

```text
assets/branding/archive/legacy-exports-2026-06/
```

Contains superseded logo exports. These files are not approved for new production use.

### Retired Product Assets

```text
assets/branding/archive/retired-products/
```

Contains product assets that are no longer approved for active production use.

### Site Backups

```text
assets/branding/archive/site-backups-2026-07/
```

Contains historical site-support files retained during branding and header-logo corrections.

These files are reference backups only and must not be loaded by the production website.

---

## Logo Update Workflow

Future updates to the primary Midwest24 logo must follow this sequence:

```text
Canonical master SVG
        ↓
Approved current exports
        ↓
Production asset replacement
        ↓
Desktop and mobile verification
        ↓
Archive superseded assets
        ↓
Governance validation
        ↓
Git commit and push
```

Required procedure:

1. Edit `assets/branding/source/midwest24-logo-master.svg`.
2. Review the logo at normal desktop and mobile display sizes.
3. Export the approved SVG, PDF, and PNG sizes into `exports/current/`.
4. Replace the applicable production asset deliberately.
5. Verify the production result on desktop and mobile.
6. Move superseded assets into the appropriate archive directory.
7. Update this README when paths, standards, or procedures change.
8. Stage the complete change set.
9. Run repository governance validation.
10. Commit and push only after validation passes.

---

## Source and Export Rules

### Required

- Preserve the canonical master SVG.
- Maintain the original aspect ratio.
- Generate exports from the canonical source.
- Keep current exports separate from production deployment copies.
- Keep archived assets separate from current assets.
- Use descriptive and stable filenames.
- Record structural or procedural branding changes in this README.

### Prohibited

- Editing a PNG and treating it as the canonical source.
- Stretching or distorting the logo.
- Changing shield proportions without an approved logo revision.
- Recoloring the logo outside the approved palette.
- Adding unapproved shadows, outlines, or effects.
- Returning retired assets to production without review.
- Overwriting the canonical source with a flattened export.
- Keeping multiple ambiguous files presented as the current master.

---

## Brand Colors

### Primary Navy

```text
#001F4D
```

### Core Blue

```text
#0EA5FF
```

### Bright Blue Accent

```text
#22B8FF
```

### White

```text
#FFFFFF
```

---

## Export Standards

PNG exports should use:

- Transparent backgrounds where appropriate.
- Preserved aspect ratio.
- Appropriate resolution for the intended use.
- Color-profile preservation when supported.
- Lossless optimization where practical.

Current standard PNG sizes:

```text
1024 px
512 px
256 px
```

Visual quality, transparency, correct dimensions, and accurate rendering must also be verified.

---

## Governance

Brand assets are governed repository content.

Governance validation reviews the staged files before a commit is created and checks them against the repository rules implemented by the governance engine.

Governance validation does not replace visual review, browser testing, HTML validation, accessibility testing, or application testing.

Run governance validation with:

```bash
python3 scripts/governance/governance_engine.py
```

Only commit branding changes after governance validation passes.

## Workspace and Files launcher release — 2026-11-04

The approved **Midwest24 Core Workspace** and **Midwest24 Files** marks are
`logos/midwest24-core-workspace-icon.png` and
`logos/midwest24-files-icon.png`. The Files mark adds a distinct
folder-and-document pictogram in the approved Core shield family after the
Files Quantum upgrade left its Authentik tile without a `meta_icon` value.

The complete seventeen-icon visual review is retained at
`reference/midwest24-core-launcher-family-workspace-files-review-20261104.png`.
The generated Files source and prompt are recorded in
`source/midwest24-files-icon-generation-20261104.md`. These repository assets
must be deployed to the existing `midwest24.com` static asset location before
their Authentik mappings are changed.

## Records launcher release — 2026-11-05

`logos/midwest24-core-records-icon.png` is the canonical launcher mark for
**Midwest24 Core Records**. It uses a distinct
two-drawer records-cabinet pictogram for the financial-records and evidence
workspace implemented with Paperless-ngx. The full visual review is retained
at `reference/midwest24-core-launcher-family-records-review-20261105.png`; its
generation and review record is
`source/midwest24-core-records-icon-generation-20261105.md`.

The approved asset must be published to the existing static asset location
before its Authentik mapping is changed. It is the source for both Authentik
and the Records application logo.
The application route and access controls remain separate deployment steps.

## Curriculum launcher release — 2026-11-20

`logos/midwest24-core-curriculum-icon.png` is the canonical launcher mark for
**Midwest24 Core Curriculum**. Its open-book and
three-stage learning-path pictogram distinguishes the simple static reading
copy from Coaching/Moodle, Documents, Institute, Files, and Records while
retaining the approved dimensional Core shield.

The editable source is
`source/midwest24-core-curriculum-icon.svg`, and the complete nineteen-icon
visual review is
`reference/midwest24-core-launcher-family-curriculum-review-20261120.png`.
Rebuild and publication details are recorded in
`source/midwest24-core-curriculum-icon-generation-20261120.md`.

The original dated PNG was published through the existing `midwest24-site`
Cloudflare Pages project. That historical URL and its hash are recorded in
`reference/release-register.md`. Future publication must use the canonical path above and
verify the served bytes before changing the Authentik mapping. The Curriculum
launcher must use the existing **Midwest24 Core Coaching Participants** group
and direct users to `https://curriculum.midwest24.com/`; it must not change
Moodle's Coaching tile, the Cloudflare Access policy, or curriculum content.

---

## Ownership

Brand owner:

```text
Midwest24
```

Founder:

```text
Jesse Russow
```

All approved logos, graphics, trademarks, source files, exports, and branding materials in this repository are proprietary Midwest24 assets.

## Approved Enterprise Artwork — Activation Pending

Midwest24 Core Enterprise artwork was approved on 2026-09-11. Its separate
1600 x 500 RGBA wordmark, 1024 x 1024 RGBA icon, and seven-file favicon
package are stored under the standard products, icons, and favicons/enterprise
paths. Approval evidence and rebuild notes are in source/enterprise/README.md
and reference/midwest24-core-enterprise-approved-reference.png.

These assets do not activate Enterprise publicly. Enterprise is intentionally
absent from midwest24-core-products.json until public activation is authorized.
The current eight-product registry and validator remain unchanged.
