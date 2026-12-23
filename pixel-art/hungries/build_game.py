#!/usr/bin/env python3
"""Bundle atlas_payload.json + game_template.html -> standalone /home/mactzu/Work/ellies-game/index.html."""
from __future__ import annotations

from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT_ROOT = HERE.parent.parent
TEMPLATE = HERE / "game_template.html"
PAYLOAD = HERE / "atlas_payload.json"
OUT = PROJECT_ROOT / "hungries-v1.html"


def main() -> None:
    tpl = TEMPLATE.read_text(encoding="utf-8")
    payload = PAYLOAD.read_text(encoding="utf-8")
    marker = "/*__ATLAS_PAYLOAD__*/ null"
    if marker not in tpl:
        raise SystemExit(f"Marker {marker!r} not found in {TEMPLATE}")
    html = tpl.replace(marker, payload, 1)
    OUT.write_text(html, encoding="utf-8")
    print(f"Built standalone game -> {OUT} ({OUT.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
