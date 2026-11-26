#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]

REGISTRY = (
    ROOT
    / "assets"
    / "branding"
    / "products"
    / "midwest24-core-products.json"
)

EXPECTED = {
    "drive.midwest24.com":
        "Midwest24 Core Drive",

    "board.midwest24.com":
        "Midwest24 Core Board",

    "auth.midwest24.com":
        "Midwest24 Core Identity",

    "office.midwest24.com":
        "Midwest24 Core Documents",

    "vault.midwest24.com":
        "Midwest24 Core Vault",

    "institute.midwest24.com":
        "Midwest24 Core Institute",

    "command.midwest24.com":
        "Midwest24 Core Command",

    "convert.midwest24.com":
        "Midwest24 Core Convert",
}

PNG_SIZES = {
    "favicon-16x16.png":
        (16, 16),

    "favicon-32x32.png":
        (32, 32),

    "apple-touch-icon.png":
        (180, 180),

    "android-chrome-192x192.png":
        (192, 192),

    "android-chrome-512x512.png":
        (512, 512),
}

PRODUCT_HASHES = {
    "assets/branding/logos/midwest24-core-drive-icon.png": "bbf3dedcc11d4169bf3ef62fa17c6a67db58b648fb50aae4ac4d92de096af945",
    "assets/branding/products/midwest24-core-drive-logo-light.png": "7ee219b2659736688ede3dc287f3a2cf66c7bdbda408774ad731e3eb162a6db0",
    "assets/branding/logos/midwest24-core-board-icon.png": "4aa9c927e40baf7b7cbce3f7ab9986ef32a7763c1ec7c0565ce1adf189f2584c",
    "assets/branding/products/midwest24-core-board-logo-light.png": "8b9912e73cd39ff682e9f055695cb52d709a86a15b9cc50bb6d59dc0e533f1b6",
    "assets/branding/logos/midwest24-core-identity-icon.png": "2fed62beecd4abd71a6d111224921f3b3120c86cce1510c13d7f52e6b6314f4b",
    "assets/branding/products/midwest24-core-identity-logo-light.png": "c564251a535577e572fe9d6dd408f1c113fa9960b7afacc8e1050901b457866e",
    "assets/branding/logos/midwest24-core-documents-icon.png": "eac0ab0dcce4d6d06d5dd474f16b4fdd72bc7d0725a8c5677a38e155d02f40b3",
    "assets/branding/products/midwest24-core-documents-logo-light.png": "5a8a1ef2db1dcfcee854a1783c1e453859940869c3dc6e8894634bd46a7ce7ac",
    "assets/branding/logos/midwest24-core-vault-icon.png": "2bf24a82568cee7e6e597dfdb52d38839a026b61c06243de4f67b41f078a08ac",
    "assets/branding/products/midwest24-core-vault-logo-light.png": "ca3bbb7286326a86c160f12368c39aabf0c12fcd528c9d951468b27647a7532e",
    "assets/branding/logos/midwest24-core-institute-icon.png": "f58e740f6089c431ac7c9d7cebff93d599c43dd883c94f83de17c247d36b405a",
    "assets/branding/products/midwest24-core-institute-logo-light.png": "08a7cf98c2dac221259b3f7d3646ad608d124dbc04c43c5663ea88391e5e0586",
    "assets/branding/logos/midwest24-core-command-icon.png": "9c8a7e26d6c76c062659a84942fc8fe0c0dcda37f9cebb534749548148b8e0be",
    "assets/branding/products/midwest24-core-command-logo-light.png": "7fc9449f799537941d33b1b508279ba0d3b8918d8e547f312210dd6f4245e934",
    "assets/branding/logos/midwest24-core-convert-icon.png": "804488b401e589d2f7da52709c54bcbaedeb1a4b5038f2500b237b727b0d4053",
    "assets/branding/products/midwest24-core-convert-logo-light.png": "b470f690f7c6db06b1a0014559c90c5f6a72586a9b66a080f04d72e53400a261"
}

SURFACE_HASHES = {
    "assets/branding/backgrounds/midwest24-core-identity-background.png": "40ff2c007e7dc948d2c538c58544c73d8873c1d34760d0294dde19b69afd4b93",
    "assets/branding/products/midwest24-core-identity-login-logo.svg": "7254c5acf2dc92502b81c040a67609ccae8b5bd08715e63df4c8ff84a5dadfe6",
    "assets/branding/website/midwest24-core-logo-light-glow-footer.png": "bec4c3e4920a4ed4f4a3e8c165dc10c35d246a9c547b2b98711c9b085a19d971",
    "assets/branding/website/midwest24-core-logo-light-glow.png": "3b6975e0c3fe597d4f39365f1009c14df74fab45ba12b297e2badfc24c9a358a",
    "assets/branding/website/midwest24-core-logo-light.png": "f9a8d0579947a2a6d3073b08c7b10e09755701fe77317821b2132540c2913709",
    "assets/branding/website/midwest24-logo-light.png": "c28414714c2b4cb539e755e6a169efd8fcdb46fa56fd09a7edffd6e2dd0eecb1",
}

INTERNAL_LAUNCHER_HASHES = {
    "assets/branding/logos/midwest24-core-manual-icon.png": "b7baa0bbe8879e0de33d2deb429279bc4c68d73030d1b02182ea73dc7166b2cc",
}


def digest(path: Path) -> str:
    h = hashlib.sha256()

    with path.open("rb") as fh:
        for block in iter(
            lambda: fh.read(1024 * 1024),
            b"",
        ):
            h.update(block)

    return h.hexdigest()


def fail(message: str) -> None:
    raise SystemExit(
        f"FAIL: {message}"
    )


def main() -> None:
    data = json.loads(
        REGISTRY.read_text(
            encoding="utf-8",
        )
    )

    products = data.get(
        "products",
        [],
    )

    actual = {
        p["hostname"]:
            p["product_name"]
        for p in products
    }

    if actual != EXPECTED:
        fail(
            "public product registry mismatch\n"
            f"Expected: {EXPECTED}\n"
            f"Actual: {actual}"
        )

    if any(
        "midwestguard.net"
        in p["hostname"]
        for p in products
    ):
        fail(
            "midwestguard.net service found "
            "in Midwest24 Core public registry"
        )

    for old in (
        ROOT
        / "assets/branding/"
        "midwest-24-core-command-logo.png",

        ROOT
        / "assets/branding/logos/"
        "midwest-24-core-command-icon.png",
    ):
        if old.exists():
            fail(
                "legacy Command asset path "
                f"still exists: {old}"
            )

    branding = ROOT / "assets/branding"

    loose_images = [
        path
        for path in branding.iterdir()
        if path.is_file()
        and path.suffix.lower() in {".png", ".jpg", ".jpeg", ".svg", ".webp"}
    ]
    if loose_images:
        fail(
            "image files must be filed under source, exports, logos, "
            "products, favicons, reference, or archive: "
            + ", ".join(str(path.relative_to(ROOT)) for path in loose_images)
        )

    release_files = [
        path
        for path in (branding / "releases").rglob("*")
        if path.is_file()
    ]
    if release_files:
        fail(
            "release records belong in assets/branding/reference/release-register.md: "
            + ", ".join(str(path.relative_to(ROOT)) for path in release_files)
        )

    misplaced_product_derivatives = [
        path
        for path in (branding / "products").iterdir()
        if path.is_file()
        and (
            "favicon" in path.name
            or "apple-touch" in path.name
            or "android-chrome" in path.name
        )
    ]
    if misplaced_product_derivatives:
        fail(
            "browser derivatives belong under assets/branding/favicons: "
            + ", ".join(
                str(path.relative_to(ROOT))
                for path in misplaced_product_derivatives
            )
        )

    expected_product_files = {
        Path(product["logo"]).name
        for product in products
    } | {
        "midwest24-core-coaching-logo-light.png",
        "midwest24-core-coaching-logo.png",
        "midwest24-core-enterprise-logo-light.png",
        "midwest24-core-identity-login-logo.svg",
        "midwest24-core-systems-logo-light.png",
        "midwest24-core-systems-logo.png",
        "midwest24-core-products.json",
    }
    actual_product_files = {
        path.name
        for path in (branding / "products").iterdir()
        if path.is_file()
    }
    if actual_product_files != expected_product_files:
        fail(
            "products must contain only governed product wordmarks and the "
            "registry\n"
            f"Expected: {sorted(expected_product_files)}\n"
            f"Actual: {sorted(actual_product_files)}"
        )

    for relative, expected_hash in {
        **PRODUCT_HASHES,
        **SURFACE_HASHES,
        **INTERNAL_LAUNCHER_HASHES,
    }.items():
        path = ROOT / relative

        if not path.is_file():
            fail(
                "missing approved product "
                f"asset: {relative}"
            )

        if digest(path) != expected_hash:
            fail(
                "approved product asset "
                f"hash changed: {relative}"
            )

    manual_favicons = branding / "favicons" / "manual"
    for filename, expected_size in PNG_SIZES.items():
        path = manual_favicons / filename
        if not path.is_file():
            fail(f"Manual browser package is missing {path.relative_to(ROOT)}")
        with Image.open(path) as image:
            if image.size != expected_size:
                fail(
                    f"Manual browser derivative {filename} must be "
                    f"{expected_size[0]} x {expected_size[1]}; found {image.size}"
                )
    if not (manual_favicons / "favicon.ico").is_file():
        fail("Manual browser package is missing favicon.ico")
    if not (manual_favicons / "site.webmanifest").is_file():
        fail("Manual browser package is missing site.webmanifest")

    identity_background = (
        branding
        / "backgrounds"
        / "midwest24-core-identity-background.png"
    )
    with Image.open(identity_background) as image:
        if image.size != (1672, 941) or image.mode != "RGB":
            fail(
                "Identity background must be a 1672 x 941 RGB PNG; "
                f"found {image.size} {image.mode}"
            )

    catalog = (
        ROOT
        / "archive/docs/product-catalog.md"
    ).read_text(
        encoding="utf-8",
    )

    for product in products:
        logo = ROOT / product["logo"]
        icon = ROOT / product["icon"]
        fdir = ROOT / product["favicon_dir"]

        expected_icon = (
            branding
            / "logos"
            / f"midwest24-core-{product['key']}-icon.png"
        )
        if icon != expected_icon:
            fail(
                f"{product['key']}: canonical icon must be "
                f"{expected_icon.relative_to(ROOT)}; found {product['icon']}"
            )

        if not logo.is_file():
            fail(
                f"{product['key']}: "
                f"missing logo "
                f"{product['logo']}"
            )

        if not icon.is_file():
            fail(
                f"{product['key']}: "
                f"missing icon "
                f"{product['icon']}"
            )

        if (
            product["product_name"]
            not in catalog
        ):
            fail(
                f"{product['key']}: "
                "product missing from "
                "authoritative catalog"
            )

        for filename, expected_size in (
            PNG_SIZES.items()
        ):
            path = fdir / filename

            if not path.is_file():
                fail(
                    f"{product['key']}: "
                    f"missing {path}"
                )

            with Image.open(path) as image:
                if image.size != expected_size:
                    fail(
                        f"{product['key']}: "
                        f"{filename} size "
                        f"{image.size}; expected "
                        f"{expected_size}"
                    )

        if not (
            fdir / "favicon.ico"
        ).is_file():
            fail(
                f"{product['key']}: "
                "favicon.ico missing"
            )

        if not (
            fdir
            / "site.webmanifest"
        ).is_file():
            fail(
                f"{product['key']}: "
                "site.webmanifest missing"
            )

        print(
            f"PASS: "
            f"{product['product_name']} | "
            f"{product['hostname']} | "
            f"logo={product['logo_scope']} | "
            f"icon={product['icon_scope']}"
        )

    print()
    print(
        "PASS: all eight current "
        "midwest24.com Core products have"
    )
    print(
        "      an approved logo assignment "
        "and complete favicon package."
    )


if __name__ == "__main__":
    main()
