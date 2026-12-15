# Kanji Commons rooms, GitHub Pages edition

Built from the `kanji-commons/` folder on the `kanji-commons-rooms` branch with `tools/pages_build.py`.
Furniture and zones are baked into plain Tiled maps, so any web host can serve them.

## Connect them to the world

In the world's admin, add one map per room ("Custom" tab, "URL of your custom map"). The room's address
in the world must end in the name in the first column, because the doors link sibling rooms by that name
(for example `.../@/<org>/kanji-commons/team-room`). The entrance is `lobby`.

| Name in the world | Room | Custom map URL |
|---|---|---|
| `lobby` | Entrance / エントランス | https://dpenl.github.io/kanjiWorkAdv/kanji-commons-pages/maps/lobby/lobby.tmj |
| `team-room` | Team room / チームルーム | https://dpenl.github.io/kanjiWorkAdv/kanji-commons-pages/maps/team-room/team-room.tmj |
| `washitsu` | Washitsu / 和室 | https://dpenl.github.io/kanjiWorkAdv/kanji-commons-pages/maps/washitsu/washitsu.tmj |
| `practice` | Practice room / 練習室 | https://dpenl.github.io/kanjiWorkAdv/kanji-commons-pages/maps/practice/practice.tmj |
| `common-studio` | Common room A / 談話室 A | https://dpenl.github.io/kanjiWorkAdv/kanji-commons-pages/maps/common-studio/common-studio.tmj |
| `common-jp` | Common room B / 談話室 B | https://dpenl.github.io/kanjiWorkAdv/kanji-commons-pages/maps/common-jp/common-jp.tmj |
| `offices` | Offices hallway / オフィス | https://dpenl.github.io/kanjiWorkAdv/kanji-commons-pages/maps/offices/offices.tmj |
| `office-studio` | Office A / オフィス A | https://dpenl.github.io/kanjiWorkAdv/kanji-commons-pages/maps/office-studio/office-studio.tmj |
| `office-jp` | Office B / オフィス B | https://dpenl.github.io/kanjiWorkAdv/kanji-commons-pages/maps/office-jp/office-jp.tmj |
| `seminar` | Seminar room / セミナー室 | https://dpenl.github.io/kanjiWorkAdv/kanji-commons-pages/maps/seminar/seminar.tmj |
| `gallery` | Gallery / ギャラリー | https://dpenl.github.io/kanjiWorkAdv/kanji-commons-pages/maps/gallery/gallery.tmj |

## Ready for meetings: the team room

- Invitation link that lands a guest at the table: `https://play.workadventu.re/@/<org>/kanji-commons/team-room#table`
  (copy the first part from the address bar while you stand in the team room).
- Walking onto the table zone joins the table's call (Jitsi). Walking up to someone opens a small chat as usual.
- The board wall opens the shared sketch board (Excalidraw) in a new browser tab: press SPACE at the board.
  (Excalidraw refuses to run inside the room, so it can't open in the side panel.)
- The camera sign next to the table, and the "Video link" button in the top bar, give the plain video link.
- Links in this room:
  - board-table (sketch board): https://excalidraw.com/#room=211a7c71cfdc1e60e1b9,avOWDN5qUoqxJQwDzkPJjA
  - fallback-table (plain video link): https://meet.jit.si/KanjiCommons-TeamTable-4ff03e48

The sketch board keeps its drawing on Excalidraw's servers, but Excalidraw does not promise how long.
After each meeting, export it (menu, "Export image" or "Save to...") into the project folder.

Not in this edition, because they need WorkAdventure's map storage: editing rooms in the browser,
WorkAdventure's own meeting rooms (tables use Jitsi here), the megaphone in the seminar room and claiming offices.
