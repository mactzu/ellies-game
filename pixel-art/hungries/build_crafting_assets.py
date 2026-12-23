#!/usr/bin/env python3
"""Additive 24x24 pixel-art crafting icon atlas for Hungries Off the Menu (v4).
Leaves v1, v2, and v3 assets completely untouched.
"""
from __future__ import annotations

import base64
import io
import json
from pathlib import Path
from PIL import Image

import build_mockup as bm

HERE = Path(__file__).resolve().parent
ASSETS_DIR = HERE.parent.parent / "assets"
PREVIEWS_DIR = HERE / "previews"

DARK = bm.DARK
SHADOW = bm.SHADOW
RED_D, RED_M, RED_B, RED_L = bm.RED_D, bm.RED_M, bm.RED_B, bm.RED_L
GRN_D, GRN_M, GRN_B, GRN_L = bm.GRN_D, bm.GRN_M, bm.GRN_B, bm.GRN_L
GLD_D, GLD_M, GLD_B, GLD_L = bm.GLD_D, bm.GLD_M, bm.GLD_B, bm.GLD_L
CREAM_D, CREAM_M, CREAM_L = bm.CREAM_D, bm.CREAM_M, bm.CREAM_L
WD_D, WD_M, WD_B, WD_L = bm.WD_D, bm.WD_M, bm.WD_B, bm.WD_L
ST_D, ST_M, ST_B, ST_L = bm.ST_D, bm.ST_M, bm.ST_B, bm.ST_L
AQUA = bm.AQUA
BRY_D, BRY_M, BRY_L = bm.BRY_D, bm.BRY_M, bm.BRY_L

CRAFT_ICONS = [
    # New Stage 1 Core Ingredients
    "water", "yeast", "sugar", "salt", "oil",
    "tomato", "garlic", "cornmeal", "cocoa", "spices",
    "cream", "mushroom", "lemon",
    # New Stage 2 Crafted Ingredients
    "bread", "batter", "pastry_dough", "fresh_pasta", "garlic_butter",
    "burger_patty", "berry_jam", "fish_fillet", "chili_oil", "honey_glaze", "broth",
    # New Stage 3 Final-Stage Ingredients
    "pizza_base", "garlic_bread", "golden_pancakes", "crispy_waffle",
    "berry_cream", "choc_ganache", "melted_patty", "spicy_patty",
    "herb_pasta", "chowder_base", "glazed_salmon", "tart_shell",
    "seasoned_rice", "fiesta_meat",
]


def draw_craft_icon(s, name: str) -> None:
    if name == "water":
        # Clear glass pitcher / droplet jug
        s.polygon([(11, 3), (17, 13), (15, 19), (8, 19), (6, 13)], ST_L, fill=True)
        s.polygon([(11, 5), (15, 13), (14, 18), (9, 18), (8, 13)], AQUA, fill=True)
        s.line(9, 12, 10, 8, CREAM_L)
        s.px(13, 15, ST_L)

    elif name == "yeast":
        # Warm golden baker's yeast packet
        bm.rrect(s, 5, 5, 18, 19, GLD_M, cut=2)
        bm.rrect(s, 6, 6, 17, 18, CREAM_L, cut=2)
        s.rect(6, 9, 17, 14, GLD_B, fill=True)
        s.circle(11, 11, 2, GLD_L, fill=True)
        s.px(11, 16, GLD_D)
        s.px(9, 16, GLD_D)

    elif name == "sugar":
        # Cute sky-blue sugar bowl/bag with sparkling grains
        bm.rrect(s, 5, 6, 18, 20, ST_M, cut=2)
        bm.rrect(s, 6, 7, 17, 19, CREAM_L, cut=2)
        s.rect(6, 10, 17, 15, AQUA, fill=True)
        s.line(8, 12, 15, 12, CREAM_L)
        s.px(10, 17, ST_L)
        s.px(14, 16, ST_L)

    elif name == "salt":
        # Classic kitchen salt shaker
        bm.rrect(s, 7, 8, 16, 20, ST_M, cut=2)
        bm.rrect(s, 8, 9, 15, 19, CREAM_L, cut=2)
        s.rect(7, 5, 16, 8, ST_D, fill=True)
        s.rect(8, 5, 15, 7, ST_L, fill=True)
        s.px(10, 6, DARK)
        s.px(13, 6, DARK)
        s.line(9, 12, 9, 17, ST_L)

    elif name == "oil":
        # Golden olive oil bottle with cork
        s.rect(10, 3, 13, 6, WD_B, fill=True)
        s.rect(9, 6, 14, 9, GLD_M, fill=True)
        bm.rrect(s, 6, 9, 17, 20, GLD_M, cut=2)
        bm.rrect(s, 7, 10, 16, 19, GLD_B, cut=2)
        s.line(8, 11, 8, 17, GLD_L)
        s.rect(9, 13, 14, 16, CREAM_L, fill=True)
        s.px(11, 14, GRN_B)

    elif name == "tomato":
        # Plump bright red garden tomato with green stem
        s.circle(11, 13, 7, RED_M, fill=True)
        s.circle(11, 12, 6, RED_B, fill=True)
        s.circle(9, 10, 2, RED_L, fill=True)
        s.rect(10, 5, 13, 7, GRN_B, fill=True)
        s.line(8, 7, 15, 7, GRN_L)
        s.px(11, 4, GRN_D)

    elif name == "garlic":
        # Cream garlic bulb with soft cloves
        s.ellipse(5, 9, 18, 20, CREAM_D, fill=True)
        s.ellipse(6, 9, 17, 19, CREAM_L, fill=True)
        s.polygon([(9, 9), (11, 4), (14, 9)], CREAM_M, fill=True)
        s.line(9, 11, 8, 18, CREAM_D)
        s.line(14, 11, 15, 18, CREAM_D)
        s.px(11, 12, CREAM_L)

    elif name == "cornmeal":
        # Sunny golden cornmeal bag
        bm.rrect(s, 5, 6, 18, 20, GLD_D, cut=2)
        bm.rrect(s, 6, 7, 17, 19, GLD_B, cut=2)
        s.rect(7, 10, 16, 16, GLD_L, fill=True)
        s.px(9, 12, GLD_M)
        s.px(13, 13, GLD_M)
        s.px(11, 14, GLD_M)

    elif name == "cocoa":
        # Rich brown cocoa tin
        bm.rrect(s, 6, 6, 17, 20, WD_D, cut=2)
        bm.rrect(s, 7, 7, 16, 19, WD_M, cut=2)
        s.rect(6, 5, 17, 7, GLD_B, fill=True)
        s.rect(7, 11, 16, 15, RED_B, fill=True)
        s.line(8, 13, 15, 13, GLD_L)

    elif name == "spices":
        # Tiny fiery amber spice jar
        bm.rrect(s, 7, 8, 16, 20, RED_D, cut=2)
        bm.rrect(s, 8, 9, 15, 19, RED_M, cut=2)
        s.rect(7, 5, 16, 8, WD_B, fill=True)
        s.rect(8, 12, 15, 16, GLD_B, fill=True)
        s.px(11, 14, RED_B)

    elif name == "cream":
        # Cozy cream pitcher carton
        bm.rrect(s, 6, 7, 17, 20, ST_M, cut=2)
        bm.rrect(s, 7, 8, 16, 19, CREAM_L, cut=2)
        s.polygon([(6, 8), (11, 4), (17, 8)], BRY_L, fill=True)
        s.rect(8, 12, 15, 15, BRY_M, fill=True)
        s.line(9, 13, 14, 13, CREAM_L)

    elif name == "mushroom":
        # Cute forest mushroom
        s.rect(9, 12, 14, 20, CREAM_D, fill=True)
        s.rect(10, 12, 13, 19, CREAM_L, fill=True)
        s.ellipse(4, 5, 19, 14, WD_M, fill=True)
        s.ellipse(5, 6, 18, 12, WD_L, fill=True)
        s.px(8, 8, CREAM_L)
        s.px(14, 9, CREAM_L)
        s.px(11, 7, CREAM_M)

    elif name == "lemon":
        # Bright zesty yellow lemon
        s.ellipse(4, 7, 19, 18, GLD_M, fill=True)
        s.ellipse(5, 7, 18, 16, GLD_L, fill=True)
        s.px(3, 12, GLD_B)
        s.px(20, 12, GLD_B)
        s.line(8, 9, 14, 9, CREAM_L)
        s.px(17, 6, GRN_B)

    # --- STAGE 2 CRAFTED INGREDIENTS ---
    elif name == "bread":
        # Warm golden bakery loaf
        bm.rrect(s, 3, 9, 20, 19, WD_M, cut=3)
        bm.rrect(s, 4, 8, 19, 17, GLD_M, cut=3)
        s.ellipse(4, 7, 19, 13, GLD_B, fill=True)
        s.line(7, 8, 9, 11, CREAM_L)
        s.line(12, 8, 14, 11, CREAM_L)
        s.px(16, 9, GLD_L)

    elif name == "batter":
        # Mixing bowl of creamy pancake batter with wooden spoon
        s.line(15, 3, 12, 11, WD_B)
        s.ellipse(3, 10, 20, 20, ST_D, fill=True)
        s.ellipse(3, 9, 20, 18, ST_L, fill=True)
        s.ellipse(5, 10, 18, 14, CREAM_L, fill=True)
        s.ellipse(6, 11, 17, 13, GLD_L, fill=True)

    elif name == "pastry_dough":
        # Rolled golden pastry disc with scalloped edge
        s.ellipse(3, 10, 20, 19, GLD_D, fill=True)
        s.ellipse(3, 8, 20, 17, GLD_B, fill=True)
        s.ellipse(5, 9, 18, 15, CREAM_L, fill=True)
        s.ellipse(7, 10, 16, 14, GLD_L, fill=False)

    elif name == "fresh_pasta":
        # Nest of fresh golden ribbon pasta
        s.ellipse(4, 9, 19, 19, GLD_D, fill=True)
        s.ellipse(4, 8, 19, 17, GLD_B, fill=True)
        s.line(6, 10, 16, 11, GLD_L)
        s.line(7, 13, 17, 12, CREAM_L)
        s.line(6, 15, 15, 15, GLD_M)
        s.px(12, 9, CREAM_L)

    elif name == "garlic_butter":
        # Herbed golden butter pat with green flecks
        bm.rrect(s, 4, 10, 19, 18, GLD_M, cut=2)
        bm.rrect(s, 4, 8, 19, 15, GLD_L, cut=2)
        s.px(7, 10, GRN_B)
        s.px(12, 11, GRN_B)
        s.px(15, 10, GRN_L)
        s.px(9, 13, GRN_D)

    elif name == "burger_patty":
        # Seasoned juicy seared beef patty
        s.ellipse(3, 10, 20, 19, WD_D, fill=True)
        s.ellipse(3, 8, 20, 16, WD_M, fill=True)
        s.line(6, 10, 10, 14, DARK)
        s.line(12, 9, 16, 13, DARK)
        s.px(8, 9, WD_L)
        s.px(14, 10, GLD_B)

    elif name == "berry_jam":
        # Cute ruby strawberry jam jar with cream cloth lid
        bm.rrect(s, 6, 8, 17, 20, RED_D, cut=2)
        bm.rrect(s, 7, 9, 16, 19, RED_B, cut=2)
        s.rect(6, 5, 17, 8, CREAM_L, fill=True)
        s.line(6, 8, 17, 8, RED_M)
        s.rect(8, 12, 15, 16, CREAM_L, fill=True)
        s.circle(11, 14, 1, RED_B, fill=True)
        s.px(8, 10, RED_L)

    elif name == "fish_fillet":
        # Fresh lemon-herb fish fillet
        s.polygon([(3, 14), (9, 8), (19, 10), (20, 16), (11, 18)], ST_L, fill=True)
        s.polygon([(5, 14), (10, 9), (18, 11), (18, 15), (11, 16)], AQUA, fill=True)
        s.line(9, 11, 15, 12, CREAM_L)
        s.px(13, 13, GRN_B)
        s.px(16, 9, GLD_L)

    elif name == "chili_oil":
        # Sparkling red chili oil bottle
        s.rect(10, 3, 13, 6, WD_B, fill=True)
        bm.rrect(s, 6, 8, 17, 20, RED_D, cut=2)
        bm.rrect(s, 7, 9, 16, 19, RED_B, cut=2)
        s.line(8, 10, 8, 17, RED_L)
        s.line(12, 12, 14, 17, GLD_L)
        s.px(14, 11, GLD_B)

    elif name == "honey_glaze":
        # Glossy golden honey glaze bowl
        s.ellipse(3, 11, 20, 19, CREAM_D, fill=True)
        s.ellipse(4, 9, 19, 16, GLD_M, fill=True)
        s.ellipse(5, 10, 18, 15, GLD_L, fill=True)
        s.line(8, 11, 14, 11, CREAM_L)
        s.px(15, 13, GLD_B)

    elif name == "broth":
        # Warm steaming savory mushroom broth bowl
        s.ellipse(3, 10, 20, 20, ST_D, fill=True)
        s.ellipse(4, 9, 19, 16, WD_M, fill=True)
        s.ellipse(5, 10, 18, 15, GLD_M, fill=True)
        s.px(8, 12, GRN_B)
        s.px(14, 12, CREAM_L)
        s.px(10, 6, CREAM_L)
        s.px(14, 5, ST_L)

    # --- STAGE 3 FINAL-STAGE INGREDIENTS ---
    elif name == "pizza_base":
        # Saucy rolled pizza dough ready for toppings
        s.ellipse(2, 10, 21, 19, GLD_D, fill=True)
        s.ellipse(2, 8, 21, 17, GLD_B, fill=True)
        s.ellipse(5, 9, 18, 15, RED_B, fill=True)
        s.line(8, 11, 14, 11, RED_L)
        s.px(12, 13, GRN_B)

    elif name == "garlic_bread":
        # Toasted golden garlic butter baguette slices
        bm.rrect(s, 3, 10, 16, 18, WD_M, cut=2)
        bm.rrect(s, 4, 9, 15, 16, GLD_L, cut=2)
        bm.rrect(s, 9, 8, 20, 16, GLD_M, cut=2)
        bm.rrect(s, 10, 8, 19, 14, GLD_L, cut=2)
        s.px(6, 12, GRN_B)
        s.px(13, 10, GRN_B)
        s.px(16, 11, GRN_L)

    elif name == "golden_pancakes":
        # Fluffy buttered stack of golden pancakes
        s.ellipse(3, 14, 20, 20, GLD_D, fill=True)
        s.ellipse(3, 11, 20, 17, GLD_M, fill=True)
        s.ellipse(4, 8, 19, 14, GLD_B, fill=True)
        s.ellipse(5, 7, 18, 12, GLD_L, fill=True)
        s.rect(9, 6, 14, 8, CREAM_L, fill=True)

    elif name == "crispy_waffle":
        # Honey-drizzled golden waffle square
        bm.rrect(s, 4, 6, 19, 19, GLD_M, cut=2)
        bm.rrect(s, 5, 7, 18, 18, GLD_B, cut=2)
        for gx in (8, 11, 14):
            s.line(gx, 8, gx, 17, GLD_D)
        for gy in (10, 13, 16):
            s.line(6, gy, 17, gy, GLD_D)
        s.line(7, 7, 15, 7, GLD_L)

    elif name == "berry_cream":
        # Swirled pink strawberry whipped cream
        s.ellipse(4, 13, 19, 19, BRY_M, fill=True)
        s.ellipse(5, 10, 18, 16, BRY_L, fill=True)
        s.circle(11, 9, 4, CREAM_L, fill=True)
        s.circle(11, 5, 2, RED_B, fill=True)
        s.px(10, 4, RED_L)

    elif name == "choc_ganache":
        # Glossy swirled chocolate ganache bowl
        s.ellipse(3, 10, 20, 19, DARK, fill=True)
        s.ellipse(4, 8, 19, 16, WD_D, fill=True)
        s.ellipse(5, 9, 18, 15, WD_M, fill=True)
        s.line(7, 10, 14, 10, WD_L)
        s.px(9, 11, CREAM_L)

    elif name == "melted_patty":
        # Beef patty draped in melted golden cheese
        s.ellipse(3, 11, 20, 19, WD_D, fill=True)
        s.ellipse(3, 9, 20, 16, WD_M, fill=True)
        s.polygon([(5, 9), (18, 9), (19, 14), (15, 12), (11, 15), (7, 12), (4, 14)], GLD_B, fill=True)
        s.line(6, 9, 16, 9, GLD_L)

    elif name == "spicy_patty":
        # Fiery chili-seared patty with bright spark
        s.ellipse(3, 11, 20, 19, WD_D, fill=True)
        s.ellipse(3, 9, 20, 16, RED_D, fill=True)
        s.line(6, 11, 10, 14, DARK)
        s.line(12, 10, 16, 13, DARK)
        s.px(8, 6, GLD_L)
        s.px(14, 5, RED_L)
        s.px(11, 7, RED_B)

    elif name == "herb_pasta":
        # Tossed golden pasta coated in red tomato sauce & herbs
        s.ellipse(3, 10, 20, 19, ST_D, fill=True)
        s.ellipse(4, 8, 19, 16, RED_B, fill=True)
        s.line(6, 11, 16, 11, GLD_B)
        s.line(7, 13, 15, 13, GLD_L)
        s.px(10, 9, GRN_B)
        s.px(14, 10, GRN_L)

    elif name == "chowder_base":
        # Rich creamy steaming fish chowder base
        s.ellipse(3, 10, 20, 20, ST_D, fill=True)
        s.ellipse(4, 9, 19, 16, CREAM_D, fill=True)
        s.ellipse(5, 10, 18, 15, CREAM_L, fill=True)
        s.px(8, 12, GLD_B)
        s.px(13, 12, AQUA)
        s.px(15, 11, GRN_B)
        s.px(11, 5, CREAM_L)

    elif name == "glazed_salmon":
        # Honey-glazed seared salmon steak
        s.ellipse(3, 10, 20, 18, RED_M, fill=True)
        s.ellipse(4, 8, 19, 16, RED_L, fill=True)
        s.line(7, 9, 9, 14, WD_D)
        s.line(12, 9, 14, 14, WD_D)
        s.line(6, 9, 16, 9, GLD_L)
        s.px(17, 7, GLD_L)

    elif name == "tart_shell":
        # Crisp golden tart crust filled with chocolate
        s.polygon([(3, 11), (20, 11), (17, 19), (6, 19)], GLD_M, fill=True)
        s.polygon([(4, 10), (19, 10), (17, 16), (6, 16)], GLD_B, fill=True)
        s.ellipse(5, 9, 18, 14, WD_D, fill=True)
        s.ellipse(6, 10, 17, 13, WD_M, fill=True)

    elif name == "seasoned_rice":
        # Bowl of fluffy garlic-butter egg fried rice
        s.ellipse(3, 11, 20, 20, ST_D, fill=True)
        s.ellipse(4, 9, 19, 16, GLD_B, fill=True)
        s.ellipse(5, 10, 18, 15, GLD_L, fill=True)
        s.px(8, 12, CREAM_L)
        s.px(12, 11, CREAM_L)
        s.px(14, 13, GRN_B)
        s.px(9, 13, GRN_L)

    elif name == "fiesta_meat":
        # Sizzling spiced taco filling bowl
        s.ellipse(3, 11, 20, 20, WD_D, fill=True)
        s.ellipse(4, 9, 19, 16, WD_M, fill=True)
        s.px(8, 11, RED_B)
        s.px(12, 12, GLD_B)
        s.px(15, 11, GRN_B)
        s.px(10, 13, RED_L)

    bm.apply_selout(s, DARK)


def png_b64(img: Image.Image, scale: int = 1) -> str:
    if scale > 1:
        img = img.resize((img.width * scale, img.height * scale), Image.Resampling.NEAREST)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def main() -> None:
    print(f"Building {len(CRAFT_ICONS)} crafting icons for Hungries Off the Menu (v4)...")
    s = bm.new_sprite(24, 24)
    out: dict[str, Image.Image] = {}
    for i, name in enumerate(CRAFT_ICONS):
        if i > 0:
            s.add_frame(copy=False)
            s.use(frame=i + 1)
        draw_craft_icon(s, name)
        out[name] = s.composite(i + 1)

    s.set_duration(100, frames="all")
    s.save_spritesheet(str(ASSETS_DIR / "crafting-atlas.png"), scale=1, padding=0)
    s.preview(str(PREVIEWS_DIR / "crafting_atlas_preview.png"), scale=3, cols=8)
    s.stats()

    payload = {
        "items": {k: png_b64(v, 1) for k, v in out.items()},
        "items_ui": {k: png_b64(v, 2) for k, v in out.items()},
    }
    out_json = HERE / "crafting_payload.json"
    out_json.write_text(json.dumps(payload))
    print(f"Wrote {out_json} ({out_json.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
