# Hungries Restaurant (*Ellie's Game*)

A kid-friendly, forgiving 3D & 2D pixel-art cooking puzzle game built for Ellie — **playable on iPad, phone, and desktop!**

## Play on iPad (GitHub Pages)
**Live URL:** `https://mactzu.github.io/ellies-game/`

### Install as a Full-Screen iPad App
1. Open `https://mactzu.github.io/ellies-game/` in **Safari** on your iPad.
2. Tap the **Share** button (square with arrow) → **Add to Home Screen**.
3. Tap **Add** — Hungries 3D launches full-screen with Chef Ellie's pixel icon!

## Versions (All Retained!)
- **Version 4 — Hungries Off the Menu (3-Stage Crafting & Craving Guess Edition):** [hungries-off-the-menu.html](hungries-off-the-menu.html)  
  Live URL: `https://mactzu.github.io/ellies-game/hungries-off-the-menu.html` (or `https://mactzu.github.io/ellies-game/hungries-off-the-menu/`)  
  **Smart 3-stage crafting + quality tiers + Recipe Memory + Polaroid Hall of Fame!** VIPs & Bosses tell you **what flavors they generally love** (and avoid) instead of giving a fixed recipe. Color-coded ingredient families (`Bakery`, `Dairy`, `Sweet`, `Savory`, `Fiery`, `Ocean`) with live pairing glows make crafting intuitive; all **30 fixed Stage 2 & Stage 3 recipes** are retained (`water + yeast + flour → bread`, `bread + butter → toast`), AND **every 2–4 item combination** crafts a named, quality-tiered result (`Flaky Pastry` → `✨ Rich Pastry` → `⚠️ Runny Pastry`!). Discovered recipes auto-save into your **`🧠 Memory`** tab with **`⭐ Pin`** & one-tap **`⚡ Load`** for later Bosses. Top 10 high-scoring dishes record a **pixel-art Polaroid dish snapshot** in the **🏆 Hall of Fame** gallery!
- **Version 3 — iPad 3D Pixel-Art & Boss VIP Edition (default `index.html`):** [index.html](index.html) / [hungries-v3-ipad.html](hungries-v3-ipad.html)  
  16 orders (**6 Classic VIPs + 4 Epic Bosses + 6 Bonus Specials**), instant **⚡ Bosses** Challenge Board, 3D Boss aura ring & orbiting stars, full iPad touch controls (tap any 3D station, tap any floating pill label, or use the translucent on-screen D-Pad & Action button), responsive Landscape & Portrait layout, and PWA Home Screen icon.
- **Version 2 — 3D Pixel-Art Edition (retained):** [hungries-v2-3d.html](hungries-v2-3d.html) (commit `3a6f6f7`)
- **Version 1 — Classic 2D Pixel-Art Edition (retained):** [hungries-v1.html](hungries-v1.html) (commit `df8a344`)

Each version keeps its own separate browser `localStorage` save (`v1`, `v2`, `v3`).

## All 16 VIP, Boss & Bonus Orders
| # | Customer | Type | Dish | Logical Sequence |
|---|---|---|---|---|
| 1 | Mayor Barnaby | VIP | Sunny Egg on Toast | Frying Pan → Butter → Eggs → **COOK** → Dinner Plate → Toast Bread |
| 2 | Critic Colette | VIP | Cozy Tomato Pasta | Soup Pot → Pasta → Tomato Sauce → **SIMMER** → Soup Bowl → Cheese |
| 3 | Sir Reginald | VIP | Royal Cheeseburger | Frying Pan → Beef Patty → Cheese → **GRILL** → Dinner Plate → Burger Bun → Lettuce & Tomato |
| 4 | **Chef Blazebeard** | **★ BOSS** | Volcano Pepper Steak | Frying Pan → Butter → Prime Steak → Hot Chili → Herbs & Spices → **SEAR** → Dinner Plate |
| 5 | Pop Star Nova | VIP | Golden Berry Pancakes | Mixing Bowl → Flour/Milk/Eggs → Frying Pan → **FLIP** → Dessert Plate → Strawberries |
| 6 | Prof. Pumpernickel | VIP | Creamy Fish Chowder | Soup Pot → Butter → Fresh Fish → Milk → Herbs & Spices → **SIMMER** → Soup Bowl |
| 7 | **Capt. Krakenbeard** | **★ BOSS** | Captain's Sea Feast | Soup Pot → Butter → Fresh Fish → Pasta → Tomato Sauce → Herbs & Spices → **BOIL** → Soup Bowl → Cheese |
| 8 | Queen Clementine | VIP | Crown Chocolate Tart | Mixing Bowl → Flour/Butter/Chocolate → **BAKE** → Dessert Plate → Whipped Cream → Strawberries |
| 9 | **Commander Luna** | **★ BOSS** | Galactic Meteor Burger | Frying Pan → Beef Patty → Cheese → Hot Chili → **GRILL** → Dinner Plate → Burger Bun → Lettuce & Tomato → Eggs |
| 10 | **Dragon King Ignis** | **★ FINAL BOSS** | Dragon King's Banquet | Mixing Bowl → Flour/Butter/Chocolate/Eggs → **BAKE** → Dessert Plate → Whipped Cream → Strawberries → Honey Jar |
| 11 | Mayor Barnaby | Bonus | Honey Butter Waffles | Mixing Bowl → Flour/Milk/Eggs → Frying Pan → **TOAST** → Dessert Plate → Butter → Honey Jar |
| 12 | Critic Colette | Bonus | Garden Margherita Pizza | Mixing Bowl → Pizza Dough → Tomato Sauce → Cheese → **BAKE** → Dinner Plate → Herbs & Spices |
| 13 | Sir Reginald | Bonus | Crunchy Fiesta Tacos | Frying Pan → Beef Patty → Herbs & Spices → **COOK** → Dinner Plate → Taco Shells → Lettuce & Tomato → Cheese |
| 14 | Pop Star Nova | Bonus | Rainbow Berry Sundae | Mixing Bowl → Milk → Strawberries → Chocolate → **CHILL** → Dessert Plate → Whipped Cream → Honey Jar |
| 15 | Prof. Pumpernickel | Bonus | Golden Egg Fried Rice | Frying Pan → Butter → Fluffy Rice → Eggs → **FRY** → Soup Bowl → Herbs & Spices |
| 16 | Queen Clementine | Bonus | Royal Honey Salmon | Frying Pan → Butter → Fresh Fish → Honey Jar → Herbs & Spices → **SEAR** → Dinner Plate → Lettuce & Tomato |

*(Big Boss orders have 9–10 steps while Ellie's tray holds 6 — simply drop the first batch onto the Stove, then grab the plating items!)*

## Rebuilding Locally
```bash
cd pixel-art/hungries
python3 build.py          # Generates sprites (Ellie, 6 VIPs, 4 Bosses, 48 icons, iPad PWA icons)
python3 build_game.py     # Rebuilds v1 (hungries-v1.html)
python3 build_game_v2.py  # Rebuilds v2 (hungries-v2-3d.html)
python3 build_game_v3.py  # Rebuilds v3 (index.html & hungries-v3-ipad.html)
```
