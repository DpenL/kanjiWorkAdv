# Lobby (`lobby`)

The entrance hall and hub of Kanji Commons: everyone arrives here, and every room has a door on the back wall.

- `lobby.tmj`: 36 × 18 tiles.
- `lobby.wam`: 45 editor objects (39 from LimeZu Modern Interior, 3 from LimeZu Modern Exterior, 1 from KC Japanese, 2 from LimeZu Modern Office) and 29 zones.
- Door plaques, the taller back wall and the 和 on the washitsu noren are built by `tools/lobby_plaques.py` into `lobby-kanban.png` (run it again after changing a name).

## Layout
- **Back wall, left to right** (three tiles tall, a plaque centred above each door): a noren marked 和 that leads to the washitsu; doors to the offices (オフィス), the seminar room (セミナー) and the team room (チーム); a recessed tatami alcove with a blue noren that leads to the practice room; doors to common room A (談話室A), common room B (談話室B) and the gallery (ギャラリー).
- **Centre:** the welcome desk, the arrival spot on the round rug, the directory board and the standing camera sign for the plain video link.
- **Left:** a lounge on a woven rug, a pond with a bench.
- **Right:** a café on a tiled floor with four tables.
- **Front:** a tatami strip with a tea table and a low table.

## Zones
| Name | Tiles (x, y, w, h) | What it does |
|---|---|---|
| `arrival` | 17, 7, 2, 2 | start (default) |
| `exit-offices` | 4, 3, 1, 1 | door to `offices`, lands on `arrival` |
| `from-offices` | 4, 5, 1, 1 | start |
| `sign-offices` | 3, 4, 3, 2 | sign: "Offices · オフィス" |
| `exit-seminar` | 7, 3, 1, 1 | door to `seminar`, lands on `arrival` |
| `from-seminar` | 7, 5, 1, 1 | start |
| `sign-seminar` | 6, 4, 3, 2 | sign: "Seminar room · セミナー室" |
| `exit-team-room` | 10, 3, 1, 1 | door to `team-room`, lands on `arrival` |
| `from-team-room` | 10, 5, 1, 1 | start |
| `sign-team-room` | 9, 4, 3, 2 | sign: "Team room · チームルーム" |
| `exit-common-studio` | 25, 3, 1, 1 | door to `common-studio`, lands on `arrival` |
| `from-common-studio` | 25, 5, 1, 1 | start |
| `sign-common-studio` | 24, 4, 3, 2 | sign: "Common room A · 談話室 A" |
| `exit-common-jp` | 28, 3, 1, 1 | door to `common-jp`, lands on `arrival` |
| `from-common-jp` | 28, 5, 1, 1 | start |
| `sign-common-jp` | 27, 4, 3, 2 | sign: "Common room B · 談話室 B" |
| `exit-gallery` | 31, 3, 1, 1 | door to `gallery`, lands on `arrival` |
| `from-gallery` | 31, 5, 1, 1 | start |
| `sign-gallery` | 30, 4, 3, 2 | sign: "Gallery · ギャラリー" |
| `exit-practice` | 17, 1, 2, 1 | door to `practice`, lands on `arrival` |
| `from-practice` | 17, 3, 2, 1 | start |
| `sign-practice` | 16, 2, 4, 2 | sign: "Practice room · 練習室" |
| `exit-washitsu` | 1, 3, 2, 1 | door to `washitsu`, lands on `arrival` |
| `from-washitsu` | 1, 5, 2, 1 | start |
| `sign-washitsu` | 1, 4, 2, 2 | sign: "Washitsu · 和室" |
| `info-directory` | 20, 9, 2, 1 | text: Welcome to Kanji Commons. Straight ahead, behind the blue noren: the P… |
| `stamp-lobby` | 10, 10, 1, 1 | text: Entrance \|\| エントランス |
| `fallback-lobby` | 22, 9, 2, 1 | text: https://example.org/configure-video-link |
| `cafe` | 24, 6, 11, 11 | marker only |

## To check
- The Japanese on the plaques needs a native speaker's eye. Each plaque is the short form of the door sign's name: オフィス, セミナー (セミナー室), チーム (チームルーム), 談話室A, 談話室B, ギャラリー. Katakana are set 1 px tighter than their cells so that five kana fit.
- The back wall is one tile taller than in the other rooms, so the plaques fit above the doors. The alcove keeps its own height.
