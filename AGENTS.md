# Ellie's Game — Agent Guidelines

## Project Goal
**Ellie's Game** is a kid-friendly, forgiving, turn-based pixel-art puzzle / board / matching game built in HTML5 and playable directly in any modern browser.

## Core Conventions
- **Deliverable:** Standalone HTML5 pixel-art game (`index.html`), playable directly in any modern browser with zero build server required.
- **Crisp pixel rendering:**
  - Use integer pixel scaling across the board, sprites, and UI.
  - Set `image-rendering: pixelated` / `image-rendering: crisp-edges` in CSS and `ctx.imageSmoothingEnabled = false` on 2D canvases.
  - Stick to a cohesive, limited color palette with hue-shifted ramps and selective outlines (`selout`). Never mix mismatched pixel sizes.
- **Gameplay & UX constraints:**
  - Turn-based, relaxed puzzle / board / matching pace — no twitch timers or punishing fail states.
  - Kid-friendly and forgiving UX: clear readable silhouettes, gentle progression, encouraging feedback, and generous undo/retry options.
  - Support both mouse/touch click controls **and** keyboard navigation (Arrow keys / WASD + Space / Enter).
  - Synthesized Web Audio sound effects with a persistent mute toggle (no external audio assets required).
  - Auto-save progress and best scores in `localStorage` so closing the tab never loses progress.
- **Visual QA requirement:**
  - Never ship visual assets or game screens blind.
  - Render sprite sheets (`pixelstudio.py`) and live game screens (`/home/mactzu/Work/art-studio/render.py html` or `omarchy agent look page`) to PNG and visually inspect them before handoff.

## Installed Skill Stack
Relevant skills are linked in `.agents/skills/` and `~/.gemini/config/skills/`:
- `pixel-art-studio` — Python/Pillow parametric pixel-art sprite, tile, and animation builder (`scripts/pixelstudio.py`)
- `pixelcore` — Procedural lit 2D pixel-art WebGL2 + Web Audio engine and single-file HTML builder
- `pixel-art` — Fundamentals, limited palettes, dithering, autotiling, hue-shifted ramps, and retro style craft
- `pixel-art-sprites` — Character/item silhouettes, readable 16×16 / 32×32 sprites, and compact animations
- `board-game-design` — Turn-based board/puzzle loop design, pacing, and clarity
- `game-ui-design` — Kid-friendly, readable HUD, menus, and tactile feedback
- `html5-canvas-game-dev` — Single-file HTML5 Canvas architecture (loop, input, audio, save state)
- `game-engine` — Web game engineering patterns (state machines, rendering, input, collision)
- `artistic-direction` — Creative direction and mandatory render → inspect → critique loop (`render.py`)
