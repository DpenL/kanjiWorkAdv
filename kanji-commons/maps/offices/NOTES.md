# Offices hallway (`offices`)

A small hallway between the lobby and the informant offices. Each office gets a door here, so more offices can be added without touching the lobby.

- `offices.tmj`: 16 × 8 tiles, built with the kit by `build_offices.py` in this folder (run it again after changes).
- `offices.wam`: 11 editor objects and 9 zones. The noren and the andon lamp are our own pieces, added by the script after the kit saves.

## Doors
| Door | Where | Leads to |
|---|---|---|
| Open doorway with a mat | back wall, left (tiles 4–5) | Office A, studio look (`office-studio`) |
| Noren doorway with a lamp and bonsai | back wall, right (tiles 10–11) | Office B, Japanese look (`office-jp`) |
| Front door | bottom (tiles 7–8) | Lobby, start area `from-offices` |

## Zones (tiles: x, y, w, h)
| Name | Tiles | What it does |
|---|---|---|
| `arrival` | 7, 5, 2, 1 | start (default), on the mat inside the front door |
| `exit-lobby` | 7, 7, 2, 1 | door to the lobby |
| `exit-office-studio` | 4, 0, 2, 1 | door to office A |
| `exit-office-jp` | 10, 0, 2, 1 | door to office B |
| `from-office-studio`, `from-office-jp` | 4, 2 and 10, 2 | start areas in front of each office door |
| `door-sign` | 6, 4, 4, 2 | sign "Offices · オフィス" |
| `sign-office-studio`, `sign-office-jp` | 3, 2 and 9, 2 | signs "Office A · オフィス A" and "Office B · オフィス B" |

## Adding an office
Add a door to the back wall in `build_offices.py` (the wall has room for two more between and beside the current ones if the room is widened), give it an `exit-<office>` zone and a `from-<office>` start area, and point the new office's own exit back here.

## To check
Built and checked at 2× by the lead after the agent meant to build it was cut off. It has had one look, not several rounds.
