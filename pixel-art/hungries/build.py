#!/usr/bin/env python3
"""Production pixel-art builder for Hungries Restaurant (Ellie's Game).

Upgrades Chef Ellie to a charming, expressive 32x44 9-frame animated sprite,
generates the clean walkable 384x224 restaurant background with generous
corridors, reuses the verified 6 VIPs & 34 item icons, and exports:
  - 1x master sprite sheets in /home/mactzu/Work/ellies-game/assets/
  - Previews & upscaled PNGs in ./previews/
  - atlas_payload.json (base64 PNG data URIs for single-file index.html)
"""
from __future__ import annotations

import base64
import io
import json
import os
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
PROJECT_ROOT = HERE.parent.parent
ASSETS_DIR = PROJECT_ROOT / "assets"
PREVIEWS_DIR = HERE / "previews"
ASSETS_DIR.mkdir(parents=True, exist_ok=True)
PREVIEWS_DIR.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(HERE))
sys.path.insert(0, os.path.expanduser("~/.agents/skills/pixel-art-studio/scripts"))

import build_mockup as bm  # noqa: E402
from pixelstudio import Sprite  # noqa: E402

# Reuse verified 32-color warm culinary palette
DARK = bm.DARK
SHADOW = bm.SHADOW
CREAM_D, CREAM_M, CREAM_L = bm.CREAM_D, bm.CREAM_M, bm.CREAM_L
RED_D, RED_M, RED_B, RED_L = bm.RED_D, bm.RED_M, bm.RED_B, bm.RED_L
GRN_D, GRN_M, GRN_B, GRN_L = bm.GRN_D, bm.GRN_M, bm.GRN_B, bm.GRN_L
GLD_D, GLD_M, GLD_B, GLD_L = bm.GLD_D, bm.GLD_M, bm.GLD_B, bm.GLD_L
WD_D, WD_M, WD_B, WD_L = bm.WD_D, bm.WD_M, bm.WD_B, bm.WD_L
ST_D, ST_M, ST_B, ST_L = bm.ST_D, bm.ST_M, bm.ST_B, bm.ST_L
BRY_D, BRY_M, BRY_L = bm.BRY_D, bm.BRY_M, bm.BRY_L
SK_D, SK_M, SK_L = bm.SK_D, bm.SK_M, bm.SK_L
AQUA = bm.AQUA


def png_b64(img: Image.Image, scale: int = 1) -> str:
    if scale > 1:
        img = img.resize((img.width * scale, img.height * scale), Image.Resampling.NEAREST)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def save_nearest(img: Image.Image, path: Path, scale: int = 1) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if scale > 1:
        img = img.resize((img.width * scale, img.height * scale), Image.Resampling.NEAREST)
    img.save(path)


# ---------------------------------------------------------------------------
# 1. Redesigned Chef Ellie (32x44, 9 expressive animated frames)
# ---------------------------------------------------------------------------
ELLIE_FRAME_NAMES = [
    "idle_0",
    "idle_1",
    "walk_0",
    "walk_1",
    "walk_2",
    "walk_3",
    "carry_0",
    "carry_1",
    "cheer_0",
]


def draw_chef_ellie_frame(s: Sprite, mode: str) -> None:
    """Draw a single 32x44 frame of Chef Ellie (facing slightly forward/right)."""
    bob = 0
    lleg_dy, rleg_dy = 0, 0
    larm_dy, rarm_dy = 0, 0
    tail_dy = 0
    eyes = "open"
    holding_spoon = False
    carrying = False
    cheering = False

    if mode == "idle_0":
        holding_spoon = True
    elif mode == "idle_1":
        bob = 1
        tail_dy = 1
        holding_spoon = True
    elif mode == "walk_0":
        bob = -1
        lleg_dy, rleg_dy = -1, 1
        larm_dy, rarm_dy = 1, -1
        tail_dy = 1
    elif mode == "walk_1":
        bob = 0
        lleg_dy, rleg_dy = 0, 0
    elif mode == "walk_2":
        bob = -1
        lleg_dy, rleg_dy = 1, -1
        larm_dy, rarm_dy = -1, 1
        tail_dy = 0
    elif mode == "walk_3":
        bob = 0
        lleg_dy, rleg_dy = 0, 0
    elif mode == "carry_0":
        carrying = True
    elif mode == "carry_1":
        bob = -1
        lleg_dy, rleg_dy = -1, 1
        tail_dy = 1
        carrying = True
    elif mode == "cheer_0":
        bob = -1
        eyes = "happy"
        cheering = True
        tail_dy = -1

    y0 = bob  # gentle vertical bob for head/torso

    # --- Ponytail (behind right shoulder, bounces cutely!) ---
    py_ = 16 + y0 + tail_dy
    s.ellipse(21, py_ + 1, 27, py_ + 8, WD_D, fill=True)
    s.ellipse(21, py_, 26, py_ + 6, WD_M, fill=True)
    s.ellipse(22, py_, 25, py_ + 4, WD_B, fill=True)
    s.px(23, py_ + 1, WD_L)
    s.px(24, py_ + 1, WD_L)
    # Soft tapered tip of ponytail
    s.px(26, py_ + 6, WD_D)
    s.px(25, py_ + 7, WD_D)
    # Cute coral-red hair bow at ponytail base
    s.rect(20, py_, 23, py_ + 2, RED_B, fill=True)
    s.px(21, py_ + 1, RED_M)
    s.px(20, py_, RED_L)
    s.px(22, py_ + 2, RED_D)

    # --- Hair back silhouette (framing ears & neck warmly) ---
    s.ellipse(8, 12 + y0, 22, 24 + y0, WD_D, fill=True)
    s.ellipse(9, 12 + y0, 21, 23 + y0, WD_M, fill=True)

    # --- Sculpted Cloud-like Chef Toque (puffy 3-dome crown) ---
    ht = y0
    # Shadow mass first
    s.circle(11, 8 + ht, 3, CREAM_D, fill=True)
    s.circle(20, 8 + ht, 3, CREAM_D, fill=True)
    s.circle(15, 5 + ht, 4, CREAM_D, fill=True)
    s.circle(16, 5 + ht, 4, CREAM_D, fill=True)
    s.rect(9, 7 + ht, 22, 11 + ht, CREAM_D, fill=True)
    # Shifted top-left warm white puff
    s.circle(11, 7 + ht, 3, CREAM_M, fill=True)
    s.circle(19, 7 + ht, 3, CREAM_M, fill=True)
    s.circle(15, 5 + ht, 3, CREAM_L, fill=True)
    s.circle(11, 6 + ht, 2, CREAM_L, fill=True)
    s.rect(10, 7 + ht, 20, 10 + ht, CREAM_L, fill=True)
    s.rect(19, 7 + ht, 21, 10 + ht, CREAM_M, fill=True)
    # Subtle soft pleat lines inside the toque
    s.line(13, 6 + ht, 13, 9 + ht, CREAM_M)
    s.line(18, 6 + ht, 18, 9 + ht, CREAM_D)
    s.px(13, 6 + ht, CREAM_L)
    # Cheerful coral-red hat band + tiny gold star pin
    s.rect(10, 11 + ht, 21, 12 + ht, RED_M, fill=True)
    s.rect(10, 11 + ht, 18, 11 + ht, RED_B, fill=True)
    s.line(10, 11 + ht, 14, 11 + ht, RED_L)
    s.line(19, 12 + ht, 21, 12 + ht, RED_D)
    # Gold star pin on left side of band
    s.px(12, 11 + ht, GLD_L)
    s.px(13, 11 + ht, GLD_B)
    s.px(12, 12 + ht, GLD_M)

    # --- Rounded Oval Face (soft chin, NEVER a square box!) ---
    fy = 13 + y0
    # Slight neck shadow
    s.rect(14, fy + 10, 17, fy + 11, SK_M, fill=True)
    # Rounded head base (SK_M right/jaw shadow, SK_L main face)
    s.rect(11, fy + 1, 20, fy + 8, SK_M, fill=True)
    s.rect(12, fy + 9, 19, fy + 9, SK_M, fill=True)
    s.rect(14, fy + 10, 17, fy + 10, SK_M, fill=True)
    # Lit warm peach skin shifted up-left
    s.rect(11, fy + 1, 19, fy + 7, SK_L, fill=True)
    s.rect(12, fy + 8, 18, fy + 8, SK_L, fill=True)
    s.rect(13, fy + 9, 17, fy + 9, SK_L, fill=True)

    # --- Soft Curved Parted Chestnut Bangs & Hair Sheen ---
    # Top arch
    s.rect(10, fy, 21, fy + 1, WD_M, fill=True)
    # Left parted swoop
    s.rect(10, fy + 1, 14, fy + 2, WD_M, fill=True)
    s.rect(10, fy + 2, 12, fy + 3, WD_M, fill=True)
    s.px(13, fy + 2, WD_B)
    # Right parted swoop
    s.rect(16, fy + 1, 21, fy + 2, WD_M, fill=True)
    s.rect(18, fy + 2, 21, fy + 3, WD_M, fill=True)
    # Soft glossy sheen highlight on left & right bangs
    s.line(11, fy + 1, 13, fy + 1, WD_B)
    s.px(12, fy, WD_L)
    s.px(13, fy, WD_L)
    s.line(17, fy + 1, 19, fy + 1, WD_B)
    # Skin peeks gently at hair part (x=15)
    s.px(15, fy + 1, SK_L)
    # Tapered face-framing side locks (hug cheeks gracefully!)
    s.rect(9, fy + 3, 10, fy + 7, WD_M, fill=True)
    s.px(10, fy + 8, WD_D)
    s.rect(20, fy + 3, 21, fy + 7, WD_D, fill=True)
    s.px(20, fy + 8, WD_M)

    # --- Expressive Eyes, Lashes, Rosy Cheeks & Delicate Smile ---
    if eyes == "open":
        # Cute subtle brow/lash curve
        s.line(12, fy + 3, 13, fy + 3, WD_D)
        s.line(18, fy + 3, 19, fy + 3, WD_D)
        # Sparkling 2x3 chibi eyes
        s.rect(12, fy + 4, 13, fy + 6, DARK, fill=True)
        s.px(11, fy + 4, DARK)  # tiny winged eyelash
        s.px(12, fy + 4, CREAM_L)  # crisp top-left catchlight
        s.px(13, fy + 6, ST_B)     # warm bright lower eye glint

        s.rect(18, fy + 4, 19, fy + 6, DARK, fill=True)
        s.px(20, fy + 4, DARK)  # tiny winged eyelash
        s.px(18, fy + 4, CREAM_L)  # catchlight
        s.px(19, fy + 6, ST_B)     # subtle lower eye glint
        # Delicate cute 2px smile
        s.px(15, fy + 8, RED_M)
        s.px(16, fy + 8, RED_M)
    else:
        # Happy celebrating ^ ^ curved eyes!
        s.px(11, fy + 5, DARK)
        s.px(12, fy + 4, DARK)
        s.px(13, fy + 4, DARK)
        s.px(14, fy + 5, DARK)
        s.px(17, fy + 5, DARK)
        s.px(18, fy + 4, DARK)
        s.px(19, fy + 4, DARK)
        s.px(20, fy + 5, DARK)
        # Joyful open smile
        s.rect(14, fy + 7, 17, fy + 8, RED_M, fill=True)
        s.line(15, fy + 7, 16, fy + 7, RED_L)

    # Soft coral blush pixels on cheeks
    s.px(11, fy + 7, RED_L)
    s.px(20, fy + 7, RED_L)

    # --- Neat Coral-Red Chef Neckerchief ---
    ny = 24 + y0
    s.rect(12, ny, 19, ny + 1, RED_M, fill=True)
    s.rect(12, ny, 18, ny, RED_B, fill=True)
    s.px(13, ny, RED_L)
    # Little triangle knot tie
    s.rect(15, ny + 1, 16, ny + 2, RED_B, fill=True)
    s.px(15, ny + 3, RED_M)

    # --- Tailored Double-Breasted White Chef Coat ---
    cy = 25 + y0
    s.rect(10, cy, 21, cy + 7, CREAM_M, fill=True)
    s.rect(10, cy, 19, cy + 6, CREAM_L, fill=True)
    s.rect(19, cy + 1, 21, cy + 7, CREAM_D, fill=True)
    # Center lapel seam & tidy tiny buttons
    s.line(15, cy + 2, 15, cy + 4, CREAM_M)
    s.px(13, cy + 2, SHADOW)
    s.px(13, cy + 4, SHADOW)
    s.px(17, cy + 2, SHADOW)
    s.px(17, cy + 4, SHADOW)

    # --- Pretty Scalloped Emerald Apron ---
    ay = cy + 4
    s.rect(10, ay, 21, ay + 1, GRN_B, fill=True)      # crisp waistband
    s.line(10, ay, 19, ay, GRN_L)
    s.rect(11, ay + 1, 20, ay + 7, GRN_M, fill=True)  # apron skirt
    s.rect(11, ay + 1, 18, ay + 6, GRN_B, fill=True)
    s.line(11, ay + 1, 11, ay + 6, GRN_L)
    # Flared skirt hem accent + cute pocket
    s.rect(10, ay + 7, 21, ay + 8, GRN_M, fill=True)
    s.line(11, ay + 7, 18, ay + 7, GRN_B)
    s.line(10, ay + 8, 21, ay + 8, CREAM_L)           # crisp white ruffle trim!
    s.rect(13, ay + 3, 17, ay + 5, GRN_M, fill=False)
    s.px(15, ay + 4, GLD_B)                           # tiny gold star badge on pocket

    # --- Legs & Cute Rounded Brown Chef Shoes ---
    ly = 38
    s.rect(12, ly + lleg_dy, 14, ly + 2 + lleg_dy, SHADOW, fill=True)
    s.rect(17, ly + rleg_dy, 19, ly + 2 + rleg_dy, SHADOW, fill=True)
    # Left shoe
    s.rect(11, 41 + lleg_dy, 14, 42 + lleg_dy, WD_D, fill=True)
    s.rect(11, 41 + lleg_dy, 13, 41 + lleg_dy, WD_M, fill=True)
    s.px(12, 41 + lleg_dy, WD_L)
    # Right shoe
    s.rect(17, 41 + rleg_dy, 20, 42 + rleg_dy, WD_D, fill=True)
    s.rect(17, 41 + rleg_dy, 19, 41 + rleg_dy, WD_M, fill=True)
    s.px(18, 41 + rleg_dy, WD_L)

    # --- Arms & Props ---
    if cheering:
        # Both arms joyfully raised above shoulders!
        s.rect(6, 20 + y0, 9, 26 + y0, CREAM_L, fill=True)
        s.rect(7, 25 + y0, 10, 27 + y0, CREAM_M, fill=True)
        s.rect(6, 18 + y0, 8, 20 + y0, SK_L, fill=True)
        s.rect(22, 20 + y0, 25, 26 + y0, CREAM_M, fill=True)
        s.rect(21, 25 + y0, 24, 27 + y0, CREAM_D, fill=True)
        s.rect(23, 18 + y0, 25, 20 + y0, SK_M, fill=True)
        # Cute golden celebration sparkles near hands
        s.px(4, 15 + y0, GLD_L)
        s.px(27, 15 + y0, GLD_L)
        s.px(3, 18 + y0, GLD_B)
        s.px(28, 18 + y0, GLD_B)
    elif carrying:
        # Arms tucked forward holding a sleek silver serving tray at waist height!
        s.rect(7, cy + 1, 10, cy + 5, CREAM_L, fill=True)
        s.rect(21, cy + 1, 24, cy + 5, CREAM_M, fill=True)
        s.rect(8, cy + 4, 10, cy + 6, SK_L, fill=True)
        s.rect(21, cy + 4, 23, cy + 6, SK_M, fill=True)
        # Silver serving tray across front (dish sprite composites cleanly above!)
        s.rect(5, cy + 3, 26, cy + 4, ST_D, fill=True)
        s.rect(6, cy + 2, 25, cy + 3, ST_L, fill=True)
        s.line(7, cy + 2, 23, cy + 2, CREAM_L)
        s.px(5, cy + 3, ST_M)
        s.px(26, cy + 3, ST_M)
    else:
        # Tailored sleeves with rolled cuffs swinging naturally on walk
        s.rect(8, cy + 1 + larm_dy, 10, cy + 6 + larm_dy, CREAM_L, fill=True)
        s.line(8, cy + 5 + larm_dy, 10, cy + 5 + larm_dy, CREAM_M)
        s.rect(8, cy + 6 + larm_dy, 9, cy + 7 + larm_dy, SK_L, fill=True)

        s.rect(21, cy + 1 + rarm_dy, 23, cy + 6 + rarm_dy, CREAM_M, fill=True)
        s.line(21, cy + 5 + rarm_dy, 23, cy + 5 + rarm_dy, CREAM_D)
        s.rect(22, cy + 6 + rarm_dy, 23, cy + 7 + rarm_dy, SK_M, fill=True)

        if holding_spoon:
            # Signature golden-birch wooden tasting spoon held clearly away from ponytail
            s.line(23, cy + 6, 27, cy + 1, WD_D)
            s.line(24, cy + 5, 27, cy + 1, GLD_M)
            s.circle(27, cy, 2, GLD_B, fill=True)
            s.px(26, cy - 1, GLD_L)

    # Uniform crisp outer dark outline (selout style)
    s.outline(DARK, where="outside")


def build_new_chef_ellie() -> tuple[list[Image.Image], Sprite]:
    s = bm.new_sprite(32, 44)
    frames: list[Image.Image] = []
    for i, name in enumerate(ELLIE_FRAME_NAMES):
        if i > 0:
            s.add_frame(copy=False)
            s.use(frame=i + 1)
        draw_chef_ellie_frame(s, name)
        frames.append(s.composite(i + 1))

    s.set_duration(180, frames="all")
    s.tag("idle", 1, 2)
    s.tag("walk", 3, 6)
    s.tag("carry", 7, 8)
    s.tag("cheer", 9, 9)
    s.save_spritesheet(str(ASSETS_DIR / "chef-ellie.png"), scale=1, padding=0)
    s.preview(str(PREVIEWS_DIR / "chef_ellie_preview.png"), scale=5, cols=5)
    s.save_silhouette(str(PREVIEWS_DIR / "chef_ellie_silhouette.png"), frame=1, scale=5)
    save_nearest(frames[0], PREVIEWS_DIR / "chef_ellie_idle_6x.png", scale=6)
    save_nearest(frames[8], PREVIEWS_DIR / "chef_ellie_serve_6x.png", scale=6)
    s.stats()
    return frames, s


# ---------------------------------------------------------------------------
# 2. Clean Walkable 384x224 Restaurant Background (Generous Corridors!)
# ---------------------------------------------------------------------------
def build_walkable_bg() -> Image.Image:
    W, H = 384, 224
    s = bm.new_sprite(W, H)

    # Outer frame
    s.rect(0, 0, W - 1, H - 1, WD_D, fill=True)

    # ---- RIGHT ROOM: VIP Dining & Counter Floor (honey wood planks) ----
    s.rect(198, 22, 374, 212, WD_B, fill=True)
    for y in range(24, 212, 12):
        s.line(198, y, 374, y, WD_M)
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
    for fx, acc in [(226, RED_B), (318, GRN_B)]:
        s.rect(fx, 16, fx + 24, 33, WD_D, fill=True)
        s.rect(fx + 2, 18, fx + 22, 31, CREAM_L, fill=True)
        s.circle(fx + 12, 25, 4, acc, fill=True)
        s.px(fx + 11, 24, GLD_L)
    # Cozy wall sconce lamp
    s.rect(282, 16, 290, 26, GLD_M, fill=True)
    s.rect(283, 17, 289, 23, GLD_L, fill=True)
    s.line(282, 26, 290, 26, WD_D)

    # Royal Berry & Gold VIP runner rug
    s.rect(206, 86, 366, 148, BRY_D, fill=True)
    s.rect(209, 89, 363, 145, BRY_M, fill=True)
    s.rect(212, 92, 360, 142, GLD_M, fill=False)
    for rx, ry in [(216, 96), (356, 96), (216, 138), (356, 138)]:
        s.circle(rx, ry, 2, GLD_B, fill=True)

    # Decorative potted plants tucked safely in far corners
    for px_, py_ in [(352, 46), (352, 182)]:
        bm.draw_shadow_ellipse(s, px_ + 8, py_ + 22, 7, 2)
        s.rect(px_ + 3, py_ + 14, px_ + 13, py_ + 22, RED_M, fill=True)
        s.rect(px_ + 3, py_ + 14, px_ + 10, py_ + 21, RED_B, fill=True)
        s.rect(px_ + 2, py_ + 12, px_ + 14, py_ + 14, RED_B, fill=True)
        s.circle(px_ + 8, py_ + 8, 5, GRN_M, fill=True)
        s.circle(px_ + 6, py_ + 6, 4, GRN_B, fill=True)
        s.circle(px_ + 11, py_ + 9, 3, GRN_B, fill=True)
        s.px(px_ + 5, py_ + 4, GRN_L)
        s.px(px_ + 9, py_ + 6, GRN_L)

    # ---- LEFT ROOM: Kitchen (Red rounded border wall + checkered tile floor) ----
    bm.rrect(s, 8, 10, 198, 214, RED_D, cut=6)
    bm.rrect(s, 10, 12, 196, 212, RED_B, cut=5)
    bm.rrect(s, 14, 16, 192, 208, CREAM_M, cut=3)

    for ty in range(16, 208, 16):
        for tx in range(14, 192, 16):
            light = ((tx // 16) + (ty // 16)) % 2 == 0
            col = CREAM_L if light else CREAM_M
            s.rect(tx, ty, min(tx + 15, 191), min(ty + 15, 207), col, fill=True)
            s.line(tx, ty, min(tx + 15, 191), ty, CREAM_D if not light else CREAM_M)

    # Kitchen inner back wall tile strip
    s.rect(14, 16, 191, 32, ST_L, fill=True)
    for wx in range(14, 192, 12):
        s.line(wx, 16, wx, 32, ST_B)
    s.line(14, 24, 191, 24, ST_B)
    s.line(14, 32, 191, 32, RED_M)

    # Wide Open Archway connecting Kitchen -> Dining Floor (y=138..202)
    s.rect(188, 138, 200, 202, WD_B, fill=True)
    for ay in range(144, 202, 12):
        s.line(188, ay, 200, ay, WD_M)
        s.line(188, ay + 1, 200, ay + 1, WD_L)
    s.rect(190, 133, 199, 138, RED_M, fill=True)
    s.rect(190, 202, 199, 207, RED_M, fill=True)
    s.line(191, 134, 198, 134, RED_L)
    s.line(191, 203, 198, 203, RED_L)

    # Outer dark borders
    s.rect(8, 10, 198, 10, DARK)
    s.rect(8, 214, 198, 214, DARK)
    s.rect(8, 10, 8, 214, DARK)
    s.rect(374, 10, 374, 214, DARK)
    s.rect(198, 10, 374, 10, DARK)
    s.rect(198, 214, 374, 214, DARK)

    # ======================================================================
    # STATION 1: STOVE & PREP BENCH (Top-Left: x=22..98, y=22..68)
    # ======================================================================
    bm.draw_kitchen_shadow(s, 22, 68, 98, 71)
    bm.rrect(s, 22, 30, 66, 68, DARK, cut=1)
    s.rect(23, 31, 65, 53, ST_L, fill=True)
    s.rect(23, 54, 65, 67, ST_M, fill=True)
    s.line(23, 53, 65, 53, DARK)
    s.rect(30, 58, 58, 65, SHADOW, fill=True)
    s.rect(32, 59, 56, 63, ST_D, fill=True)
    s.line(30, 56, 58, 56, CREAM_L)
    s.rect(22, 22, 66, 30, ST_D, fill=True)
    s.rect(23, 23, 65, 28, ST_B, fill=True)
    for kx in (29, 37, 51, 59):
        s.circle(kx, 26, 1, DARK, fill=True)
        s.px(kx, 26, CREAM_L)
    for bx in (35, 53):
        s.circle(bx, 42, 7, DARK, fill=True)
        s.circle(bx, 42, 5, SHADOW, fill=True)
        s.circle(bx, 42, 3, ST_D, fill=False)
        s.px(bx, 42, RED_M)

    # Connected wooden Prep Bench (x=66..98, y=30..68)
    bm.rrect(s, 66, 30, 98, 68, DARK, cut=1)
    s.rect(67, 31, 97, 53, WD_L, fill=True)
    s.rect(67, 54, 97, 67, WD_M, fill=True)
    s.line(67, 53, 97, 53, WD_D)
    s.rect(71, 36, 93, 48, CREAM_M, fill=True)
    s.rect(72, 37, 92, 47, CREAM_L, fill=True)
    s.line(75, 45, 83, 39, ST_L)
    s.line(83, 39, 88, 37, WD_D)

    # ======================================================================
    # STATION 2: PANTRY (Top-Right: x=118..182, y=20..68)
    # ======================================================================
    bm.draw_kitchen_shadow(s, 118, 68, 182, 71)
    bm.rrect(s, 118, 20, 182, 68, DARK, cut=2)
    s.rect(120, 22, 180, 66, WD_D, fill=True)
    s.rect(120, 22, 180, 25, WD_B, fill=True)
    s.line(120, 22, 180, 22, WD_L)
    for sy in (38, 51, 64):
        s.rect(120, sy, 180, sy + 2, WD_B, fill=True)
        s.line(120, sy, 180, sy, WD_L)
    # Shelf items
    s.rect(124, 28, 133, 37, CREAM_L, fill=True)
    s.line(125, 30, 132, 30, RED_B)
    s.rect(137, 27, 145, 37, GLD_B, fill=True)
    s.rect(139, 29, 143, 35, GLD_M, fill=True)
    s.rect(150, 29, 156, 37, RED_B, fill=True)
    s.rect(151, 27, 155, 29, GLD_B, fill=True)
    s.rect(160, 29, 166, 37, RED_M, fill=True)
    s.rect(169, 30, 176, 37, GLD_M, fill=True)
    s.ellipse(123, 42, 137, 50, GLD_M, fill=True)
    s.ellipse(125, 43, 135, 48, GLD_B, fill=True)
    s.rect(141, 43, 148, 50, GLD_B, fill=True)
    s.rect(142, 41, 147, 43, CREAM_L, fill=True)
    s.rect(152, 44, 158, 50, GRN_B, fill=True)
    s.rect(161, 44, 167, 50, WD_B, fill=True)
    s.rect(170, 43, 177, 50, RED_B, fill=True)
    s.rect(124, 55, 134, 63, WD_M, fill=True)
    s.line(124, 59, 134, 59, RED_B)
    s.ellipse(138, 56, 151, 63, GLD_B, fill=True)
    s.rect(155, 55, 167, 63, CREAM_M, fill=True)
    s.rect(170, 55, 177, 63, ST_B, fill=True)

    # ======================================================================
    # STATION 3: CUPBOARDS (Middle-Right: x=108..164, y=94..140)
    #   Leaves generous walk corridors on ALL sides!
    # ======================================================================
    bm.draw_kitchen_shadow(s, 108, 140, 164, 143)
    bm.rrect(s, 108, 94, 164, 140, DARK, cut=2)
    s.rect(110, 96, 162, 138, WD_M, fill=True)
    s.rect(110, 96, 162, 100, WD_L, fill=True)
    # Upper glass cabinet doors
    s.rect(113, 102, 135, 120, ST_D, fill=True)
    s.rect(137, 102, 159, 120, ST_D, fill=True)
    s.rect(114, 103, 134, 119, ST_L, fill=True)
    s.rect(138, 103, 158, 119, ST_L, fill=True)
    for py_ in (114, 110, 106):
        s.ellipse(117, py_, 131, py_ + 4, CREAM_L, fill=True)
        s.line(118, py_ + 3, 130, py_ + 3, CREAM_D)
    s.rect(141, 108, 150, 117, ST_M, fill=True)
    s.rect(142, 106, 149, 108, ST_B, fill=True)
    s.circle(154, 112, 3, SHADOW, fill=True)
    # Lower cabinet doors
    s.rect(113, 123, 135, 136, WD_B, fill=True)
    s.rect(137, 123, 159, 136, WD_B, fill=True)
    s.rect(115, 125, 133, 134, WD_L, fill=False)
    s.rect(139, 125, 157, 134, WD_L, fill=False)
    s.px(133, 129, GLD_B)
    s.px(139, 129, GLD_B)

    # ======================================================================
    # STATION 4: FRIDGES (Bottom-Left: x=22..110, y=158..204)
    # ======================================================================
    bm.draw_kitchen_shadow(s, 23, 203, 109, 206)
    bm.rrect(s, 22, 158, 110, 204, DARK, cut=5)
    bm.rrect(s, 24, 160, 108, 202, ST_M, cut=4)
    bm.rrect(s, 24, 160, 105, 198, ST_B, cut=4)
    bm.rrect(s, 26, 162, 104, 178, ST_L, cut=3)
    s.line(30, 164, 86, 164, CREAM_L)
    s.line(66, 161, 66, 201, ST_D)
    s.line(67, 161, 67, 201, CREAM_L)
    s.rect(59, 179, 62, 194, CREAM_L, fill=True)
    s.rect(60, 180, 61, 193, ST_D, fill=False)
    s.rect(70, 179, 73, 194, CREAM_L, fill=True)
    s.rect(71, 180, 72, 193, ST_D, fill=False)
    s.rect(34, 181, 42, 190, GLD_L, fill=True)
    s.px(38, 181, RED_B)
    s.circle(48, 187, 2, GRN_B, fill=True)
    s.rect(82, 182, 90, 189, AQUA, fill=True)
    s.circle(97, 188, 2, RED_B, fill=True)
    for vx in range(32, 102, 6):
        s.line(vx, 200, vx + 3, 200, SHADOW)

    # ======================================================================
    # RIGHT ZONE: GREEN ORDER & SERVING COUNTER (x=268..308, y=62..156)
    # ======================================================================
    s.rect(271, 155, 305, 159, WD_D, fill=True)
    s.dither(272, 156, 304, 159, WD_D, WD_M, mix=0.45, pattern="checker")
    bm.rrect(s, 268, 62, 308, 156, DARK, cut=7)
    bm.rrect(s, 270, 64, 306, 154, GRN_M, cut=6)
    bm.rrect(s, 272, 66, 304, 142, GRN_B, cut=5)
    s.line(277, 67, 299, 67, GRN_L)
    s.line(274, 70, 274, 136, GRN_L)
    s.rect(275, 71, 301, 137, GRN_B, fill=True)
    s.line(274, 142, 302, 142, GRN_D)

    # Cream placemat
    bm.rrect(s, 277, 94, 299, 122, CREAM_D, cut=2)
    bm.rrect(s, 278, 95, 298, 121, CREAM_L, cut=2)
    # Tiny red napkin accent
    s.rect(281, 125, 295, 130, RED_B, fill=True)
    s.line(282, 126, 294, 126, RED_L)

    # Golden brass service bell
    s.ellipse(283, 74, 293, 82, DARK, fill=True)
    s.ellipse(284, 75, 292, 81, GLD_M, fill=True)
    s.ellipse(284, 74, 291, 79, GLD_B, fill=True)
    s.px(286, 75, GLD_L)
    s.px(288, 73, GLD_L)

    bg = s.composite(1)
    save_nearest(bg, ASSETS_DIR / "restaurant-bg.png", scale=1)
    save_nearest(bg, PREVIEWS_DIR / "restaurant_bg_4x.png", scale=4)
    return bg


# ---------------------------------------------------------------------------
# 1B. Four Epic & Funny 36x52 Boss VIP Customers
# ---------------------------------------------------------------------------
BOSS_ORDER = [
    "boss_blazebeard",
    "boss_krakenbeard",
    "boss_luna",
    "boss_ignis",
]


def draw_boss_sprite(s: Sprite, name: str) -> None:
    """Draw a grand 36x52 pixel-art Boss VIP customer (1px transparent border kept)."""
    if name == "boss_blazebeard":
        # Fiery Master Chef Judge — towering crimson/gold toque + braided orange beard + gold ladle!
        # Towering toque crown
        s.circle(12, 7, 4, CREAM_D, fill=True)
        s.circle(23, 7, 4, CREAM_D, fill=True)
        s.circle(17, 5, 5, CREAM_D, fill=True)
        s.circle(12, 6, 3, CREAM_L, fill=True)
        s.circle(17, 5, 4, CREAM_L, fill=True)
        s.circle(22, 7, 3, CREAM_M, fill=True)
        s.rect(10, 7, 25, 13, CREAM_M, fill=True)
        s.rect(11, 7, 22, 12, CREAM_L, fill=True)
        s.line(14, 5, 14, 11, CREAM_M)
        s.line(20, 5, 20, 11, CREAM_D)
        # Crimson & gold judge hat band
        s.rect(10, 12, 25, 14, RED_M, fill=True)
        s.rect(10, 12, 23, 13, RED_B, fill=True)
        s.rect(16, 12, 19, 14, GLD_B, fill=True)
        s.px(17, 12, GLD_L)
        # Head
        bm.rrect(s, 11, 15, 24, 24, SK_M, cut=2)
        bm.rrect(s, 11, 15, 22, 23, SK_L, cut=2)
        # Stern-funny bushy fiery brows + eyes
        s.line(12, 17, 15, 18, RED_B)
        s.line(20, 18, 23, 17, RED_B)
        s.rect(13, 19, 14, 20, DARK, fill=True)
        s.px(13, 19, CREAM_L)
        s.rect(21, 19, 22, 20, DARK, fill=True)
        s.px(21, 19, CREAM_L)
        # Big braided fiery beard!
        s.ellipse(9, 21, 26, 31, RED_M, fill=True)
        s.ellipse(10, 21, 24, 29, RED_B, fill=True)
        s.ellipse(12, 22, 22, 28, GLD_M, fill=True)
        s.rect(15, 25, 20, 32, RED_B, fill=True)
        s.rect(16, 26, 19, 32, GLD_B, fill=True)
        s.rect(16, 31, 19, 32, GLD_L, fill=True)
        s.line(13, 23, 22, 23, CREAM_L)  # mustache
        # Dark Master Judge coat with crimson trim & 3 golden star medals
        s.rect(7, 27, 28, 43, DARK, fill=True)
        s.rect(8, 27, 26, 42, SHADOW, fill=True)
        s.line(10, 27, 10, 42, RED_B)
        s.line(25, 27, 25, 42, RED_M)
        s.rect(16, 27, 19, 42, RED_M, fill=True)
        for my in (33, 36, 39):
            s.rect(12, my, 13, my + 1, GLD_B, fill=True)
            s.px(12, my, GLD_L)
            s.rect(22, my, 23, my + 1, GLD_B, fill=True)
        # Arms + gleaming golden tasting ladle!
        s.rect(4, 28, 7, 38, SHADOW, fill=True)
        s.rect(4, 38, 7, 40, SK_L, fill=True)
        s.rect(28, 28, 31, 36, SHADOW, fill=True)
        s.rect(28, 36, 31, 38, SK_M, fill=True)
        s.line(30, 35, 32, 21, GLD_M)
        s.circle(31, 19, 3, GLD_B, fill=True)
        s.px(30, 18, GLD_L)
        # Boots
        s.rect(11, 43, 15, 48, SHADOW, fill=True)
        s.rect(20, 43, 24, 48, SHADOW, fill=True)
        s.rect(10, 48, 16, 50, DARK, fill=True)
        s.rect(19, 48, 25, 50, DARK, fill=True)
        s.px(11, 48, ST_M)
        s.px(20, 48, ST_M)

    elif name == "boss_krakenbeard":
        # Seven-Seas Pirate Boss — tricorne hat, eyepatch, teal/red coat & parrot!
        # Wide pirate tricorne hat
        s.polygon([(4, 13), (18, 3), (32, 13), (27, 15), (9, 15)], DARK, fill=True)
        s.polygon([(6, 12), (18, 5), (30, 12)], SHADOW, fill=True)
        s.line(6, 13, 30, 13, GLD_B)
        # Golden skull/anchor crest
        s.circle(18, 10, 2, GLD_B, fill=True)
        s.px(18, 9, GLD_L)
        # Face & bandana
        s.rect(10, 14, 25, 16, RED_B, fill=True)
        bm.rrect(s, 11, 16, 24, 25, SK_M, cut=2)
        bm.rrect(s, 11, 16, 22, 24, SK_L, cut=2)
        # Eyepatch on left eye + gleaming right eye
        s.line(11, 17, 24, 20, DARK)
        s.rect(12, 19, 15, 21, DARK, fill=True)
        s.rect(20, 19, 21, 21, DARK, fill=True)
        s.px(20, 19, CREAM_L)
        # Big dark captain's beard
        s.ellipse(10, 22, 25, 31, DARK, fill=True)
        s.ellipse(11, 22, 23, 29, SHADOW, fill=True)
        s.line(14, 24, 21, 24, RED_M)
        # Sea-teal & crimson captain's coat with gold epaulettes
        s.rect(7, 28, 28, 43, ST_D, fill=True)
        s.rect(8, 28, 25, 42, ST_M, fill=True)
        s.rect(14, 28, 21, 41, CREAM_L, fill=True)
        s.rect(14, 28, 15, 42, RED_B, fill=True)
        s.rect(20, 28, 21, 42, RED_B, fill=True)
        # Gold shoulder epaulettes & big brass belt buckle
        s.rect(6, 27, 11, 29, GLD_B, fill=True)
        s.rect(24, 27, 29, 29, GLD_B, fill=True)
        s.rect(8, 37, 27, 39, WD_D, fill=True)
        s.rect(15, 36, 20, 40, GLD_B, fill=True)
        s.rect(16, 37, 19, 39, WD_D, fill=True)
        # Arms
        s.rect(4, 29, 7, 38, ST_D, fill=True)
        s.rect(4, 38, 7, 40, SK_L, fill=True)
        s.rect(28, 29, 31, 38, ST_D, fill=True)
        s.rect(28, 38, 31, 40, SK_M, fill=True)
        # Cute bright green & red parrot perched on shoulder!
        s.circle(6, 23, 3, GRN_B, fill=True)
        s.px(5, 22, GRN_L)
        s.px(6, 20, RED_B)
        s.px(8, 22, GLD_L)  # beak
        s.line(4, 25, 3, 28, RED_B)  # tail
        # Sea boots
        s.rect(10, 43, 15, 48, WD_D, fill=True)
        s.rect(20, 43, 25, 48, WD_D, fill=True)
        s.rect(9, 48, 16, 50, DARK, fill=True)
        s.rect(19, 48, 26, 50, DARK, fill=True)

    elif name == "boss_luna":
        # Galactic Space Commander — rounded white helmet, aqua visor & retro spacesuit!
        # Tiny golden antenna on helmet
        s.line(25, 10, 29, 4, ST_M)
        s.circle(29, 4, 2, GLD_B, fill=True)
        s.px(29, 3, GLD_L)
        # Big glossy space helmet
        s.circle(17, 15, 9, ST_M, fill=True)
        s.circle(17, 14, 8, CREAM_L, fill=True)
        s.circle(16, 13, 7, CREAM_L, fill=True)
        # Glowing curved aqua/gold visor
        bm.rrect(s, 11, 11, 23, 19, ST_D, cut=2)
        bm.rrect(s, 12, 12, 22, 18, AQUA, cut=2)
        s.line(13, 13, 18, 13, ST_L)
        s.px(13, 14, CREAM_L)
        s.px(20, 16, GLD_L)  # reflected star!
        # Cute smiling face silhouette softly visible behind visor? Keep visor crisp retro-iconic!
        s.rect(11, 22, 23, 24, BRY_M, fill=True)  # plum neck ring
        # Bulky astro suit torso with shoulder pads
        bm.rrect(s, 6, 24, 28, 30, ST_M, cut=2)
        bm.rrect(s, 7, 24, 26, 29, CREAM_L, cut=2)
        s.rect(9, 28, 25, 42, CREAM_M, fill=True)
        s.rect(9, 28, 23, 41, CREAM_L, fill=True)
        # Cosmic plum trim & star emblem chest pack
        s.rect(12, 30, 22, 36, ST_D, fill=True)
        s.rect(13, 31, 21, 35, SHADOW, fill=True)
        s.rect(14, 32, 15, 34, RED_B, fill=True)
        s.rect(17, 32, 18, 34, GRN_B, fill=True)
        s.rect(20, 32, 20, 34, GLD_B, fill=True)
        s.rect(9, 39, 25, 41, BRY_M, fill=True)
        s.rect(16, 39, 18, 41, GLD_B, fill=True)
        # Arms & gloves
        s.rect(5, 29, 9, 37, CREAM_L, fill=True)
        s.rect(4, 36, 9, 39, BRY_M, fill=True)
        s.rect(25, 29, 29, 37, CREAM_M, fill=True)
        s.rect(25, 36, 30, 39, BRY_D, fill=True)
        # Astro boots
        s.rect(10, 42, 15, 48, CREAM_M, fill=True)
        s.rect(19, 42, 24, 48, CREAM_M, fill=True)
        s.rect(9, 47, 16, 50, BRY_M, fill=True)
        s.rect(18, 47, 25, 50, BRY_M, fill=True)
        s.line(10, 47, 14, 47, BRY_L)
        s.line(19, 47, 23, 47, BRY_L)

    elif name == "boss_ignis":
        # Royal Dragon King Final Boss — crimson dragon, golden crown, horns, wings & plum cape!
        # Dragon wings peeking behind shoulders
        s.polygon([(11, 25), (2, 18), (3, 30), (9, 34)], RED_D, fill=True)
        s.polygon([(10, 26), (4, 21), (5, 29)], BRY_M, fill=True)
        s.polygon([(24, 25), (33, 18), (32, 30), (26, 34)], RED_D, fill=True)
        s.polygon([(25, 26), (31, 21), (30, 29)], BRY_M, fill=True)
        # Curved ivory horns
        s.polygon([(10, 12), (6, 4), (13, 9)], CREAM_L, fill=True)
        s.line(7, 5, 11, 10, CREAM_D)
        s.polygon([(25, 12), (29, 4), (22, 9)], CREAM_L, fill=True)
        s.line(28, 5, 24, 10, CREAM_D)
        # Golden royal crown perched between horns!
        s.rect(12, 8, 23, 12, GLD_M, fill=True)
        s.rect(12, 8, 21, 11, GLD_B, fill=True)
        s.polygon([(12, 8), (14, 4), (16, 8)], GLD_B, fill=True)
        s.polygon([(16, 8), (18, 2), (20, 8)], GLD_L, fill=True)
        s.polygon([(20, 8), (22, 4), (23, 8)], GLD_B, fill=True)
        s.px(18, 9, RED_B)
        s.px(14, 10, AQUA)
        s.px(21, 10, GRN_B)
        # Friendly-epic dragon head & snout
        bm.rrect(s, 10, 12, 25, 23, RED_M, cut=2)
        bm.rrect(s, 10, 12, 23, 21, RED_B, cut=2)
        # Golden dragon eyes + cheerful snout grin!
        s.rect(12, 15, 14, 17, GLD_L, fill=True)
        s.px(13, 16, DARK)
        s.rect(21, 15, 23, 17, GLD_L, fill=True)
        s.px(22, 16, DARK)
        # Snout ridge & nostrils + happy grin with little fangs
        s.rect(13, 19, 22, 22, RED_L, fill=True)
        s.px(15, 20, DARK)
        s.px(20, 20, DARK)
        s.line(14, 22, 21, 22, DARK)
        s.px(15, 22, CREAM_L)
        s.px(20, 22, CREAM_L)
        # Royal plum cape & golden belly scales
        s.polygon([(7, 24), (28, 24), (31, 45), (4, 45)], BRY_D, fill=True)
        s.polygon([(7, 24), (24, 24), (25, 45), (4, 45)], BRY_M, fill=True)
        s.rect(10, 24, 25, 27, CREAM_L, fill=True)
        s.px(13, 25, DARK)
        s.px(18, 26, DARK)
        s.px(22, 25, DARK)
        s.ellipse(12, 27, 23, 44, GLD_M, fill=True)
        s.ellipse(13, 27, 22, 43, GLD_B, fill=True)
        for sy in (30, 34, 38, 42):
            s.line(14, sy, 21, sy, GLD_D)
        s.line(14, 29, 20, 29, GLD_L)
        # Strong little clawed dragon feet
        s.rect(10, 44, 15, 49, RED_B, fill=True)
        s.rect(20, 44, 25, 49, RED_B, fill=True)
        s.px(10, 49, CREAM_L)
        s.px(12, 49, CREAM_L)
        s.px(20, 49, CREAM_L)
        s.px(22, 49, CREAM_L)

    s.outline(DARK, where="outside")


def build_boss_customers() -> dict[str, Image.Image]:
    s = bm.new_sprite(36, 52)
    out: dict[str, Image.Image] = {}
    for i, name in enumerate(BOSS_ORDER):
        if i > 0:
            s.add_frame(copy=False)
            s.use(frame=i + 1)
        draw_boss_sprite(s, name)
        img = s.composite(i + 1)
        out[name] = img
        save_nearest(img, PREVIEWS_DIR / f"{name}_4x.png", scale=4)
    s.set_duration(500, frames="all")
    s.save_spritesheet(str(ASSETS_DIR / "boss-customers.png"), scale=1, padding=0)
    s.preview(str(PREVIEWS_DIR / "boss_customers_preview.png"), scale=4, cols=4)
    s.stats()
    return out


def build_pwa_icons(ellie_idle: Image.Image) -> None:
    """Create crisp nearest-neighbor iPad/PWA app icons featuring Chef Ellie (opaque bg for iOS)."""
    base = bm.new_sprite(48, 48)
    base.rect(0, 0, 47, 47, DARK, fill=True)
    bm.rrect(base, 2, 2, 45, 45, RED_B, cut=4)
    bm.rrect(base, 4, 4, 43, 43, GLD_B, cut=3)
    bm.rrect(base, 6, 6, 41, 41, GRN_D, cut=2)
    bm.rrect(base, 7, 7, 40, 40, CREAM_L, cut=2)
    icon_48 = base.composite(1)
    icon_48.alpha_composite(ellie_idle, (8, 3))
    for fname, sz in [("apple-touch-icon.png", 180), ("icon-192.png", 192), ("icon-512.png", 512)]:
        resized = icon_48.resize((sz, sz), Image.Resampling.NEAREST)
        resized.save(ASSETS_DIR / fname)
    print("Generated iPad/PWA icons: apple-touch-icon.png (180), icon-192.png, icon-512.png")


def main() -> None:
    print("Building production assets for Hungries Restaurant (with Bosses & iPad icons!)...")
    ellie_frames, _ = build_new_chef_ellie()
    _, vips = bm.build_vip_customers()
    bosses = build_boss_customers()
    items = bm.build_items_atlas()
    bg = build_walkable_bg()
    build_pwa_icons(ellie_frames[0])

    # Compose updated preview scenes with the nicer Chef Ellie too (for mockup PDF sync)
    from PIL import ImageDraw
    mayor = vips["mayor_barnaby"]
    dish_egg = items["dish_egg_toast"]

    def make_scene(ellie_img: Image.Image, ellie_pos: tuple[int, int], with_dish: bool = False, dots: bool = False, cooking: bool = False) -> Image.Image:
        sc = bg.copy()
        d = ImageDraw.Draw(sc)
        if dots:
            bm.draw_walking_dots(sc, [
                (330, 146), (318, 166), (294, 178), (262, 180),
                (230, 180), (200, 174), (174, 164), (150, 150),
            ])
        d.ellipse([226, 128, 250, 134], fill=bm.hex2rgba(BRY_D))
        ex, ey = ellie_pos
        shadow_col = CREAM_D if ex < 190 else BRY_D
        d.ellipse([ex + 6, ey + 40, ex + 26, ey + 45], fill=bm.hex2rgba(shadow_col))
        if cooking:
            d.ellipse([29, 36, 41, 48], fill=bm.hex2rgba(RED_B))
            d.ellipse([31, 38, 39, 46], fill=bm.hex2rgba(GLD_L))
            sc.alpha_composite(items["frying_pan"], (23, 30))
            d.rectangle([33, 25, 34, 26], fill=bm.hex2rgba(CREAM_L))
            d.rectangle([36, 22, 37, 23], fill=bm.hex2rgba(ST_L))
        sc.alpha_composite(mayor, (222, 82))
        if with_dish:
            sc.alpha_composite(dish_egg, (276, 96))
            for spx, spy in [(216, 80), (258, 78), (264, 98), (304, 88), (346, 82), (242, 70)]:
                bm.draw_sparkle(sc, spx, spy, GLD_L)
            # Bell ring lines
            d.line([280, 72, 277, 69], fill=bm.hex2rgba(GLD_L))
            d.line([296, 72, 299, 69], fill=bm.hex2rgba(GLD_L))
            d.point((288, 69), fill=bm.hex2rgba(GLD_L))
        sc.alpha_composite(ellie_img, ellie_pos)
        return sc

    sc1 = make_scene(ellie_frames[0], (314, 86), dots=True)
    sc2 = make_scene(ellie_frames[0], (44, 62), cooking=True)
    sc3 = make_scene(ellie_frames[8], (314, 86), with_dish=True)
    save_nearest(sc1, ASSETS_DIR / "scene-overview.png", scale=1)
    save_nearest(sc1, PREVIEWS_DIR / "scene_1_overview_4x.png", scale=4)
    save_nearest(sc2, ASSETS_DIR / "scene-cooking.png", scale=1)
    save_nearest(sc2, PREVIEWS_DIR / "scene_2_cooking_4x.png", scale=4)
    save_nearest(sc3, ASSETS_DIR / "scene-serving.png", scale=1)
    save_nearest(sc3, PREVIEWS_DIR / "scene_3_serving_4x.png", scale=4)

    # Export embedded atlas_payload.json for single-file index.html bundler
    payload = {
        "restaurant_bg": png_b64(bg, 1),
        "chef_ellie": {name: png_b64(img, 1) for name, img in zip(ELLIE_FRAME_NAMES, ellie_frames)},
        "chef_ellie_ui": {
            "idle": png_b64(ellie_frames[0], 3),
            "cheer": png_b64(ellie_frames[8], 3),
            "carry": png_b64(ellie_frames[6], 3),
        },
        "vips": {k: png_b64(v, 1) for k, v in vips.items()},
        "vips_ui": {k: png_b64(v, 2) for k, v in vips.items()},
        "bosses": {k: png_b64(v, 1) for k, v in bosses.items()},
        "bosses_ui": {k: png_b64(v, 2) for k, v in bosses.items()},
        "items": {k: png_b64(v, 1) for k, v in items.items()},
        "items_ui": {k: png_b64(v, 2) for k, v in items.items()},
        "palette": bm.HUNGRIES_PALETTE,
    }
    (HERE / "atlas_payload.json").write_text(json.dumps(payload))
    print(f"Wrote atlas_payload.json ({(HERE / 'atlas_payload.json').stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
