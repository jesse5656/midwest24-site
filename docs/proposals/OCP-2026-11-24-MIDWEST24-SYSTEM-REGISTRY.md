# Operational Change Proposal

Version: 1.0.0

Status: Approved

---

## Title

Establish the canonical Midwest24 hostname and service registry.

## Purpose

Give system decisions one complete, machine-readable view of every active,
configured, degraded, retired, and reserved `midwest24.com` hostname and a
generated human-readable view from the same data.

## Authorization

The owner explicitly directed on November 24, 2026 that every
`*.midwest24.com` domain aligned with a TrueNAS application or another service
have a complete human- and machine-readable place in `midwest24-site` so the
full system picture is available for decisions.

## Scope

- `automation/midwest24-system-registry.json`
- `docs/MIDWEST24-SYSTEM-REGISTRY.md`
- `scripts/system/render_system_registry.py`
- `.github/workflows/governance.yml`
- the branding registry authority note
- the corresponding operating-manual architecture standard

## Authorized Change

1. Add a canonical JSON registry covering hostname, lifecycle, DNS,
   publication route, runtime application, access boundary, repository, and
   operating-manual ownership.
2. Generate the human-readable registry from that JSON.
3. Validate registry structure and generated-view freshness in repository CI.
4. Keep the existing branding registry authoritative only for artwork.
5. Record observed discrepancies without automatically mutating live services.

## Controls

- Store no credentials, tokens, private evidence, or application data.
- Distinguish live inventory from signed-in functional acceptance.
- Reconcile against Cloudflare DNS, Tunnel and Access state and the TrueNAS
  application inventory after topology changes.
- Do not repair, retire, or delete live services merely because reconciliation
  finds drift; handle each correction as its own controlled change.

## Validation

- Run `python3 scripts/system/render_system_registry.py --check`.
- Parse the JSON with the standard library.
- Run governance validation and tests.
- Build the affected operating manual in strict mode.
- Review the staged diff for credentials and unrelated changes.
