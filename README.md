# Hungries Restaurant (*Ellie's Game*)

A kid-friendly, forgiving pixel-art cooking & ordering puzzle game built for Ellie. Play directly in any modern browser — zero servers or build tools needed!

## Versions
- **Version 2 — 3D Pixel-Art Edition (default):** [index.html](index.html) / [hungries-v2-3d.html](hungries-v2-3d.html)  
  Cozy HD-2D / cel-shaded 3D voxel diorama (`576×324` nearest-neighbor WebGL pixel buffer powered by local [three.min.js](three.min.js)), crisp pixel shadows (`BasicShadowMap`), stepped 4-band toon lighting, 3D Stove cookware & flames, `[V]` camera toggle (**Cozy 3D** / **High 3D**), upright `32×44` animated Chef Ellie & VIP standees, and slightly smaller, cleaner UI text.
- **Version 1 — Classic 2D Pixel-Art Edition (retained):** [hungries-v1.html](hungries-v1.html) (git tag/commit `df8a344`)  
  Original standalone single-file 2D Canvas edition with larger text. Switch between v2 and v1 anytime using the **`v1 (2D)`** link in the top bar or Title Screen!

Each version keeps its own browser `localStorage` save (`ellies-game:hungries:v2` and `ellies-game:hungries:v1`).

## How to Play
1. **Take the VIP Order** at the **Green Counter** (6 important guests with escalating dishes).
2. **Walk into the Kitchen** (under the red-brick archway) to gather cookware, plates, and fresh/dry ingredients (watch out for fun decoys — click again to put them back anytime!):
   - **Cupboards** — Frying Pan, Soup Pot, Mixing Bowl, Dinner Plate, Soup Bowl, Dessert Plate
   - **Fridges** — Butter, Eggs, Cheese, Milk, Beef Patty, Fresh Fish, Lettuce & Tomato, Strawberries, Whipped Cream
   - **Pantry** — Toast Bread, Pasta, Tomato Sauce, Burger Bun, Flour, Herbs & Spices, Chocolate
3. **Cook in Order** at the **Stove & Prep Bench** (cookware → ingredients → Cook action → plate/bowl → garnish). Out-of-order steps never end the game — **Chef Ellie** gives a friendly hint!
4. **Serve at the Green Counter** to ring the bell, earn `★★`–`★★★`, stamp the recipe into the **Hungries Cookbook**, and welcome the next VIP guest (unlocks **Encore VIP Mode** after Order #6!).

## Controls
- **Move:** `WASD` / `Arrow Keys`, or **click anywhere** on the 3D/2D floor or any station (Chef Ellie auto-walks under the archway!)
- **Open / Interact:** `Space` / `Enter` near a station, or click it directly
- **At the Stove:** Click tray items or press `1`–`6` to add in order, `Space`/`Enter` to cook, `Z` to undo
- **Shortcuts:** `V` Toggle 3D Camera (v2) · `H` Friendly Hint · `C` Hungries Cookbook · `M` Mute Sound · `?` Help · `Esc` Close drawer/modal

## The 6 VIP Recipes
| # | VIP Customer | Dish | Logical Sequence |
|---|---|---|---|
| 1 | Mayor Barnaby | Sunny Egg on Toast | Frying Pan → Butter → Eggs → **COOK** → Dinner Plate → Toast Bread |
| 2 | Critic Colette | Cozy Tomato Pasta | Soup Pot → Pasta → Tomato Sauce → **SIMMER** → Soup Bowl → Cheese |
| 3 | Sir Reginald | Royal Cheeseburger | Frying Pan → Beef Patty → Cheese → **GRILL** → Dinner Plate → Burger Bun → Lettuce & Tomato |
| 4 | Pop Star Nova | Golden Berry Pancakes | Mixing Bowl → Flour/Milk/Eggs → Frying Pan → **FLIP** → Dessert Plate → Strawberries |
| 5 | Prof. Pumpernickel | Creamy Fish Chowder | Soup Pot → Butter → Fresh Fish → Milk → Herbs & Spices → **SIMMER** → Soup Bowl |
| 6 | Queen Clementine | Crown Chocolate Tart | Mixing Bowl → Flour/Butter/Chocolate → **BAKE** → Dessert Plate → Whipped Cream → Strawberries |

## Rebuilding
```bash
cd pixel-art/hungries
python3 build.py          # Regenerates sprites, Chef Ellie (32x44, 9 frames) & atlas_payload.json
python3 build_game.py     # Rebuilds Version 1 (hungries-v1.html)
python3 build_game_v2.py  # Rebuilds Version 2 (index.html & hungries-v2-3d.html)
python3 build_mockup_pdf.py
```
