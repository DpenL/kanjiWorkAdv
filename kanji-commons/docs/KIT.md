# kckit: the room kit

`tools/kckit.py` builds a WorkAdventure room in LimeZu style from a short Python script:

- the **`.tmj`** (Tiled) gets floors, walls, collisions, the `start` layer and `floorLayer`;
- the **`.wam`** gets furniture entities and areas.

Both files are validated on save, and `render()` draws the room the way WA does, entities included.
Units are **tiles** (32 px) unless a parameter says `px`. Rectangles are `(x, y, w, h)`.

## 1. A complete example

This is the kit test (`maps/_kit-tests/build_kit_tests.py` runs this block as written). It builds a
12×10 meeting room with a table for 10.

```python
import sys
K = "/tmp/claude-0/-home-user-KanKyouKen/c7ffb529-6d00-5a67-943b-eb0431a6c49a/scratchpad/kc-world"
sys.path.insert(0, K + "/tools")
import kckit as kc

r = kc.Room("kit-meeting", 12, 10, title="Kit test - meeting room",
            description="12x10 meeting room built with tools/kckit.py",
            script="../../src/kc-room.ts")
s = r.walls((0, 0, 12, 10), "linen", floor="planks-pale",
            doors=[("S", 5)],                                  # 2-tile gap, columns 5-6 of the south wall
            windows=[("N", 2, "wood-light"), ("N", 8, "wood-light")])

# Map edges: put plain wall-top white (tile 67) under the outer bars so no raw black shows.
for y in range(r.h):
    r.tile("floor", 0, y, "walls_floor_tileset", 67)
    r.tile("floor", r.w - 1, y, "walls_floor_tileset", 67)
for x in range(r.w):
    if x not in (5, 6):                                        # keep the door stub as floor
        r.tile("floor", x, r.h - 1, "walls_floor_tileset", 67)

r.wall_item("Whiteboard", 5, s, color="#D8D2DE")               # hangs on the north face
r.against_wall("Potted ficus", 1, s)                           # stands on the first walkable row
r.against_wall("Potted ficus", 10, s)
r.table_set("Table 224x96", 2.5, 4, "Conference Chair",
            north=4, south=4, west=1, east=1, chair_color="#cde8f0")

r.arrival((5, 8, 2, 1))                                        # start area, right inside the door
r.meeting("table", (1, 3, 10, 5))                              # LiveKit room kc-kit-meeting-table + highlight
r.fallback("table", (1, 8, 2, 1), video_url="https://example.org/configure-video-link")
r.board("main", (5, 2, 2, 1))                                  # floor row in front of the whiteboard
r.exit("lobby", (5, 9, 2, 1), area_name="from-kit-meeting")   # the door gap itself

r.save(out_dir=K + "/maps/_kit-tests", name="meeting")         # writes and validates .tmj + .wam
r.check()                                                      # reachability, furniture vs walls, seats
r.render(K + "/renders/_kit-tests__meeting")                   # __32px, __preview, __overlay_*
kc.zoom(K + "/renders/_kit-tests__meeting__32px.png", (0, 0, 12, 4), 3)   # crop for eye-checking
```

Result: `renders/_kit-tests__meeting__preview.png` (plus `__32px`, `__overlay_preview`, `__zoom_0_0`).
Default output for a real room is `maps/<id>/<id>.tmj|.wam` and `renders/<id>__*.png`.

## 2. API at a glance

**Room and shell**

| Call | What it does |
|---|---|
| `Room(id, w, h, title=, description=, script=, out_dir=)` | New map. The layers are `start` and `collisions` (both hidden), `floor`, `walls`, `walls2`, `belowFurniture`, `furniture`, `floorLayer`, `abovePlayer1` and `abovePlayer2`, with the 9 tilesets of the small-workshop preset at `../../tilesets/limezu/`. |
| `floor(style, rect)` | Paints floor. Wall shadows (under the north face, along the west wall) are added automatically. |
| `walls(rect, style, doors=[], windows=[], floor=None)` → `Shell` | Encloses `rect`, which is the outer bounds. The north wall is a 2-tile face on rows `y` and `y+1`. West = column `x`, east = column `x+w-1`, south = row `y+h-1`. Walkable interior = `shell.interior = (x+1, y+2, w-2, h-3)`. Other attributes: `face_y`, `floor_y`, `left`, `right`, `bottom`. |
| doors | `("N"|"S", at, width=2)`: `at` = column offset from `x`. `("W"|"E", at, width=2)`: `at` = row offset from `y`, at least 2. North doors cut through both face rows. |
| windows | `("N", at, kind)`, 2×2 on the north face. Kinds: `wood-light`, `wood-dark`, `wood-red`, `wood-pale`. |
| `partition(x, y, length, "down"|"right", style)` | Thin interior wall. `"down"` = bar in column `x`; start it on the face row (`shell.face_y`) to join the north wall. `"right"` = a low bar only. |
| `tile(layer, x, y, tileset, tile_id)` | Raw tile, 0-based id in that tileset. It is applied last, so it overrides the automatic floor and walls. |
| `collide(rect)` / `free(rect)` | Force tiles blocked or walkable. |

**Furniture (`.wam` entities)**

| Call | What it does |
|---|---|
| `place(name, color=None, direction="Down", x=, y=, px=False, collection=None, collide=None, label=None)` → id | `x, y` = top-left of the image. An unknown name raises `UnknownEntity` with the closest names. Pass `color`, otherwise you get the first colour. |
| `wall_item(name, x, shell, color=)` | Centres the visible pixels on the face, between the top bar and the baseboard. For paintings, scrolls, clocks, boards and screens. |
| `against_wall(name, x, shell, color=)` | The visible bottom sits on the first walkable row. For shelves, plants and vending machines. |
| `table_set(table, x, y, chair, north=, south=, west=, east=, table_color=, chair_color=)` | Places a table, then chairs tucked in on each side, facing it (Down, Up, Right, Left), with draw order kept right. Returns `{table, chairs, seats}`. |
| `row(name, x, y, n, step=1, ...)` | Places `n` copies in a row, for audience seating. |
| `footprint(name, color, direction)` / `kc.footprint(...)` | Returns `w`, `h` (px), `tiles_w`, `tiles_h`, `collisionGrid`, `depthOffset` and `id`. |

**Areas (`.wam`)**

| Call | What it does |
|---|---|
| `area(name, rect, [props], px=False)` | Any area. Build the properties with `kc.prop_start`, `prop_livekit(room, muted=True)`, `prop_highlight`, `prop_jitsi`, `prop_website(link, trigger="onaction")`, `prop_silent`, `prop_exit(url, area_name)`, `prop_tooltip(text, seconds)`, `prop_focusable`, `prop_description(text)`. Any other schema shape can go in as a plain dict with `"id"` and `"type"`. |
| conventions (BRIEF.md) | `arrival(rect)`, `meeting(id, rect)` (LiveKit + highlight; `kind="jitsi"` for the old zone), `fallback(id, rect, video_url=)`, `board(id, rect)`, `quiet(rect)`, `cafe(rect)`, `exit(target, rect, url=, area_name="arrival")`, `info(id, rect, tooltip=)`. |

**Output**

| Call | What it does |
|---|---|
| `save(out_dir=, name=)` | Writes the files. Raises `KitError` if a check fails. The `.wam` checks use the JSON schema (`version` 2.0.0, like the presets; map-storage migrates it to 2.1.0). The `.tmj` checks mirror map-storage's `MapValidator`. |
| `check()` | Prints and returns problems: tiles unreachable from `arrival`, unreachable areas or seats, and furniture standing on a wall bar, half on the face or outside the floor. |
| `render(out_prefix=, overlay=True)` | Runs `tools/render_tiled.py`, with collections in WA load order. |
| `kc.zoom(png, rect, scale)` | Writes an upscaled crop of a `__32px` render. |
| `kc.validate_tmj(p)`, `kc.validate_wam(p)`, `kc.render(tmj, wam, prefix)` | The same tools on files built some other way. |

## 3. Wall and floor styles

All styles, windows and the door-gap ends are on one sheet: **`docs/catalog/walls_floors.png`**
(`python3 -I tools/kckit.py styles` regenerates it and prints the names).

- **Walls, dark outlines:** linen, sage, steel, taupe, teal, crimson, rose-check, cocoa, mauve-stripe, cocoa-stripe, lattice, oak, red-wood, walnut, driftwood
- **Walls, two-tone outlines:** sand, sky, coral, mint, terracotta, violet, blush, ivory, butter, birch, red-panel, shoji-dark, shoji-orange
- **Floors:** planks-pale, wood-honey, wood-dark, planks-light, planks-orange, herringbone, parquet-light, wood-grey, tatami, plain-beige, plain-cream, plain-taupe, plain-slate, plain-mint, plain-lavender, plain-terracotta, concrete, carpet-grey, carpet-taupe, carpet-mocha, square-beige, square-tan, square-brown, diagonal-beige, check-rose, check-blue, checker-brown, maze-grey, circle-rose, circle-brown, tile-rose, tiles-cream, tiles-mint, tiles-terracotta, ornament-violet, ornament-pink, stripe-cream

Walls are LimeZu "thin" walls: a 14 px white bar drawn inside the wall tile, with LimeZu's own junction
boxes at corners, T-joints and door ends. Use one outline family per building (see Known limits).

## 4. Finding furniture

```
python3 -I tools/kckit.py catalog --search kotatsu       # list + docs/catalog/search-kotatsu.png (every colour/direction)
python3 -I tools/kckit.py catalog --sheet seats          # a predefined sheet, a tag, or a name regex
python3 -I tools/kckit.py catalog --all-sheets           # regenerate all sheets below
python3 -I tools/kckit.py footprint "Kotatsu Table" --color "#9E7968"
python3 -I tools/kckit.py validate maps/x/x.tmj maps/x/x.wam
```

Sheets in `docs/catalog/`: `sheet-japanese`, `-seats`, `-tables`, `-office-electronics`, `-plants`,
`-decor-wall`, `-decor-small`, `-decor-seasonal` (Christmas/Halloween: keep them out of neutral rooms),
`-kitchen-cafe`, `-library-museum`, `-lighting`, `-rugs-carpets`. Each label gives the name, the number of
colours, the directions (D L R U), the size in px, and `▪` if the item has a collision grid. Only the LimeZu
collections are searched. `--all-collections` adds WA's old "basic" sets, which are a different art style.

## 5. Gotchas

- **Depth sorting.** WA draws entities in order of `y + image height + depthOffset` (the offset comes from
  the collection). Players sort by their feet. A chair behind (north of) a table must sort before the
  table. `table_set` handles that. When you hand-place furniture, compare these sums.
- **floorLayer.** Every entity, and every player, is drawn where the `floorLayer` object layer sits: above
  `floor`, `walls`, `walls2`, `belowFurniture` and `furniture`, and below `abovePlayer1/2`. Tiles on the
  above layers cover people.
- **Entity anchoring.** `x, y` is the image's top-left corner. Most images have transparent margins, so
  work from `footprint()` or use `wall_item`, `against_wall` and `table_set`, which use the visible box.
  A `collisionGrid` is laid out in 32 px cells starting at tile `(floor(x/32), floor(y/32))`. If an entity
  with a grid is off the tile grid, its grid shifts. The kit warns you when this happens.
- **Doors.** Doors are 2 tiles wide by default. A 1-tile door jams. Keep at least 2 face tiles beside a
  north door: the kit warns about 1-tile stubs. Side doors start at `at = 2`, below the face. A door at the
  map edge is a stub off the map; put an `exit-*` area on its tiles.
- **Collisions.** These are automatic: every wall, face and bar tile collides, and so does every tile with
  no floor (the void). Furniture blocks only through its collection `collisionGrid`. Many seats, rugs,
  lamps, sofas and the Japanese low tables have no grid, so people walk over them. Block them with
  `collide=True`, `collide=(dx, dy, w, h)` or `r.collide(rect)`. The `collisions` and `start` layers are
  hidden. WA still uses them: hidden layers collide, and start tiles are read anyway.
- **Shared walls.** Rooms that share a wall overlap by one tile: `B.x = A.x + A.w - 1`, or
  `B.y = A.y + A.h - 1` for the room below, whose north face is the shared wall. The kit warns about
  double walls.
- **Map edges.** A thin bar leaves an 18 px strip on the outer side of the edge columns and a 20 px strip
  under the south bar. By default they show black. The brief does not allow raw black outside a room, so
  fill those cells with white (tile 67), as in the example, or frame the room with other rooms.

## 6. Our own Japanese pieces (kc-jp)

The shoji and fusuma walls, noren, tokonoma and tatami tiles, plus the free-standing kc-jp objects, are
documented in **[ART-JP.md, section 4](ART-JP.md#4-how-to-use)**: how to embed the tilesets, the entity
collection URL, placement rows and collisions. The kit does not know these pieces yet (see below).
`maps/jp-specimen/` shows them working.

## 7. Known limits

- **No kc-jp support in the kit.** `tile()` only knows the 9 preset tilesets. `place()`, `check()` and
  `render()` only know the hosted collections. Builders currently save first, then append the kc-jp
  tilesets to the `.tmj` with `firstgid = kc.MAXGID + 1` and re-run `kc.validate_tmj`, and render kc-jp
  entities with `render_tiled.py --collections ... public/kc-jp-entities`.
- **Map edges are not sealed automatically.** Use the tile-67 snippet.
- **Off-grid collision grids.** `against_wall`, `table_set` and `place(px=True)` often give positions off
  the tile grid. WA then snaps the grid. For example, a potted ficus against the wall gets its blocking
  cell on the face, so its pot can be walked over. The kit warns but does not correct this. Add
  `r.collide(...)` where it matters.
- **`check()` is heuristic.** Seats are found by name. A "feet" band near the image bottom decides whether
  an item is on the floor, on the face or on a bar. Reachability is a 4-neighbour flood on tiles. Still
  look at the render.
- **Mixed outline families.** Dark and two-tone styles have slightly different outline greys. A shared
  junction takes the bars of whichever room wrote it last. Two-tone styles have no bar end-cap tiles, so
  their south-door ends use a bar plus a box. It reads fine, but it is not identical.
- **`partition(..., "right")` is a low bar**, not a wall with a face. For a full horizontal wall, build two
  rooms that share it.
- **Doors are plain openings** (no door sprites). Windows go only on north faces, 2×2, in 4 kinds.
- **Ids:** entity and area ids are stable (derived from the room id and the call order, so inserting a
  call shifts later ids). Property ids are random. A rebuild therefore diffs in property ids.
- **Duplicate prefabs:** 69 prefab ids are defined twice with different images. WA shows the last one,
  and the renders match WA. The kit warns when you place one.
- **Defaults fixed on 25 Nov:** `prop_tooltip` duration is now in seconds (default 4). WA multiplies it by
  1000; the old default of 5000 meant 83 minutes. `meeting()` now writes LiveKit + highlight, as the brief
  prefers. The module docstring example used a table that does not exist facing Down.
- **Tested:** the meeting room above, plus single-room door, window and partition cases and a
  corridor-with-two-rooms junction layout checked once by eye. The planned 26×16 seminar test and the
  corridor test were not kept as kit tests. The real seminar and lobby rooms were built with the kit.
