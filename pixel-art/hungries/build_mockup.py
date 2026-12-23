#!/usr/bin/env python3
"""Parametric pixel-art builder for Hungries Restaurant (Ellie's Game) visual mockup.

Generates:
  - 1x master sprite sheets in /home/mactzu/Work/ellies-game/assets/
  - Pre-upscaled nearest-neighbor PNGs & QA previews in ./previews/
  - palette.json metadata for the mockup PDF builder
"""
from __future__ import annotations

import json
import math
import os
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.expanduser("~/.agents/skills/pixel-art-studio/scripts"))
from pixelstudio import Sprite, hex2rgba, ramp, rgba2hex  # noqa: E402

HERE = Path(__file__).resolve().parent
PROJECT_ROOT = HERE.parent.parent
ASSETS_DIR = PROJECT_ROOT / "assets"
PREVIEWS_DIR = HERE / "previews"
ASSETS_DIR.mkdir(parents=True, exist_ok=True)
PREVIEWS_DIR.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------------------
# Unified 32-Color Warm Culinary Palette (hue-shifted ramps, shared dark)
# ---------------------------------------------------------------------------
DARK = "#1a1c2c"        # 0  shared darkest outline / ink
SHADOW = "#2b2a42"      # 1  deep plum-slate shadow / suit dark

# Warm cream / ceramic whites (3)
CREAM_D = "#b8b0a8"     # 2  cool ceramic shadow
CREAM_M = "#dfd7c8"     # 3  warm linen / floor tile light
CREAM_L = "#f7f3e8"     # 4  chef hat / milk / bright ceramic

# Terracotta / brick reds (4)
RED_D = "#6c2430"       # 5  deep maroon trim shadow
RED_M = "#a83739"       # 6  brick red / cape
RED_B = "#cf4e41"       # 7  tomato / strawberry / kitchen trim
RED_L = "#ed8068"       # 8  coral highlight / rosy cheek

# Emerald greens — Green Order/Serving Counter, herbs, lettuce (4)
GRN_D = "#194d42"       # 9  deep pine shadow
GRN_M = "#217a59"       # 10 emerald side face
GRN_B = "#36ab6e"       # 11 vibrant counter top / lettuce
GRN_L = "#88d47c"       # 12 bright mint highlight / rim

# Golden yellow / butter / cheese / bread / brass (4)
GLD_D = "#995c24"       # 13 toasted crust / amber shadow
GLD_M = "#d1892e"       # 14 warm honey / toast / brass
GLD_B = "#f0be46"       # 15 butter / cheese / pancake / bell
GLD_L = "#fae588"       # 16 sunny egg / sparkle / highlight

# Warm wood / chocolate / patty (4)
WD_D = "#3d221f"        # 17 espresso / dark chocolate
WD_M = "#693b2c"        # 18 walnut / cabinet / patty
WD_B = "#995d3e"        # 19 warm oak / wood floor
WD_L = "#c98b5b"        # 20 honey plank / highlight

# Cool steel / fridge / stove / cookware (4)
ST_D = "#3c4b66"        # 21 cast iron / pan dark
ST_M = "#627c99"        # 22 brushed steel shadow
ST_B = "#91b0c4"        # 23 retro fridge / pot mid
ST_L = "#c9e0ea"        # 24 glossy steel / glass glint

# Royal berry / plum — VIP rug, Queen, Pop Star (3)
BRY_D = "#4a254d"       # 25 plum shadow
BRY_M = "#7c3f8a"       # 26 royal velvet / gown
BRY_L = "#c462b0"       # 27 pop star magenta highlight

# Skin tones (3) — distinct warm tones without exceeding 32 total
SK_D = "#8c4a38"        # 28 deep warm skin shade (clear distance from WD_B)
SK_M = "#d9946c"        # 29 medium warm skin
SK_L = "#f2c19b"        # 30 light peach skin

# Bright sky / aqua accent (1) — soda, ice glow, sparkle accent
AQUA = "#4cb8d4"        # 31 cool aqua glass / soda / cold glow

HUNGRIES_PALETTE = [
    DARK, SHADOW,
    CREAM_D, CREAM_M, CREAM_L,
    RED_D, RED_M, RED_B, RED_L,
    GRN_D, GRN_M, GRN_B, GRN_L,
    GLD_D, GLD_M, GLD_B, GLD_L,
    WD_D, WD_M, WD_B, WD_L,
    ST_D, ST_M, ST_B, ST_L,
    BRY_D, BRY_M, BRY_L,
    SK_D, SK_M, SK_L,
    AQUA,
]
assert len(HUNGRIES_PALETTE) == 32

PALETTE_GROUPS = [
    ("Ink & Shadow", [DARK, SHADOW]),
    ("Cream / Ceramic", [CREAM_D, CREAM_M, CREAM_L]),
    ("Terracotta / Red", [RED_D, RED_M, RED_B, RED_L]),
    ("Emerald Counter", [GRN_D, GRN_M, GRN_B, GRN_L]),
    ("Gold / Food", [GLD_D, GLD_M, GLD_B, GLD_L]),
    ("Wood / Roast", [WD_D, WD_M, WD_B, WD_L]),
    ("Steel / Fridge", [ST_D, ST_M, ST_B, ST_L]),
    ("Royal Berry", [BRY_D, BRY_M, BRY_L]),
    ("Skin & Aqua", [SK_D, SK_M, SK_L, AQUA]),
]


def new_sprite(w: int, h: int) -> Sprite:
    return Sprite(w, h, palette=HUNGRIES_PALETTE, snap=True)


def save_nearest(img: Image.Image, path: Path, scale: int = 1) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if scale > 1:
        img = img.resize((img.width * scale, img.height * scale), Image.Resampling.NEAREST)
    img.save(path)


def rrect(s: Sprite, x0: int, y0: int, x1: int, y1: int, color: str, cut: int = 1, only=None) -> None:
    """Crisp chamfered pixel rounded rectangle."""
    x0, x1 = sorted((x0, x1))
    y0, y1 = sorted((y0, y1))
    s.rect(x0 + cut, y0, x1 - cut, y1, color, fill=True, only=only)
    s.rect(x0, y0 + cut, x1, y1 - cut, color, fill=True, only=only)


def draw_kitchen_shadow(s: Sprite, x0: int, y0: int, x1: int, y1: int) -> None:
    """Subtle grounded contact shadow directly beneath kitchen stations (no dark floating blob)."""
    s.rect(x0 + 1, y0, x1 - 1, y1, CREAM_D, fill=True)
    s.dither(x0 + 2, y0, x1 - 2, y1, CREAM_D, ST_M, mix=0.35, pattern="checker")


def draw_shadow_ellipse(s: Sprite, cx: int, cy: int, rx: int, ry: int, color: str = SHADOW) -> None:
    """Classic checker-dithered contact shadow."""
    s.ellipse(cx - rx, cy - ry, cx + rx, cy + ry, color, fill=True)


def apply_selout(s: Sprite, outline_col: str = DARK, light_col: str | None = None) -> None:
    s.outline(outline_col, where="outside")
    if light_col:
        # Subtle light-side pixel relief on top/left pixels of outer ink stays dark for readability
        pass


# ---------------------------------------------------------------------------
# 1. Chef Ellie (32x32, 2 frames: idle & serving)
# ---------------------------------------------------------------------------
def build_chef_ellie() -> tuple[Sprite, list[Image.Image]]:
    s = new_sprite(32, 32)

    def draw_body(serving: bool = False) -> None:
        # --- Chef Toque (tall, puffy silhouette) ---
        s.circle(12, 6, 3, CREAM_D, fill=True)
        s.circle(19, 6, 3, CREAM_D, fill=True)
        s.circle(16, 4, 4, CREAM_D, fill=True)
        s.rect(10, 6, 21, 10, CREAM_D, fill=True)
        # Lighter puff shifted toward top-left light
        s.circle(11, 5, 3, CREAM_M, fill=True)
        s.circle(15, 4, 3, CREAM_L, fill=True)
        s.circle(18, 5, 2, CREAM_M, fill=True)
        s.rect(11, 6, 19, 9, CREAM_L, fill=True)
        s.px(20, 7, CREAM_M)
        s.px(20, 8, CREAM_M)
        s.px(21, 7, CREAM_D)
        s.px(21, 8, CREAM_D)
        # Pleat lines in toque
        s.line(13, 5, 13, 8, CREAM_M)
        s.line(17, 5, 17, 8, CREAM_M)
        # Hat band
        s.rect(10, 9, 21, 10, CREAM_M, fill=True)
        s.line(10, 10, 21, 10, CREAM_D)
        s.line(11, 9, 17, 9, CREAM_L)

        # --- Hair (warm chestnut bob peeking out) ---
        s.rect(9, 11, 22, 17, WD_D, fill=True)
        s.rect(9, 11, 21, 16, WD_M, fill=True)
        s.rect(9, 11, 14, 13, WD_B, fill=True)
        # Ponytail / hair curl on right side
        s.rect(22, 13, 24, 16, WD_D, fill=True)
        s.px(23, 13, WD_M)
        s.px(23, 14, WD_M)

        # --- Face (shifted warm skin) ---
        s.rect(11, 11, 20, 17, SK_M, fill=True)
        s.rect(11, 11, 18, 16, SK_L, fill=True)
        # Bangs over forehead
        s.rect(10, 11, 21, 12, WD_M, fill=True)
        s.px(11, 11, WD_B)
        s.px(12, 11, WD_B)
        s.px(13, 11, WD_B)
        s.px(15, 12, WD_D)
        s.px(19, 12, WD_D)
        s.px(14, 13, SK_L)
        s.px(15, 13, SK_L)
        # Expressive eyes (2px tall) + glint
        s.rect(12, 14, 13, 15, DARK, fill=True)
        s.px(12, 14, CREAM_L)
        s.rect(17, 14, 18, 15, DARK, fill=True)
        s.px(17, 14, CREAM_L)
        # Rosy cheeks & smile
        s.px(11, 16, RED_L)
        s.px(19, 16, RED_L)
        s.line(14, 16, 16, 16, RED_M)

        # --- Red chef neckerchief ---
        s.rect(12, 18, 19, 19, RED_M, fill=True)
        s.rect(12, 18, 17, 18, RED_B, fill=True)
        s.px(13, 18, RED_L)
        # Little knot tail
        s.rect(14, 19, 15, 21, RED_B, fill=True)
        s.px(15, 21, RED_M)

        # --- White double-breasted coat + emerald apron ---
        s.rect(10, 19, 21, 25, CREAM_M, fill=True)
        s.rect(10, 19, 18, 24, CREAM_L, fill=True)
        s.rect(19, 20, 21, 25, CREAM_D, fill=True)
        # Coat buttons
        s.px(13, 21, DARK)
        s.px(13, 23, DARK)
        s.px(17, 21, DARK)
        s.px(17, 23, DARK)
        # Emerald waist apron
        s.rect(11, 23, 20, 27, GRN_M, fill=True)
        s.rect(11, 23, 18, 26, GRN_B, fill=True)
        s.line(11, 23, 19, 23, GRN_L)
        # Apron pocket
        s.rect(13, 24, 17, 25, GRN_M, fill=False)

        # --- Legs & Shoes ---
        s.rect(12, 27, 14, 29, SHADOW, fill=True)
        s.rect(17, 27, 19, 29, SHADOW, fill=True)
        s.rect(11, 29, 14, 30, WD_D, fill=True)
        s.rect(17, 29, 20, 30, WD_D, fill=True)
        s.px(12, 29, WD_M)
        s.px(18, 29, WD_M)

        if not serving:
            # Relaxed arms + wooden spoon peeking in hand
            s.rect(8, 20, 10, 24, CREAM_L, fill=True)
            s.px(8, 24, SK_L)
            s.px(9, 24, SK_L)
            s.rect(21, 20, 23, 24, CREAM_M, fill=True)
            s.px(21, 24, SK_M)
            s.px(22, 24, SK_M)
            # Cute wooden spoon held in right hand
            s.line(23, 23, 26, 19, WD_B)
            s.circle(26, 18, 2, WD_L, fill=True)
            s.px(25, 17, GLD_L)
        else:
            # Cheerful proud arms raised beside the served dish (or holding plate cleanly away from face)
            s.rect(6, 17, 9, 23, CREAM_L, fill=True)
            s.rect(6, 16, 8, 18, SK_L, fill=True)
            s.rect(22, 17, 25, 23, CREAM_M, fill=True)
            s.rect(23, 16, 25, 18, SK_M, fill=True)
            # Twinkle celebration sparks near raised hands
            s.px(4, 14, GLD_L)
            s.px(27, 14, GLD_L)

        apply_selout(s, DARK)

    draw_body(serving=False)
    s.add_frame(copy=False)
    s.use(frame=2)
    draw_body(serving=True)
    s.set_duration(450, frames="all")
    s.tag("idle", 1, 1)
    s.tag("serve", 2, 2)
    frames = [s.composite(1), s.composite(2)]
    s.save_spritesheet(str(ASSETS_DIR / "chef-ellie.png"), scale=1, padding=0)
    s.preview(str(PREVIEWS_DIR / "chef_ellie_preview.png"), scale=6)
    s.save_silhouette(str(PREVIEWS_DIR / "chef_ellie_silhouette.png"), frame=1, scale=6)
    s.stats()
    return s, frames


# ---------------------------------------------------------------------------
# 2. Six Expressive VIP Customers (32x48 tall sprites)
# ---------------------------------------------------------------------------
def build_vip_customers() -> tuple[Sprite, dict[str, Image.Image]]:
    vips_order = [
        "mayor_barnaby",
        "critic_colette",
        "sir_reginald",
        "pop_star_nova",
        "prof_pumpernickel",
        "queen_clementine",
    ]
    s = new_sprite(32, 48)

    def head_base(skin_d: str, skin_m: str, skin_l: str, hy: int = 12) -> None:
        # Neck
        s.rect(14, hy + 10, 17, hy + 12, skin_d, fill=True)
        # Head rounded block
        rrect(s, 10, hy, 21, hy + 10, skin_m, cut=2)
        rrect(s, 10, hy, 19, hy + 9, skin_l, cut=2)
        # Eyes
        s.rect(12, hy + 4, 13, hy + 5, DARK, fill=True)
        s.px(12, hy + 4, CREAM_L)
        s.rect(18, hy + 4, 19, hy + 5, DARK, fill=True)
        s.px(18, hy + 4, CREAM_L)
        # Cheeks & cheerful mouth
        s.px(11, hy + 7, RED_L)
        s.px(20, hy + 7, RED_L)
        s.line(14, hy + 8, 17, hy + 8, RED_M)

    def draw_vip(name: str) -> None:
        if name == "mayor_barnaby":
            # Tall black/slate top hat with gold band
            s.rect(10, 2, 21, 11, DARK, fill=True)
            s.rect(11, 2, 18, 10, SHADOW, fill=True)
            s.line(12, 3, 12, 9, ST_D)
            s.rect(10, 9, 21, 10, GLD_M, fill=True)
            s.line(10, 9, 18, 9, GLD_B)
            # Brim
            s.rect(7, 11, 24, 12, DARK, fill=True)
            s.line(8, 11, 20, 11, ST_D)
            head_base(SK_D, SK_M, SK_L, hy=13)
            # Side hair puffs
            s.rect(9, 14, 10, 18, CREAM_D, fill=True)
            s.rect(21, 14, 22, 18, CREAM_D, fill=True)
            # Grand jaunty white handlebar mustache!
            s.rect(12, 18, 19, 19, CREAM_L, fill=True)
            s.px(11, 18, CREAM_M)
            s.px(10, 17, CREAM_L)
            s.px(20, 18, CREAM_M)
            s.px(21, 17, CREAM_L)
            s.line(12, 19, 19, 19, CREAM_M)
            s.px(15, 18, CREAM_L)
            s.px(16, 18, CREAM_L)
            # Dark suit coat & vest
            s.rect(8, 25, 23, 38, SHADOW, fill=True)
            s.rect(8, 25, 19, 37, ST_D, fill=True)
            # White shirt V + bowtie
            s.polygon([(13, 25), (18, 25), (16, 31)], CREAM_L, fill=True)
            s.rect(14, 25, 17, 26, RED_B, fill=True)
            # Diagonal red mayor sash with gold medal
            s.line(9, 25, 21, 36, RED_B)
            s.line(10, 25, 22, 36, RED_B)
            s.line(9, 26, 20, 36, RED_M)
            s.circle(18, 33, 2, GLD_B, fill=True)
            s.px(17, 32, GLD_L)
            # Arms
            s.rect(6, 26, 8, 35, ST_D, fill=True)
            s.rect(23, 26, 25, 35, SHADOW, fill=True)
            s.rect(6, 35, 8, 36, SK_L, fill=True)
            s.rect(23, 35, 25, 36, SK_M, fill=True)
            # Pants & polished shoes
            s.rect(10, 38, 14, 44, SHADOW, fill=True)
            s.rect(17, 38, 21, 44, SHADOW, fill=True)
            s.rect(9, 44, 14, 46, DARK, fill=True)
            s.rect(17, 44, 22, 46, DARK, fill=True)
            s.px(10, 44, ST_M)
            s.px(18, 44, ST_M)

        elif name == "critic_colette":
            # Crimson French beret tilted
            s.ellipse(8, 6, 23, 13, RED_M, fill=True)
            s.ellipse(9, 6, 20, 11, RED_B, fill=True)
            s.px(11, 7, RED_L)
            s.px(12, 7, RED_L)
            s.rect(15, 4, 16, 6, RED_M, fill=True)
            # Dark bob hair behind head
            s.rect(8, 12, 23, 23, DARK, fill=True)
            s.rect(8, 12, 20, 22, WD_D, fill=True)
            head_base(SK_D, SK_M, SK_L, hy=13)
            # Stylish glasses
            s.rect(11, 16, 14, 19, DARK, fill=False)
            s.rect(17, 16, 20, 19, DARK, fill=False)
            s.line(15, 17, 16, 17, DARK)
            s.px(12, 17, ST_L)
            s.px(18, 17, ST_L)
            # Golden scarf + plum turtleneck coat
            s.rect(9, 25, 22, 39, BRY_D, fill=True)
            s.rect(9, 25, 19, 38, BRY_M, fill=True)
            s.rect(11, 24, 20, 26, GLD_B, fill=True)
            s.line(12, 24, 18, 24, GLD_L)
            s.rect(17, 26, 19, 33, GLD_M, fill=True)
            s.line(17, 26, 17, 32, GLD_B)
            # Arms + tiny golden review notebook on right
            s.rect(7, 26, 9, 34, BRY_M, fill=True)
            s.rect(22, 26, 24, 32, BRY_D, fill=True)
            s.rect(22, 30, 27, 36, GLD_M, fill=True)
            s.rect(23, 31, 26, 35, CREAM_L, fill=True)
            s.px(24, 32, RED_B)
            s.px(24, 34, DARK)
            # Legs & boots
            s.rect(11, 39, 14, 44, SHADOW, fill=True)
            s.rect(17, 39, 20, 44, SHADOW, fill=True)
            s.rect(10, 44, 14, 46, WD_D, fill=True)
            s.rect(17, 44, 21, 46, WD_D, fill=True)

        elif name == "sir_reginald":
            # Royal golden crown
            s.rect(10, 8, 21, 12, GLD_M, fill=True)
            s.rect(10, 8, 19, 11, GLD_B, fill=True)
            s.polygon([(10, 8), (11, 4), (13, 8)], GLD_B, fill=True)
            s.polygon([(14, 8), (16, 3), (18, 8)], GLD_L, fill=True)
            s.polygon([(19, 8), (20, 4), (21, 8)], GLD_B, fill=True)
            s.px(16, 9, RED_B)
            s.px(12, 10, AQUA)
            s.px(19, 10, GRN_B)
            head_base(SK_D, SK_M, SK_L, hy=12)
            # Cheerful brown beard
            s.rect(10, 19, 21, 23, WD_M, fill=True)
            s.rect(11, 20, 20, 24, WD_B, fill=True)
            s.line(14, 20, 17, 20, RED_L)
            # Flowing crimson royal cape with cream trim
            s.polygon([(7, 24), (24, 24), (26, 42), (5, 42)], RED_M, fill=True)
            s.polygon([(7, 24), (18, 24), (16, 42), (5, 42)], RED_B, fill=True)
            s.rect(8, 24, 23, 27, CREAM_L, fill=True)
            s.px(11, 25, DARK)
            s.px(15, 26, DARK)
            s.px(19, 25, DARK)
            # Golden royal cape clasp
            s.rect(14, 24, 17, 25, GLD_B, fill=True)
            s.px(15, 24, GLD_L)
            # Steel doublet & belt
            s.rect(11, 27, 20, 38, ST_D, fill=True)
            s.rect(11, 27, 17, 37, ST_M, fill=True)
            s.rect(11, 33, 20, 35, WD_D, fill=True)
            s.rect(14, 33, 17, 35, GLD_B, fill=True)
            # Boots
            s.rect(11, 39, 14, 44, WD_D, fill=True)
            s.rect(17, 39, 20, 44, WD_D, fill=True)
            s.rect(10, 44, 14, 46, DARK, fill=True)
            s.rect(17, 44, 21, 46, DARK, fill=True)

        elif name == "pop_star_nova":
            # Vivid magenta spiky pop hair
            s.circle(16, 12, 7, BRY_M, fill=True)
            s.polygon([(8, 12), (10, 6), (14, 10)], BRY_L, fill=True)
            s.polygon([(14, 8), (17, 3), (20, 9)], BRY_L, fill=True)
            s.polygon([(19, 10), (24, 6), (24, 14)], BRY_M, fill=True)
            s.rect(8, 14, 10, 23, BRY_M, fill=True)
            s.rect(21, 14, 23, 23, BRY_D, fill=True)
            head_base(SK_D, SK_M, SK_L, hy=13)
            # Golden star sunglasses!
            s.rect(10, 16, 14, 19, GLD_B, fill=True)
            s.rect(17, 16, 21, 19, GLD_B, fill=True)
            s.line(15, 17, 16, 17, GLD_M)
            s.rect(11, 17, 13, 18, DARK, fill=True)
            s.rect(18, 17, 20, 18, DARK, fill=True)
            s.px(11, 17, GLD_L)
            s.px(18, 17, GLD_L)
            # Sparkling pop jacket (aqua + berry)
            s.rect(9, 25, 22, 37, AQUA, fill=True)
            s.rect(12, 25, 19, 37, CREAM_L, fill=True)
            s.rect(12, 29, 19, 33, BRY_L, fill=True)
            s.px(15, 31, GLD_L)
            s.px(16, 30, GLD_B)
            # Skirt / stage pants
            s.rect(9, 36, 22, 40, BRY_M, fill=True)
            s.rect(10, 36, 19, 39, BRY_L, fill=True)
            # Arms + microphone held high!
            s.rect(6, 26, 9, 33, AQUA, fill=True)
            s.rect(22, 24, 25, 30, AQUA, fill=True)
            s.px(24, 23, SK_L)
            s.line(25, 22, 26, 18, ST_D)
            s.circle(26, 17, 2, ST_L, fill=True)
            s.px(27, 17, ST_M)
            # Legs & boots
            s.rect(11, 40, 13, 44, SK_L, fill=True)
            s.rect(18, 40, 20, 44, SK_M, fill=True)
            s.rect(10, 44, 14, 46, BRY_D, fill=True)
            s.rect(17, 44, 21, 46, BRY_D, fill=True)

        elif name == "prof_pumpernickel":
            # Fluffy silver-steel hair tufts
            s.circle(9, 14, 4, ST_B, fill=True)
            s.circle(22, 14, 4, ST_B, fill=True)
            s.circle(10, 13, 2, ST_L, fill=True)
            s.circle(21, 13, 2, ST_L, fill=True)
            s.rect(10, 10, 21, 13, ST_M, fill=True)
            s.rect(11, 10, 19, 11, ST_L, fill=True)
            head_base(WD_M, SK_D, SK_M, hy=12)
            # Big round spectacles
            s.circle(13, 16, 2, DARK, fill=False)
            s.circle(18, 16, 2, DARK, fill=False)
            s.px(12, 15, ST_L)
            s.px(17, 15, ST_L)
            s.line(15, 16, 16, 16, DARK)
            # Emerald bow tie & warm tweed coat
            s.rect(8, 25, 23, 39, WD_M, fill=True)
            s.rect(8, 25, 19, 38, WD_B, fill=True)
            s.rect(12, 25, 19, 35, CREAM_M, fill=True)
            s.rect(13, 25, 18, 27, GRN_B, fill=True)
            s.px(15, 26, GRN_L)
            s.px(16, 26, GRN_L)
            # Tweed buttons & pocket square
            s.px(15, 30, WD_D)
            s.px(15, 33, WD_D)
            s.rect(18, 29, 20, 30, RED_B, fill=True)
            # Arms + magnifying glass!
            s.rect(6, 26, 8, 34, WD_B, fill=True)
            s.rect(23, 26, 25, 33, WD_M, fill=True)
            s.line(25, 31, 26, 27, WD_D)
            s.circle(26, 24, 3, GLD_B, fill=False)
            s.circle(26, 24, 2, AQUA, fill=True)
            s.px(25, 23, CREAM_L)
            # Pants & shoes
            s.rect(11, 39, 14, 44, WD_D, fill=True)
            s.rect(17, 39, 20, 44, WD_D, fill=True)
            s.rect(10, 44, 14, 46, DARK, fill=True)
            s.rect(17, 44, 21, 46, DARK, fill=True)

        elif name == "queen_clementine":
            # Tall golden tiara with ruby & aqua gems
            s.rect(10, 8, 21, 12, GLD_M, fill=True)
            s.polygon([(10, 8), (13, 4), (16, 2), (19, 4), (21, 8)], GLD_B, fill=True)
            s.px(15, 4, GLD_L)
            s.px(16, 5, RED_B)
            s.px(12, 9, AQUA)
            s.px(19, 9, AQUA)
            # Long golden hair
            s.rect(8, 12, 23, 26, GLD_D, fill=True)
            s.rect(8, 12, 20, 25, GLD_M, fill=True)
            s.rect(8, 12, 12, 20, GLD_B, fill=True)
            head_base(SK_D, SK_M, SK_L, hy=12)
            # Grand royal plum & gold ballgown
            s.rect(10, 24, 21, 30, BRY_M, fill=True)
            s.rect(11, 24, 20, 26, CREAM_L, fill=True)
            s.polygon([(10, 30), (21, 30), (26, 45), (5, 45)], BRY_D, fill=True)
            s.polygon([(10, 30), (19, 30), (21, 45), (5, 45)], BRY_M, fill=True)
            # Center gold satin panel
            s.polygon([(14, 27), (17, 27), (19, 45), (12, 45)], GLD_M, fill=True)
            s.polygon([(14, 27), (16, 27), (17, 45), (12, 45)], GLD_B, fill=True)
            s.line(15, 29, 15, 43, GLD_L)
            # Arms + golden royal scepter
            s.rect(7, 25, 10, 31, BRY_M, fill=True)
            s.rect(21, 25, 24, 31, BRY_D, fill=True)
            s.line(25, 36, 25, 18, GLD_M)
            s.circle(25, 17, 2, GLD_B, fill=True)
            s.px(25, 17, RED_B)
            s.px(24, 16, GLD_L)
            # Royal hem
            s.line(5, 45, 26, 45, GLD_B)

        apply_selout(s, DARK)

    out: dict[str, Image.Image] = {}
    for i, name in enumerate(vips_order):
        if i > 0:
            s.add_frame(copy=False)
            s.use(frame=i + 1)
        draw_vip(name)
        img = s.composite(i + 1)
        out[name] = img
        save_nearest(img, PREVIEWS_DIR / f"vip_{name}_4x.png", scale=4)

    s.set_duration(500, frames="all")
    s.save_spritesheet(str(ASSETS_DIR / "vip-customers.png"), scale=1, padding=0)
    s.preview(str(PREVIEWS_DIR / "vip_customers_preview.png"), scale=4, cols=6)
    s.stats()
    return s, out


# ---------------------------------------------------------------------------
# 3. Cookware, Ingredients, Decoys & Finished Dishes (24x24 icons)
# ---------------------------------------------------------------------------
ITEM_ORDER = [
    # Cupboards — Cookware & Plates
    ("frying_pan", "cupboards", False),
    ("soup_pot", "cupboards", False),
    ("mixing_bowl", "cupboards", False),
    ("dinner_plate", "cupboards", False),
    ("soup_bowl", "cupboards", False),
    ("dessert_plate", "cupboards", False),
    ("teapot", "cupboards", True),
    ("coffee_mug", "cupboards", True),
    # Fridges — Cold & Fresh
    ("butter", "fridges", False),
    ("eggs", "fridges", False),
    ("cheese", "fridges", False),
    ("milk", "fridges", False),
    ("beef_patty", "fridges", False),
    ("fresh_fish", "fridges", False),
    ("lettuce_tomato", "fridges", False),
    ("strawberries", "fridges", False),
    ("whipped_cream", "fridges", False),
    ("prime_steak", "fridges", False),
    ("pickle_jar", "fridges", True),
    ("fizzy_soda", "fridges", True),
    # Pantry — Dry Goods & Sauces
    ("toast_bread", "pantry", False),
    ("pasta", "pantry", False),
    ("tomato_sauce", "pantry", False),
    ("burger_bun", "pantry", False),
    ("flour", "pantry", False),
    ("herbs_spices", "pantry", False),
    ("chocolate", "pantry", False),
    ("hot_chili", "pantry", True),
    ("honey_jar", "pantry", True),
    ("pizza_dough", "pantry", False),
    ("rice", "pantry", False),
    ("taco_shells", "pantry", False),
    # 6 Finished Hero Dishes
    ("dish_egg_toast", "dish", False),
    ("dish_tomato_pasta", "dish", False),
    ("dish_cheeseburger", "dish", False),
    ("dish_berry_pancakes", "dish", False),
    ("dish_fish_chowder", "dish", False),
    ("dish_chocolate_tart", "dish", False),
    # 4 Boss Signature Dishes
    ("dish_volcano_steak", "dish", False),
    ("dish_pirate_feast", "dish", False),
    ("dish_meteor_burger", "dish", False),
    ("dish_dragon_banquet", "dish", False),
    # 6 Bonus Special Dishes
    ("dish_honey_waffles", "dish", False),
    ("dish_margherita_pizza", "dish", False),
    ("dish_fiesta_tacos", "dish", False),
    ("dish_berry_sundae", "dish", False),
    ("dish_fried_rice", "dish", False),
    ("dish_honey_salmon", "dish", False),
]


def draw_icon(s: Sprite, name: str) -> None:
    if name == "frying_pan":
        # Long wooden/dark handle
        s.line(15, 13, 21, 19, WD_D)
        s.line(15, 12, 21, 18, WD_M)
        s.line(16, 12, 20, 16, WD_B)
        # Cast-iron pan body
        s.circle(10, 11, 7, ST_D, fill=True)
        s.circle(10, 10, 6, SHADOW, fill=True)
        s.circle(10, 10, 5, ST_D, fill=True)
        # Steel rim glint
        s.line(5, 7, 9, 5, ST_L)
        s.px(7, 8, ST_M)
        s.px(8, 8, ST_M)

    elif name == "soup_pot":
        # Side handles
        s.rect(2, 11, 4, 13, ST_M, fill=True)
        s.rect(19, 11, 21, 13, ST_M, fill=True)
        # Pot cylinder
        rrect(s, 4, 9, 19, 19, ST_M, cut=1)
        rrect(s, 4, 9, 16, 18, ST_B, cut=1)
        s.line(6, 10, 6, 17, ST_L)
        # Lid slightly lifted silhouette
        s.rect(3, 7, 20, 9, ST_B, fill=True)
        s.line(4, 7, 17, 7, ST_L)
        s.rect(10, 4, 13, 6, GLD_B, fill=True)
        s.px(11, 4, GLD_L)

    elif name == "mixing_bowl":
        s.ellipse(3, 9, 20, 20, ST_M, fill=True)
        s.ellipse(3, 9, 18, 18, ST_B, fill=True)
        s.rect(3, 7, 20, 12, ST_L, fill=True)
        s.ellipse(4, 6, 19, 10, CREAM_D, fill=True)
        s.ellipse(5, 7, 18, 9, SHADOW, fill=True)
        s.line(5, 13, 7, 16, ST_L)

    elif name == "dinner_plate":
        s.ellipse(2, 6, 21, 18, CREAM_D, fill=True)
        s.ellipse(2, 5, 20, 17, CREAM_L, fill=True)
        s.ellipse(5, 8, 17, 14, CREAM_M, fill=False)
        s.line(6, 7, 11, 6, CREAM_L)
        # Little emerald rim trim
        s.ellipse(3, 6, 19, 16, GRN_B, fill=False)

    elif name == "soup_bowl":
        s.ellipse(3, 10, 20, 19, RED_M, fill=True)
        s.ellipse(3, 10, 18, 18, RED_B, fill=True)
        s.ellipse(3, 6, 20, 12, CREAM_L, fill=True)
        s.ellipse(5, 7, 18, 11, CREAM_D, fill=True)
        s.px(6, 14, RED_L)
        s.px(7, 15, RED_L)

    elif name == "dessert_plate":
        s.ellipse(3, 7, 20, 17, CREAM_D, fill=True)
        s.ellipse(3, 6, 19, 16, CREAM_L, fill=True)
        s.ellipse(4, 7, 18, 15, GLD_B, fill=False)
        s.ellipse(6, 9, 16, 13, CREAM_M, fill=False)
        s.px(11, 6, GLD_L)

    elif name == "teapot":
        # Spout & handle
        s.line(3, 12, 6, 10, BRY_M)
        s.line(3, 13, 6, 12, BRY_L)
        s.rect(17, 9, 20, 15, BRY_M, fill=False)
        # Pot belly
        s.circle(12, 13, 6, BRY_M, fill=True)
        s.circle(11, 12, 5, BRY_L, fill=True)
        s.rect(10, 5, 13, 7, GLD_B, fill=True)
        s.px(9, 10, CREAM_L)

    elif name == "coffee_mug":
        s.rect(15, 9, 19, 16, CREAM_D, fill=False)
        rrect(s, 5, 6, 15, 19, AQUA, cut=1)
        rrect(s, 5, 6, 12, 18, ST_L, cut=1)
        s.ellipse(6, 6, 14, 9, WD_D, fill=True)
        s.px(7, 11, CREAM_L)
        s.line(8, 11, 8, 16, CREAM_L)

    elif name == "butter":
        # Wrapper plate
        s.rect(3, 14, 20, 18, CREAM_D, fill=True)
        s.line(4, 14, 19, 14, CREAM_L)
        # Butter stick isometric block
        s.polygon([(5, 11), (14, 7), (19, 10), (10, 14)], GLD_L, fill=True)
        s.polygon([(5, 11), (10, 14), (10, 17), (5, 14)], GLD_B, fill=True)
        s.polygon([(10, 14), (19, 10), (19, 13), (10, 17)], GLD_M, fill=True)

    elif name == "eggs":
        # Carton base
        s.rect(3, 13, 20, 19, WD_L, fill=True)
        s.line(3, 19, 20, 19, WD_B)
        # 2 crisp eggs
        s.ellipse(5, 6, 12, 15, CREAM_D, fill=True)
        s.ellipse(5, 5, 11, 14, CREAM_L, fill=True)
        s.ellipse(11, 7, 18, 16, CREAM_D, fill=True)
        s.ellipse(11, 6, 17, 15, CREAM_M, fill=True)
        s.ellipse(11, 6, 16, 13, CREAM_L, fill=True)

    elif name == "cheese":
        # Classic wedge
        s.polygon([(4, 16), (4, 11), (14, 5), (20, 10), (20, 16)], GLD_M, fill=True)
        s.polygon([(4, 11), (14, 5), (20, 10), (10, 10)], GLD_L, fill=True)
        s.rect(4, 11, 20, 16, GLD_B, fill=True)
        # Holes
        s.circle(9, 13, 1, GLD_D, fill=True)
        s.circle(15, 12, 1, GLD_M, fill=True)
        s.px(13, 15, GLD_D)

    elif name == "milk":
        # Tall carton
        s.rect(6, 7, 17, 20, ST_B, fill=True)
        s.rect(6, 7, 13, 20, CREAM_L, fill=True)
        # Gable top
        s.polygon([(6, 7), (10, 3), (14, 7)], CREAM_L, fill=True)
        s.polygon([(14, 7), (10, 3), (17, 7)], ST_L, fill=True)
        s.rect(8, 12, 15, 16, AQUA, fill=True)
        s.line(8, 13, 12, 13, CREAM_L)

    elif name == "beef_patty":
        s.ellipse(3, 10, 20, 18, WD_D, fill=True)
        s.ellipse(3, 7, 20, 15, RED_M, fill=True)
        s.ellipse(4, 7, 19, 13, RED_B, fill=True)
        # Sear stripes
        s.line(6, 9, 9, 12, WD_D)
        s.line(11, 8, 14, 12, WD_D)
        s.line(15, 9, 17, 11, WD_D)
        s.px(7, 8, RED_L)

    elif name == "fresh_fish":
        # Tail
        s.polygon([(16, 12), (21, 7), (21, 17)], ST_M, fill=True)
        # Body
        s.ellipse(3, 7, 18, 17, ST_B, fill=True)
        s.ellipse(4, 7, 17, 13, AQUA, fill=True)
        s.line(6, 8, 14, 8, ST_L)
        s.circle(7, 11, 1, DARK, fill=True)
        s.px(7, 10, CREAM_L)
        # Scales
        s.px(11, 12, ST_L)
        s.px(14, 11, ST_L)

    elif name == "lettuce_tomato":
        # Frilly lettuce base
        s.circle(8, 14, 4, GRN_M, fill=True)
        s.circle(13, 15, 4, GRN_B, fill=True)
        s.circle(16, 13, 3, GRN_B, fill=True)
        s.px(7, 12, GRN_L)
        s.px(11, 13, GRN_L)
        # Juicy tomato on top-right
        s.circle(14, 10, 4, RED_M, fill=True)
        s.circle(13, 9, 3, RED_B, fill=True)
        s.px(12, 8, RED_L)
        s.rect(13, 5, 14, 6, GRN_B, fill=True)

    elif name == "strawberries":
        for bx, by in [(8, 12), (15, 13)]:
            s.polygon([(bx - 4, by - 2), (bx + 4, by - 2), (bx, by + 6)], RED_M, fill=True)
            s.polygon([(bx - 3, by - 2), (bx + 2, by - 2), (bx - 1, by + 5)], RED_B, fill=True)
            s.px(bx - 1, by, GLD_L)
            s.px(bx + 1, by + 2, GLD_L)
            s.px(bx - 2, by - 1, RED_L)
            # Leaf cap
            s.rect(bx - 2, by - 4, bx + 2, by - 3, GRN_B, fill=True)
            s.px(bx, by - 5, GRN_L)

    elif name == "whipped_cream":
        s.rect(7, 15, 16, 20, ST_B, fill=True)
        s.line(7, 15, 12, 15, CREAM_L)
        # Big fluffy swirl
        s.ellipse(4, 12, 19, 17, CREAM_D, fill=True)
        s.ellipse(4, 11, 18, 16, CREAM_L, fill=True)
        s.ellipse(6, 8, 17, 13, CREAM_L, fill=True)
        s.ellipse(8, 5, 14, 9, CREAM_L, fill=True)
        s.px(10, 4, CREAM_L)
        s.line(7, 13, 15, 13, CREAM_M)

    elif name == "pickle_jar":
        s.rect(6, 4, 17, 7, GLD_B, fill=True)
        rrect(s, 5, 7, 18, 20, GRN_D, cut=1)
        rrect(s, 6, 8, 17, 19, GRN_M, cut=1)
        s.rect(8, 10, 10, 17, GRN_B, fill=True)
        s.rect(12, 9, 15, 18, GRN_L, fill=True)
        s.line(7, 9, 7, 17, CREAM_L)

    elif name == "fizzy_soda":
        rrect(s, 7, 5, 16, 20, RED_B, cut=1)
        s.rect(7, 5, 16, 7, ST_L, fill=True)
        s.rect(7, 18, 16, 20, ST_M, fill=True)
        s.line(8, 11, 15, 11, CREAM_L)
        s.line(8, 12, 15, 12, AQUA)
        s.px(9, 8, RED_L)
        s.px(9, 9, RED_L)

    elif name == "toast_bread":
        # Loaf crust rounded top
        s.circle(8, 8, 4, GLD_D, fill=True)
        s.circle(15, 8, 4, GLD_D, fill=True)
        s.rect(5, 8, 18, 19, GLD_D, fill=True)
        # Soft toasted interior
        s.circle(8, 9, 3, GLD_B, fill=True)
        s.circle(15, 9, 3, GLD_B, fill=True)
        s.rect(6, 9, 17, 18, GLD_B, fill=True)
        s.rect(7, 10, 15, 17, GLD_L, fill=True)
        s.px(13, 12, GLD_M)

    elif name == "pasta":
        # Cardboard box
        rrect(s, 6, 4, 17, 20, GLD_M, cut=1)
        s.rect(6, 4, 13, 20, GLD_B, fill=True)
        # Window showing golden spaghetti strands
        s.rect(8, 8, 15, 16, WD_M, fill=True)
        for sx in (9, 11, 13, 15):
            s.line(sx, 9, sx, 15, GLD_L)
        s.rect(8, 5, 15, 7, RED_B, fill=True)

    elif name == "tomato_sauce":
        s.rect(9, 3, 14, 5, GLD_M, fill=True)
        rrect(s, 6, 6, 17, 20, RED_M, cut=1)
        rrect(s, 6, 6, 14, 19, RED_B, cut=1)
        # Cream label with tiny tomato dot
        s.rect(6, 11, 17, 16, CREAM_L, fill=True)
        s.circle(11, 13, 2, RED_B, fill=True)
        s.line(8, 7, 8, 10, RED_L)

    elif name == "burger_bun":
        # Bottom bun
        s.rect(4, 15, 19, 19, GLD_D, fill=True)
        s.rect(4, 15, 17, 17, GLD_M, fill=True)
        # Top sesame dome
        s.ellipse(3, 5, 20, 16, GLD_M, fill=True)
        s.ellipse(4, 5, 18, 13, GLD_B, fill=True)
        s.px(8, 8, CREAM_L)
        s.px(12, 7, CREAM_L)
        s.px(15, 9, CREAM_L)
        s.px(10, 10, CREAM_L)

    elif name == "flour":
        # Plump tied sack
        s.ellipse(5, 8, 18, 20, CREAM_D, fill=True)
        s.ellipse(5, 7, 16, 19, CREAM_L, fill=True)
        s.polygon([(8, 4), (15, 4), (13, 8), (10, 8)], CREAM_M, fill=True)
        s.line(9, 8, 14, 8, RED_B)
        # Tiny wheat mark
        s.line(11, 12, 11, 16, GLD_M)
        s.px(10, 13, GLD_B)
        s.px(12, 14, GLD_B)

    elif name == "herbs_spices":
        s.rect(8, 5, 15, 7, WD_B, fill=True)
        rrect(s, 6, 8, 17, 19, CREAM_M, cut=1)
        s.rect(7, 11, 16, 18, GRN_M, fill=True)
        s.rect(7, 11, 13, 17, GRN_B, fill=True)
        s.px(9, 13, GRN_L)
        s.px(13, 14, GLD_L)
        s.line(7, 9, 7, 11, CREAM_L)

    elif name == "chocolate":
        # Scored chocolate bar
        s.rect(5, 5, 18, 19, WD_D, fill=True)
        for ry in (6, 11, 16):
            for rx in (6, 12):
                s.rect(rx, ry, rx + 4, ry + 3, WD_M, fill=True)
                s.line(rx, ry, rx + 3, ry, WD_B)
        # Diagonal wrapper corner
        s.polygon([(5, 14), (19, 14), (19, 19), (5, 19)], RED_B, fill=True)
        s.line(6, 15, 16, 15, GLD_B)

    elif name == "hot_chili":
        s.line(16, 5, 18, 7, GRN_B)
        s.polygon([(15, 6), (17, 8), (11, 17), (5, 19), (8, 13)], RED_M, fill=True)
        s.polygon([(14, 7), (15, 9), (10, 15), (7, 17)], RED_B, fill=True)
        s.px(12, 9, RED_L)

    elif name == "honey_jar":
        s.rect(8, 4, 15, 6, CREAM_L, fill=True)
        s.line(7, 7, 16, 7, RED_B)
        s.ellipse(5, 7, 18, 20, GLD_M, fill=True)
        s.ellipse(6, 8, 16, 18, GLD_B, fill=True)
        # Cream honey label band
        s.rect(6, 12, 17, 16, CREAM_L, fill=True)
        s.line(8, 14, 15, 14, WD_B)
        s.px(11, 13, GLD_B)
        s.px(12, 13, GLD_B)
        s.px(8, 9, GLD_L)
        s.px(8, 10, GLD_L)

    # --- 6 Finished Hero Plated Dishes ---
    elif name == "dish_egg_toast":
        s.ellipse(2, 10, 21, 20, CREAM_D, fill=True)
        s.ellipse(2, 9, 20, 19, CREAM_L, fill=True)
        s.ellipse(3, 10, 19, 18, GRN_B, fill=False)
        # Golden toast slice
        s.rect(4, 7, 12, 15, GLD_D, fill=True)
        s.rect(5, 8, 11, 14, GLD_B, fill=True)
        s.line(6, 9, 9, 9, GLD_L)
        # Sunny side up egg
        s.ellipse(10, 9, 19, 16, CREAM_L, fill=True)
        s.circle(14, 12, 2, GLD_B, fill=True)
        s.px(13, 11, GLD_L)
        s.px(14, 11, GLD_L)
        # Tiny parsley leaf & soft steam
        s.px(7, 12, GRN_B)
        s.px(11, 4, ST_L)
        s.px(15, 5, CREAM_L)

    elif name == "dish_tomato_pasta":
        s.ellipse(2, 10, 21, 20, RED_M, fill=True)
        s.ellipse(2, 9, 20, 17, CREAM_L, fill=True)
        # Golden noodles mound
        s.ellipse(5, 7, 18, 15, GLD_B, fill=True)
        s.line(6, 11, 16, 11, GLD_M)
        s.line(7, 9, 15, 9, GLD_L)
        # Rich tomato sauce & cheese & basil
        s.ellipse(8, 7, 15, 11, RED_B, fill=True)
        s.px(10, 8, GLD_L)
        s.px(13, 9, GLD_L)
        s.rect(11, 5, 13, 6, GRN_B, fill=True)

    elif name == "dish_cheeseburger":
        s.ellipse(2, 12, 21, 20, CREAM_D, fill=True)
        s.ellipse(2, 11, 20, 19, CREAM_L, fill=True)
        # Bottom bun, patty, cheese, tomato, lettuce, top bun
        s.rect(5, 15, 18, 17, GLD_M, fill=True)
        s.rect(5, 13, 18, 15, WD_D, fill=True)
        s.rect(5, 12, 18, 13, GLD_B, fill=True)
        s.px(8, 14, GLD_B)
        s.rect(5, 11, 18, 12, GRN_B, fill=True)
        s.rect(6, 10, 17, 11, RED_B, fill=True)
        s.ellipse(5, 5, 18, 12, GLD_B, fill=True)
        s.px(9, 7, CREAM_L)
        s.px(13, 6, CREAM_L)
        s.px(15, 8, CREAM_L)

    elif name == "dish_berry_pancakes":
        s.ellipse(2, 13, 21, 20, CREAM_D, fill=True)
        s.ellipse(2, 12, 20, 19, CREAM_L, fill=True)
        # Three stacked golden pancakes
        for py in (13, 10, 7):
            s.ellipse(5, py, 18, py + 4, GLD_D, fill=True)
            s.ellipse(5, py - 1, 18, py + 3, GLD_B, fill=True)
            s.line(7, py, 15, py, GLD_L)
        # Maple drizzle & strawberries
        s.px(10, 8, WD_M)
        s.px(11, 9, WD_M)
        s.circle(9, 6, 2, RED_B, fill=True)
        s.circle(14, 6, 2, RED_B, fill=True)
        s.px(11, 4, GRN_B)

    elif name == "dish_fish_chowder":
        s.ellipse(2, 10, 21, 20, ST_M, fill=True)
        s.ellipse(2, 9, 20, 16, CREAM_L, fill=True)
        s.ellipse(4, 8, 19, 14, CREAM_M, fill=True)
        s.ellipse(5, 8, 18, 13, GLD_L, fill=True)
        # Golden butter pool & fish chunks & herbs
        s.circle(10, 10, 2, CREAM_L, fill=True)
        s.px(14, 10, AQUA)
        s.px(8, 11, GRN_B)
        s.px(13, 12, GRN_B)
        s.px(11, 4, ST_L)

    elif name == "dish_chocolate_tart":
        s.ellipse(2, 13, 21, 20, CREAM_D, fill=True)
        s.ellipse(2, 12, 20, 19, CREAM_L, fill=True)
        # Golden tart crust & chocolate ganache
        s.ellipse(4, 9, 19, 17, GLD_M, fill=True)
        s.ellipse(5, 8, 18, 14, WD_D, fill=True)
        s.ellipse(6, 9, 17, 13, WD_M, fill=True)
        # Cream rosettes & ruby berry crown
        s.circle(8, 8, 2, CREAM_L, fill=True)
        s.circle(15, 8, 2, CREAM_L, fill=True)
        s.circle(11, 6, 2, RED_B, fill=True)
        s.px(11, 3, GLD_L)

    elif name == "prime_steak":
        # Thick marbled ribeye cut on subtle bone rim
        s.ellipse(3, 8, 20, 19, RED_D, fill=True)
        s.ellipse(3, 6, 20, 16, RED_M, fill=True)
        s.ellipse(4, 7, 19, 14, RED_B, fill=True)
        # Cream fat marbling & T-bone accent
        s.line(7, 8, 12, 12, CREAM_L)
        s.line(12, 12, 17, 9, CREAM_L)
        s.circle(11, 11, 1, CREAM_L, fill=True)
        s.px(6, 9, RED_L)
        s.px(15, 8, RED_L)

    elif name == "dish_volcano_steak":
        # Ceramic dinner plate with sizzling seared steak, butter pat & red chili spark!
        s.ellipse(2, 11, 21, 20, CREAM_D, fill=True)
        s.ellipse(2, 10, 20, 19, CREAM_L, fill=True)
        s.ellipse(3, 11, 19, 18, RED_B, fill=False)
        s.ellipse(5, 8, 18, 16, WD_D, fill=True)
        s.ellipse(5, 7, 17, 14, WD_M, fill=True)
        # Sear marks & melting golden herb butter
        s.line(7, 9, 10, 13, DARK)
        s.line(12, 8, 15, 12, DARK)
        s.rect(9, 9, 13, 11, GLD_B, fill=True)
        s.px(10, 9, GLD_L)
        # Fiery red chili & herb garnish
        s.line(15, 6, 18, 9, RED_B)
        s.px(17, 5, GRN_B)
        s.px(10, 4, GLD_L)
        s.px(13, 5, RED_L)

    elif name == "dish_pirate_feast":
        # Deep sea-captain bowl overflowing with golden fish, pasta & melted cheese
        s.ellipse(2, 10, 21, 20, ST_D, fill=True)
        s.ellipse(2, 9, 20, 16, ST_L, fill=True)
        s.ellipse(4, 8, 19, 14, RED_B, fill=True)
        # Golden spaghetti & crisp fish fillet
        s.line(6, 10, 16, 10, GLD_B)
        s.line(7, 12, 15, 12, GLD_M)
        s.polygon([(6, 8), (14, 6), (17, 10), (9, 11)], AQUA, fill=True)
        s.line(8, 7, 13, 7, ST_L)
        s.px(10, 10, GLD_L)
        s.rect(14, 5, 16, 6, GRN_B, fill=True)
        s.px(7, 5, CREAM_L)

    elif name == "dish_meteor_burger":
        # Tall double-stack galactic burger topped with sunny egg & golden spark!
        s.ellipse(2, 14, 21, 21, ST_M, fill=True)
        s.ellipse(2, 13, 20, 20, CREAM_L, fill=True)
        s.rect(5, 16, 18, 18, GLD_M, fill=True)  # bottom bun
        s.rect(5, 14, 18, 16, WD_D, fill=True)   # patty 1
        s.rect(5, 13, 18, 14, GLD_B, fill=True)  # cheese 1
        s.rect(5, 11, 18, 13, WD_D, fill=True)   # patty 2
        s.rect(5, 10, 18, 11, GRN_B, fill=True)  # lettuce
        s.rect(6, 9, 17, 10, RED_B, fill=True)   # tomato
        s.ellipse(5, 4, 18, 10, GLD_B, fill=True)# top bun
        # Star egg topper / meteor glow!
        s.circle(11, 4, 2, CREAM_L, fill=True)
        s.px(11, 4, GLD_B)
        s.px(17, 5, AQUA)
        s.px(5, 5, GLD_L)

    elif name == "dish_dragon_banquet":
        # Grand royal chocolate-berry-honey tart topped with a tiny golden crown!
        s.ellipse(2, 14, 21, 21, GLD_M, fill=True)
        s.ellipse(2, 13, 20, 20, CREAM_L, fill=True)
        s.ellipse(4, 10, 19, 18, GLD_B, fill=True)
        s.ellipse(5, 9, 18, 15, WD_D, fill=True)
        s.ellipse(6, 10, 17, 14, WD_M, fill=True)
        # Cream & golden honey drizzle + ruby berries
        s.circle(7, 9, 2, CREAM_L, fill=True)
        s.circle(16, 9, 2, CREAM_L, fill=True)
        s.circle(9, 11, 1, RED_B, fill=True)
        s.circle(14, 11, 1, RED_B, fill=True)
        # Tiny golden crown on top!
        s.rect(9, 5, 14, 8, GLD_B, fill=True)
        s.px(9, 4, GLD_L)
        s.px(11, 3, GLD_L)
        s.px(12, 3, GLD_L)
        s.px(14, 4, GLD_L)
        s.px(11, 6, RED_B)
        s.px(13, 6, AQUA)

    elif name == "pizza_dough":
        # Fluffy round golden pizza dough ball dusted with flour
        s.ellipse(3, 12, 20, 20, CREAM_D, fill=True)
        s.ellipse(4, 8, 19, 18, GLD_L, fill=True)
        s.ellipse(5, 7, 18, 16, CREAM_L, fill=True)
        s.ellipse(7, 9, 16, 14, CREAM_M, fill=False)
        s.px(9, 10, CREAM_L)
        s.px(14, 11, CREAM_L)
        s.px(12, 13, CREAM_D)

    elif name == "rice":
        # Cozy pantry sack of fluffy white jasmine rice
        rrect(s, 5, 7, 18, 20, CREAM_D, cut=2)
        rrect(s, 6, 8, 17, 19, CREAM_L, cut=2)
        s.rect(6, 11, 17, 14, RED_B, fill=True)
        s.rect(7, 12, 16, 13, RED_L, fill=True)
        s.line(8, 6, 15, 6, GLD_B)
        s.rect(10, 4, 13, 7, CREAM_M, fill=True)
        s.px(9, 16, CREAM_D)
        s.px(13, 17, CREAM_D)
        s.px(11, 15, CREAM_M)

    elif name == "taco_shells":
        # Two crisp folded golden corn taco shells
        s.polygon([(3, 17), (7, 8), (15, 8), (18, 17)], GLD_M, fill=True)
        s.polygon([(4, 16), (8, 9), (14, 9), (16, 16)], GLD_B, fill=True)
        s.polygon([(8, 18), (12, 9), (19, 10), (21, 18)], GLD_M, fill=True)
        s.polygon([(9, 17), (13, 10), (18, 11), (19, 17)], GLD_L, fill=True)
        s.px(11, 14, GLD_D)
        s.px(15, 13, GLD_M)
        s.px(7, 13, GLD_D)

    elif name == "dish_honey_waffles":
        # Golden waffle stack on dessert plate with melting butter & honey drizzle
        s.ellipse(2, 14, 21, 21, CREAM_D, fill=True)
        s.ellipse(2, 13, 20, 20, CREAM_L, fill=True)
        rrect(s, 5, 11, 18, 18, GLD_M, cut=2)
        rrect(s, 5, 7, 18, 14, GLD_B, cut=2)
        # Crispy waffle grid
        for gx in (8, 11, 14):
            s.line(gx, 8, gx, 13, GLD_D)
        for gy in (9, 12):
            s.line(6, gy, 17, gy, GLD_D)
        # Honey sheen + butter pat on top
        s.line(8, 14, 8, 16, GLD_L)
        s.line(15, 13, 15, 16, GLD_L)
        s.rect(9, 6, 14, 8, CREAM_L, fill=True)
        s.rect(10, 6, 13, 8, GLD_L, fill=True)

    elif name == "dish_margherita_pizza":
        # Fresh-baked pizza with golden crust, red tomato sauce, melted cheese & basil
        s.ellipse(2, 10, 21, 20, WD_D, fill=True)
        s.ellipse(2, 8, 21, 18, GLD_M, fill=True)
        s.ellipse(3, 9, 20, 17, GLD_B, fill=True)
        s.ellipse(5, 10, 18, 16, RED_B, fill=True)
        # Melted mozzarella dollops
        s.circle(8, 12, 2, CREAM_L, fill=True)
        s.circle(14, 11, 2, CREAM_L, fill=True)
        s.circle(11, 14, 2, CREAM_L, fill=True)
        # Fresh basil leaves
        s.rect(10, 11, 12, 12, GRN_B, fill=True)
        s.px(7, 14, GRN_B)
        s.px(15, 13, GRN_L)
        s.px(12, 6, GLD_L)

    elif name == "dish_fiesta_tacos":
        # Trio-style crunchy fiesta tacos on dinner plate with lettuce, tomato & cheese
        s.ellipse(2, 14, 21, 21, CREAM_D, fill=True)
        s.ellipse(2, 13, 20, 20, CREAM_L, fill=True)
        # Taco 1 (left)
        s.polygon([(4, 16), (6, 9), (12, 9), (14, 16)], GLD_B, fill=True)
        s.line(6, 10, 11, 10, GRN_B)
        s.px(7, 9, RED_B)
        s.px(10, 9, GLD_L)
        # Taco 2 (front right)
        s.polygon([(9, 17), (11, 10), (18, 10), (20, 17)], GLD_L, fill=True)
        s.line(11, 11, 17, 11, GRN_B)
        s.px(13, 10, RED_B)
        s.px(16, 10, GLD_B)
        s.px(15, 14, GLD_M)
        s.px(8, 14, GLD_M)

    elif name == "dish_berry_sundae":
        # Sparkly berry-chocolate sundae topped with whipped cream & strawberry
        s.ellipse(4, 18, 19, 21, ST_M, fill=True)
        s.polygon([(6, 13), (17, 13), (14, 19), (9, 19)], CREAM_L, fill=True)
        s.ellipse(5, 9, 18, 14, WD_M, fill=True)  # chocolate scoop
        s.ellipse(7, 7, 16, 12, BRY_L, fill=True)  # berry scoop
        s.circle(11, 7, 3, CREAM_L, fill=True)  # whipped cream
        s.circle(11, 4, 2, RED_B, fill=True)    # strawberry on top
        s.px(11, 3, GRN_B)
        s.px(17, 7, GLD_L)
        s.px(5, 8, AQUA)

    elif name == "dish_fried_rice":
        # Steaming cozy soup bowl of golden egg fried rice with green herbs
        s.ellipse(3, 12, 20, 20, ST_D, fill=True)
        s.ellipse(3, 11, 20, 18, ST_L, fill=True)
        s.ellipse(4, 9, 19, 15, GLD_L, fill=True)
        s.ellipse(5, 10, 18, 14, GLD_B, fill=True)
        # Rice grains, scrambled egg bits & green onion flecks
        s.px(7, 11, CREAM_L)
        s.px(10, 10, CREAM_L)
        s.px(14, 11, CREAM_L)
        s.px(12, 13, CREAM_L)
        s.px(8, 13, GLD_M)
        s.px(15, 12, GRN_B)
        s.px(9, 12, GRN_B)
        s.px(12, 9, GRN_L)
        s.px(13, 6, CREAM_L)  # steam
        s.px(9, 5, ST_L)

    elif name == "dish_honey_salmon":
        # Seared salmon fillet glazed in golden honey with fresh garden greens
        s.ellipse(2, 12, 21, 20, CREAM_D, fill=True)
        s.ellipse(2, 11, 20, 19, CREAM_L, fill=True)
        s.ellipse(3, 12, 19, 18, GRN_B, fill=True)
        s.ellipse(5, 8, 18, 16, RED_M, fill=True)
        s.ellipse(6, 7, 17, 14, RED_L, fill=True)
        # Crispy grill stripes & honey gloss
        s.line(8, 8, 10, 13, WD_D)
        s.line(12, 8, 14, 13, WD_D)
        s.line(7, 9, 15, 9, GLD_L)
        s.circle(16, 12, 2, GRN_L, fill=True)
        s.px(12, 5, GLD_L)

    apply_selout(s, DARK)


def build_items_atlas() -> dict[str, Image.Image]:
    s = new_sprite(24, 24)
    out: dict[str, Image.Image] = {}
    for i, (name, _cat, _decoy) in enumerate(ITEM_ORDER):
        if i > 0:
            s.add_frame(copy=False)
            s.use(frame=i + 1)
        draw_icon(s, name)
        img = s.composite(i + 1)
        out[name] = img
        save_nearest(img, PREVIEWS_DIR / f"item_{name}_3x.png", scale=3)

    s.save_spritesheet(str(ASSETS_DIR / "items-atlas.png"), scale=1, padding=0)
    s.preview(str(PREVIEWS_DIR / "items_atlas_preview.png"), scale=3, cols=7)
    s.stats()
    return out


# ---------------------------------------------------------------------------
# 4. Three 384x224 Single-Screen Restaurant Scenes (24x14 tiles of 16x16)
#    Strictly matches /home/mactzu/Work/Ellie's Game base layout.jpg
# ---------------------------------------------------------------------------
W, H = 384, 224


def build_scene_base(cooking_active: bool = False, serving_active: bool = False) -> Image.Image:
    s = new_sprite(W, H)

    # ---- Outer warm floor / wall surround ----
    s.rect(0, 0, W - 1, H - 1, WD_D, fill=True)

    # ---- RIGHT ROOM: VIP Dining & Counter Floor (honey wood planks) ----
    s.rect(198, 22, 374, 212, WD_B, fill=True)
    for y in range(24, 212, 12):
        s.line(198, y, 374, y, WD_M)
        # Subtle plank highlights & vertical staggered joints
        s.line(198, y + 1, 374, y + 1, WD_L)
        offset = ((y // 12) % 2) * 20
        for x in range(208 + offset, 372, 40):
            s.line(x, y, x, min(y + 11, 212), WD_M)

    # Dining back wall (cream wainscoting + framed food pictures)
    s.rect(198, 10, 374, 38, CREAM_M, fill=True)
    s.line(198, 38, 374, 38, WD_D)
    s.rect(198, 39, 374, 48, WD_M, fill=True)
    s.line(198, 39, 374, 39, WD_L)
    s.line(198, 48, 374, 48, DARK)
    # Framed picture 1 & 2 on dining wall
    for fx, acc in [(226, RED_B), (318, GRN_B)]:
        s.rect(fx, 16, fx + 24, 33, WD_D, fill=True)
        s.rect(fx + 2, 18, fx + 22, 31, CREAM_L, fill=True)
        s.circle(fx + 12, 25, 4, acc, fill=True)
        s.px(fx + 11, 24, GLD_L)
    # Cozy wall sconce lamp in center-right
    s.rect(282, 16, 290, 26, GLD_M, fill=True)
    s.rect(283, 17, 289, 23, GLD_L, fill=True)
    s.line(282, 26, 290, 26, WD_D)

    # Royal Berry & Gold VIP runner rug
    s.rect(206, 86, 366, 150, BRY_D, fill=True)
    s.rect(209, 89, 363, 147, BRY_M, fill=True)
    s.rect(212, 92, 360, 144, GLD_M, fill=False)
    # Decorative corner diamonds
    for rx, ry in [(216, 96), (356, 96), (216, 140), (356, 140)]:
        s.circle(rx, ry, 2, GLD_B, fill=True)

    # Potted plant in top-right & bottom-right corners for restaurant coziness
    for px_, py_ in [(352, 46), (352, 178)]:
        draw_shadow_ellipse(s, px_ + 8, py_ + 22, 8, 3)
        s.rect(px_ + 3, py_ + 14, px_ + 13, py_ + 22, RED_M, fill=True)
        s.rect(px_ + 3, py_ + 14, px_ + 10, py_ + 21, RED_B, fill=True)
        s.rect(px_ + 2, py_ + 12, px_ + 14, py_ + 14, RED_B, fill=True)
        s.circle(px_ + 8, py_ + 8, 5, GRN_M, fill=True)
        s.circle(px_ + 6, py_ + 6, 4, GRN_B, fill=True)
        s.circle(px_ + 11, py_ + 9, 3, GRN_B, fill=True)
        s.px(px_ + 5, py_ + 4, GRN_L)
        s.px(px_ + 9, py_ + 6, GRN_L)

    # ---- LEFT ROOM: Kitchen (Checkered floor + Red rounded border wall) ----
    # Outer terracotta-red rounded Kitchen frame (echoes red rounded box in sketch!)
    rrect(s, 8, 10, 198, 214, RED_D, cut=6)
    rrect(s, 10, 12, 196, 212, RED_B, cut=5)
    rrect(s, 14, 16, 192, 208, CREAM_M, cut=3)

    # Subtle 16x16 kitchen checkered floor tiles inside (clipped nicely)
    for ty in range(16, 208, 16):
        for tx in range(14, 192, 16):
            light = ((tx // 16) + (ty // 16)) % 2 == 0
            col = CREAM_L if light else CREAM_M
            s.rect(tx, ty, min(tx + 15, 191), min(ty + 15, 207), col, fill=True)
            # Quiet subtle tile corner pixel
            s.line(tx, ty, min(tx + 15, 191), ty, CREAM_D if not light else CREAM_M)

    # Kitchen inner back wall strip (top tiles look elevated)
    s.rect(14, 16, 191, 34, ST_L, fill=True)
    for wx in range(14, 192, 12):
        s.line(wx, 16, wx, 34, ST_B)
    s.line(14, 25, 191, 25, ST_B)
    s.line(14, 34, 191, 34, RED_M)

    # Open archway on the right Kitchen wall connecting directly to Green Counter!
    s.rect(188, 86, 200, 148, WD_B, fill=True)
    for ay in range(88, 148, 12):
        s.line(188, ay, 200, ay, WD_M)
        s.line(188, ay + 1, 200, ay + 1, WD_L)
    s.line(188, 86, 200, 86, WD_D)
    s.line(188, 148, 200, 148, WD_D)
    # Archway red trim caps
    s.rect(190, 81, 199, 86, RED_M, fill=True)
    s.rect(190, 148, 199, 153, RED_M, fill=True)
    s.line(191, 82, 198, 82, RED_L)
    s.line(191, 149, 198, 149, RED_L)

    # Re-trace clean outer dark ink border around Kitchen frame & dining edge
    s.rect(8, 10, 198, 10, DARK)
    s.rect(8, 214, 198, 214, DARK)
    s.rect(8, 10, 8, 214, DARK)
    s.rect(374, 10, 374, 214, DARK)
    s.rect(198, 10, 374, 10, DARK)
    s.rect(198, 214, 374, 214, DARK)

    # ======================================================================
    # KITCHEN STATION 1: STOVE & PREP BENCH (Top-Left: x=22..96, y=26..72)
    # ======================================================================
    draw_kitchen_shadow(s, 22, 71, 102, 74)
    # Metallic stove body
    rrect(s, 22, 34, 68, 71, DARK, cut=1)
    s.rect(23, 35, 67, 56, ST_L, fill=True)
    s.rect(23, 57, 67, 70, ST_M, fill=True)
    s.line(23, 56, 67, 56, DARK)
    # Oven window & handle
    s.rect(30, 61, 60, 68, SHADOW, fill=True)
    s.rect(32, 62, 58, 66, GLD_M if cooking_active else ST_D, fill=True)
    s.line(30, 59, 60, 59, CREAM_L)
    # Backguard with knobs
    s.rect(22, 26, 68, 34, ST_D, fill=True)
    s.rect(23, 27, 67, 32, ST_B, fill=True)
    for kx in (30, 38, 52, 60):
        s.circle(kx, 30, 1, DARK, fill=True)
        s.px(kx, 30, RED_B if (cooking_active and kx == 30) else CREAM_L)
    # Two burners
    for bx in (35, 55):
        s.circle(bx, 45, 7, DARK, fill=True)
        s.circle(bx, 45, 5, SHADOW, fill=True)
        if cooking_active and bx == 35:
            s.circle(bx, 45, 4, RED_B, fill=True)
            s.circle(bx, 45, 2, GLD_L, fill=True)
        else:
            s.circle(bx, 45, 3, ST_D, fill=False)
            s.px(bx, 45, RED_M)

    # Sizzling pan on left burner if cooking_active
    if cooking_active:
        s.line(42, 46, 48, 51, WD_D)
        s.circle(35, 45, 5, ST_D, fill=True)
        s.circle(35, 45, 4, SHADOW, fill=True)
        # Butter & sunny egg sizzling inside!
        s.ellipse(32, 42, 38, 48, CREAM_L, fill=True)
        s.circle(35, 45, 2, GLD_B, fill=True)
        s.px(34, 44, GLD_L)

    # Connected wooden Prep Bench on right of stove (x=70..104)
    rrect(s, 68, 34, 102, 71, DARK, cut=1)
    s.rect(69, 35, 101, 56, WD_L, fill=True)
    s.rect(69, 57, 101, 70, WD_M, fill=True)
    s.line(69, 56, 101, 56, WD_D)
    s.rect(74, 39, 96, 51, CREAM_M, fill=True)
    s.rect(75, 40, 95, 50, CREAM_L, fill=True)
    # Little knife on cutting board
    s.line(78, 48, 86, 42, ST_L)
    s.line(86, 42, 91, 40, WD_D)

    # ======================================================================
    # KITCHEN STATION 2: PANTRY (Top-Right: x=118..184, y=22..72)
    # ======================================================================
    draw_kitchen_shadow(s, 118, 72, 184, 75)
    rrect(s, 118, 22, 184, 72, DARK, cut=2)
    s.rect(120, 24, 182, 70, WD_D, fill=True)
    s.rect(120, 24, 182, 27, WD_B, fill=True)
    s.line(120, 24, 182, 24, WD_L)
    # 3 wooden shelves packed with colorful dry goods
    for sy in (41, 55, 68):
        s.rect(120, sy, 182, sy + 2, WD_B, fill=True)
        s.line(120, sy, 182, sy, WD_L)
    # Shelf 1: flour sack, pasta box, tomato sauce jars
    s.rect(125, 31, 134, 40, CREAM_L, fill=True)
    s.line(126, 33, 133, 33, RED_B)
    s.rect(138, 30, 146, 40, GLD_B, fill=True)
    s.rect(140, 32, 144, 38, GLD_M, fill=True)
    s.rect(151, 32, 157, 40, RED_B, fill=True)
    s.rect(152, 30, 156, 32, GLD_B, fill=True)
    s.rect(161, 32, 167, 40, RED_M, fill=True)
    s.rect(170, 33, 177, 40, GLD_M, fill=True)
    # Shelf 2: bread loaf, honey jar, spice tins
    s.ellipse(124, 45, 138, 54, GLD_M, fill=True)
    s.ellipse(126, 46, 136, 52, GLD_B, fill=True)
    s.rect(142, 46, 149, 54, GLD_B, fill=True)
    s.rect(143, 44, 148, 46, CREAM_L, fill=True)
    s.rect(153, 47, 159, 54, GRN_B, fill=True)
    s.rect(162, 47, 168, 54, WD_B, fill=True)
    s.rect(171, 46, 178, 54, RED_B, fill=True)
    # Shelf 3: chocolate, burger buns, flour bin
    s.rect(125, 59, 135, 67, WD_M, fill=True)
    s.line(125, 63, 135, 63, RED_B)
    s.ellipse(139, 60, 152, 67, GLD_B, fill=True)
    s.rect(156, 59, 168, 67, CREAM_M, fill=True)
    s.rect(171, 59, 178, 67, ST_B, fill=True)

    # ======================================================================
    # KITCHEN STATION 3: CUPBOARDS (Middle-Right: x=120..182, y=94..148)
    # ======================================================================
    draw_kitchen_shadow(s, 120, 148, 182, 151)
    rrect(s, 120, 94, 182, 148, DARK, cut=2)
    s.rect(122, 96, 180, 146, WD_M, fill=True)
    s.rect(122, 96, 180, 100, WD_L, fill=True)
    # Upper glass-door cabinet showing stacked plates & soup pot!
    s.rect(125, 102, 150, 124, ST_D, fill=True)
    s.rect(152, 102, 177, 124, ST_D, fill=True)
    s.rect(126, 103, 149, 123, ST_L, fill=True)
    s.rect(153, 103, 176, 123, ST_L, fill=True)
    # Inside glass left: stack of white dinner plates
    for py_ in (118, 114, 110):
        s.ellipse(129, py_, 146, py_ + 4, CREAM_L, fill=True)
        s.line(130, py_ + 3, 145, py_ + 3, CREAM_D)
    # Inside glass right: soup pot & pan silhouette
    s.rect(156, 111, 167, 121, ST_M, fill=True)
    s.rect(157, 109, 166, 111, ST_B, fill=True)
    s.circle(171, 115, 3, SHADOW, fill=True)
    # Lower wood cupboard doors + gold knobs
    s.rect(125, 127, 150, 144, WD_B, fill=True)
    s.rect(152, 127, 177, 144, WD_B, fill=True)
    s.rect(127, 129, 148, 142, WD_L, fill=False)
    s.rect(154, 129, 175, 142, WD_L, fill=False)
    s.px(148, 134, GLD_B)
    s.px(154, 134, GLD_B)

    # ======================================================================
    # KITCHEN STATION 4: FRIDGES (Bottom-Left: x=22..116, y=156..204)
    #   Wide horizontal double-door retro fridge matching the sketch oval!
    # ======================================================================
    draw_kitchen_shadow(s, 23, 203, 115, 206)
    rrect(s, 22, 156, 116, 204, DARK, cut=5)
    rrect(s, 24, 158, 114, 202, ST_M, cut=4)
    rrect(s, 24, 158, 111, 198, ST_B, cut=4)
    # Glossy rounded top surface
    rrect(s, 26, 160, 110, 177, ST_L, cut=3)
    s.line(30, 162, 92, 162, CREAM_L)
    # Double door split seam
    s.line(69, 159, 69, 201, ST_D)
    s.line(70, 159, 70, 201, CREAM_L)
    # Chrome vertical handles
    s.rect(62, 178, 65, 194, CREAM_L, fill=True)
    s.rect(63, 179, 64, 193, ST_D, fill=False)
    s.rect(73, 178, 76, 194, CREAM_L, fill=True)
    s.rect(74, 179, 75, 193, ST_D, fill=False)
    # Cute magnets & cold sticky note on fridge doors
    s.rect(34, 180, 43, 190, GLD_L, fill=True)
    s.px(38, 180, RED_B)
    s.circle(49, 186, 2, GRN_B, fill=True)
    s.rect(86, 181, 95, 188, AQUA, fill=True)
    s.circle(102, 187, 2, RED_B, fill=True)
    # Vent grille bottom
    for vx in range(32, 108, 6):
        s.line(vx, 200, vx + 3, 200, SHADOW)

    # ======================================================================
    # RIGHT ZONE: GREEN ORDER & SERVING COUNTER (x=268..308, y=64..166)
    #   Directly echoes the green rounded rectangle between VIP & Player!
    # ======================================================================
    s.rect(271, 165, 305, 169, WD_D, fill=True)
    s.dither(272, 166, 304, 169, WD_D, WD_M, mix=0.45, pattern="checker")
    rrect(s, 268, 64, 308, 166, DARK, cut=7)
    rrect(s, 270, 66, 306, 164, GRN_M, cut=6)
    rrect(s, 272, 68, 304, 152, GRN_B, cut=5)
    # Beveled emerald top highlight
    s.line(277, 69, 299, 69, GRN_L)
    s.line(274, 72, 274, 146, GRN_L)
    s.rect(275, 73, 301, 147, GRN_B, fill=True)
    # Front base apron lip
    s.line(274, 152, 302, 152, GRN_D)

    # Cream placemat on counter
    rrect(s, 277, 98, 299, 126, CREAM_D, cut=2)
    rrect(s, 278, 99, 298, 125, CREAM_L, cut=2)
    # Tiny red napkin accent beside placemat
    s.rect(281, 129, 295, 134, RED_B, fill=True)
    s.line(282, 130, 294, 130, RED_L)

    # Golden brass service bell near top of counter
    s.ellipse(283, 77, 293, 85, DARK, fill=True)
    s.ellipse(284, 78, 292, 84, GLD_M, fill=True)
    s.ellipse(284, 77, 291, 82, GLD_B, fill=True)
    s.px(286, 78, GLD_L)
    s.px(288, 76, GLD_L)
    if serving_active:
        # Ring lines!
        s.line(280, 74, 278, 72, GLD_L)
        s.line(296, 74, 298, 72, GLD_L)
        s.px(288, 72, GLD_L)

    return s.composite(1)


def draw_sparkle(draw_im: Image.Image, cx: int, cy: int, color: str = GLD_L) -> None:
    rgba = hex2rgba(color)
    d = ImageDraw.Draw(draw_im)
    for dx, dy in [(0, 0), (-1, 0), (1, 0), (0, -1), (0, 1), (-2, 0), (2, 0), (0, -2), (0, 2)]:
        if 0 <= cx + dx < draw_im.width and 0 <= cy + dy < draw_im.height:
            d.point((cx + dx, cy + dy), fill=rgba)


def draw_walking_dots(img: Image.Image, pts: list[tuple[int, int]]) -> None:
    d = ImageDraw.Draw(img)
    dot_c = hex2rgba(GLD_L)
    edge_c = hex2rgba(DARK)
    for x, y in pts:
        d.rectangle([x - 1, y - 1, x + 2, y + 2], fill=edge_c)
        d.rectangle([x, y, x + 1, y + 1], fill=dot_c)


def build_scenes(ellie_frames: list[Image.Image], vips: dict[str, Image.Image], items: dict[str, Image.Image]) -> None:
    mayor = vips["mayor_barnaby"]
    ellie_idle, ellie_serve = ellie_frames
    dish_egg = items["dish_egg_toast"]

    # Scene 1: Overview — exact base layout with Mayor Barnaby left, Green Counter middle, Chef Ellie right
    sc1 = build_scene_base(cooking_active=False, serving_active=False)
    # Dotted walking path through the Kitchen archway toward Cupboards / Pantry / Fridges
    draw_walking_dots(sc1, [
        (332, 134), (324, 148), (312, 158), (298, 174), (274, 182), (248, 182),
        (222, 170), (208, 150), (200, 126), (186, 118),
    ])
    # Contact shadows & characters
    d1 = ImageDraw.Draw(sc1)
    d1.ellipse([229, 130, 255, 136], fill=hex2rgba(BRY_D))
    d1.ellipse([322, 125, 348, 131], fill=hex2rgba(BRY_D))
    sc1.alpha_composite(mayor, (226, 86))
    sc1.alpha_composite(ellie_idle, (318, 98))
    save_nearest(sc1, ASSETS_DIR / "scene-overview.png", scale=1)
    save_nearest(sc1, PREVIEWS_DIR / "scene_1_overview_4x.png", scale=4)

    # Scene 2: Inside Kitchen Cooking — Ellie at Stove & Prep Bench sizzling pan!
    sc2 = build_scene_base(cooking_active=True, serving_active=False)
    d2 = ImageDraw.Draw(sc2)
    d2.ellipse([229, 130, 255, 136], fill=hex2rgba(BRY_D))
    d2.ellipse([48, 99, 74, 105], fill=hex2rgba(CREAM_D))
    sc2.alpha_composite(mayor, (226, 86))
    # Steam puffs over sizzling pan
    for sx, sy in [(32, 36), (37, 33), (34, 29)]:
        d2.rectangle([sx, sy, sx + 1, sy + 1], fill=hex2rgba(CREAM_L))
    sc2.alpha_composite(ellie_idle, (45, 72))
    save_nearest(sc2, ASSETS_DIR / "scene-cooking.png", scale=1)
    save_nearest(sc2, PREVIEWS_DIR / "scene_2_cooking_4x.png", scale=4)

    # Scene 3: Serving & VIP Celebration at the Green Counter!
    sc3 = build_scene_base(cooking_active=False, serving_active=True)
    d3 = ImageDraw.Draw(sc3)
    d3.ellipse([229, 130, 255, 136], fill=hex2rgba(BRY_D))
    d3.ellipse([321, 126, 347, 132], fill=hex2rgba(BRY_D))
    sc3.alpha_composite(mayor, (226, 86))
    # Finished Sunny Egg on Toast resting on the Green Counter placemat!
    sc3.alpha_composite(dish_egg, (276, 99))
    sc3.alpha_composite(ellie_serve, (318, 98))
    # Sparkles & joyful star burst around Mayor Barnaby & Counter
    for spx, spy in [(218, 84), (259, 80), (264, 100), (304, 92), (348, 88), (242, 74)]:
        draw_sparkle(sc3, spx, spy, GLD_L)
    save_nearest(sc3, ASSETS_DIR / "scene-serving.png", scale=1)
    save_nearest(sc3, PREVIEWS_DIR / "scene_3_serving_4x.png", scale=4)


def main() -> None:
    print("Building Hungries Restaurant pixel art...")
    _, ellie_frames = build_chef_ellie()
    _, vips = build_vip_customers()
    items = build_items_atlas()
    build_scenes(ellie_frames, vips, items)

    # Save Chef Ellie hero portrait upscaled 6x
    save_nearest(ellie_frames[0], PREVIEWS_DIR / "chef_ellie_idle_6x.png", scale=6)
    save_nearest(ellie_frames[1], PREVIEWS_DIR / "chef_ellie_serve_6x.png", scale=6)

    # Export palette swatch & metadata
    sw = Sprite(16, 16, palette=HUNGRIES_PALETTE, snap=True)
    sw.save_swatch(str(PREVIEWS_DIR / "palette_swatch.png"), cell=28)
    meta = {
        "palette": HUNGRIES_PALETTE,
        "palette_groups": PALETTE_GROUPS,
        "items": [{"name": n, "category": c, "decoy": d} for n, c, d in ITEM_ORDER],
    }
    (HERE / "mockup_meta.json").write_text(json.dumps(meta, indent=2))
    print("Done! All sprites, scenes, and previews written.")


if __name__ == "__main__":
    main()
