#!/usr/bin/env python3
"""Bundle atlas_payload.json + crafting_payload.json + game_v4_template.html -> hungries-off-the-menu.html.
Leaves v1, v2, and v3 (including index.html) completely untouched!
"""
from __future__ import annotations

from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT_ROOT = HERE.parent.parent
TEMPLATE = HERE / "game_v4_template.html"
PAYLOAD = HERE / "atlas_payload.json"
CRAFT_PAYLOAD = HERE / "crafting_payload.json"
OUT_V4 = PROJECT_ROOT / "hungries-off-the-menu.html"


def main() -> None:
    tpl = TEMPLATE.read_text(encoding="utf-8")
    payload = PAYLOAD.read_text(encoding="utf-8")
    craft_payload = CRAFT_PAYLOAD.read_text(encoding="utf-8")

    marker_a = "/*__ATLAS_PAYLOAD__*/ null"
    marker_c = "/*__CRAFTING_PAYLOAD__*/ null"
    if marker_a not in tpl:
        raise SystemExit(f"Marker {marker_a!r} not found in {TEMPLATE}")
    if marker_c not in tpl:
        raise SystemExit(f"Marker {marker_c!r} not found in {TEMPLATE}")

    html = tpl.replace(marker_a, payload, 1).replace(marker_c, craft_payload, 1)
    OUT_V4.write_text(html, encoding="utf-8")
    print(f"Built v4 Crafting Edition -> {OUT_V4} ({OUT_V4.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
