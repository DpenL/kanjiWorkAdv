# Informant office (Japanese modern) (`office-jp`)

Template B, a small personal office for one informant (expert). The informant's desk faces the door; guests sit at a small table for three under the board. A personal area covers the room.

- Size: 13 × 11 tiles (416 × 352 px). Script: `../../src/kc-room.ts`.
- Seats: **4** (informant's desk 1, guest table 3).
- Furniture: 19 editor entities in the .wam (move or swap them in the map editor); the .tmj only holds the shell (floor, tatami, walls, wall pieces and their collisions).

## Areas

| Area | Pixel rect (x, y, w, h) | Tiles | Properties | Purpose |
|---|---|---|---|---|
| `personal-office` | 32, 96, 352, 224 | 1,3 11×7 | personal area (claim: dynamic, tags ['informant'], ownerId null) | The whole room. An informant (tag `informant`) claims it; visitors then see the owner's visit card when the owner is away. |
| `arrival` | 160, 256, 64, 32 | 5,8 2×1 | start (default) | Default start, two rows inside the door: arriving on the row right above the exit sent players straight back out. |
| `exit-lobby` | 160, 320, 64, 32 | 5,10 2×1 | exit → ../lobby/lobby.wam #from-offices | Door back to the lobby (lands on the lobby's `from-offices`). The integrator fixes the URL. |
| `door-sign` | 128, 256, 128, 64 | 4,8 4×2 | tooltip "Office · オフィス" (4 s) | Shows the room name on arrival. Owners can change it to their name. |
| `board-office` | 256, 96, 64, 32 | 8,3 2×1 | openWebsite https://example.org/configure-board (on action) | Board above the guest table: SPACE opens the notes board (URL set by the script). |
| `meet-office` | 224, 128, 160, 128 | 7,4 5×4 | meeting room `kc-office-jp-office` (mic muted on entry); highlight | Guest table for three: LiveKit meeting room, mic muted on entry, highlighted. |
| `fallback-office` | 320, 256, 64, 64 | 10,8 2×2 | description: "https://example.org/configure-video-link" | Spot beside the camera: SPACE shows the plain video link (URL = this description). |

## Palette (Japanese modern, "wood temple")

- Same shell as `common-jp`: light wood-slat walls with kc-jp shoji windows and a tokonoma, dark polished wood floor, aged tatami (kc-jp tiles, six-mat platforms with no four-corner joints).
- A low writing desk with a zaisu chair facing the door; tea for three guests (tea table with iron kettle, tan zaisu) under a kokuban blackboard; a plum-blossom painting and a small vase in the tokonoma; bonsai, a bush plant, a paper-shade lamp and slippers by the door.

## How to copy and change it

- Copy `maps/office-<skin>/` to `maps/office-<name>/`, rename both files and set `mapUrl` in the .wam.
- In the map editor: rename the meeting room (`roomName`) to `kc-office-<name>-office`, set the plain video URL in `fallback-office`, change the door sign, and keep `personal-office` unclaimed (`ownerId` null) so the informant can claim it on first visit.
- Furniture is all entities: the owner can swap the art, books and plants to make it theirs. Keep the camera next to `fallback-office`.
- Both skins share the floor plan and the area rectangles.

## Known limits

- Walls and floor follow the official small-workshop preset's room-builder structure; shoji, tokonoma and tatami are kc-jp tiles in the .tmj.
- Zaisu chairs, the low tables and the lamp have no collision grid in the WA library (avatars can walk over them); the shelf and camera collide.
- Free-standing kc-jp pieces (getabako, akari lamp, kanban) wait for ART-JP.md; LimeZu pieces are used instead.
