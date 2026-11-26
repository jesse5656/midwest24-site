#!/usr/bin/env python3
"""Validate the canonical Midwest24 hostname registry and render its human view."""
from __future__ import annotations

import argparse
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
REGISTRY = ROOT / "automation" / "midwest24-system-registry.json"
OUTPUT = ROOT / "docs" / "MIDWEST24-SYSTEM-REGISTRY.md"
LIFECYCLES = {"active", "configured", "degraded", "retired", "reserved"}
DNS_STATES = {"present", "absent", "reserved"}
ACCESS_MODES = {"public", "wildcard", "exact", "exact-path", "none"}


def fail(message: str) -> None:
    raise SystemExit(f"FAIL: {message}")


def validate(data: dict) -> list[dict]:
    if data.get("schema_version") != "1.0.0":
        fail("unsupported registry schema")
    entries = data.get("hostnames")
    if not isinstance(entries, list) or not entries:
        fail("hostnames must be a non-empty list")

    seen: set[str] = set()
    for entry in entries:
        hostname = entry.get("hostname", "")
        if hostname != "midwest24.com" and not hostname.endswith(".midwest24.com"):
            fail(f"out-of-scope hostname: {hostname!r}")
        if hostname in seen:
            fail(f"duplicate hostname: {hostname}")
        seen.add(hostname)
        if entry.get("lifecycle") not in LIFECYCLES:
            fail(f"invalid lifecycle for {hostname}")
        if entry.get("dns", {}).get("state") not in DNS_STATES:
            fail(f"invalid DNS state for {hostname}")
        if entry.get("access", {}).get("mode") not in ACCESS_MODES:
            fail(f"invalid access mode for {hostname}")
        for required in ("role", "product", "publication", "runtime", "repository", "manual"):
            if required not in entry:
                fail(f"{hostname} is missing {required}")
        publication = entry["publication"]
        if publication.get("kind") == "cloudflare_tunnel" and not publication.get("route"):
            fail(f"tunnel route missing for {hostname}")
        if entry["lifecycle"] == "reserved" and entry["dns"]["state"] == "present":
            fail(f"reserved hostname unexpectedly has DNS: {hostname}")
    for control in data.get("path_controls", []):
        hostname = control.get("hostname", "")
        if hostname not in seen:
            fail(f"path control references an unregistered hostname: {hostname}")
        if not control.get("path") or not control.get("application_id"):
            fail(f"incomplete path control for {hostname}")
    for route in data.get("private_routes", []):
        for required in ("endpoint", "product", "network", "origin", "access", "state", "verification"):
            if not route.get(required):
                fail(f"private route is missing {required}")
    for service in data.get("infrastructure_services", []):
        for required in (
            "service",
            "platform",
            "runtime",
            "scope",
            "security_boundary",
            "state",
            "verification",
            "manual",
        ):
            if not service.get(required):
                fail(f"infrastructure service is missing {required}")
    return sorted(entries, key=lambda item: item["hostname"])


def render(data: dict, entries: list[dict]) -> str:
    lines = [
        "# Midwest24 System Registry",
        "",
        "> Generated from `automation/midwest24-system-registry.json`. Edit the JSON and rerun",
        "> `python3 scripts/system/render_system_registry.py`; do not edit this page directly.",
        "",
        f"Live reconciliation: **{data['last_live_reconciliation_utc']}**",
        "",
        "This registry covers active, configured, degraded, retired, and reserved",
        "`midwest24.com` hostnames. It records topology and authority without storing",
        "credentials, tokens, private evidence, or application data.",
        "An active row means the route exists and the recorded runtime was running at",
        "reconciliation time; it does not replace a signed-in acceptance test.",
        "",
        "| Hostname | Product or service | Role | Lifecycle | Publication | Runtime | Access | Repository | Manual |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for item in entries:
        publication = item["publication"]
        runtime = item["runtime"]
        access = item["access"]
        pub_text = publication["kind"]
        if publication.get("route"):
            pub_text += f" → `{publication['route']}`"
        runtime_text = runtime.get("application") or runtime.get("platform", "unknown")
        if runtime.get("state"):
            runtime_text += f" ({runtime['state']})"
        access_text = access["mode"]
        if access.get("application_name"):
            access_text += f": {access['application_name']}"
        application_authentication = item.get("application_authentication")
        if application_authentication:
            access_text += (
                f"; app: {application_authentication['mode']} via "
                f"{application_authentication['provider']}"
            )
        repo = item["repository"].get("name", "unassigned")
        if item["repository"].get("path"):
            repo += f" / `{item['repository']['path']}`"
        manual = item["manual"].get("path") or "unassigned"
        lines.append(
            "| " + " | ".join([
                f"`{item['hostname']}`",
                item["product"],
                item["role"],
                item["lifecycle"],
                pub_text,
                runtime_text,
                access_text,
                repo,
                f"`{manual}`" if manual != "unassigned" else manual,
            ]) + " |"
        )

    lines.extend([
        "",
        "## Shared and path-specific edge controls",
        "",
    ])
    for control in data.get("shared_controls", []):
        lines.append(
            f"- `{control['pattern']}` — {control['name']} "
            f"(`{control['application_id']}`): {control['purpose']}"
        )
    for control in data.get("path_controls", []):
        lines.append(
            f"- `{control['hostname']}{control['path']}` — {control['name']} "
            f"(`{control['application_id']}`), lifecycle: {control['lifecycle']}"
        )

    lines.extend([
        "",
        "## Private administration routes",
        "",
    ])
    for route in data.get("private_routes", []):
        lines.append(
            f"- `{route['endpoint']}` — {route['product']}; "
            f"network: {route['network']}; origin: `{route['origin']}`; "
            f"access: {route['access']}; state: {route['state']}; "
            f"verification: {route['verification']}"
        )

    lines.extend([
        "",
        "## Internal infrastructure services",
        "",
    ])
    for service in data.get("infrastructure_services", []):
        lines.append(
            f"- **{service['service']}** — platform: {service['platform']}; "
            f"runtime: `{service['runtime']}`; scope: {service['scope']}; "
            f"security boundary: {service['security_boundary']}; "
            f"state: {service['state']}; verification: {service['verification']}; "
            f"manual: `{service['manual']}`"
        )

    lines.extend([
        "",
        "## Domain-level services",
        "",
    ])
    for service in data.get("domain_services", []):
        lines.append(
            f"- **{service['service']}** — {service['provider']}: {service['dns']} "
            f"({service['verification']})"
        )

    lines.extend([
        "",
        "## Reconciliation findings",
        "",
    ])
    for finding in data.get("findings", []):
        lines.append(f"- **{finding['severity'].upper()}:** {finding['text']}")
    lines.extend([
        "",
        "## Evidence sources",
        "",
    ])
    for source in data.get("evidence_sources", []):
        lines.append(f"- {source}")
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="fail if the rendered file is stale")
    args = parser.parse_args()
    data = json.loads(REGISTRY.read_text(encoding="utf-8"))
    rendered = render(data, validate(data))
    if args.check:
        if not OUTPUT.exists() or OUTPUT.read_text(encoding="utf-8") != rendered:
            fail(f"rendered registry is stale: {OUTPUT.relative_to(ROOT)}")
        print(f"PASS: {len(data['hostnames'])} registered hostnames; rendered view is current")
        return
    OUTPUT.write_text(rendered, encoding="utf-8")
    print(f"Rendered {len(data['hostnames'])} hostnames to {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
