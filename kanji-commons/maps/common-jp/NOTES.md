# Common room (Japanese modern) (`common-jp`)

Template A, one common room per partner school. Door at the bottom centre; a doors-open cafe top left, the school's shelves top centre, a 6-seat table under its board top right, a lounge in the middle, a reading chair bottom left, a small-group nook bottom right, the guest book by the door.

- Size: 24 × 16 tiles (768 × 512 px). Script: `../../src/kc-room.ts`.
- Seats: **19** (table 6, tea corner 4, kotatsu 4, nook 4, reading chair 1).
- Furniture: 45 editor entities in the .wam (move or swap them in the map editor); the .tmj only holds the shell (floor, tatami, walls, wall pieces and their collisions).

## Areas

| Area | Pixel rect (x, y, w, h) | Tiles | Properties | Purpose |
|---|---|---|---|---|
| `arrival` | 352, 416, 64, 32 | 11,13 2×1 | start (default) | Default start, two rows inside the door: arriving on the row right above the exit sent players straight back out. |
| `exit-lobby` | 352, 480, 64, 32 | 11,15 2×1 | exit → ../lobby/lobby.wam #from-common-1 | Door back to the lobby (lands on the lobby's `from-common-1`). The integrator fixes the URL. |
| `door-sign` | 320, 416, 128, 64 | 10,13 4×2 | tooltip "Common room · 談話室" (4 s) | Shows the room name when people arrive or leave. |
| `cafe` | 32, 96, 224, 160 | 1,3 7×5 | (no property: a named zone) | Doors-open cafe for before and after meetings (no property; for scripts and the editor). |
| `info-shelf-1` | 256, 96, 64, 64 | 8,3 2×2 | description: "This shelf is yours: add links to your school's materials in the map editor. || この棚はあなたの学校の棚です。マップエディターで、学校の資料へのリンクを追加してください。" | Left shelf: SPACE shows the placeholder text. Put the school's links here (EN || JA). |
| `info-shelf-2` | 384, 96, 64, 64 | 12,3 2×2 | description: "This shelf is yours: add links to your school's materials in the map editor. || この棚はあなたの学校の棚です。マップエディターで、学校の資料へのリンクを追加してください。" | Right shelf: same as info-shelf-1. |
| `board-table` | 544, 96, 64, 32 | 17,3 2×1 | openWebsite https://example.org/configure-board (on action) | Board above the table: SPACE opens the notes board (URL set by the script). |
| `meet-table` | 448, 96, 224, 192 | 14,3 7×6 | meeting room `kc-common-jp-table` (mic muted on entry); highlight | 6-seat table: LiveKit meeting room, mic muted on entry, highlighted when you walk in. |
| `fallback-table` | 672, 192, 64, 64 | 21,6 2×2 | description: "https://example.org/configure-video-link" | Spot beside the camera: SPACE shows the plain video link (URL = this description). |
| `stamp-common` | 416, 416, 64, 64 | 13,13 2×2 | description: "Common room || 談話室" | Guest book: walking past adds the room's stamp to the visitor's card. |

## Palette (Japanese modern, "wood temple")

- Light wood-slat walls (room builder face 12:36/13:36) with kc-jp shoji windows, an indigo noren over the tea counter and a tokonoma between the school's shelves; dark polished wood floor (54:12 block).
- Aged tatami (kc-jp tiles) laid in traditional patterns with no four-corner joints: six-mat platforms for the tea corner, the kotatsu and the nook, twelve mats under the meeting table, four in the reading corner.
- Tan zaisu chairs, warm-wood low tables (charcoal in the nook), kotatsu, tea table with an iron kettle, round zabuton, paper-shade floor lamps, bonsai and bush plants; a kokuban blackboard as the board.
- The scroll in the tokonoma reads 土 口 山: three first-year kanji that are also radicals.

## How to copy and change it

- Copy `maps/common-<skin>/` to `maps/common-<school>/`, rename both files and set `mapUrl` in the .wam.
- In the map editor: rename the meeting room (`roomName`) to `kc-common-<school>-table`, put the school's links in `info-shelf-1/2` ("English || 日本語"), the plain video URL in `fallback-table`, the stamp name in `stamp-common`, and fix the lobby exit and door sign.
- Furniture is all entities: drag, delete or swap them freely. Keep the camera beside `fallback-table` and the guest book beside `stamp-common` so the spots stay findable.
- Both skins share the floor plan and every area rectangle, so a school can switch skin by swapping the .tmj shell and the furniture without touching the areas.

## Known limits

- Walls and floor follow the official small-workshop preset's room-builder structure; the shoji windows, the noren doorway, the tokonoma and the tatami are kc-jp tiles (art lead's LimeZu-style set) in the .tmj, so they stay put when furniture moves. The noren doorway is decorative (the kitchen behind it is not walkable).
- Zaisu chairs, cushions, low tables, the kotatsu and the lectern have no collision grid in the WA library, so avatars can walk over them. The counter, shelves and camera collide.
- Free-standing kc-jp pieces (akari lamp, zataku table, kanban signs) are not used yet: ART-JP.md does not say how their entity collection is referenced. The lamps are LimeZu paper-shade floor lamps instead.
- Not used on purpose: the katana stand (kitsch), the second hanging scroll (its glyphs are pseudo-kana), and the hackathon preset's Pipoya base chip (painterly RPG style that clashes with LimeZu; no licence statement).
