# Common room (studio) (`common-studio`)

Template A, one common room per partner school. Door at the bottom centre; a doors-open cafe top left, the school's shelves top centre, a 6-seat table under its board top right, a lounge in the middle, a reading chair bottom left, a small-group nook bottom right, the guest book by the door.

- Size: 24 × 16 tiles (768 × 512 px). Script: `../../src/kc-room.ts`.
- Seats: **20** (table 6, cafe 4, lounge 5, nook 4, reading chair 1).
- Furniture: 50 editor entities in the .wam (move or swap them in the map editor); the .tmj only holds the shell (floor, tatami, walls, wall pieces and their collisions).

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
| `meet-table` | 448, 96, 224, 192 | 14,3 7×6 | meeting room `kc-common-studio-table` (mic muted on entry); highlight | 6-seat table: LiveKit meeting room, mic muted on entry, highlighted when you walk in. |
| `fallback-table` | 672, 192, 64, 64 | 21,6 2×2 | description: "https://example.org/configure-video-link" | Spot beside the camera: SPACE shows the plain video link (URL = this description). |
| `stamp-common` | 416, 416, 64, 64 | 13,13 2×2 | description: "Common room || 談話室" | Guest book: walking past adds the room's stamp to the visitor's card. |

## Palette (contemporary studio)

- Warm white plaster walls with a grey skirting (room builder face 12:16/13:16), light oak planks (34:0 block).
- Charcoal office armchairs and a pale-oak table for meetings; grey sofa and slate felt rugs; mustard lounge chairs as the one accent; white armchairs in the nook; dark-walnut window frames; plants in every corner.
- Bentwood chairs and a walnut counter in the cafe; a cork pinboard above it.

## How to copy and change it

- Copy `maps/common-<skin>/` to `maps/common-<school>/`, rename both files and set `mapUrl` in the .wam.
- In the map editor: rename the meeting room (`roomName`) to `kc-common-<school>-table`, put the school's links in `info-shelf-1/2` ("English || 日本語"), the plain video URL in `fallback-table`, the stamp name in `stamp-common`, and fix the lobby exit and door sign.
- Furniture is all entities: drag, delete or swap them freely. Keep the camera beside `fallback-table` and the guest book beside `stamp-common` so the spots stay findable.
- Both skins share the floor plan and every area rectangle, so a school can switch skin by swapping the .tmj shell and the furniture without touching the areas.

## Known limits

- Walls and floor follow the official small-workshop preset's room-builder structure (the shared kit was not ready when this was built). Wall tops run to the map edge; the doorway stub leads off the map.
- Some LimeZu entities ship without a collision grid (sofas, armchairs, lamps, rugs, the lectern), so avatars can walk over them. Tables, counters, shelves and the fridge collide.
- The renderer draws LiveKit areas in grey; in WorkAdventure `meet-table` is a normal meeting room.
