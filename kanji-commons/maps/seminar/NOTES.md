# Seminar room / セミナー室 (`seminar`)

Talks, workshops and seminars for 10–20 people. 30 × 20 tiles (960 × 640 px). Built with
`tools/kckit.py` from `$SP/sgwork/build_seminar.py`; tmj script `../../src/kc-room.ts`.
Renders: `renders/seminar__preview.png`, `renders/seminar__overlay_preview.png`.

## Layout
- North wall: two projector screens over a wide wooden stage, PA speakers either side; board wall on
  the left (whiteboard, pinboard, flip chart); coffee machine, water cooler and clock on the right.
- Centre: 3 rows × 8 seats (4 + aisle + 4) on a taupe carpet, all facing the stage (chairs "Up").
- West side: lounge (couch, round table, armchair, floor lamp). East side: standing coffee table with
  four bar stools, plants along the wall.
- Back corners: two breakout tables for 6, each with a blue info sign = the plain-video spot.
- South wall: door to the lobby, arrival right inside it.

## Areas (px: x, y, w, h)
| name | rect | properties | purpose |
|---|---|---|---|
| `stage` (area id `kc-seminar-stage`) | 320, 64, 320, 96 | speakerMegaphone `kc-seminar-stage`, focusable (zoom_margin 1.5) | podium/stage: whoever stands here speaks to the audience |
| `audience` | 288, 192, 384, 224 | listenerMegaphone, speakerZoneName `kc-seminar-stage` | the seat block hears the stage |
| `meet-breakout-1` | 32, 384, 256, 160 | livekitRoomProperty `kc-seminar-breakout-1` (audio muted at start), highlight | west breakout table |
| `meet-breakout-2` | 672, 384, 256, 160 | livekitRoomProperty `kc-seminar-breakout-2` (audio muted at start), highlight | east breakout table |
| `fallback-breakout-1` | 32, 544, 96, 64 | description = plain video URL | sign spot below breakout 1 (script shows the link) |
| `fallback-breakout-2` | 832, 544, 96, 64 | description = plain video URL | sign spot below breakout 2 |
| `board-seminar` | 96, 64, 160, 64 | openWebsite https://example.org/configure-board, onaction, newTab | notes board left of the stage |
| `arrival` | 416, 544, 128, 32 | start (default) | two rows inside the door (one row lower sent players straight back out) |
| `door-sign` | 416, 544, 128, 64 | tooltip "Seminar room · セミナー室" (4 s) | room name on arrival |
| `exit-lobby` | 448, 608, 64, 32 | exit `../lobby/lobby.wam`, areaName `from-seminar` | the door |
| `stamp-seminar` | 288, 512, 384, 32 | description "Seminar room \|\| セミナー室" | band in front of the arrival; walking into the room collects the stamp |

Why the stage area id is `kc-seminar-stage`: WorkAdventure resolves a listener's `speakerZoneName`
against **area ids** (libs/map-editor `getSpeakerMegaphoneAreaName`), so the id and the megaphone name
are the same string. If you recreate the stage in the editor, pick it again in the audience's
listener settings.

## Seats
24 audience + 2 × 6 breakout + 3 lounge + 4 bar stools = 43 places (free tier: 10 at once).

## Palette
Sage walls, honey plank floor, taupe carpet under the audience; light blue-grey shell chairs, pale oak
tables, mustard and caramel lounge pieces, green plants. Map edges: wall tops run to the border.

## Editing tips
- Every piece of furniture is a map-editor entity; walls/floors/carpet are tiles.
- Plain-video link: edit the description of `fallback-breakout-1/2`. Board link: `board-seminar`.
- To seat more people, copy a chair row one row down (rows stay 2 tiles apart so aisles stay clear)
  and stretch `audience` to cover it.
