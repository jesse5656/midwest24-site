# Midwest24 Core Manual icon — generation record

## Purpose

Create a dedicated launcher icon for **Midwest24 Core Manual**, the protected
operations manual published at `manual.midwest24.com`.

## Visual authority

- Approved family: `../reference/midwest24-core-launcher-family-approved-2026-10-29.png`
- Complete review: `../reference/midwest24-core-launcher-family-manual-review-20261125.png`
- Canonical mark: `../logos/midwest24-core-manual-icon.png`
- Browser package: `../favicons/manual/`
- Release evidence: `../reference/release-register.md`

## Design and build

The new mark preserves the approved dimensional navy shield, curved white
inset, royal-blue/navy field, upper-left cyan highlight, and central ridge. Its
white closed bound handbook pictogram is distinct from the loose Documents
page and open Curriculum book.

The generated 1254 × 1254 RGBA input is retained as
`midwest24-core-manual-icon-generated-20261125.png` with SHA-256
`58390d53b55a0c78d7c98cf4fd34c6420d41dc991c374713bf872f5d29ef6d45`.
Pixels with alpha below 8 were removed as generation-edge noise; the remaining
visible artwork was proportionally fitted to a transparent 1024 × 1024 canvas
with five-percent padding. The resulting canonical PNG has SHA-256
`b7baa0bbe8879e0de33d2deb429279bc4c68d73030d1b02182ea73dc7166b2cc`.

Browser derivatives use the same proportional fitting rule at 16, 32, 180,
192, and 512 pixels, plus a multi-size ICO and web manifest. The complete
launcher contact sheet was reviewed at normal tile size to confirm readable
weight, family resemblance, transparency, and a distinct Manual meaning.

## Release boundary

Repository filing, public asset publication, the Authentik launcher, and the
protected manual are separate release states. Verify the canonical public
image before applying the Authentik mapping, then verify the saved launcher
URL and policy-engine result live.
