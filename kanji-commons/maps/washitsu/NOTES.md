# Washitsu (`washitsu`)

A tatami meeting room for eight, in the Japanese look. It is the art lead's specimen room (`maps/jp-specimen/`) turned into a room that ships: same floor plan and furniture, with the zones and settings every Kanji Commons room uses.

- `washitsu.tmj`: 14 × 11 tiles. Layers: `start`, `collisions`, `floor`, `walls`, `floorLayer`.
- `washitsu.wam`: 30 editor objects (14 of our own Japanese pieces, 16 from WorkAdventure's library) and 8 zones.
- Our own pieces come from `public/kc-jp-entities/`. The build needs `--storage-base` to fill in that collection's full address.

## Zones (in tiles: x, y, width, height)
| Name | Tiles | What it does |
|---|---|---|
| `arrival` | 6, 8, 2, 1 | Landing spot on the step with the slippers (on the entry stone, right above the exit, players were sent straight back out) |
| `exit-lobby` | 6, 10, 2, 1 | Door back to the lobby (`../lobby/lobby.wam`, start area `from-washitsu`) |
| `meet-table` | 3, 3, 6, 3 | Meeting table; people join muted; the zone lights up when entered |
| `fallback-table` | 9, 5, 2, 2 | The standing sign with a camera. Its description holds the plain video link (placeholder for now) |
| `board-table` | 7, 3, 2, 1 | Under the 漢字 plaque: opens the notes board (placeholder link) |
| `quiet` | 1, 3, 2, 2 | The cushion facing the alcove: no sound or video |
| `door-sign` | 6, 8, 2, 2 | Shows "Washitsu · 和室" on arrival |
| `stamp-washitsu` | 5, 7, 4, 2 | Gives the 和 stamp |

## Differences from the specimen
- The noren doorway on the back wall is closed (two collision tiles) and no longer an exit. The specimen linked it to a café room that doesn't exist.
- The meeting zone uses the hosted "Meeting room" instead of Jitsi.
- A `start` tile layer was added under the arrival zone as a fallback.

## Seats: 11
Eight floor chairs at the low table, two at the tea corner, one cushion at the alcove.

## Look
Pale wood walls, aged tatami laid without four-way joints, a warm low table, indigo noren. A cooler variant (cream wall, slate table, grey-blue cushions) is rendered at `renders/jp-specimen__alt-modern__32px.png`.

## To check
- The Japanese on the plaque and signs needs a native speaker's eye.
- The plaque's two glyphs come from Unifont (GPL-2+ with font exception according to its package). See `docs/ART-JP.md`.
