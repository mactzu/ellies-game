#!/usr/bin/env python3
"""Build a 4-page landscape visual mockup PDF for Hungries Restaurant (Ellie's Game).

Embeds pre-upscaled nearest-neighbor PNGs as base64 data URIs so PDF viewers render
razor-sharp pixel art with zero bilinear blur.
"""
from __future__ import annotations

import base64
import html
import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT_ROOT = HERE.parent.parent
PREVIEWS_DIR = HERE / "previews"
DECK_HTML = HERE / "mockup_deck.html"
OUT_PDF = PROJECT_ROOT / "Hungries-Restaurant-Mockup.pdf"


def b64_png(filename: str) -> str:
    data = (PREVIEWS_DIR / filename).read_bytes()
    return f"data:image/png;base64,{base64.b64encode(data).decode('ascii')}"


def item_img(name: str, size: int = 44, cls: str = "") -> str:
    cls_attr = f' class="{cls}"' if cls else ""
    return f'<img src="{b64_png(f"item_{name}_3x.png")}" width="{size}" height="{size}"{cls_attr} alt="{html.escape(name)}">'


def vip_img(name: str, w: int = 64, h: int = 96) -> str:
    return f'<img src="{b64_png(f"vip_{name}_4x.png")}" width="{w}" height="{h}" alt="{html.escape(name)}">'


def ellie_portrait_img(which: str, w: int = 54, h: int = 74) -> str:
    return f'<img src="{b64_png(f"chef_ellie_{which}_6x.png")}" width="{w}" height="{h}" alt="Chef Ellie">'


def main() -> None:
    meta = json.loads((HERE / "mockup_meta.json").read_text())

    sc1 = b64_png("scene_1_overview_4x.png")
    sc2 = b64_png("scene_2_cooking_4x.png")
    sc3 = b64_png("scene_3_serving_4x.png")
    ellie_idle = b64_png("chef_ellie_idle_6x.png")
    ellie_serve = b64_png("chef_ellie_serve_6x.png")

    # Palette groups HTML
    pal_groups_html = []
    for label, colors in meta["palette_groups"]:
        swatches = "".join(
            f'<div class="sw" title="{c}"><span class="sw-box" style="background:{c}"></span><span class="sw-hex">{c.upper()}</span></div>'
            for c in colors
        )
        pal_groups_html.append(
            f'<div class="pal-group"><div class="pal-label">{html.escape(label)}</div><div class="pal-row">{swatches}</div></div>'
        )
    palette_html = "".join(pal_groups_html)

    # Item catalog HTML
    def cat_card(title: str, subtitle: str, accent: str, items: list[tuple[str, str]]) -> str:
        tiles = "".join(
            f'<div class="cat-item">{item_img(k, 40)}<span>{html.escape(lbl)}</span></div>'
            for k, lbl in items
        )
        return (
            f'<div class="cat-card" style="border-top-color:{accent}">'
            f'<div class="cat-head"><strong style="color:{accent}">{html.escape(title)}</strong>'
            f'<span class="cat-sub">{html.escape(subtitle)}</span></div>'
            f'<div class="cat-grid">{tiles}</div></div>'
        )

    catalog_html = "".join([
        cat_card("Cupboards", "Pots, Pans & Plates", "#c98b5b", [
            ("frying_pan", "Frying Pan"),
            ("soup_pot", "Soup Pot"),
            ("mixing_bowl", "Mix Bowl"),
            ("dinner_plate", "Dinner Plate"),
            ("soup_bowl", "Soup Bowl"),
            ("dessert_plate", "Dessert Plate"),
        ]),
        cat_card("Fridges", "Cold & Fresh", "#627c99", [
            ("butter", "Butter"),
            ("eggs", "Eggs"),
            ("cheese", "Cheese"),
            ("milk", "Milk"),
            ("beef_patty", "Beef Patty"),
            ("fresh_fish", "Fresh Fish"),
            ("lettuce_tomato", "Lettuce/Tom."),
            ("strawberries", "Strawberries"),
            ("whipped_cream", "Whip Cream"),
        ]),
        cat_card("Pantry", "Dry Goods & Sauces", "#cf4e41", [
            ("toast_bread", "Toast Bread"),
            ("pasta", "Pasta"),
            ("tomato_sauce", "Tomato Sauce"),
            ("burger_bun", "Burger Bun"),
            ("flour", "Flour"),
            ("herbs_spices", "Herbs/Spices"),
            ("chocolate", "Chocolate"),
        ]),
        cat_card("Fun Decoys", "Red Herrings!", "#7c3f8a", [
            ("teapot", "Teapot"),
            ("coffee_mug", "Coffee Mug"),
            ("pickle_jar", "Pickle Jar"),
            ("fizzy_soda", "Fizzy Soda"),
            ("hot_chili", "Hot Chili"),
            ("honey_jar", "Honey Jar"),
        ]),
    ])

    # Cast showcase HTML (Page 3)
    vips = [
        ("mayor_barnaby", "Order #1 • Mayor Barnaby", "Sunny Egg on Toast", "dish_egg_toast", "Friendly mayor with a big morning appetite!"),
        ("critic_colette", "Order #2 • Critic Colette", "Cozy Tomato Pasta", "dish_tomato_pasta", "Writes glowing reviews in her golden notebook."),
        ("sir_reginald", "Order #3 • Sir Reginald", "Royal Cheeseburger", "dish_cheeseburger", "Loves crisp lettuce and melted crown cheese."),
        ("pop_star_nova", "Order #4 • Pop Star Nova", "Golden Berry Pancakes", "dish_berry_pancakes", "Needs a fluffy stack before the big concert!"),
        ("prof_pumpernickel", "Order #5 • Prof. Pumpernickel", "Creamy Fish Chowder", "dish_fish_chowder", "Studies soup aroma with his magnifying glass."),
        ("queen_clementine", "Order #6 • Queen Clementine", "Crown Chocolate Tart", "dish_chocolate_tart", "The grand finale royal dessert request!"),
    ]
    vip_cards_html = "".join(
        f'''<div class="vip-card">
          <div class="vip-sprite-wrap">{vip_img(key, 64, 96)}</div>
          <div class="vip-info">
            <div class="vip-tag">{html.escape(tag)}</div>
            <div class="vip-dish-row">
              {item_img(dish_key, 36)}
              <div>
                <div class="vip-dish-name">{html.escape(dish_name)}</div>
                <div class="vip-blurb">{html.escape(blurb)}</div>
              </div>
            </div>
          </div>
        </div>'''
        for key, tag, dish_name, dish_key, blurb in vips
    )

    # 6 Recipe sequence strips HTML (Page 4)
    recipes = [
        ("1. Mayor Barnaby", "Sunny Egg on Toast", "dish_egg_toast", [
            ("item", "frying_pan", "Pan"),
            ("item", "butter", "Butter"),
            ("item", "eggs", "Eggs"),
            ("action", "COOK", "Sizzle"),
            ("item", "dinner_plate", "Plate"),
            ("item", "toast_bread", "Toast"),
        ]),
        ("2. Critic Colette", "Cozy Tomato Pasta", "dish_tomato_pasta", [
            ("item", "soup_pot", "Pot"),
            ("item", "pasta", "Pasta"),
            ("item", "tomato_sauce", "Sauce"),
            ("action", "SIMMER", "Stove"),
            ("item", "soup_bowl", "Bowl"),
            ("item", "cheese", "Cheese"),
        ]),
        ("3. Sir Reginald", "Royal Cheeseburger", "dish_cheeseburger", [
            ("item", "frying_pan", "Pan"),
            ("item", "beef_patty", "Patty"),
            ("item", "cheese", "Cheese"),
            ("action", "GRILL", "Stove"),
            ("item", "dinner_plate", "Plate"),
            ("item", "burger_bun", "Bun"),
            ("item", "lettuce_tomato", "Toppings"),
        ]),
        ("4. Pop Star Nova", "Berry Pancakes", "dish_berry_pancakes", [
            ("item", "mixing_bowl", "Bowl"),
            ("item", "flour", "Flour*"),
            ("item", "milk", "Milk*"),
            ("item", "eggs", "Eggs*"),
            ("item", "frying_pan", "Pan"),
            ("action", "FLIP", "Cook"),
            ("item", "dessert_plate", "Plate"),
            ("item", "strawberries", "Berries"),
        ]),
        ("5. Prof. Pumpernickel", "Fish Chowder", "dish_fish_chowder", [
            ("item", "soup_pot", "Pot"),
            ("item", "butter", "Butter"),
            ("item", "fresh_fish", "Fish"),
            ("item", "milk", "Milk"),
            ("item", "herbs_spices", "Herbs"),
            ("action", "SIMMER", "Stove"),
            ("item", "soup_bowl", "Bowl"),
        ]),
        ("6. Queen Clementine", "Crown Choc. Tart", "dish_chocolate_tart", [
            ("item", "mixing_bowl", "Bowl"),
            ("item", "flour", "Flour*"),
            ("item", "butter", "Butter*"),
            ("item", "chocolate", "Choc.*"),
            ("action", "BAKE", "Oven"),
            ("item", "dessert_plate", "Plate"),
            ("item", "whipped_cream", "Cream"),
            ("item", "strawberries", "Berries"),
        ]),
    ]
    recipe_rows_html = []
    for who, dish, dish_key, steps in recipes:
        step_parts = []
        for idx, (kind, val, label) in enumerate(steps):
            if idx > 0:
                step_parts.append('<span class="arr">&rsaquo;</span>')
            if kind == "item":
                step_parts.append(
                    f'<div class="r-step">{item_img(val, 28)}<span>{html.escape(label)}</span></div>'
                )
            else:
                step_parts.append(
                    f'<div class="r-step r-action"><b>{html.escape(val)}</b><span>{html.escape(label)}</span></div>'
                )
        recipe_rows_html.append(
            f'''<div class="recipe-row">
              <div class="recipe-lead">
                {item_img(dish_key, 34)}
                <div>
                  <div class="recipe-dish">{html.escape(dish)}</div>
                  <div class="recipe-who">{html.escape(who)}</div>
                </div>
              </div>
              <div class="recipe-steps">{"".join(step_parts)}<span class="arr">&rsaquo;</span><div class="r-step r-serve"><b>SERVE</b><span>Counter</span></div></div>
            </div>'''
        )

    # Shelf drawers HTML (Page 2)
    def shelf_tile(icon: str, label: str, state_cls: str = "", badge: str = "") -> str:
        badge_html = f'<span class="sh-badge {state_cls}">{html.escape(badge)}</span>' if badge else ""
        return (
            f'<div class="sh-slot {state_cls}">'
            f'{badge_html}{item_img(icon, 48)}'
            f'<span class="sh-name">{html.escape(label)}</span></div>'
        )

    cupboard_drawer = "".join([
        shelf_tile("frying_pan", "Frying Pan", "picked", "IN TRAY"),
        shelf_tile("soup_pot", "Soup Pot"),
        shelf_tile("mixing_bowl", "Mix Bowl"),
        shelf_tile("teapot", "Teapot", "decoy", "DECOY"),
        shelf_tile("dinner_plate", "Dinner Plate", "needed", "NEEDED"),
        shelf_tile("soup_bowl", "Soup Bowl"),
        shelf_tile("dessert_plate", "Dessert Plate"),
        shelf_tile("coffee_mug", "Coffee Mug", "decoy", "DECOY"),
    ])

    fridge_drawer = "".join([
        shelf_tile("butter", "Butter", "picked", "IN TRAY"),
        shelf_tile("eggs", "Eggs", "selected", "PICK!"),
        shelf_tile("cheese", "Cheese"),
        shelf_tile("pickle_jar", "Pickle Jar", "decoy", "DECOY"),
        shelf_tile("milk", "Milk"),
        shelf_tile("beef_patty", "Beef Patty"),
        shelf_tile("strawberries", "Strawberries"),
        shelf_tile("fizzy_soda", "Fizzy Soda", "decoy", "DECOY"),
    ])

    html_doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Hungries Restaurant — Visual Mockup Deck</title>
<style>
  @page {{ size: 1440px 810px; margin: 0; }}
  * {{ box-sizing: border-box; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
  html, body {{
    margin: 0; padding: 0; width: 1440px;
    background: #1a1c2c; color: #f7f3e8;
    font-family: "DejaVu Sans", "Liberation Sans", system-ui, sans-serif;
  }}
  .mono {{ font-family: "DejaVu Sans Mono", "JetBrainsMono Nerd Font", monospace; }}
  .page {{
    width: 1440px; height: 810px;
    overflow: hidden;
    page-break-after: always; break-after: page;
    position: relative;
    background:
      radial-gradient(circle at 12% 10%, rgba(207, 78, 65, 0.14), transparent 40%),
      radial-gradient(circle at 88% 85%, rgba(54, 171, 110, 0.14), transparent 42%),
      #1a1c2c;
    padding: 24px 32px;
    display: flex; flex-direction: column; gap: 14px;
  }}
  .page:last-child {{ page-break-after: auto; break-after: auto; }}

  /* Shared Deck Header / Footer */
  .deck-top {{
    display: flex; justify-content: space-between; align-items: center;
    border-bottom: 2px solid #3c4b66; padding-bottom: 8px;
  }}
  .deck-title {{
    display: flex; align-items: center; gap: 12px;
    font-size: 20px; font-weight: 800; letter-spacing: 0.4px; color: #f7f3e8;
  }}
  .pill-tag {{
    background: #cf4e41; color: #f7f3e8; font-size: 11px; font-weight: 800;
    padding: 3px 9px; border-radius: 4px; letter-spacing: 0.8px; text-transform: uppercase;
  }}
  .pill-tag.green {{ background: #217a59; }}
  .pill-tag.berry {{ background: #7c3f8a; }}
  .pill-tag.gold {{ background: #d1892e; color: #1a1c2c; }}
  .deck-meta {{ font-size: 12px; color: #c9e0ea; font-weight: 600; }}

  .deck-foot {{
    margin-top: auto;
    display: flex; justify-content: space-between; align-items: center;
    font-size: 11.5px; color: #b8b0a8;
    border-top: 1px solid rgba(201, 224, 234, 0.18); padding-top: 7px;
  }}

  /* Pixel-art game window chrome */
  .game-win {{
    background: #2b2a42;
    border: 4px solid #1a1c2c;
    box-shadow: 0 0 0 2px #c98b5b, 0 12px 30px rgba(0,0,0,0.45);
    border-radius: 10px;
    overflow: hidden;
    display: flex; flex-direction: column;
  }}
  .marquee-bar {{
    background: linear-gradient(180deg, #3c4b66 0%, #2b2a42 100%);
    border-bottom: 3px solid #1a1c2c;
    padding: 7px 14px;
    display: flex; justify-content: space-between; align-items: center; gap: 10px;
  }}
  .brand-sign {{
    background: #f7f3e8; color: #1a1c2c;
    border: 3px solid #3b5dc9;
    outline: 2px solid #1a1c2c;
    padding: 3px 14px; border-radius: 5px;
    font-weight: 900; font-size: 18px; letter-spacing: 1px;
    box-shadow: inset 0 -2px 0 #dfd7c8;
  }}
  .hud-group {{ display: flex; align-items: center; gap: 7px; }}
  .hud-pill {{
    background: #1a1c2c; border: 2px solid #627c99; border-radius: 5px;
    padding: 4px 8px; font-size: 11.5px; font-weight: 700; color: #f7f3e8;
    white-space: nowrap;
  }}
  .hud-pill.order {{ border-color: #f0be46; color: #fae588; }}
  .hud-pill.stars {{ border-color: #f0be46; color: #f0be46; }}
  .hud-pill.btn {{ background: #3c4b66; border-color: #91b0c4; color: #f7f3e8; }}

  /* Scene canvas wrapper with crisp floating labels */
  .scene-wrap {{
    position: relative; line-height: 0; background: #3d221f;
  }}
  .scene-wrap img.scene-img {{
    display: block; width: 100%; height: auto;
  }}
  .station-badge {{
    position: absolute;
    background: rgba(26, 28, 44, 0.92);
    color: #f7f3e8;
    border: 2px solid #f7f3e8;
    border-radius: 5px;
    padding: 2px 7px;
    font-size: 10.5px; font-weight: 800; line-height: 1.2;
    letter-spacing: 0.4px;
    text-transform: uppercase;
    box-shadow: 0 2px 0 #1a1c2c;
  }}
  .station-badge.red {{ border-color: #ed8068; color: #fae588; background: rgba(108, 36, 48, 0.94); }}
  .station-badge.green {{ border-color: #88d47c; color: #f7f3e8; background: rgba(25, 77, 66, 0.95); }}
  .station-badge.blue {{ border-color: #c9e0ea; color: #f7f3e8; background: rgba(60, 75, 102, 0.94); }}
  .station-badge.wood {{ border-color: #f0be46; color: #fae588; background: rgba(61, 34, 31, 0.94); }}

  .speech-bubble {{
    position: absolute;
    background: #f7f3e8; color: #1a1c2c;
    border: 3px solid #1a1c2c;
    border-radius: 10px;
    padding: 6px 10px;
    font-size: 12px; font-weight: 800; line-height: 1.25;
    box-shadow: 0 4px 0 rgba(26,28,44,0.6);
  }}
  .speech-bubble::after {{
    content: ""; position: absolute; bottom: -10px; left: 32px;
    border-width: 10px 8px 0 8px; border-style: solid;
    border-color: #1a1c2c transparent transparent transparent;
  }}
  .speech-bubble.ellie::after {{ left: auto; right: 26px; }}
  .speech-bubble .sb-sub {{ display: block; font-size: 10.5px; color: #693b2c; font-weight: 700; margin-top: 2px; }}

  /* Bottom recipe & tray bar on Page 1 */
  .tray-bar {{
    background: #3d221f; border-top: 3px solid #1a1c2c;
    padding: 8px 12px;
    display: flex; justify-content: space-between; align-items: center; gap: 12px;
  }}
  .seq-box {{ display: flex; align-items: center; gap: 6px; }}
  .seq-label {{ font-size: 10px; font-weight: 800; color: #fae588; letter-spacing: 0.7px; text-transform: uppercase; margin-right: 4px; }}
  .seq-slot {{
    width: 64px; height: 58px;
    background: #2b2a42; border: 2px solid #995d3e; border-radius: 6px;
    display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 2px;
    font-size: 9.5px; font-weight: 700; color: #dfd7c8;
  }}
  .seq-slot.active {{ border-color: #f0be46; background: #4a254d; color: #fae588; }}
  .seq-slot.cook {{ border-color: #cf4e41; background: #6c2430; color: #fae588; }}
  .seq-slot b {{ font-size: 11px; color: #fae588; }}
  .seq-arr {{ color: #f0be46; font-size: 18px; font-weight: 900; }}
  .tray-carry {{
    background: #2b2a42; border: 2px solid #36ab6e; border-radius: 6px;
    padding: 5px 10px; display: flex; flex-direction: column; align-items: center; gap: 2px;
    min-width: 196px;
  }}
  .tray-carry-title {{ font-size: 9.5px; font-weight: 800; color: #88d47c; letter-spacing: 0.6px; text-transform: uppercase; }}
  .tray-slots {{ display: flex; gap: 5px; }}
  .t-empty {{
    width: 29px; height: 32px; border: 2px dashed #627c99; border-radius: 4px;
    background: rgba(26,28,44,0.45); display: grid; place-items: center; font-size: 9px; color: #91b0c4;
  }}

  /* Page 1 layout */
  .p1-body {{ display: flex; gap: 24px; align-items: stretch; flex: 1; min-height: 0; }}
  .p1-left {{ width: 968px; display: flex; flex-direction: column; justify-content: center; }}
  .p1-right {{
    flex: 1; display: flex; flex-direction: column; gap: 12px; justify-content: center;
  }}
  .info-card {{
    background: #2b2a42; border: 2px solid #3c4b66; border-left: 5px solid #36ab6e;
    border-radius: 8px; padding: 12px 14px;
  }}
  .info-card.red {{ border-left-color: #cf4e41; }}
  .info-card.gold {{ border-left-color: #f0be46; }}
  .info-card.berry {{ border-left-color: #c462b0; }}
  .info-card h3 {{ margin: 0 0 6px; font-size: 13.5px; color: #fae588; letter-spacing: 0.3px; }}
  .info-card ul {{ margin: 0; padding-left: 16px; font-size: 12px; line-height: 1.5; color: #dfd7c8; }}
  .info-card li strong {{ color: #f7f3e8; }}
  .info-card p {{ margin: 0; font-size: 12px; line-height: 1.48; color: #dfd7c8; }}
  .key-cap {{
    display: inline-block; background: #1a1c2c; border: 1.5px solid #91b0c4;
    border-radius: 4px; padding: 0 5px; font-size: 10.5px; font-weight: 800; color: #fae588;
  }}

  /* Page 2 layout */
  .p2-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 22px; flex: 1; min-height: 0; align-items: stretch; }}
  .panel-box {{
    background: #2b2a42; border: 3px solid #1a1c2c; box-shadow: 0 0 0 2px #627c99;
    border-radius: 10px; padding: 14px 16px; display: flex; flex-direction: column; gap: 11px;
  }}
  .panel-box.warm {{ box-shadow: 0 0 0 2px #c98b5b; }}
  .panel-head {{ display: flex; justify-content: space-between; align-items: center; }}
  .panel-head h2 {{ margin: 0; font-size: 16px; color: #fae588; }}
  .panel-head span {{ font-size: 11px; color: #c9e0ea; font-weight: 700; }}

  .drawer-mock {{
    background: #693b2c; border: 3px solid #1a1c2c; border-radius: 8px; padding: 10px 12px;
  }}
  .drawer-mock.fridge {{ background: #3c4b66; }}
  .drawer-title {{
    display: flex; justify-content: space-between; align-items: center;
    margin-bottom: 8px; font-size: 12.5px; font-weight: 900; color: #f7f3e8;
    letter-spacing: 0.4px; text-transform: uppercase;
  }}
  .drawer-title small {{ font-size: 10.5px; color: #fae588; font-weight: 700; text-transform: none; }}
  .shelf-grid {{
    display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px;
    background: rgba(26, 28, 44, 0.38); padding: 9px; border-radius: 6px;
    border-bottom: 5px solid #3d221f;
  }}
  .drawer-mock.fridge .shelf-grid {{ border-bottom-color: #91b0c4; background: rgba(201, 224, 234, 0.14); }}
  .sh-slot {{
    position: relative; background: #1a1c2c; border: 2px solid #995d3e; border-radius: 6px;
    padding: 9px 4px 6px; display: flex; flex-direction: column; align-items: center; gap: 3px;
  }}
  .drawer-mock.fridge .sh-slot {{ border-color: #91b0c4; }}
  .sh-slot.picked {{ border-color: #36ab6e; background: #194d42; }}
  .sh-slot.needed {{ border-color: #f0be46; }}
  .sh-slot.selected {{ border-color: #fae588; box-shadow: 0 0 0 2px #f0be46; background: #2b2a42; }}
  .sh-slot.decoy {{ border-color: #7c3f8a; opacity: 0.92; }}
  .sh-name {{ font-size: 10.5px; font-weight: 700; color: #f7f3e8; text-align: center; }}
  .sh-badge {{
    position: absolute; top: -7px; right: 4px;
    font-size: 8.5px; font-weight: 900; padding: 1px 5px; border-radius: 3px;
    background: #f0be46; color: #1a1c2c; letter-spacing: 0.3px;
  }}
  .sh-badge.picked {{ background: #36ab6e; color: #f7f3e8; }}
  .sh-badge.decoy {{ background: #7c3f8a; color: #f7f3e8; }}
  .sh-badge.selected {{ background: #fae588; color: #1a1c2c; }}

  .helper-strip {{
    background: #194d42; border: 2px solid #88d47c; border-radius: 7px;
    padding: 8px 12px; font-size: 11.5px; color: #f7f3e8; line-height: 1.4;
  }}
  .hint-card {{
    background: #f7f3e8; color: #1a1c2c; border: 3px solid #1a1c2c;
    border-left: 8px solid #cf4e41; border-radius: 8px;
    padding: 9px 12px; display: flex; align-items: center; gap: 12px;
  }}
  .hint-card img {{ flex-shrink: 0; }}
  .hint-card .hc-kicker {{ font-size: 10px; font-weight: 900; color: #cf4e41; text-transform: uppercase; letter-spacing: 0.6px; }}
  .hint-card .hc-text {{ font-size: 12.5px; font-weight: 800; line-height: 1.3; margin-top: 2px; }}
  .stove-progress {{
    background: #3d221f; border: 2px solid #c98b5b; border-radius: 8px;
    padding: 9px 10px; display: flex; align-items: center; justify-content: space-between; gap: 4px;
  }}
  .sp-chip {{
    flex: 1; background: #2b2a42; border: 2px solid #627c99; border-radius: 6px;
    padding: 5px 4px; display: flex; flex-direction: column; align-items: center; gap: 2px;
    font-size: 9.5px; font-weight: 800; color: #dfd7c8;
  }}
  .sp-chip.done {{ border-color: #36ab6e; background: #194d42; color: #f7f3e8; }}
  .sp-chip.now {{ border-color: #f0be46; background: #6c2430; color: #fae588; }}
  .sp-chip .sp-check {{ color: #88d47c; font-size: 10px; }}

  /* Page 3 layout */
  .p3-grid {{ display: grid; grid-template-columns: 628px 1fr; gap: 22px; flex: 1; min-height: 0; }}
  .p3-left {{ display: flex; flex-direction: column; gap: 12px; }}
  .win-banner {{
    background: linear-gradient(90deg, #194d42 0%, #217a59 50%, #194d42 100%);
    border: 3px solid #f0be46; border-radius: 10px;
    padding: 12px 16px; display: flex; justify-content: space-between; align-items: center;
  }}
  .win-banner h2 {{ margin: 0; font-size: 19px; color: #fae588; }}
  .win-banner p {{ margin: 3px 0 0; font-size: 12px; color: #f7f3e8; }}
  .win-stars {{ font-size: 28px; color: #fae588; letter-spacing: 3px; text-shadow: 0 2px 0 #1a1c2c; }}

  .cookbook-preview {{
    background: #f7f3e8; color: #1a1c2c; border: 3px solid #693b2c;
    border-radius: 10px; padding: 11px 14px; display: flex; align-items: center; gap: 14px;
    box-shadow: 0 4px 0 #1a1c2c;
  }}
  .cookbook-preview h3 {{ margin: 0 0 3px; font-size: 14px; color: #6c2430; }}
  .cookbook-preview p {{ margin: 0; font-size: 11.5px; color: #3d221f; line-height: 1.38; }}
  .stamp {{
    margin-left: auto; border: 3px solid #217a59; color: #217a59;
    border-radius: 6px; padding: 4px 9px; font-size: 11px; font-weight: 900;
    transform: rotate(-6deg); letter-spacing: 0.6px; text-transform: uppercase;
  }}

  .p3-right {{ display: flex; flex-direction: column; gap: 11px; }}
  .ellie-hero {{
    background: #2b2a42; border: 3px solid #36ab6e; border-radius: 10px;
    padding: 10px 14px; display: flex; align-items: center; gap: 14px;
  }}
  .ellie-hero h2 {{ margin: 0; font-size: 17px; color: #88d47c; }}
  .ellie-hero p {{ margin: 3px 0 0; font-size: 11.5px; color: #dfd7c8; line-height: 1.38; }}
  .ellie-poses {{ display: flex; gap: 8px; flex-shrink: 0; background: #1a1c2c; padding: 6px 8px; border-radius: 8px; }}
  .vip-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 10px; flex: 1; }}
  .vip-card {{
    background: #2b2a42; border: 2px solid #627c99; border-radius: 9px;
    padding: 8px 10px; display: flex; align-items: center; gap: 10px;
  }}
  .vip-sprite-wrap {{
    width: 72px; height: 104px; flex-shrink: 0;
    background: #1a1c2c; border: 2px solid #c98b5b; border-radius: 6px;
    display: grid; place-items: center;
  }}
  .vip-info {{ display: flex; flex-direction: column; gap: 6px; min-width: 0; }}
  .vip-tag {{ font-size: 11px; font-weight: 900; color: #fae588; letter-spacing: 0.2px; }}
  .vip-dish-row {{ display: flex; align-items: center; gap: 7px; background: rgba(26,28,44,0.55); padding: 5px 6px; border-radius: 6px; }}
  .vip-dish-name {{ font-size: 12px; font-weight: 800; color: #f7f3e8; }}
  .vip-blurb {{ font-size: 10px; color: #c9e0ea; line-height: 1.25; margin-top: 2px; }}

  /* Page 4 layout */
  .p4-catalog {{ display: grid; grid-template-columns: 0.92fr 1.25fr 1fr 0.9fr; gap: 12px; }}
  .cat-card {{
    background: #2b2a42; border: 2px solid #3c4b66; border-top: 5px solid #c98b5b;
    border-radius: 8px; padding: 9px 10px;
  }}
  .cat-head {{ display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 7px; }}
  .cat-head strong {{ font-size: 13px; text-transform: uppercase; letter-spacing: 0.4px; }}
  .cat-sub {{ font-size: 10px; color: #c9e0ea; font-weight: 600; }}
  .cat-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 6px; }}
  .cat-item {{
    background: #1a1c2c; border: 1.5px solid #3c4b66; border-radius: 5px;
    padding: 4px 2px; display: flex; flex-direction: column; align-items: center; gap: 2px;
    font-size: 9px; font-weight: 700; color: #dfd7c8; text-align: center;
  }}

  .pal-bar {{
    background: #2b2a42; border: 2px solid #3c4b66; border-radius: 8px;
    padding: 7px 12px; display: flex; justify-content: space-between; align-items: center; gap: 8px;
  }}
  .pal-group {{ display: flex; flex-direction: column; gap: 3px; }}
  .pal-label {{ font-size: 8.5px; font-weight: 800; color: #c9e0ea; text-transform: uppercase; letter-spacing: 0.4px; }}
  .pal-row {{ display: flex; gap: 3px; }}
  .sw {{ display: flex; flex-direction: column; align-items: center; gap: 1px; }}
  .sw-box {{ width: 28px; height: 18px; border-radius: 3px; border: 1.5px solid #1a1c2c; display: block; }}
  .sw-hex {{ font-size: 6.8px; color: #b8b0a8; font-family: "DejaVu Sans Mono", monospace; }}

  .recipes-wrap {{
    display: flex; flex-direction: column; gap: 6px; flex: 1;
    background: #2b2a42; border: 2px solid #627c99; border-radius: 9px; padding: 9px 12px;
  }}
  .recipes-head {{
    display: flex; justify-content: space-between; align-items: center;
    margin-bottom: 2px;
  }}
  .recipes-head h3 {{ margin: 0; font-size: 13.5px; color: #fae588; text-transform: uppercase; letter-spacing: 0.4px; }}
  .recipes-head span {{ font-size: 10.5px; color: #c9e0ea; font-weight: 600; }}
  .recipe-row {{
    background: #1a1c2c; border: 1.5px solid #3c4b66; border-radius: 6px;
    padding: 4px 10px; display: flex; align-items: center; justify-content: space-between; gap: 10px;
  }}
  .recipe-lead {{ display: flex; align-items: center; gap: 9px; width: 245px; flex-shrink: 0; }}
  .recipe-dish {{ font-size: 12px; font-weight: 800; color: #f7f3e8; }}
  .recipe-who {{ font-size: 10px; color: #f0be46; font-weight: 700; }}
  .recipe-steps {{ display: flex; align-items: center; gap: 5px; flex: 1; justify-content: flex-start; }}
  .r-step {{
    background: #2b2a42; border: 1.5px solid #627c99; border-radius: 5px;
    padding: 2px 6px; display: flex; flex-direction: column; align-items: center;
    min-width: 66px; font-size: 8.5px; font-weight: 700; color: #dfd7c8;
  }}
  .r-step.r-action {{
    background: #6c2430; border-color: #cf4e41; padding: 7px 7px; color: #fae588; min-width: 68px;
  }}
  .r-step.r-serve {{
    background: #194d42; border-color: #36ab6e; padding: 7px 7px; color: #88d47c; min-width: 64px;
  }}
  .r-step.r-serve b {{ font-size: 9.5px; letter-spacing: 0.4px; }}
  .r-step.r-action b {{ font-size: 10px; letter-spacing: 0.4px; }}
  .arr {{ color: #f0be46; font-size: 16px; font-weight: 900; }}
</style>
</head>
<body>

<!-- ====================================================================== -->
<!-- PAGE 1: MAIN GAME SCREEN MOCKUP                                        -->
<!-- ====================================================================== -->
<section class="page">
  <div class="deck-top">
    <div class="deck-title">
      <span class="pill-tag">Mockup 1 / 4</span>
      Hungries Restaurant &mdash; Main Single-Screen Game Layout
    </div>
    <div class="deck-meta">Ellie&rsquo;s Game &bull; 384&times;224 Pixel Canvas (Integer-Scaled HTML5) &bull; Pre-Build Visual Preview</div>
  </div>

  <div class="p1-body">
    <div class="p1-left">
      <div class="game-win">
        <div class="marquee-bar">
          <div class="brand-sign">HUNGRIES RESTAURANT</div>
          <div class="hud-group">
            <span class="hud-pill order">Order #1: Mayor Barnaby</span>
            <span class="hud-pill stars">&#9733; 12 / 18</span>
            <span class="hud-pill btn">[C] Book</span>
            <span class="hud-pill btn">[H] Hint</span>
            <span class="hud-pill btn">[Z] Undo</span>
            <span class="hud-pill btn">[M] Sound</span>
          </div>
        </div>

        <div class="scene-wrap" style="width:960px;height:560px;">
          <img class="scene-img" src="{sc1}" width="960" height="560" alt="Hungries Restaurant main screen">
          <div class="station-badge red" style="left:28px;top:6px;">Kitchen</div>
          <div class="station-badge blue" style="left:72px;top:178px;">Stove &amp; Prep</div>
          <div class="station-badge wood" style="left:336px;top:180px;">Pantry</div>
          <div class="station-badge wood" style="left:328px;top:376px;">Cupboards</div>
          <div class="station-badge blue" style="left:128px;top:516px;">Fridges</div>
          <div class="station-badge green" style="left:656px;top:426px;">Green Counter</div>

          <div class="speech-bubble" style="left:492px;top:120px;width:196px;">
            &ldquo;One Sunny Egg on Toast, please!&rdquo;
            <span class="sb-sub">Important Customer (CPU)</span>
          </div>
          <div class="speech-bubble ellie" style="left:748px;top:166px;width:170px;">
            &ldquo;On it! Time to check the Kitchen!&rdquo;
            <span class="sb-sub">Player: Chef Ellie</span>
          </div>
        </div>

        <div class="tray-bar">
          <div class="seq-box">
            <span class="seq-label">Recipe<br>Order</span>
            <div class="seq-slot active">{item_img("frying_pan", 30)}<span>1. Pan</span></div>
            <span class="seq-arr">&rsaquo;</span>
            <div class="seq-slot">{item_img("butter", 30)}<span>2. Butter</span></div>
            <span class="seq-arr">&rsaquo;</span>
            <div class="seq-slot">{item_img("eggs", 30)}<span>3. Eggs</span></div>
            <span class="seq-arr">&rsaquo;</span>
            <div class="seq-slot cook"><b>COOK!</b><span>4. Stove</span></div>
            <span class="seq-arr">&rsaquo;</span>
            <div class="seq-slot">{item_img("dinner_plate", 30)}<span>5. Plate</span></div>
            <span class="seq-arr">&rsaquo;</span>
            <div class="seq-slot">{item_img("toast_bread", 30)}<span>6. Toast</span></div>
          </div>
          <div class="tray-carry">
            <span class="tray-carry-title">Chef Ellie&rsquo;s Tray (0 / 6)</span>
            <div class="tray-slots">
              <div class="t-empty">1</div><div class="t-empty">2</div><div class="t-empty">3</div>
              <div class="t-empty">4</div><div class="t-empty">5</div><div class="t-empty">6</div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="p1-right">
      <div class="info-card red">
        <h3>Matches Your Sketch Layout</h3>
        <ul>
          <li><strong>Top Banner:</strong> <em>Hungries Restaurant</em> marquee sign + live HUD bar.</li>
          <li><strong>Left Red-Trimmed Room:</strong> <em>Kitchen</em> with <strong>Pantry</strong> (top-right), <strong>Cupboards</strong> (middle-right), <strong>Fridges</strong> (bottom-left), plus a <strong>Stove &amp; Prep Bench</strong> (top-left).</li>
          <li><strong>Right VIP Dining Area:</strong> <strong>Important Customer</strong> left of the <strong>Green Counter</strong>, and <strong>Chef Ellie</strong> starting right of the counter.</li>
        </ul>
      </div>

      <div class="info-card">
        <h3>How Chef Ellie Moves</h3>
        <ul>
          <li><strong>Keyboard:</strong> <span class="key-cap">WASD</span> or <span class="key-cap">Arrows</span> to walk, <span class="key-cap">Space</span> / <span class="key-cap">Enter</span> to open stations &amp; pick items.</li>
          <li><strong>Mouse / Touch:</strong> Click <em>Pantry</em>, <em>Cupboards</em>, <em>Fridges</em>, <em>Stove</em>, or the <em>Green Counter</em> &mdash; Ellie automatically walks through the archway!</li>
          <li><strong>Golden Dots:</strong> Visual breadcrumb path guides Ellie straight from the counter to the kitchen.</li>
        </ul>
      </div>

      <div class="info-card gold">
        <h3>Kid-Friendly &amp; Forgiving</h3>
        <ul>
          <li><strong>No Fail Timers:</strong> Take your time finding pots, pans, plates &amp; ingredients.</li>
          <li><strong>Gentle Hints:</strong> Out-of-order steps never end the game &mdash; Chef Ellie gives a friendly clue instead.</li>
          <li><strong>Auto-Save:</strong> Progress, stars, and unlocked Cookbook recipes save automatically in your browser.</li>
        </ul>
      </div>

      <div class="info-card berry">
        <h3>Single-File HTML5 Pixel Art</h3>
        <p>Built from <strong>32 cohesive colors</strong> on a crisp <strong>16&times;16</strong> tile grid with zero external servers needed. Opens directly in any modern browser.</p>
      </div>
    </div>
  </div>

  <div class="deck-foot">
    <span>Hungries Restaurant &bull; Visual Concept Mockup (Based on <em>Ellie&rsquo;s Game base layout.jpg</em>)</span>
    <span class="mono">Page 1 of 4</span>
  </div>
</section>

<!-- ====================================================================== -->
<!-- PAGE 2: SHELF SEARCH DRAWERS & LOGICAL COOKING ORDER                   -->
<!-- ====================================================================== -->
<section class="page">
  <div class="deck-top">
    <div class="deck-title">
      <span class="pill-tag green">Mockup 2 / 4</span>
      Inside the Kitchen &mdash; Searching Shelves &amp; Cooking in Order
    </div>
    <div class="deck-meta">Pantry, Cupboards &amp; Fridges Drawers &bull; Stove &amp; Prep Assembly &bull; Gentle Hint System</div>
  </div>

  <div class="p2-grid">
    <!-- Left Column: Shelf Search Drawer Mockup -->
    <div class="panel-box">
      <div class="panel-head">
        <h2>Step 1: Open Pantry, Cupboards &amp; Fridges</h2>
        <span>Needed Items + Playful Decoys</span>
      </div>

      <div class="drawer-mock">
        <div class="drawer-title">
          <span>Cupboards &mdash; Pots, Pans, Bowls &amp; Plates</span>
          <small>Click or press Enter to grab</small>
        </div>
        <div class="shelf-grid">{cupboard_drawer}</div>
      </div>

      <div class="drawer-mock fridge">
        <div class="drawer-title">
          <span>Fridges &mdash; Cold &amp; Fresh Ingredients</span>
          <small>Esc closes drawer</small>
        </div>
        <div class="shelf-grid">{fridge_drawer}</div>
      </div>

      <div class="helper-strip">
        <strong>Smart &amp; Forgiving Search:</strong> Each station stocks the right cookware &amp; ingredients mixed with silly decoys (like a <em>Teapot</em>, <em>Pickle Jar</em>, or <em>Fizzy Soda</em>). Accidentally grabbed a decoy? Put it back anytime with one click &mdash; zero penalties!
      </div>
    </div>

    <!-- Right Column: Stove & Prep Assembly Mockup -->
    <div class="panel-box warm">
      <div class="panel-head">
        <h2>Step 2: Cook &amp; Plate in Logical Order</h2>
        <span>Stove &amp; Prep Bench Active</span>
      </div>

      <div class="scene-wrap" style="border:3px solid #1a1c2c;border-radius:8px;overflow:hidden;">
        <img class="scene-img" src="{sc2}" width="632" height="369" alt="Chef Ellie cooking at the stove">
        <div class="station-badge red" style="left:16px;top:6px;">Burner ON &bull; Sizzling!</div>
        <div class="station-badge green" style="left:434px;top:276px;">Waiting VIP</div>
      </div>

      <div class="stove-progress">
        <div class="sp-chip done">{item_img("frying_pan", 30)}<span>1. Pan</span><span class="sp-check">&#10003; Placed</span></div>
        <span class="seq-arr">&rsaquo;</span>
        <div class="sp-chip done">{item_img("butter", 30)}<span>2. Butter</span><span class="sp-check">&#10003; Melted</span></div>
        <span class="seq-arr">&rsaquo;</span>
        <div class="sp-chip done">{item_img("eggs", 30)}<span>3. Eggs</span><span class="sp-check">&#10003; Added</span></div>
        <span class="seq-arr">&rsaquo;</span>
        <div class="sp-chip now"><b style="font-size:12px;">COOK!</b><span>4. Sizzle</span><span style="font-size:9px;color:#fae588;">Tap Space</span></div>
        <span class="seq-arr">&rsaquo;</span>
        <div class="sp-chip">{item_img("dinner_plate", 30)}<span>5. Plate</span><span style="font-size:9px;color:#91b0c4;">Next</span></div>
      </div>

      <div class="hint-card">
        <img src="{ellie_idle}" width="48" height="66" alt="Chef Ellie hint">
        <div>
          <div class="hc-kicker">Friendly Out-of-Order Hint Example (Zero Game Over!)</div>
          <div class="hc-text">&ldquo;Oops! Grab a <em>Frying Pan</em> from the Cupboards first so the butter and eggs don&rsquo;t spill on the stove!&rdquo;</div>
        </div>
      </div>
    </div>
  </div>

  <div class="deck-foot">
    <span>Real culinary logic taught gently: Cookware &rarr; Ingredients &rarr; Stove Action &rarr; Plate/Bowl &rarr; Garnish &rarr; Serve!</span>
    <span class="mono">Page 2 of 4</span>
  </div>
</section>

<!-- ====================================================================== -->
<!-- PAGE 3: SERVING AT THE GREEN COUNTER & MEET THE CAST                   -->
<!-- ====================================================================== -->
<section class="page">
  <div class="deck-top">
    <div class="deck-title">
      <span class="pill-tag berry">Mockup 3 / 4</span>
      Serving the VIP Guest &amp; Meet the Cast of Hungries
    </div>
    <div class="deck-meta">Green Counter Celebration &bull; Chef Ellie &bull; 6 Escalating VIP Customers</div>
  </div>

  <div class="p3-grid">
    <div class="p3-left">
      <div class="scene-wrap" style="border:4px solid #1a1c2c;box-shadow:0 0 0 2px #36ab6e;border-radius:10px;overflow:hidden;">
        <img class="scene-img" src="{sc3}" width="620" height="362" alt="Serving Mayor Barnaby at the Green Counter">
        <div class="station-badge green" style="left:408px;top:276px;">Ding! Order Ready</div>
        <div class="speech-bubble" style="left:282px;top:16px;width:154px;">
          &ldquo;Bravo, Chef Ellie!&rdquo;
          <span class="sb-sub">5 / 5 Delicious!</span>
        </div>
      </div>

      <div class="win-banner">
        <div>
          <h2>Order #1 Complete!</h2>
          <p><strong>Mayor Barnaby</strong> loved your <em>Sunny Egg on Toast</em>!</p>
        </div>
        <div class="win-stars">&#9733;&#9733;&#9733;</div>
      </div>

      <div class="cookbook-preview">
        {item_img("dish_egg_toast", 52)}
        <div>
          <h3>Hungries Cookbook &mdash; Recipe Unlocked!</h3>
          <p>Every finished dish is stamped into Ellie&rsquo;s Cookbook with its star rating so she can replay favorites anytime. Completing all 6 VIPs unlocks <strong>Encore VIP Mode</strong>!</p>
        </div>
        <div class="stamp">Master<br>Chef!</div>
      </div>
    </div>

    <div class="p3-right">
      <div class="ellie-hero">
        <div class="ellie-poses">
          <img src="{ellie_idle}" width="64" height="88" alt="Chef Ellie idle">
          <img src="{ellie_serve}" width="64" height="88" alt="Chef Ellie celebrating">
        </div>
        <div>
          <h2>Player Character &mdash; Chef Ellie</h2>
          <p>Expressive <strong>32&times;44</strong> pixel chef with puffy cloud toque, red ribbon &amp; gold star pin, parted hair, bouncy ponytail, sparkling eyes, and ruffled emerald apron. Includes <strong>idle</strong>, <strong>4-frame walk</strong>, <strong>carry</strong>, and <strong>cheer</strong> poses!</p>
        </div>
      </div>

      <div class="vip-grid">{vip_cards_html}</div>
    </div>
  </div>

  <div class="deck-foot">
    <span>Each VIP customer stands 32&times;48 pixels tall beside the Green Counter with unique silhouette, props &amp; signature dish.</span>
    <span class="mono">Page 3 of 4</span>
  </div>
</section>

<!-- ====================================================================== -->
<!-- PAGE 4: SPRITE CATALOG, 32-COLOR PALETTE & 6-RECIPE ORDER SHEET        -->
<!-- ====================================================================== -->
<section class="page">
  <div class="deck-top">
    <div class="deck-title">
      <span class="pill-tag gold">Mockup 4 / 4</span>
      Cookware &amp; Ingredients Catalog, 32-Color Palette &amp; 6 VIP Recipes
    </div>
    <div class="deck-meta">34 Hand-Crafted 24&times;24 Pixel Icons &bull; Zero Semi-Alpha &bull; Unified Culinary Palette</div>
  </div>

  <div class="p4-catalog">{catalog_html}</div>

  <div class="pal-bar">{palette_html}</div>

  <div class="recipes-wrap">
    <div class="recipes-head">
      <h3>All 6 Escalating VIP Recipe Sequences</h3>
      <span>* Ingredients in the same Mixing Bowl may be added in any order before cooking!</span>
    </div>
    {"".join(recipe_rows_html)}
  </div>

  <div class="deck-foot">
    <span>Pixel Art QA verified: 0 semi-alpha pixels &bull; 0 orphan noise pixels &bull; 0 near-duplicate colors &bull; Pre-upscaled nearest-neighbor PNGs</span>
    <span class="mono">Page 4 of 4</span>
  </div>
</section>

</body>
</html>
"""
    DECK_HTML.write_text(html_doc, encoding="utf-8")
    print(f"Wrote {DECK_HTML} ({len(html_doc):,} bytes)")

    cmd = [
        "chromium",
        "--headless",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={OUT_PDF}",
        f"file://{DECK_HTML}",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print("STDOUT:", res.stdout)
        print("STDERR:", res.stderr)
        raise SystemExit(res.returncode)
    print(f"Rendered PDF -> {OUT_PDF} ({OUT_PDF.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
