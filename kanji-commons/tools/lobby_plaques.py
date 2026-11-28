#!/usr/bin/env python3
"""Lobby back wall: one name plaque centred above each door, on a wall one tile taller.

Why: the plaques used to hang between the doors, so it was unclear which door a plaque named,
and both common rooms read 談話室. Now every plaque hangs above its own door, and the names match
the door signs (the short form drops 室/ルーム: セミナー for セミナー室, チーム for チームルーム).

What it does (idempotent: it writes exact values, so running it twice changes nothing more):
- builds maps/lobby/lobby-kanban.png: three plain wall pieces for the taller wall, then each plaque
  cut into tiles on the room's 32 px grid
- in maps/lobby/lobby.tmj: raises the left and right back walls by one row (row 1), clears the old
  plaques from the wall between the doors, and puts the new plaques on layer "belowFurniture"

Glyphs are Unifont JP at 16 px, drawn without anti-aliasing. Katakana are set a little tighter than
their 16 px cells (1 px between inked glyphs), so five-kana names fit; kanji keep 2 px.
"""
import json, os
from PIL import Image, ImageDraw, ImageFont

K = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAP = os.path.join(K, "maps/lobby/lobby.tmj")
PNG = os.path.join(K, "maps/lobby/lobby-kanban.png")
BLANK = os.path.join(K, "tilesets/kc-jp/entities/kanban_h.png")
WALLS = os.path.join(K, "tilesets/limezu/walls_floor_tileset.png")
FONT = "/usr/share/fonts/opentype/unifont/unifont_jp.otf"
INK = (0x3A, 0x3A, 0x50, 255)
GRAIN = (0xD2, 0x9A, 0x62, 255)

# (door centre x in px, text). Doors are the exit zones on the back wall. The washitsu and practice entrances are noren:
# they carry the room's name on the cloth (和室, 練習) instead of a plaque.
PLAQUES = [
    (144, "オフィス"),       # offices
    (240, "セミナー"),       # seminar room
    (336, "チーム"),         # team room
    (816, "談話室Ａ"),       # common room A (full-width letter, so it does not read as a subscript)
    (912, "談話室Ｂ"),       # common room B
    (1008, "ギャラリー"),    # gallery
]
PLAQUE_W = 84          # body 78 px, face 68 px: room for five tightly set kana
WASHITSU_W = 64        # the noren is two tiles wide; keep its plaque at the original size
TOP_ROW = 1            # plaques are drawn into rows 1-2
PLAQUE_Y = -2          # top of the plaque image in its two-row strip: body at map y 50-79, cords from the wall cap

WALL_FG = 9060
T_TOP, T_TOP_L, T_TOP_R = 9511, 9510, 9513         # wall top row (cap + face)
T_END_R_TOP, T_END_L_TOP = 9518, 9598              # wall ends beside the alcove, top row
T_FACE, T_END_R, T_END_L = 9551, 9558, 9638        # bottom row (face + skirting)
T_EDGE_L, T_EDGE_R = 9550, 9553                    # outer side walls
S_ALC_L, S_ALC_R = 9950, 9953                      # alcove side strips (overlay on layer walls2)
NOREN = (12173, 12174, 12189, 12190)               # kc-jp noren doorway tiles at the washitsu entrance (columns 1-2, rows 2-3)
NOREN_P = (12171, 12172, 12187, 12188)             # the blue noren of the practice room, in the alcove (columns 17-18, rows 0-1)


def wall_tile(gid):
    im = Image.open(WALLS).convert("RGBA")
    cols = im.width // 32
    i = gid - WALL_FG
    return im.crop(((i % cols) * 32, (i // cols) * 32, (i % cols) * 32 + 32, (i // cols) * 32 + 32))


def plain_from(gid):
    """A middle wall piece: the face rows of a bottom piece, repeated, without the skirting."""
    t = wall_tile(gid)
    row = t.crop((0, 6, 32, 7))
    out = Image.new("RGBA", (32, 32))
    for y in range(32):
        out.paste(row, (0, y))
    return out


def widen(blank, width):
    """Widen the plaque: split the face at the column fewest grain streaks cross, fill the gap with plain
    face columns, then add two streaks in the new stretch."""
    if width == blank.width:
        return blank.copy()
    extra = width - blank.width
    base = blank.getpixel((20, 30))
    crossings = {x: sum(blank.getpixel((x, y)) != base for y in range(25, 45)) for x in range(24, 41)}
    split = min(crossings, key=lambda x: (crossings[x], abs(x - 32)))
    col = blank.crop((split, 0, split + 1, blank.height))
    for y in range(25, 45):
        col.putpixel((0, y), base)
    out = Image.new("RGBA", (width, blank.height))
    out.paste(blank.crop((0, 0, split, blank.height)), (0, 0))
    for i in range(extra):
        out.paste(col, (split + i, 0))
    out.paste(blank.crop((split, 0, blank.width, blank.height)), (split + extra, 0))
    d = ImageDraw.Draw(out)
    for gx, gy, gl in ((split + 2, 30, 8), (split + extra - 10, 39, 7)):
        d.line((gx, gy, gx + gl - 1, gy), fill=GRAIN)
    return out


def noren_with(text, m, tiles):
    """A lobby copy of a kc-jp noren (four tiles, two by two) with the room's name in place of the white circle:
    one glyph per cloth panel, as on a real two-panel noren. The slit between the panels stays visible."""
    ts = next(t for t in m["tilesets"] if t["name"] == "kc-jp")
    im = Image.open(os.path.join(K, "tilesets/kc-jp/kc-jp.png")).convert("RGBA")
    cols, fg = ts["columns"], ts["firstgid"]
    n = Image.new("RGBA", (64, 64))
    for g, x, y in zip(tiles, (0, 32, 0, 32), (0, 0, 32, 32)):
        i = g - fg
        n.paste(im.crop(((i % cols) * 32, (i // cols) * 32, (i % cols) * 32 + 32, (i // cols) * 32 + 32)), (x, y))
    orig = n.copy()
    light = [(x, y) for y in range(14, 44) for x in range(16, 48) if n.getpixel((x, y))[3] and sum(n.getpixel((x, y))[:3]) > 600]
    cloth = n.getpixel((28, 22))
    for xy in light:
        n.putpixel(xy, cloth)
    ys = [p[1] for p in light]
    cy = (min(ys) + max(ys) + 1) / 2
    row = [x for x in range(64) if n.getpixel((x, round(cy)))[:3] == cloth[:3]]
    x0, x1 = min(row), max(row)
    font = ImageFont.truetype(FONT, 16)
    centres = [(x0 + x1 + 1) / 2] if len(text) == 1 else [(x0 + 32) / 2, (33 + x1 + 1) / 2]
    for ch, cx in zip(text, centres):
        g, _ = glyph(ch, font)
        bb = g.getbbox()
        g = g.crop((0, bb[1], g.width, bb[3]))
        n.paste(Image.new("RGBA", g.size, (242, 239, 228, 255)), (round(cx - g.width / 2), round(cy - g.height / 2)), g)
    for y in range(64):
        if sum(orig.getpixel((32, y))[:3]) <= 600 and orig.getpixel((32, y))[3]:
            n.putpixel((32, y), orig.getpixel((32, y)))
    return [n.crop((0, 0, 32, 32)), n.crop((32, 0, 64, 32)), n.crop((0, 32, 32, 64)), n.crop((32, 32, 64, 64))]


def glyph(ch, font):
    m = Image.new("L", (24, 18), 0)
    d = ImageDraw.Draw(m)
    d.fontmode = "1"
    d.text((0, 0), ch, font=font, fill=255)
    if not set(m.tobytes()) <= {0, 255}:
        raise SystemExit("glyph rendering is not 1-bit")
    bb = m.getbbox()
    return m.crop((bb[0], 0, bb[2], 18)), ch


def stamp(plaque, text):
    font = ImageFont.truetype(FONT, 16)
    gl = [glyph(c, font) for c in text]
    gaps = [1 if (0x30A0 <= ord(a) <= 0x30FF and 0x30A0 <= ord(b) <= 0x30FF) else 2 for (_, a), (_, b) in zip(gl, gl[1:])]
    total = sum(g.width for g, _ in gl) + sum(gaps)
    union = Image.new("L", (total, 18), 0)
    x = 0
    for i, (g, _) in enumerate(gl):
        union.paste(g, (x, 0))
        x += g.width + (gaps[i] if i < len(gaps) else 0)
    bb = union.getbbox()
    union = union.crop((0, bb[1], total, bb[3]))
    fx0, fy0, fx1, fy1 = 8, 25, plaque.width - 9, 44
    if total > fx1 - fx0 + 1:
        raise SystemExit(f"{text}: {total}px is wider than the face ({fx1 - fx0 + 1}px)")
    px = fx0 + (fx1 - fx0 + 1 - total) // 2
    py = fy0 + (fy1 - fy0 + 1 - union.height) // 2
    plaque.paste(Image.new("RGBA", union.size, INK), (px, py), union)
    return plaque


def main():
    blank = Image.open(BLANK).convert("RGBA")
    m = json.load(open(MAP, encoding="utf-8"))
    pieces = [plain_from(T_FACE), plain_from(T_END_R), plain_from(T_END_L)] + noren_with("和室", m, NOREN) + noren_with("練習", m, NOREN_P)   # MID, MID_R, MID_L, two noren x4
    placed = []   # (col, row, tile image)
    for cx, text in PLAQUES:
        w = WASHITSU_W if text == "和室" else PLAQUE_W
        p = stamp(widen(blank, w), text)
        left = cx - w // 2
        c0, c1 = left // 32, (left + w - 1) // 32
        strip = Image.new("RGBA", ((c1 - c0 + 1) * 32, 64))
        strip.paste(p, (left - c0 * 32, PLAQUE_Y), p)
        for i in range(c1 - c0 + 1):
            for r in range(2):
                t = strip.crop((i * 32, r * 32, i * 32 + 32, r * 32 + 32))
                if t.getbbox():
                    placed.append((c0 + i, TOP_ROW + r, t))
    tiles = pieces + [t for _, _, t in placed]
    cols = 16
    rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new("RGBA", (cols * 32, rows * 32))
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i % cols) * 32, (i // cols) * 32))
    sheet.save(PNG)

    W = m["width"]
    ts = next(t for t in m["tilesets"] if t["name"] == "lobby-kanban")
    ts.update(columns=cols, tilecount=cols * rows, imagewidth=cols * 32, imageheight=rows * 32)
    fg = ts["firstgid"]
    MID, MID_R, MID_L = fg, fg + 1, fg + 2
    L = {l["name"]: l for l in m["layers"] if l["type"] == "tilelayer"}
    walls, walls2, below = L["walls"]["data"], L["walls2"]["data"], L["belowFurniture"]["data"]

    def setc(data, x, y, g):
        data[y * W + x] = g

    # Taller back wall: row 1 becomes the top row, row 2 a plain middle row, row 3 stays the bottom row.
    for x in list(range(0, 14)) + list(range(22, 36)):
        top = {0: T_TOP_L, 13: T_END_R_TOP, 22: T_END_L_TOP, 35: T_TOP_R}.get(x, T_TOP)
        mid = {0: T_EDGE_L, 13: MID_R, 22: MID_L, 35: T_EDGE_R}.get(x, MID)
        setc(walls, x, 1, top)
        setc(walls, x, 2, mid)
    # Alcove side strips run down the whole height of the taller wall.
    for y in (1, 2, 3):
        setc(walls2, 13, y, S_ALC_L)
        setc(walls2, 22, y, S_ALC_R)
    # Old plaques (between the doors) off the wall; any earlier copy of the new plaques off layer belowFurniture.
    for i, g in enumerate(walls2):
        if fg <= (g & 0x0FFFFFFF) < fg + 1000:
            walls2[i] = 0
    for i, g in enumerate(below):
        if fg <= (g & 0x0FFFFFFF) < fg + 1000:
            below[i] = 0
    # The two noren with their names: washitsu 和|室 (columns 1-2, rows 2-3), practice room 練|習 (columns 17-18, rows 0-1).
    for k, (x, y) in enumerate(((1, 2), (2, 2), (1, 3), (2, 3))):
        setc(walls2, x, y, fg + 3 + k)
    for k, (x, y) in enumerate(((17, 0), (18, 0), (17, 1), (18, 1))):
        setc(walls2, x, y, fg + 7 + k)
    for n, (x, y, _) in enumerate(placed):
        setc(below, x, y, fg + len(pieces) + n)
    json.dump(m, open(MAP, "w", encoding="utf-8"), ensure_ascii=False)
    print(f"{len(PLAQUES)} plaques, {len(placed)} plaque tiles, sheet {sheet.size}")


if __name__ == "__main__":
    main()
