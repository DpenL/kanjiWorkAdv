# Gallery (`gallery`)

One room with two wings: a library to read and work in, and an exhibition floor with stands for games and tools.

- `gallery.tmj`: 36 × 22 tiles.
- `gallery.wam`: 67 editor objects (64 from LimeZu Modern Interior, 2 from LimeZu Modern Office, 1 from KC Japanese) and 18 zones.

## Layout
- **Library wing (left, dark wood floor):** shelves along the walls, a long reading table for ten, a tatami study island with four low desks, a reading corner with armchairs (`quiet`), and a small tatami corner with shoji.
- **Exhibition wing (right, light planks):** painted fusuma panels on the back wall, a roped-off display under a wave painting, and five stands. Each stand sits on a tatami mat with a lectern for its text.
- **Door:** bottom centre, between the wings. The standing camera sign for the plain video link is just right of it.

## Stands
Each stand has two zones: `stand-<n>` opens a link in a new tab, and `info-stand-<n>` shows a short text. Both are placeholders until someone sets them in the map editor. Stands 1 and 3 also have a small meeting zone (`meet-stand-1`, `meet-stand-3`) where a demo-giver can talk to visitors.

## Zones
| Name | Tiles (x, y, w, h) | What it does |
|---|---|---|
| `quiet` | 1, 2, 6, 4 | no sound or video |
| `stand-1` | 19, 10, 4, 2 | opens a link (https://example.org/configure-stand-1) |
| `info-stand-1` | 23, 10, 1, 1 | text: Stand 1: add a game or tool in the map editor. \|\| スタンド1：マップエディターでゲームやツ… |
| `stand-2` | 30, 10, 2, 2 | opens a link (https://example.org/configure-stand-2) |
| `info-stand-2` | 29, 10, 1, 1 | text: Stand 2: add a game or tool in the map editor. \|\| スタンド2：マップエディターでゲームやツ… |
| `stand-3` | 19, 17, 2, 2 | opens a link (https://example.org/configure-stand-3) |
| `info-stand-3` | 21, 17, 1, 1 | text: Stand 3: add a game or tool in the map editor. \|\| スタンド3：マップエディターでゲームやツ… |
| `stand-4` | 25, 17, 3, 2 | opens a link (https://example.org/configure-stand-4) |
| `info-stand-4` | 24, 17, 1, 1 | text: Stand 4: add a game or tool in the map editor. \|\| スタンド4：マップエディターでゲームやツ… |
| `stand-5` | 30, 17, 3, 2 | opens a link (https://example.org/configure-stand-5) |
| `info-stand-5` | 33, 17, 1, 1 | text: Stand 5: add a game or tool in the map editor. \|\| スタンド5：マップエディターでゲームやツ… |
| `meet-stand-1` | 18, 7, 6, 5 | meeting zone, joins muted |
| `meet-stand-3` | 18, 14, 5, 5 | meeting zone, joins muted |
| `arrival` | 16, 19, 4, 1 | start (default), two rows inside the door (one row lower sent players straight back out) |
| `door-sign` | 16, 19, 4, 2 | sign: "Gallery · ギャラリー" |
| `exit-lobby` | 17, 21, 2, 1 | door to `lobby`, lands on `from-gallery` |
| `stamp-gallery` | 13, 18, 10, 1 | text: Gallery \|\| ギャラリー |
| `fallback-gallery` | 21, 19, 2, 2 | text: Plain video link for talks at the stands: https://example.org/configur… |

## To check
- The gallery builder was cut off before its final look-over and before writing notes; these notes were written from the files.
- An independent look at the picture is still to come.
