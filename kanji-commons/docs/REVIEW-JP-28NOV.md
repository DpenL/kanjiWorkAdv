# Japanese rooms: art-direction review, 28 Nov 2026

An independent reviewer who knows Japanese interiors judged the Japanese rooms from their pictures alone. All coordinates are 1× pixels. The overall verdict was that the set is well drawn and mostly respectful, and that its materials are more accurate than most Japan-themed tilesets. What still marked it as "Japan-themed" rather than Japanese was a handful of conventions repeated in every room. Every kanji and kana was checked pixel by pixel; all were correct except 漢 on the cool skin's plaque.

## Grades at review time

| Room | Grade | Verdict |
|---|---|---|
| washitsu (warm) | B | A convincing modern tatami room; void-white shoji, plank walls and crate-like zaisu backs hold it back |
| washitsu, cool skin | B− | Plaster walls are the more authentic choice, but the tatami melts into the floor |
| practice | C | A white lantern pair read as a mourning altar; the garden was Western; nothing in the room said "practice" |
| common-jp | B | The best palette in the set; plank walls, bonsai on the floor, a black chalkboard |
| office-jp | B+ | The calmest room; its alcove holds a framed picture rather than a scroll |
| gallery | B− | The library works; the exhibition wing reads as a trade fair |
| lobby | B− | Correct signage, but the Japanese accents feel bolted on |
| own pieces | B | Strong pieces (tsukubai, tōrō, karakami fusuma, koshi shoji, andon, fence); the torii and plain chōchin carry risk |

## Fixed

- **Mourning lanterns.** The plain white chōchin pair flanking the practice alcove is removed (`tools/polish_round5.py`). Plain white chōchin are hung for the first Obon after a death and at wakes.
- **漢 had an extra stroke.** Two stray pixels are removed from the 漢字 plaque.
- **Shoji paper.** It had the empty map's white (248,248,248), so it read as holes; it is now warm washi (240,234,216).
- **One scroll everywhere.** Each alcove now has its own glyph: washitsu 山, practice 一, common room B 川, library 月. The two scrolls hanging outside an alcove are removed, and signature and seal now close at the lower left.
- **Plaques.** The washitsu's 和室 plaque inside the room is now a framed calligraphy plaque, 一字千金. The carved ビデオ plaque is removed; the camera sign marks the video spot.
- **Practice room.**
  - The lectern, which read as a chapel stand, is replaced by a sign marked 習 at the stamp spot.
  - Three of five floor lamps are removed.
  - The potted plants on the garden are replaced by a stone lantern and a tsukubai.
  - The gravel is now pale raked sand.
- **Fusuma handles.** They sat at the meeting edges; they now sit a hand's width in from the outer edges.
- **Cliché.** The potted "lucky bamboo" in the washitsu is removed.
- **Tatami** (fixed before this review). Areas laid as a straight grid, where four corners meet (the funeral layout), are re-laid with T-joints only (`tools/tatami_layout.py`). Slate tables are now wood, slippers sit in front of the doors, and zaisu sit on the mats.

## Still open (proposed fixes)

1. **Walls.** Full-height vertical planks (washitsu, common room B, office B, library) read as a sauna. The strongest Japanese signal is plaster (juraku) with 3 px posts every 64 px and a nageshi rail. This needs new wall tiles.
2. **Shoe zones.**
   - The tatami vestibule in front of the 練習 noren and the lobby tea strip are reached in shoes. Make them stone tataki, or give the strip a raised edge with shoes left in front of it.
   - Common room B and office B need a tataki strip with a step at the door.
   - The café's basket-weave floor reads as half-tatami; make it wood parquet.
3. **Back-facing zaisu.** Seen from behind they read as small crates. Draw a back view with the cushion as the main shape and a thin lacquer backrest.
4. **Gardens.** The rock-ringed rectangular ponds (practice, lobby) and the terracotta topiary cones are Western garden language. Use an irregular shoreline with few stones and koi, and a pine or a bamboo bed behind the fence.
5. **Common room B.**
   - It still has the studio's Western bookshelves; the library has no tansu, so these need a piece of our own.
   - The black chalkboard should be green, as in Japanese schools.
   - Bonsai stand on the floor in several rooms; give them stands.
6. **Gallery exhibition wing.**
   - The same fusuma motif appears four times; paint one continuous landscape or use plain karakami.
   - The Great Wave hangs in a gilded baroque frame.
   - Arcades and PCs stand directly on tatami; put them on plinths.
7. **Tatami borders.** A 2 px navy heri makes the floor read as a grid of panels; 1 px dark plus 1 px mid-tone is calmer.
8. **Cool skin.** Its tatami colour equals a floor colour, its round cushion reads as a stone, and periwinkle cushions read as office furniture (indigo is the authentic cool tone).
9. **Office B.** The alcove holds a framed picture; a hanging scroll belongs there.

**Keep out of the rooms:** the torii from the sheet. It marks a shrine's sacred ground and must not be used as a decorative gate. Red chōchin read as a pub.
