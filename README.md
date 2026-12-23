# Hungries Restaurant (*Ellie's Game*)

A kid-friendly, forgiving, single-file HTML5 pixel-art cooking & ordering puzzle game built for Ellie. Play directly in any modern browser — no server or build step needed!

## How to Play
Open [index.html](index.html) directly in your browser (double-click or `xdg-open index.html`).

1. **Take the VIP Order** at the **Green Counter** (6 important guests with escalating dishes).
2. **Search the Kitchen** (red-trimmed left room) to gather cookware, plates, and fresh/dry ingredients (watch out for fun decoys — click again to put them back anytime!):
   - **Cupboards** — Frying Pan, Soup Pot, Mixing Bowl, Dinner Plate, Soup Bowl, Dessert Plate
   - **Fridges** — Butter, Eggs, Cheese, Milk, Beef Patty, Fresh Fish, Lettuce & Tomato, Strawberries, Whipped Cream
   - **Pantry** — Toast Bread, Pasta, Tomato Sauce, Burger Bun, Flour, Herbs & Spices, Chocolate
3. **Cook in Order** at the **Stove & Prep Bench** (cookware → ingredients → Cook action → plate/bowl → garnish). Out-of-order steps never end the game — **Chef Ellie** gives a friendly hint!
4. **Serve at the Green Counter** to ring the bell, earn `★★`–`★★★`, stamp the recipe into the **Hungries Cookbook**, and welcome the next VIP guest (unlocks **Encore VIP Mode** after Order #6!).

## Controls
- **Move:** `WASD` / `Arrow Keys`, or **click anywhere** on the floor or any station (Chef Ellie auto-walks through the archway!)
- **Open / Interact:** `Space` / `Enter` near a station, or click it directly
- **At the Stove:** Click tray items or press `1`–`6` to add in order, `Space`/`Enter` to cook, `Z` to undo
- **Shortcuts:** `H` Friendly Hint · `C` Hungries Cookbook · `M` Mute Sound · `?` Help · `Esc` Close drawer/modal

## The 6 VIP Recipes
| # | VIP Customer | Dish | Logical Sequence |
|---|---|---|---|
| 1 | Mayor Barnaby | Sunny Egg on Toast | Frying Pan → Butter → Eggs → **COOK** → Dinner Plate → Toast Bread |
| 2 | Critic Colette | Cozy Tomato Pasta | Soup Pot → Pasta → Tomato Sauce → **SIMMER** → Soup Bowl → Cheese |
| 3 | Sir Reginald | Royal Cheeseburger | Frying Pan → Beef Patty → Cheese → **GRILL** → Dinner Plate → Burger Bun → Lettuce & Tomato |
| 4 | Pop Star Nova | Golden Berry Pancakes | Mixing Bowl → Flour/Milk/Eggs → Frying Pan → **FLIP** → Dessert Plate → Strawberries |
| 5 | Prof. Pumpernickel | Creamy Fish Chowder | Soup Pot → Butter → Fresh Fish → Milk → Herbs & Spices → **SIMMER** → Soup Bowl |
| 6 | Queen Clementine | Crown Chocolate Tart | Mixing Bowl → Flour/Butter/Chocolate → **BAKE** → Dessert Plate → Whipped Cream → Strawberries |

## Project Files & Rebuilding
- `index.html` — Standalone single-file playable game (`file://` ready, all sprites & Web Audio synthesized inline)
- `Hungries-Restaurant-Mockup.pdf` — 4-page visual mockup deck showing layout, drawers, cast, and recipes
- `assets/` — `1×` master pixel-art sprite sheets (`chef-ellie.png`, `vip-customers.png`, `items-atlas.png`, `restaurant-bg.png`)
- `pixel-art/hungries/build.py` — Parametric Python/Pillow (`pixelstudio.py`) sprite, animation & background builder
- `pixel-art/hungries/game_template.html` & `build_game.py` — Game source template and single-file bundler
- `pixel-art/hungries/build_mockup_pdf.py` — Visual mockup PDF generator

To rebuild sprites, the playable game, and the mockup PDF:
```bash
cd pixel-art/hungries
python3 build.py
python3 build_game.py
python3 build_mockup_pdf.py
```

Progress auto-saves in browser `localStorage` (`ellies-game:hungries:v1`).
