#!/usr/bin/env python3
"""Bundle atlas_payload.json + game_v3_template.html -> index.html & hungries-v3-ipad.html."""
from __future__ import annotations

from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT_ROOT = HERE.parent.parent
TEMPLATE = HERE / "game_v3_template.html"
PAYLOAD = HERE / "atlas_payload.json"
OUT_INDEX = PROJECT_ROOT / "index.html"
OUT_V3 = PROJECT_ROOT / "hungries-v3-ipad.html"


def main() -> None:
    tpl = TEMPLATE.read_text(encoding="utf-8")
    payload = PAYLOAD.read_text(encoding="utf-8")
    marker = "/*__ATLAS_PAYLOAD__*/ null"
    if marker not in tpl:
        raise SystemExit(f"Marker {marker!r} not found in {TEMPLATE}")
    html = tpl.replace(marker, payload, 1)
    OUT_INDEX.write_text(html, encoding="utf-8")
    OUT_V3.write_text(html, encoding="utf-8")
    print(f"Built v3 iPad+Bosses 3D game -> {OUT_INDEX} & {OUT_V3} ({OUT_INDEX.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
