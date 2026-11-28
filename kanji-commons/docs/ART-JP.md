# Japanese skins: art inventory, new pieces, specimen (ART-JP)

Status 25 Nov 2026. Everything here matches LimeZu's 32 px, 3/4 top-down look: 1 px `#3a3a50` outlines,
the LimeZu palette (sampled from the julio entity set), top-left light, no anti-aliasing, no drop shadows
(like the julio entities). Images: `docs/art-jp/`. Renders: `renders/jp-specimen__*.png`.

## 1. What already exists

| Source | What it covers | Sheet |
|---|---|---|
| **LimeZu Modern Interior** (julio collection, hosted WA) | tatami-style carpets 2×2 / 1×2, futon (Tatami Bed + pillow), zaisu chairs (3 colours, 4 directions), sitting cushion, floor pillows, low tables (2), kotatsu (8), tea table with kettle, small drawer, hanging scroll (2), sakura wall art, shoji-like window with curtains, vases (6), katana stands, slippers, room heater, bonsai + potted pines | `art-jp/inventory_limezu-japanese-set.png` |
| Other julio entities that read as Japanese | lotus, stone-rimmed pond, wooden garden fence, paper-shade standing lamp, wooden wall lamp, jars, drawers, rice cooker, cat; outdoors: rocks, stepping stones, water plants, wooden pier, logs, bushes | `art-jp/inventory_limezu-supporting.png` |
| Room builder `walls_floor_tileset` | walls: cream plaster (shikkui) 15–17,12–13; pale vertical wood 35–37,12–13; beige 4–6,36–37; khaki/earth 4–6,48–49; brown earth 16–18,50–51; warm/dark boards 4–6,52–55; grey concrete 4–6,46–47. Floors: pale planks 0–2,34–35; mid planks 31–32,13–14; dark wood 12–14,54–55; straw planks 19–21,54–55; olive stripes 12–14,52–53; stone 0–2,48–49 / 0–2,56–57 | `art-jp/inventory_roombuilder-walls-floors.png` |
| Pipoya `[Base]BaseChip_pipo` (hackathon preset) | checked: a western RPG chip (castles, inns, potions). Its "shoji/tatami" walls are white arches and striped wallpaper. The render style is soft-shaded RPG-Maker with coloured outlines and glow halos, which clashes with LimeZu. The preset gives no licence for it (no `tilesetCopyright`; `LICENSE.assets` covers only WA resources). **Not used.** | – |

Note: the room builder and `modern_interiors_*` are 16 px art doubled (2 px "pixels"), while the julio
entities are true 32 px (1 px detail). WA presets mix both, and so does this set: shell tiles keep 2 px
edge lines where they touch room-builder tiles; objects use 1 px detail like the julio entities.

## 2. Gaps (before → now)

| Need | Modern | Historic | Fantasy | Status |
|---|---|---|---|---|
| Shoji walls, fusuma, hashira posts | ● | ● | ● | **made** |
| Tokonoma + scroll + ikebana | ● | ● | ○ | **made** |
| Noren doorway with crest | ● | ● | ● | **made** (indigo, kakishibu) |
| Tatami floor tiles (seamless, wall-shadow variants) | ● | ● | ○ | **made** (aged, fresh) |
| Andon / paper lamp / chōchin | ● | ● | ● | **made** |
| Kanban plaque for room names (blank + text tool) | ● | ● | ● | **made** |
| Genkan step + getabako | ● | ● | ○ | **made** |
| Long low table for 6–8 | ● | ● | ○ | **made** (zataku) |
| Stone lantern, tsukubai, bamboo, bamboo fence | ○ | ● | ● | **made** |
| Torii, sakura / momiji trees | ○ | ● | ● | **made** |
| Ranma / kumiko transom, engawa edge tile, byōbu screen | ○ | ● | ○ | still missing |
| Temple exterior: tiled roof eaves, wooden veranda railing, karesansui raked gravel | – | ● | ● | still missing (biggest gap for historic) |
| Fantasy: kitsune/yokai props, shimenawa rope, glowing spirit lanterns | – | – | ● | still missing |
| Dusk / night lighting (a darkening overlay layer, warm light pools) | ○ | ● | ● | not drawn; can be done with a semi-transparent tile layer |

## 3. What I made: `tilesets/kc-jp/`

Files: `kc-jp.png` + `kc-jp.tsj` (original art), `kc-jp-derived.png` + `kc-jp-derived.tsj` (LimeZu-derived),
`entities/*.png` + `entities/collection.json` (WA collection **"KC Japanese"**, 33 variants), `pieces.json`
(manifest: tile rects, prefab ids, licence). Shipped copy of the collection: `public/kc-jp-entities/`.
Generators: `tools/kc-jp-art/` (pure PIL; `kcjp_build.py` rebuilds everything). Room-name text:
`tools/kanban_text.py --text 茶室 --out …` stamps 1–3 crisp 16 px glyphs (Unifont JP) on the blank plaque.

Licence key: **own** = original pixel art drawn for this project (no third-party pixels; the owner picks the
licence, CC-BY 4.0 suggested). **WA** = recoloured/composited LimeZu pixels → WorkAdventure specific
resources licence (use only inside WA maps).

| Piece (entity name) | Size | Use | Licence | Honest quality note |
|---|---|---|---|---|
| Shoji Wall, plain + koshi (wood kick panel) | 64×64 | wall | own | strong; the best piece |
| Fusuma Wall, karakami print + painted mountains/moon | 64×64 | wall | own | good; painted variant is simple |
| Hashira Post (closes a shoji/fusuma run) | 32×64 | wall | own | fine |
| Tokonoma Alcove | 64×64 | wall | own | good with the scroll + ikebana |
| Enso Scroll | 32×64 | wall (in tokonoma) | own | good |
| Sakura Ikebana | 32×64 | tokonoma / shelf | own | good |
| Noren Doorway, indigo + kakishibu, ring crest | 64×64 | wall, walkable | own | good |
| Kanban Sign, blank + 漢字 | 64×64 | wall | own; the 2 glyphs are rendered Unifont JP (GPL-2+ per the Debian package, upstream also OFL-1.1); redraw by hand if you want zero doubt | good; text tool kanji/kana only |
| Standing Kanban, blank + camera pictogram | 32×64 | floor | own | good; made for `fallback-*` spots |
| Andon Lamp; Paper Floor Lamp (akari) | 32×64 | floor | own | good |
| Chochin Lantern, red + white | 32×64 | wall | own | fair: reads well but plain |
| Stone Lantern, lit + unlit | 32×64 | floor / garden | own | good |
| Bamboo Planter | 32×96 | floor | own | fair: leaves are slightly busy |
| Bamboo Fence (yotsume-gaki, tiles horizontally) | 64×64 | garden | own | fair |
| Tsukubai Basin | 64×64 | garden | own | **weakest**: readable, not elegant. Use sparingly |
| Getabako Shoe Cabinet | 64×64 | floor | own | fine, plain |
| Zataku Long Table, warm + charcoal | 128×64 | floor | own | good; matches the julio low tables |
| Torii Gate | 128×128 | exterior | own | strong |
| Tatami Mat (entity) + tatami tiles (24: aged/fresh, H/V, wall-shadow variants) | 64×32 / 32×64 / 32 | floor | own | good |
| Wall caps (corners, door ends) | 32 | shell tiles | own | exact LimeZu line weights |
| Sakura Tree; Momiji Tree (from LimeZu "Swinging Tree", swing removed) | 192×160 | exterior | **WA** | strong (it is LimeZu's own tree) |
| Genkan step + stone edge tiles (from room-builder floors) | 32 | shell tiles | **WA** | good |

Dropped: a vertical kanban (read as a door), a black torii (merged with its outline).

## 4. How to use

**Tiles (Tiled / `.tmj`).** Embed `kc-jp.tsj` and `kc-jp-derived.tsj` (WA's own maps embed tilesets; the specimen
shows how). Tatami tile ids are in `pieces.json → tiles` (e.g. `tatami_aged_H_L`); lay mats so no four corners meet
(`tools/kc-jp-art/tatami_layout.py W H` prints valid layouts). Use the `_shT` variants under the back wall and `_shL`
along the left wall, like the room-builder floors. Bottom tiles of solid objects carry `collides`.
Per the owner's editing rule, put **objects as entities, not tiles**; use tiles for walls and floors only.

**Entities in the hosted world** (checked in WA source, commit `b706ab8`):
- `GameScene.loadEntityCollections()` passes each `entityCollections[].url` to `fetch()` **unchanged**. It is not
  resolved against the `.wam` (only `mapUrl` is). Then `EntitiesCollectionsManager` builds image URLs with
  `new URL(entity.imagePath, url)`, which throws on a relative base. A relative URL fails to load, and every entity
  from that collection silently disappears. The docs sentence "or a relative URL to the map file" is wrong for the
  current code. **Write an absolute URL.**
- `imagePath` inside `collection.json` may be relative to the collection file (ours are bare file names).
- With no `version` field, ids are derived as `<collectionName>:<name>:<color>:<direction>` (we also write the same
  `id` explicitly). Map-storage serves uploaded files with CORS on, so the front can fetch them.
- Ship path: `public/kc-jp-entities/` → vite copies `public/` to `dist/` → the upload stores `dist/` under your upload
  directory (`UploadController` writes every zip entry at `<directory>/<path>`).
- **Exact URL:** take the room's `.wam` URL `https://<map-storage-host><directory>/maps/<room>/<room>.wam` and replace
  `maps/<room>/<room>.wam` with `kc-jp-entities/collection.json`:
  `{"url": "https://<map-storage-host><directory>/kc-jp-entities/collection.json", "type": "file"}`.
  The host and directory are deployment settings (the `MAP_STORAGE_URL` and directory used by `npm run upload`, or the
  `.wam` request in the browser's network tab). They cannot be read from source. Every upload must include the folder,
  because an upload deletes the directory's other files.
- No-tooling alternative: drag each PNG from `entities/` into the map editor's upload zone (it becomes world-wide
  "Custom" entities). Depth: **Standing** for lamps, lanterns, plants, signs, torii, trees; **On the floor** for tatami;
  wall pieces are not walked past, so either works. Leave them grid-bound and set the collision cells as in
  `collection.json` (bottom row for standing pieces, back row for the zataku).
- Placement: wall pieces go at the top of the 2 wall-face rows (y = row 1 × 32 in a room-builder shell). Rows 0–11 stay
  transparent so the wall cap shows. Floor pieces' feet sit about 4 px above their image bottom.

## 5. Specimen: `maps/jp-specimen/` (14 × 11)

![specimen](../renders/jp-specimen__2x.png)

Washitsu meeting room for the "wood temple, serenity" note: pale-wood walls, tokonoma (ensō scroll and sakura
ikebana) with a single cushion facing it (`quiet`), two shoji modules, an 漢字 kanban, aged tatami laid without
four-way joints, and a warm zataku with 8 zaisu (`meet-table`). Also a standing sign for `fallback-table`, a bamboo
planter, a noren doorway to the café (`exit-cafe`), a tea corner with andon, a genkan step with slippers and a
getabako with bonsai, and arrival on the genkan stone. 30 entities (14 kc-jp, 16 LimeZu), WAM schema-valid, all
seats and exits reachable. Iterations: v1 had dead floor bottom-left and a stray lamp. v2 added the tea corner,
moved the lamps and shortened the bamboo, which poked above the wall cap. Then four palettes were compared.
Crops: `renders/jp-specimen__2x-crop-*.png`. Modern alternative: `renders/jp-specimen__alt-modern__2x.png`.

## 6. Sources for later

**No external pack's licence could be verified from this session.** itch.io pages live on creator subdomains, which
the proxy blocks (403), and the itch.io listing returned 429. The creator's GitHub repo `pixel-boy/NinjaAdventure`
is a Godot project with no licence file. So nothing is listed as verified. Options to check by hand:
- *Ninja Adventure* (Pixel-boy & AAA, itch.io): the owner reports CC0. It is 16 px with a brighter palette and softer
  outlines, so expect a fit of about 2/5 next to LimeZu even when doubled. Fine for a separate retro/fantasy room, not
  to mix in.
- Pipoya packs: their terms (pipoya.net / itch) need reading before any use. Style fit about 1/5.
- LimeZu's own paid "Modern Interiors / Exteriors" updates hold more Japanese pieces. They can't be used here (paid,
  and outside the WA licence).

## 7. Recommendations

- **Japanese historic ("wood temple" study hall):** dark-wood floor (room builder 12–14,54–55) with aged tatami;
  khaki/earth walls (4–6,48–49) with shoji and fusuma (painted variant); tokonoma; andon light only; stone lanterns
  and bamboo fence in a small garden; a torii at the approach. Next art to make: roof eaves + veranda railing, a
  ranma transom and karesansui gravel tiles.
- **Japanese fantasy (garden at dusk):** sakura/momiji trees, torii, lit stone lanterns and red chōchin. Add a
  20–35 % indigo multiply-style overlay tile layer for dusk, so the glowing pieces (lantern windows, andon, chōchin)
  carry the scene. Next art: spirit-lantern and kitsune props, shimenawa rope.
- Keep LimeZu's julio Japanese furniture as the base. Use kc-jp for architecture and light. Avoid the Pipoya chip
  and 16 px packs inside the same room.
