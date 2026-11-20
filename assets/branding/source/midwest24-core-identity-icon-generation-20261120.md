# Midwest24 Core Identity icon repair — 2026-11-20

The previous Identity image did not visually match the approved Midwest24 Core
launcher family. It was replaced at the same canonical path with a new Identity
shield derived from the approved 2026-10-29 family reference.

## Design input

- Family reference: `../reference/midwest24-core-launcher-family-approved-2026-10-29.png`
- Product meaning: identity and user access
- Pictogram: one centered white person, distinct from every other Core product
- Construction: dimensional navy rim, white inset, blue-to-navy field and
  upper-left cyan light matching the approved family

The image was generated with the built-in image generation tool. The prompt
required a matching Core shield, a single white person pictogram, no words or
letters, and transparency outside the shield. The output was normalized to a
1024 × 1024 RGBA PNG without changing its composition.

## Production record

- Canonical file: `../logos/midwest24-core-identity-icon.png`
- SHA-256: `701a76ea79ddaea174c715289bcb69c88e4e2459c0114c0eb92217bbbd79c6c0`
- Browser derivatives: rebuilt under `../favicons/identity/` from the canonical
  icon
- Review: compared in a complete contact sheet containing all eight governed
  Core products at normal launcher size

## Publication

Commit `00f0c38` was deployed to the `midwest24.com` Cloudflare Worker as
version `782c07ed-2874-4fd3-8698-ec769ad38ce2`. The public canonical PNG and
all six image favicon derivatives were fetched after deployment and matched
their committed SHA-256 hashes. The obsolete Identity SVG URL continues to
redirect to the separate Identity login lockup. This generation record remains
excluded from the public asset surface and returned HTTP 404 as intended.
