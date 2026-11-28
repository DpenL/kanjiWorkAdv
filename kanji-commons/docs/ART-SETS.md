# New art sets (28 Nov 2026)

These are three additions to our own pixel art, drawn to the same rules as the kc-jp pieces: a 32 px grid, a 1 px `#3a3a50` outline, light from the top left and no anti-aliasing. None of them changes a room. They are furniture collections that room owners can place in WorkAdventure's map editor, plus a few floor tiles.

The sources are in `tools/kc-jp-art/p_sets.py`. To rebuild them, run `python3 -I tools/kc-jp-art/build_sets.py` (pieces, collections and sheets) and then `scenes_sets.py` (the scene pictures). The previews are in `docs/art-sets/`.

| Set | Editor collection | Folder | Pieces |
|---|---|---|---|
| Improved Japanese pieces | KC Japanese | `public/kc-jp-entities/` | 5 new; the originals are kept for comparison (`v2_compare_2x.png`) |
| Japanese history and fantasy | KC History | `public/kc-history-entities/` | 16, plus tiles in `tilesets/kc-history/` |
| Neo Tokyo | KC Neo | `public/kc-neo-entities/` | 15, plus tiles in `tilesets/kc-neo/` |

Every room lists all three collections, so after the upload they appear in the map editor everywhere.

## Improved Japanese pieces (v2)

| Piece | Replaces | Why |
|---|---|---|
| Festival chochin, white with red bands and a 丸に一 crest | the plain white chochin | Plain white chochin are mourning lanterns. |
| Zaisu (back) | the library's back view of the floor chair | From behind, the old one reads as a small crate. |
| Tansu chest | the Western bookshelf in common room B | A Japanese chest of drawers. |
| Bonsai on a stand, in a shallow pot | a bonsai standing on the floor | Bonsai are shown on a stand. |
| Green school board | the black board | Japanese school boards are green. |

## Japanese history and fantasy (KC History)

- **History:** a gold folding screen, an irori hearth with a kettle, a hibachi, samurai armour, a katana stand, a janome umbrella, a daruma, a maneki-neko, a tanuki statue, a taiko drum, a kawara roof eave and a red arched bridge.
- **Fantasy:** a chochin-obake and a kasa-obake (playful yokai), a hitodama wisp and a kitsune festival mask.
- **Tiles:** a castle stone wall and veranda boards.

## Neo Tokyo (KC Neo)

- **Neon signs:** 漢字, 練習, 部首 and 学習. They are vertical or horizontal, and each has a light core, a coloured tube and a dark halo.
- **Street and shop pieces:** a vending machine, a gachapon, a ramen stall, a hologram panel, a server rack, an arcade cabinet with a 漢 marquee, capsule pods, hologram koi, a lantern post, a robo-neko and a lantern drone.
- **Tiles:** asphalt, wet asphalt with neon reflections, grating, a crosswalk and a neon floor strip.

## Notes for using them

- **Torii:** keep the torii (in the kc-jp sheet) out of the rooms. It marks a shrine's sacred ground, so it must never serve as a decorative gate, a door or a teleport.
- **Chochin:**
  - Hang them at an entrance or a stall, never as a pair flanking a scroll and flowers.
  - The red ones read as an izakaya (pub) or a food stall.
  - Don't place the old plain white ones.
- **Yokai:** these are folklore and playful, and they suit a fantasy or festival room. The hitodama and the masks read best at night or in dim rooms.
- **Neon text:** it uses the same 16 px kanji font as the plaques. It needs a native speaker's check like every other Japanese text.
