#!/usr/bin/env python3
"""Validate Vannam color tokens against schema.json, WCAG 2.1 contrast, and ANSI distinctness."""

import argparse
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCHEMA_PATH = ROOT / "tokens" / "schema.json"
TOKEN_FILES = [
    ROOT / "tokens" / "vannam-dark.json",
    ROOT / "tokens" / "vannam-light.json",
]


def hex_to_rgba(hex_str: str) -> tuple[float, float, float, float]:
    raw = hex_str.lstrip("#")
    r = int(raw[0:2], 16) / 255.0
    g = int(raw[2:4], 16) / 255.0
    b = int(raw[4:6], 16) / 255.0
    a = int(raw[6:8], 16) / 255.0 if len(raw) == 8 else 1.0
    return r, g, b, a


def srgb_to_linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def relative_luminance(hex_str: str) -> float:
    r, g, b, _ = hex_to_rgba(hex_str)
    rl, gl, bl = srgb_to_linear(r), srgb_to_linear(g), srgb_to_linear(b)
    return 0.2126 * rl + 0.7152 * gl + 0.0722 * bl


def contrast_ratio(hex_a: str, hex_b: str) -> float:
    la = relative_luminance(hex_a)
    lb = relative_luminance(hex_b)
    lighter, darker = max(la, lb), min(la, lb)
    return (lighter + 0.05) / (darker + 0.05)


def hex_to_oklab(hex_str: str) -> tuple[float, float, float, float]:
    r, g, b, alpha = hex_to_rgba(hex_str)
    rl, gl, bl = srgb_to_linear(r), srgb_to_linear(g), srgb_to_linear(b)

    l = 0.4122214708 * rl + 0.5363325363 * gl + 0.0514459929 * bl
    m = 0.2119034982 * rl + 0.6806995451 * gl + 0.1073969566 * bl
    s = 0.0883024619 * rl + 0.2817188376 * gl + 0.6299787005 * bl

    l_ = math.copysign(abs(l) ** (1 / 3), l)
    m_ = math.copysign(abs(m) ** (1 / 3), m)
    s_ = math.copysign(abs(s) ** (1 / 3), s)

    L = 0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_
    a = 1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_
    b_ = 0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_
    return L, a, b_, alpha


def format_oklch(hex_str: str) -> str:
    L, a, b, alpha = hex_to_oklab(hex_str)
    C = math.hypot(a, b)
    H = (math.degrees(math.atan2(b, a)) % 360.0) if C > 1e-4 else 0.0
    if alpha < 1.0:
        return f"oklch({L:.4f} {C:.4f} {H:.1f} / {alpha:.2f})"
    return f"oklch({L:.4f} {C:.4f} {H:.1f})"


def oklab_distance(hex_a: str, hex_b: str) -> float:
    L1, a1, b1, _ = hex_to_oklab(hex_a)
    L2, a2, b2, _ = hex_to_oklab(hex_b)
    return math.sqrt((L1 - L2) ** 2 + (a1 - a2) ** 2 + (b1 - b2) ** 2)


def validate_against_schema(data, schema_node, root_schema, path="$", errors=None):
    if errors is None:
        errors = []
    if "$ref" in schema_node:
        ref_name = schema_node["$ref"].split("/")[-1]
        schema_node = root_schema["$defs"][ref_name]

    expected_type = schema_node.get("type")
    if expected_type == "object":
        if not isinstance(data, dict):
            errors.append(f"{path}: expected object")
            return errors
        props = schema_node.get("properties", {})
        for req in schema_node.get("required", []):
            if req not in data:
                errors.append(f"{path}: missing required key '{req}'")
        if schema_node.get("additionalProperties") is False:
            extra = set(data.keys()) - set(props.keys())
            for k in sorted(extra):
                errors.append(f"{path}: unexpected key '{k}'")
        for k, v in data.items():
            if k in props:
                validate_against_schema(v, props[k], root_schema, f"{path}.{k}", errors)
    elif expected_type == "string":
        if not isinstance(data, str):
            errors.append(f"{path}: expected string")
            return errors
        if "minLength" in schema_node and len(data) < schema_node["minLength"]:
            errors.append(f"{path}: shorter than minLength {schema_node['minLength']}")
        if "enum" in schema_node and data not in schema_node["enum"]:
            errors.append(f"{path}: '{data}' not in {schema_node['enum']}")
        if "pattern" in schema_node and not re.match(schema_node["pattern"], data):
            errors.append(f"{path}: '{data}' failed pattern check")
    return errors


def flatten_keys(obj, prefix="") -> set[str]:
    keys = set()
    if isinstance(obj, dict):
        for k, v in obj.items():
            full = f"{prefix}.{k}" if prefix else k
            keys.add(full)
            keys |= flatten_keys(v, full)
    return keys


def sync_oklch(obj):
    if isinstance(obj, dict):
        if set(obj.keys()) == {"hex", "oklch"}:
            obj["oklch"] = format_oklch(obj["hex"])
        else:
            for v in obj.values():
                sync_oklch(v)


def check_palette(data: dict) -> list[str]:
    failures = []
    canvas = data["backgrounds"]["canvas"]["hex"]
    mode = data["mode"]

    checks = [
        ("foregrounds.primary", data["foregrounds"]["primary"]["hex"], 7.0),
        ("foregrounds.muted", data["foregrounds"]["muted"]["hex"], 3.0),
        ("foregrounds.subtle", data["foregrounds"]["subtle"]["hex"], 3.0),
        ("chrome.borderFocus", data["chrome"]["borderFocus"]["hex"], 3.0),
        ("accents.primary", data["accents"]["primary"]["hex"], 4.5),
        ("accents.secondary", data["accents"]["secondary"]["hex"], 4.5),
    ]
    for k, val in data["diagnostics"].items():
        checks.append((f"diagnostics.{k}", val["hex"], 4.5))
    for k, val in data["syntax"].items():
        checks.append((f"syntax.{k}", val["hex"], 4.0))
    for k, val in data["diff"].items():
        checks.append((f"diff.{k}", val["hex"], 3.0))

    chromatic = ["red", "green", "yellow", "blue", "magenta", "cyan"]
    for name in chromatic:
        checks.append((f"ansi.{name}", data["ansi"][name]["hex"], 4.0))
        bright = "bright" + name.capitalize()
        checks.append((f"ansi.{bright}", data["ansi"][bright]["hex"], 4.0))

    if mode == "dark":
        checks.append(("ansi.white", data["ansi"]["white"]["hex"], 4.5))
        checks.append(("ansi.brightWhite", data["ansi"]["brightWhite"]["hex"], 4.5))
        checks.append(("ansi.brightBlack", data["ansi"]["brightBlack"]["hex"], 3.0))
    else:
        checks.append(("ansi.black", data["ansi"]["black"]["hex"], 4.5))
        checks.append(("ansi.brightBlack", data["ansi"]["brightBlack"]["hex"], 4.5))

    print(f"\n=== {data['name']} ({mode}) against canvas {canvas} ===")
    for label, hx, minimum in checks:
        cr = contrast_ratio(hx, canvas)
        status = "PASS" if cr >= minimum else "FAIL"
        print(f"  [{status}] {label:<24} {hx}  {cr:5.2f}:1 (min {minimum:.1f}:1)")
        if cr < minimum:
            failures.append(f"{data['name']} {label}: {cr:.2f}:1 < {minimum:.1f}:1")

    # ANSI 16 distinctness
    ansi = data["ansi"]
    ansi_hexes = [v["hex"].lower() for v in ansi.values()]
    if len(set(ansi_hexes)) != 16:
        failures.append(f"{data['name']}: duplicate hex values in ANSI 16 palette")

    print(f"  --- ANSI Normal vs Bright Oklab distance ---")
    for base in ["black", "red", "green", "yellow", "blue", "magenta", "cyan", "white"]:
        bright = "bright" + base.capitalize()
        dist = oklab_distance(ansi[base]["hex"], ansi[bright]["hex"])
        status = "PASS" if dist >= 0.055 else "FAIL"
        print(f"  [{status}] {base:<8} <-> {bright:<14} dE_ok = {dist:.4f}")
        if dist < 0.055:
            failures.append(
                f"{data['name']} ANSI {base}/{bright} too similar (dE_ok={dist:.4f})"
            )

    return failures


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--sync-oklch",
        action="store_true",
        help="Recompute exact OKLCH strings from hex values",
    )
    args = parser.parse_args()

    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    loaded = []
    for path in TOKEN_FILES:
        data = json.loads(path.read_text(encoding="utf-8"))
        if args.sync_oklch:
            sync_oklch(data)
            path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        loaded.append((path, data))

    all_errors = []
    for path, data in loaded:
        errs = validate_against_schema(data, schema, schema)
        if errs:
            all_errors.extend([f"{path.name}: {e}" for e in errs])

    keys_dark = flatten_keys(loaded[0][1])
    keys_light = flatten_keys(loaded[1][1])
    if keys_dark != keys_light:
        all_errors.append(f"Key parity mismatch: {keys_dark ^ keys_light}")

    for _, data in loaded:
        all_errors.extend(check_palette(data))

    if all_errors:
        print("\nVALIDATION FAILED:")
        for e in all_errors:
            print(f"  - {e}")
        return 1

    print("\nALL SCHEMA, PARITY, WCAG CONTRAST, AND ANSI CHECKS PASSED!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
