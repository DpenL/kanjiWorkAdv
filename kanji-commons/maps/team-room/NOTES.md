# Team room (`team-room`)

The team's meeting room in a "contemporary studio" look. It has one 8-seat table under a board wall, a video screen for the plain-link fallback, a doors-open café, a quiet reading nook and two side-chat spots. Arrival is right at the table, just inside a glass double door.

- `team-room.tmj`: 27 × 14 tiles (864 × 448 px). Layers: `start`, `collisions`, `floor`, `walls`, `floorLayer`, `abovePlayer` (the top of the glass partition, drawn over players). The tmj `script` property is `../../src/kc-room.ts`.
- `team-room.wam`: WAM `2.0.0` with 43 entities and 8 areas. `mapUrl` is `./team-room.tmj`. It validates with 0 errors against schemas 2.0.0 and 2.1.0, and `kckit.py validate` passes.
- Renders: `$K/renders/team-room__preview.png`, `__overlay_preview.png`, `__32px.png`, `__overlay_32px.png`.

## Shell source and licence
- **Source:** the official WorkAdventure preset `wam-preset-small-workshop`, classroom "Room03". It uses the preset's own tile vocabulary and the same 9 tileset definitions (names, firstgids, `collides` tile properties), re-pointed to `../../tilesets/limezu/`. No new tileset PNGs were needed, because all of them were already in `$K/tilesets/limezu/`.
  - wall cap `walls_floor_tileset` 1225
  - beige wallpaper with oak baseboard 1305/1345
  - white wall strips 1388/1468 with beige end faces 1508/1548
  - glass front partition with an open double door: `modern_interiors_2` 2996/2998/3015/3017/3035/3053, door leaves 3051/3052/3070/3071
- **Changes from the preset:**
  1. Widened to 27 × 14 by repeating the shell's periodic middle columns and rows.
  2. Swapped the floor kit from the preset's flat tan (1680/1681/1720/1721) to the walnut planks in the same room-builder sheet (2172/2173/2212/2213). This uses the same wall-shadow layout.
  3. Left out the glass "Room03" sign and posters.
  4. Cropped tightly to the outer walls, so no black is shown outside. The door gap leads off the bottom edge.
- **Licence:** the map structure is CC-BY-SA 3.0, as in the preset (`$K/LICENSE.map`). LimeZu art (tilesets and entity images) is under the *WorkAdventure specific resources license* (`$K/LICENSE.assets`, `$K/tilesets/limezu/LICENSE.assets`), which allows use only inside WA maps. Furniture images are not bundled: WA loads them from the hosted collections in `entityCollections`, which were copied from the preset.

## Areas (pixel rect x, y, w, h)
| name | px rect | tiles | properties | purpose |
|---|---|---|---|---|
| `meet-table` | 224, 128, 352, 224 | x7–17, y4–10 | `livekitRoomProperty` (`kc-team-room-table`, audio muted, video on) + `highlight` | Meeting zone. Covers all 8 chairs with about 1 tile of margin. |
| `board-table` | 320, 96, 160, 64 | x10–14, y3–4 | `openWebsite` sketch board (link in LINKS.txt), `newTab`, `trigger: onaction` | Sketch board, opened in a new browser tab from in front of the board wall (Excalidraw refuses to run inside the room). Row 4 lies inside the meeting zone on purpose, so notes can be opened without leaving the call. People sitting at the table get no prompt. |
| `fallback-table` | 512, 96, 64, 32 | x16–17, y3 | `areaDescriptionProperties`: "Plain video link for the team table: https://example.org/configure-video-link" | Plain video link spot under the wall screen, at the table's right end. It lies outside the meeting zone on purpose: stepping there leaves the WA call before the plain link opens. The script reads the URL from the description. |
| `arrival` | 352, 352, 128, 32 | x11–14, y11 | `start` `isDefault: true` | Spawn point just inside the door, one step below the table's bottom chairs. It lies outside the meeting zone, so early arrivals aren't pulled into the call. |
| `door-sign` | 352, 352, 128, 64 | x11–14, y11–12 | `tooltipPropertyData` "Team room · チームルーム", 4 s | Door sign. It shows on arrival (spawning inside an area fires its enter event) and when walking out. |
| `exit-lobby` | 384, 416, 64, 32 | x12–13, y13 | `exit` `../lobby/lobby.wam`, `areaName: from-team-room` | The open double door in the glass front. The lobby needs a `from-team-room` start area. |
| `cafe` | 576, 96, 256, 192 | x18–25, y3–8 | none | Doors-open café: kitchenette and lounge. |
| `quiet` | 32, 96, 192, 128 | x1–6, y3–6 | `silent` | Reading nook. |

The side chats have no areas, as the brief asks: chat A is at tiles x1–5, y9–10 and chat B at x20–24, y9–10.

## Seats: 18
- Meeting table: 8 (3 top + 3 bottom + 2 ends). All are cognac `Office armchair` and all face the table.
- Quiet nook: 2 club armchairs facing into the room, with a floor lamp between them.
- Café lounge: two 2-seat couches facing each other across a coffee table (4 seats).
- Side chat A and B: 2 egg chairs each, facing each other over a small wooden table, with room for a third person standing.

## Zones and furniture (all editor entities; nothing is baked into wall tiles)
- **Board wall** (on the wall, centred on the table): notes board with pinned papers, cork pinboard and chart whiteboard, with a wall clock on the left. The **video screen** (`TV #67687D`) sits on the baseboard ledge at the table's right end and marks the fallback spot. The script's top-bar "Video link" button is a second route to the link.
- **Table:** light-oak `Table 224x96 #dacaa9` with papers and a mug.
- **Café:** honey `Kitchen Table` counter with `Coffee machine (cups)` and a mug, a blank chalkboard (no text), a fridge, strelitzia, ficus, an off-white and a camel couch, a cane `Lobby Coffee Table` on a terracotta rug, and a floor lamp.
- **Quiet:** honey bookshelf, two cognac armchairs, a cream floor lamp, two framed paintings and a ficus.
- **Arrival:** terracotta welcome mat inside the door. A large pachira on the left wall balances the café side.

## Palette
Restrained and warm:
- walnut floor
- the preset's beige wallpaper with oak baseboard
- light-oak and honey wood
- off-white for the egg chairs, couch, lamp shades and boards
- **one accent**, cognac/terracotta: meeting chairs, club armchairs, rug, door mat, camel couch
- greens from four plants

## Editing notes
- **Grid:** tables, sofas, rugs, shelves, plants and side tables sit on the 32 px grid. A few items are deliberately offset:
  - Top chairs (y = table − 40) and end chairs (y = table + 16) are offset so their legs meet the table edge. The table art has a 20 px empty top margin.
  - Wall pieces are at y = 22–30 so they rest on or centre on the baseboard.
  - The two floor lamps are at y = 112 / 144 so their bases line up with the seats next to them.
  - Table props are placed to sit on the tabletop.
- Entity keys are deterministic UUIDs. Entities carry no inner `id` field, which keeps them strictly schema-valid; WA ignores that field anyway.
- **Checks:** a reachability check from `arrival` found every area and all 16 seat entities reachable, with no isolated floor. The arrival tiles are all walkable. There are 0 pure-black pixels in the render.

## Known issues
- **Plant pots:** the pots of the plants standing against the top wall (ficus x6 and x25, strelitzia x18–19) sit on floor row 3, but their collision falls on the wall row, so avatars can walk over the pots. This is the same as in the source preset and is cosmetic.
- **TV stand:** the TV image includes a small stand. It is placed so the stand rests on the baseboard ledge.
- **Small fallback spot:** the fallback spot is only 2 × 1 tiles. It is marked by the screen and backed up by the always-visible top-bar button.
- **Room size:** 27 × 14 is at the small end of the requested height range. The extra corridor row below the glass was removed so that no floor is cut off at the map edge.
- **Placeholders for the integrator:** the board and video URLs, and the exit to the lobby.
