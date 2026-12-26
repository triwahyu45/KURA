#!/usr/bin/env python3
"""Validate KURA 3D prop manifest JSON files (stdlib only, zero subprocess)."""
import argparse
import json
import sys
from pathlib import Path
from urllib.parse import urlparse

ALLOWED_LICENSES = {"CC0", "CC0-1.0", "CC-BY", "CC-BY-4.0", "MIT", "PUBLIC DOMAIN", "PD"}
REQUIRED_FIELDS = ("name", "license", "source_url", "poly_budget", "scale_m", "textures")


def validate_manifest(data: object) -> list[str]:
    """Return a list of validation errors (empty list means valid)."""
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["Manifest root must be a JSON object."]

    for field in REQUIRED_FIELDS:
        if field not in data:
            errors.append(f"Missing required field: '{field}'.")

    name = data.get("name")
    if "name" in data and (not isinstance(name, str) or not name.strip()):
        errors.append("'name' must be a non-empty string.")

    lic = data.get("license")
    if "license" in data:
        if not isinstance(lic, str) or lic.strip().upper() not in ALLOWED_LICENSES:
            errors.append(
                f"'license' must be one of {sorted(ALLOWED_LICENSES)} (got {lic!r})."
            )

    url = data.get("source_url")
    if "source_url" in data:
        if not isinstance(url, str) or urlparse(url).scheme not in ("http", "https"):
            errors.append("'source_url' must be a valid http/https URL string.")

    poly = data.get("poly_budget")
    if "poly_budget" in data:
        if isinstance(poly, bool) or not isinstance(poly, int) or poly <= 0:
            errors.append("'poly_budget' must be a positive integer triangle count.")

    scale = data.get("scale_m")
    if "scale_m" in data:
        if isinstance(scale, bool) or not isinstance(scale, (int, float)) or scale <= 0:
            errors.append("'scale_m' must be a positive number (meters).")

    textures = data.get("textures")
    if "textures" in data:
        if not isinstance(textures, list) or not all(
            isinstance(t, str) and t.strip() for t in textures
        ):
            errors.append("'textures' must be a list of non-empty texture names/paths.")

    return errors


def run_self_test() -> int:
    valid_sample = {
        "name": "stylized-street-lamp",
        "license": "CC0",
        "source_url": "https://example.org/assets/street-lamp",
        "poly_budget": 1800,
        "scale_m": 4.2,
        "textures": ["lamp_albedo.webp", "lamp_roughness.webp"],
    }
    bad_sample = {
        "name": "",
        "license": "NC-ONLY",
        "source_url": "ftp://invalid",
        "poly_budget": -5,
        "scale_m": 0,
        "textures": "not-a-list",
    }
    ok_errs = validate_manifest(valid_sample)
    bad_errs = validate_manifest(bad_sample)
    if ok_errs:
        print(f"SELF-TEST FAIL: valid sample rejected: {ok_errs}", file=sys.stderr)
        return 1
    if len(bad_errs) < len(REQUIRED_FIELDS):
        print(f"SELF-TEST FAIL: bad sample missed errors: {bad_errs}", file=sys.stderr)
        return 1
    print("SELF-TEST PASS: check_manifest.py validated good and invalid manifests.")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Validate a KURA 3D prop manifest JSON.")
    ap.add_argument("manifest", nargs="?", help="Path to manifest JSON file.")
    ap.add_argument("--self-test", action="store_true", help="Run built-in validator tests.")
    ap.add_argument("--json", action="store_true", help="Emit JSON output.")
    args = ap.parse_args()

    if args.self_test:
        return run_self_test()
    if not args.manifest:
        ap.error("Provide a manifest JSON path or --self-test.")

    path = Path(args.manifest)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR reading {path}: {exc}", file=sys.stderr)
        return 2

    errors = validate_manifest(data)
    if args.json:
        print(json.dumps({"valid": not errors, "errors": errors}))
    elif errors:
        for err in errors:
            print(f"FAIL: {err}", file=sys.stderr)
    else:
        print(f"PASS: {path.name} is valid.")
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
