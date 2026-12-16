# Kanji Commons rooms

Rooms for the WorkAdventure world **kanji-commons**: a place for the Radical Friends community to hold meetings, workshops and seminars. The project is built on WorkAdventure's map starter kit.

## What's in here

| Path | What it holds |
|---|---|
| `maps/<room>/` | One folder per room: `<room>.tmj` (floor and walls), `<room>.wam` (furniture and zones), `NOTES.md` |
| `src/kc-room.ts`, `src/kc/` | The one script every room shares |
| `public/kc/` | Pages the script opens, such as the stamp card |
| `tilesets/limezu/` | WorkAdventure's LimeZu tiles |
| `tilesets/kc-jp/` | Our own Japanese pieces, drawn in the same style |
| `tools/` | Room builder (`kckit.py`), renderer (`render_tiled.py`), world check (`check_world.py`), upload builder (`stage.py`) and one-command upload (`upload.sh`), script test (`test_room_script.mjs`), lobby plaques (`lobby_plaques.py`), furniture polish passes (`polish_round2.py`) |
| `docs/` | The design brief, the builder guide, art notes and furniture catalogue sheets |
| `renders/` | Checked pictures of each room |

## Changing a room without code

Open the room in WorkAdventure and use the map editor (you need the editor or admin role). Every feature hangs on a zone. The zone's **name** says what it does; its **description** holds the setting.

| Zone name | What it does | What to put in the description |
|---|---|---|
| `arrival` | Where people land | nothing |
| `meet-<id>` | A meeting table; people join muted | nothing |
| `fallback-<id>` | The marked spot by a table that offers the plain video link. It also feeds the "Video link" button in the top bar | The video call address, for example `https://…`. Not needed in the GitHub Pages edition: there the link is the table's own Jitsi call |
| `board-<id>` | Opens the notes board | Set the address in the zone's "open link" setting |
| `info-<id>` | Press SPACE to read a short text | `English text \|\| 日本語のテキスト`, with one optional address |
| `stamp-<id>` | Gives a stamp once per person | The stamp's name: `English \|\| 日本語` |
| `step-<n>-<name>` | One step of a guided practice, done by walking in | The instruction: `English \|\| 日本語` |
| `step-<n>-<name>-space` | A step confirmed with SPACE. On top of an `info-` board, reading the board completes it | as above |
| `step-<n>-<name>-video` | A step done by opening the video link | as above |
| `step-<n>-<name>-card` | A step done by opening "My card" | as above |
| `quiet` | No sound or video | nothing |
| `exit-<room>` | A door to another room | nothing |

Furniture is placed as editor objects, so it can be moved, swapped or added in the same editor.

People pick up a changed link or text the next time they load the room.

## Build and upload

**One command** (needs Node.js and Python 3; on Windows use Git Bash or WSL):

```bash
tools/upload.sh <map-storage endpoint>
```

It checks the world, tests the room script, builds every room on the ship list (`maps/ROOMS.txt`) and uploads them into the world's folder `kc`. It asks for the API key without showing it, or reads it from `MAP_STORAGE_API_KEY`. `DRY_RUN=1 tools/upload.sh <endpoint>` builds without uploading.

The steps it runs, for doing them by hand:


```bash
npm ci
python3 -I tools/stage.py
```

This builds the rooms listed in `maps/ROOMS.txt` into `../kc-deploy/dist`. Upload that folder to the world's map storage, always into the same directory (`kc`):

```bash
cd ../kc-deploy
npx upload-wa-map -u <map-storage endpoint> -k <API key> -d kc
```

Two rules of the server matter here:

- **An upload wipes its directory.** A room that is missing from the upload is deleted on the server. So every upload carries the whole ship list; `--rooms` is for local tests only.
- **An uploaded `.wam` replaces the one on the server**, including the links and texts people set in the browser. The server keeps its own `.wam` only when the upload has none for that room.

To stay safe, mark each room `live` in `maps/ROOMS.txt` once it has been uploaded. The build then leaves that room's `.wam` out, so browser edits survive later uploads. To overwrite a live room's furniture and zones on purpose:

```bash
python3 -I tools/stage.py --reset-wam team-room
```

Rooms that place our own Japanese pieces as editor objects need one more value, because WorkAdventure wants the full address of a furniture collection:

```bash
python3 -I tools/stage.py --storage-base https://<map-storage host>/kc
```

Keep the API key out of this repository.

## Check a room before it ships

```bash
python3 -I tools/render_tiled.py --map maps/team-room/team-room.tmj --root . \
  --wam maps/team-room/team-room.wam --collections <folder with the furniture images> \
  --out renders/team-room --preview 1400 --overlay
node tools/test_room_script.mjs
```

The renderer draws a room the way WorkAdventure does, furniture included, so it can be looked over at full size. The script test runs the shared script against the practice room's and team room's real zones, using a stand-in for WorkAdventure.

## Known limits

- **Two kinds of pixel art.** WorkAdventure's furniture library mixes chunky pieces with bold outlines and finer ones with thin lines. Most rooms keep to one kind; the lobby and the seminar room still mix them in places.
- **Two wall styles.** The studio rooms use light plaster walls, the Japanese rooms wood and paper. The lobby joins both, and its back wall is one tile taller than elsewhere so the door plaques fit above the doors.
- **Japanese look.** A review by someone who knows Japanese interiors (`docs/REVIEW-JP-28NOV.md`) led to fixes: mourning lanterns removed, warm washi, one scroll glyph per room, tatami without four-corner joints. Still open: plaster walls instead of planks, shoe zones in front of tatami, the back view of the floor chairs, Japanese gardens and the common room B shelves.
- **Japanese text.** Plaques, guide texts, the stamp card and the guest page were written carefully but not yet checked by a native speaker.
- **Video links in the GitHub Pages edition.** `src/kc/video.ts` repeats how WorkAdventure names a table's Jitsi call and uses its Jitsi server, `coremeet.workadventu.re`. If WorkAdventure changes either, "Video link" opens an empty call: compare it with the address of the call at the table.
- **Placeholder links.** In the map-storage edition, every `fallback-*` zone and board spot points to `https://example.org/…` until the real video tool and notes tool are chosen; `tools/check_world.py` lists them.
- **Not yet tested inside WorkAdventure.** The script is tested against a stand-in (`tools/test_room_script.mjs`); the first real test is after the upload.

## Licences

- **Map structure:** CC BY-SA 3.0, as in WorkAdventure's presets (`LICENSE.map`).
- **Code:** MIT (`LICENSE.code`).
- **LimeZu art** (tiles and furniture): the "WorkAdventure specific resources license" (`LICENSE.assets`). It may only be used inside WorkAdventure maps.
- **Our Japanese pieces** (`tilesets/kc-jp/`): see `docs/ART-JP.md` for the note on each piece.
