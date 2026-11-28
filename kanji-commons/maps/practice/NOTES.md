# Practice room / 練習室 (room-id `practice`) — PLAN (draft, before build)

Status: planning. The shared kit (`tools/kckit.py`, `docs/KIT.md`) did not exist yet when this was written.

## Concept
A calm Japanese-modern studio with a small, guided course for first-time visitors ("noob experts").
The course is a clockwise loop that starts and ends at the door, so there is no backtracking:
door → welcome rug → notice board → window bench → tatami table → video spot → stamp book → door.
Every station has the same paper floor lamp next to it, so the route reads at a glance ("follow the lanterns").

## Grid plan (24 × 18 tiles, 32 px; walls: top rows 0–2, left col 0, right col 23, bottom row 17)

```
     0         1         2
     012345678901234567890123
  0  WWWWWWWWWWWWWWWWWWWWWWWW
  1  W  [PB]  s[SHOJI] a  TV W     PB = cork notice board (step 2)   SHOJI = shoji window (step 3)
  2  WL [PB] L [SHOJI]bL  TV W     s = hanging scroll, a = sakura art, b = bonsai on drawer, TV = wall screen
  3  W  2222   333333  TTTTTT55W   2 = step-2 area (+ info-board), 3 = step-3 area, bench under the window
  4  W  2222   3BBB33  TzzzzT55W   T = tatami floor, z = zaisu chairs, t = low table (meet-practice)
  5  W  2222   333333  Tz tt zT55  5 = step-5 / fallback-practice (laptop desk + wall screen = the "sign")
  6  WS                Tz tt zT W  S = side bookshelf on the left wall
  7  WS                TzzzzzzT W
  8  WS      ~~~~~     TTTTTTTT W  ~ = centre pond with lotus (calm centrepiece, not a step)
  9  W       ~~~~~            KW   K = side bookshelf on the right wall
 10  W  P    ~~~~~            KW
 11  W  PP 1111~~~~         6666W   1 = step-1 area: round sage rug + big plant P + lamp
 12  W  PP 1RR1  L          6BL6W   6 = step-6 area: guest/stamp book lectern
 13  W     1RR1             6666W
 14  W     1111                 W
 15  W  p      7777777      p   W   7 = step-7 area (door porch), A = arrival (start, isDefault)
 16  W         77AA777          W   mat + slippers at the door (genkan)
 17  WWWWWWWWWWW[EE]WWWWWWWWWWWW   EE = exit-lobby (door gap)
```

## Step route (areas are ≥ 2×2 tiles, final rects in the "Areas" table after the build)
1. `step-1-walk` — round sage rug by the big plant (left, near the door)
2. `step-2-board-space` + `info-board` — cork notice board (top-left wall)
3. `step-3-bar-space` — wooden bench under the shoji window (top centre)
4. `step-4-table` + `meet-practice` — tatami table with zaisu chairs (top right)
5. `step-5-video` + `fallback-practice` — laptop desk with a wall screen next to the table
6. `step-6-card` — guest/stamp book on a lectern (bottom right)
7. `step-7-door` — the door porch; `exit-lobby` is the door gap below it

## Furniture picks (LimeZu, hosted collections)
- Japanese set (julio "LimeZu Modern Interior"): Japanese Chair #B48F54 (zaisu, 4 directions), Japanese Wood Table #AF6349,
  Japanese Curtain #EBE4F2 (shoji window), Japanese Hanging Scroll #9C786B, Japanese Sarura Art #D4CEC2,
  Bonsai Potted Plant, Japanese Small Drawer #916662, Japanese Carpet 1x2 #787B69 (door mat), Japanese Slipper.
- Route cues: Standing Lamp #E0D0B2 (paper shade, wooden stand) at every station.
- Landmark: Bedroom Carpet Round #8F9889 (sage) + Pachira Aquatica Potted Plant Big.
- Notice board: Pinboard #BE7149 (cork). Bench: Museum Bench #A85F46.
- Video spot: Wall Television #3A3A50 + Laptop (On) on a small cabinet.
- Stamp book: Book Stand Full (lectern with an open book).
- Centre: Museum Pond + Lotus Plant (keep only if it looks finished).
- Lesson from prototyping: rug entities sort by their top edge, so a tatami made of several rug entities draws its
  lower row over chairs and tables. The tatami zone must be floor tiles, not stacked rug entities.

## Texts (English || 日本語) — Japanese needs a native speaker's check
- step-1-walk: "Walk to the round rug by the big plant. Use the arrow keys, or right-click the spot. || 大きな観葉植物のそばの丸いラグまで歩いてみましょう。矢印キーを使うか、その場所を右クリックしてください。"
- step-2-board-space: "Stand at the notice board and press SPACE to read it. || 掲示板の前に立ち、スペースキーを押して読んでみましょう。"
- info-board: welcome text (see final table)
- step-3-bar-space: "Find the microphone and camera buttons in the bar at the top. Press SPACE when you've found them. || 画面上部のバーで、マイクとカメラのボタンを探してみましょう。見つけたらスペースキーを押してください。"
- step-4-table: "Walk to the tatami table. A meeting starts, just with you: check that you can see and hear yourself. || 畳のテーブルまで歩いてみましょう。あなただけの会議が始まります。自分の映像と音声を確かめてください。"
- step-5-video: "Find the 'Video link' button at the top and click it. It's your backup if sound or video fails. || 画面上部の「ビデオ通話リンク」ボタンを探して、クリックしてみましょう。音声や映像がうまくいかないときの予備の入り口です。"
- step-6-card: "Open 'My card' in the apps menu to see your stamps. || アプリメニューの「マイカード」を開いて、スタンプを見てみましょう。"
- step-7-door: "Walk to the door back to the lobby. You're done. See you at the table! || ロビーへ戻るドアまで歩きましょう。これで練習は完了です。テーブルでお会いしましょう！"
