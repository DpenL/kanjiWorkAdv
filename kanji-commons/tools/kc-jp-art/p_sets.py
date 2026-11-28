"""New pieces, 28 Nov 2026: improved versions of flagged kc-jp pieces (v2, the originals stay), a Japanese
history & fantasy set, and a Neo Tokyo set. Same rules as the rest of kc-jp: 32 px grid, 1 px #3a3a50
outline, top-left light, no anti-aliasing. Neon is drawn as a bright core, a saturated tube and a dark halo."""
import os
from PIL import Image, ImageDraw, ImageFont
from pxlib import *  # noqa: F401,F403

FONT = '/usr/share/fonts/opentype/unifont/unifont_jp.otf'


def glyph_mask(text, size=16):
    f = ImageFont.truetype(FONT, size)
    m = Image.new('L', (size * len(text) + 4, size + 2), 0)
    d = ImageDraw.Draw(m)
    d.fontmode = '1'
    d.text((0, 0), text, font=f, fill=255)
    return m.crop(m.getbbox())


def stamp(c, mask, x0, y0, col):
    for y in range(mask.height):
        for x in range(mask.width):
            if mask.getpixel((x, y)):
                c.p(x0 + x, y0 + y, col)


def neon(c, mask, x0, y0, core, tube, halo):
    """Neon tube text: halo around, tube colour on the strokes' edges, light core inside."""
    on = {(x0 + x, y0 + y) for y in range(mask.height) for x in range(mask.width) if mask.getpixel((x, y))}
    ring = {(x + dx, y + dy) for x, y in on for dx in (-1, 0, 1) for dy in (-1, 0, 1)} - on
    for x, y in ring:
        c.p(x, y, halo)
    for x, y in on:
        nb = sum((x + dx, y + dy) in on for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        c.p(x, y, core if nb >= 2 else tube)


def shade_rect(c, x0, y0, x1, y1, hi, base, lo):
    c.rect(x0, y0, x1, y1, base)
    c.hline(x0, x1, y0, hi)
    c.vline(x0, y0, y1, hi)
    c.hline(x0, x1, y1, lo)
    c.vline(x1, y0, y1, lo)


# ============================================================ v2: improved kc-jp pieces
def chochin_festival():
    """White chochin with red bands and a 丸に一 crest: a festival or shop lantern, never a mourning one."""
    from p_obj import chochin
    c = chochin(body=(WH, P3, P1, P0), rim=(R3, OUT))
    for y in (21, 22, 40, 41):
        for x in range(32):
            q = c.get(x, y)
            if q[3] and q[:3] != C(OUT)[:3]:
                c.p(x, y, R1 if x < 16 else R3)
    crest = [".###.", "#...#", "#####", "#...#", ".###."]
    for dy, row in enumerate(crest):
        for dx, ch in enumerate(row):
            if ch == '#':
                c.p(14 + dx, 29 + dy, OUT)
    return c


def zaisu_back(cushion=(GR1, GR2, GR3)):
    """Floor chair seen from behind: the cushion is the main shape, the backrest a thin lacquer band."""
    hi, base, lo = cushion
    c = Canvas(32, 32)
    c.rect(8, 4, 23, 13, base)
    c.hline(8, 23, 4, hi); c.vline(8, 4, 13, hi); c.hline(9, 23, 13, lo); c.vline(23, 5, 13, lo)
    c.p(15, 8, lo); c.p(16, 8, lo)                                   # the cushion's tuft
    c.rect(6, 14, 25, 19, DW3)
    c.hline(7, 24, 14, DW1); c.hline(6, 25, 19, DW4)
    c.p(6, 14, None); c.p(25, 14, None)                              # rounded top corners
    c.rect(14, 16, 17, 17, OUT)                                      # hand-hole
    c.outline(OUT)
    return c


def tansu():
    """Chest of drawers in dark wood with iron ring handles and corner fittings (64x64, standing)."""
    c = Canvas(64, 64)
    c.rect(6, 16, 57, 21, DW1); c.hline(6, 57, 16, LW4)              # top surface
    shade_rect(c, 6, 22, 57, 59, DW2, DW3, DW4)
    rows = [(24, 33, 2), (35, 44, 2), (46, 57, 1)]
    for y0, y1, n in rows:
        w = (52 - (n - 1) * 2) // n
        for i in range(n):
            x0 = 8 + i * (w + 2)
            x1 = x0 + w - 1
            shade_rect(c, x0, y0, x1, y1, DW1, DW2, DW4)
            cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
            c.hline(cx - 2, cx + 2, cy - 1, D1)                       # warabite handle
            c.p(cx - 2, cy, D1); c.p(cx + 2, cy, D1); c.hline(cx - 1, cx + 1, cy + 1, D2)
    for x, y in ((6, 22), (57, 22), (6, 59), (57, 59)):              # iron corners
        dx = 1 if x < 30 else -1
        dy = 1 if y < 40 else -1
        c.p(x, y, D1); c.p(x + dx, y, D1); c.p(x, y + dy, D1)
    c.vline(9, 60, 61, DW4); c.vline(54, 60, 61, DW4)                # feet
    c.outline(OUT)
    return c


def bonsai_stand():
    """Pine bonsai in a shallow pot on a low dark-wood stand (32x64, standing)."""
    c = Canvas(32, 64)
    c.rect(6, 48, 25, 50, DW2); c.hline(6, 25, 48, DW1)              # stand top
    c.rect(7, 51, 24, 52, DW3)
    c.vline(7, 53, 58, DW3); c.vline(24, 53, 58, DW4)
    c.rect(9, 44, 22, 47, (122, 86, 64)); c.hline(9, 22, 44, (150, 110, 84)); c.hline(10, 21, 47, (96, 66, 50))
    c.hline(10, 21, 43, (92, 74, 60))                                # soil
    trunk = [(15, 42), (15, 41), (14, 40), (14, 39), (15, 38), (16, 37), (17, 36), (17, 35), (16, 34), (15, 33)]
    for x, y in trunk:
        c.p(x, y, DW2); c.p(x + 1, y, DW3)
    c.hline(17, 21, 37, DW3)                                         # branch
    for cx, cy, rx, ry in ((11, 31, 6, 3), (21, 35, 5, 2.5), (16, 26, 5, 3)):
        c.ellipse(cx, cy, rx, ry, GR4)
        c.ellipse(cx - 1, cy - 1, rx - 2, ry - 1, GR3)
        c.hline(int(cx - rx + 2), int(cx + rx - 3), int(cy - ry), GR2)
    c.outline(OUT)
    return c


def chalkboard_green():
    """Japanese school board: green, chalk tray, a date and duty column on the right (64x64, wall)."""
    c = Canvas(64, 64)
    c.rect(2, 14, 61, 49, LW3); c.hline(2, 61, 14, LW2)
    c.rect(4, 16, 59, 47, (46, 78, 60))
    for x, y, w in ((8, 22, 14), (8, 27, 20), (8, 32, 10), (26, 22, 8), (24, 36, 16)):
        c.hline(x, x + w, y, (74, 108, 88))                          # wiped chalk
    c.vline(52, 17, 46, (220, 228, 220))
    for y in range(19, 45, 3):
        c.hline(54, 57, y, (220, 228, 220))                          # 日直 column, abstracted
    c.rect(4, 48, 59, 50, LW4); c.hline(4, 59, 48, LW2)
    for x, col in ((12, WH), (16, GL2), (19, R1)):
        c.hline(x, x + 2, 48, col)
    c.outline(OUT)
    return c


# ============================================================ Japanese history & fantasy
GOLD0, GOLD1, GOLD2, GOLD3 = '#fff0a8', '#f1ce8e', '#e0b870', '#b5894a'
LAC0, LAC1, LAC2 = '#4a3a44', '#2e2630', '#1d1820'
NEON = {'mag': ('#ffd6f0', '#ff3cac', '#7a1c5c'), 'cyan': ('#d4fbff', '#36e0ff', '#145a78'),
        'yel': ('#fffbd4', '#ffe14a', '#7a6418'), 'grn': ('#dcffe6', '#4dff8a', '#16603a')}
NV0, NV1, NV2, NV3 = '#100e1c', '#1a1830', '#2a2440', '#3d3558'


def byobu():
    """Four-panel folding screen in gold leaf with a pine (64x64, standing)."""
    c = Canvas(64, 64)
    for i in range(4):
        x0 = 4 + i * 14
        light = i % 2 == 0
        top = 14 if light else 16
        c.rect(x0, top, x0 + 13, 56, GOLD1 if light else GOLD2)
        c.hline(x0, x0 + 13, top, GOLD0 if light else GOLD1)
        for k in range(top + 4, 56, 5):                               # gold-leaf squares
            c.hline(x0 + 1, x0 + 12, k, GOLD2 if light else GOLD3)
        c.vline(x0, top, 56, LAC1); c.hline(x0, x0 + 13, 56, LAC1); c.hline(x0, x0 + 13, top, LAC1)
    c.vline(59, 14, 56, LAC1)
    for x, y in ((10, 46), (12, 42), (15, 39), (19, 37), (23, 36), (27, 37)):
        c.rect(x, y, x + 1, y + 1, DW3)                               # pine trunk across panels
    for cx, cy in ((21, 31), (31, 29), (14, 35), (39, 33)):
        c.ellipse(cx, cy, 5, 2, GR4); c.hline(cx - 3, cx + 2, cy - 2, GR3)
    c.outline(OUT)
    return c


def irori():
    """Sunken hearth with an iron kettle on a pot hook; the hook's rope rises off the top (64x64, floor)."""
    c = Canvas(64, 64)
    shade_rect(c, 6, 10, 57, 57, DW1, DW2, DW4)
    c.rect(11, 15, 52, 52, ST4); c.rect(12, 16, 51, 51, ST3)
    for x, y in ((20, 40), (24, 43), (29, 41), (35, 44), (40, 40), (26, 46), (33, 38)):
        c.rect(x, y, x + 2, y + 1, OUT)                               # charcoal
        c.p(x + 1, y, R1); c.p(x, y + 1, GL2)
    c.vline(31, 0, 22, LW4); c.vline(32, 0, 22, LW3)                  # jizai-kagi
    c.rect(29, 20, 34, 21, DW3)
    c.ellipse(31.5, 30, 8, 6, D1); c.ellipse(30.5, 29, 6, 4, D2)      # tetsubin
    c.hline(27, 33, 26, D3); c.rect(39, 28, 41, 29, D1)
    c.outline(OUT)
    return c


def hibachi():
    """Round porcelain brazier with ash, embers and iron chopsticks (32x32)."""
    c = Canvas(32, 32)
    c.ellipse(15.5, 18, 11, 9, IN2); c.ellipse(15.5, 17, 11, 8, P2)
    for a in range(8, 24, 4):
        c.p(a, 22, IN0); c.p(a + 1, 23, IN0)                          # blue band
    c.ellipse(15.5, 15, 8, 5, ST3); c.ellipse(15.5, 15, 7, 4, ST2)
    for x, y in ((12, 14), (16, 15), (19, 13)):
        c.p(x, y, R1); c.p(x + 1, y, GL2)
    c.pts([(20 + i, 6 + i) for i in range(8)], D1); c.pts([(22 + i, 6 + i) for i in range(7)], D2)
    c.outline(OUT)
    return c


def yoroi():
    """Samurai armour on its storage box, with a gold crest (32x64, standing)."""
    c = Canvas(32, 64)
    shade_rect(c, 7, 48, 24, 59, LAC0, LAC1, LAC2)                   # yoroi-bitsu
    c.hline(9, 22, 53, GOLD2)
    c.rect(8, 24, 23, 45, LAC1)                                       # body
    for y, col in zip(range(25, 45, 3), (R1, IN1, R1, IN1, R1, IN1, R1)):
        c.hline(9, 22, y, col)                                        # lacing rows
    c.rect(4, 25, 7, 38, LAC1); c.rect(24, 25, 27, 38, LAC1)          # sode
    for y in range(26, 38, 3):
        c.hline(4, 7, y, R1); c.hline(24, 27, y, R1)
    c.ellipse(15.5, 16, 7, 5, LAC1); c.hline(10, 21, 13, LAC0)        # kabuto
    c.rect(11, 18, 20, 22, R4); c.hline(12, 19, 21, OUT)              # mempo
    c.pts([(10, 10), (11, 9), (12, 8), (13, 9)], GOLD1); c.pts([(18, 9), (19, 8), (20, 9), (21, 10)], GOLD1)
    c.p(15, 9, GOLD0); c.p(16, 9, GOLD1)
    c.outline(OUT)
    return c


def katana_kake():
    """Black lacquer stand with two curved swords: wrapped hilt, gold guard, black scabbard (32x32, standing)."""
    c = Canvas(32, 32)
    c.rect(5, 27, 26, 28, LAC1); c.hline(5, 26, 27, LAC0)
    for x in (7, 24):
        c.vline(x, 9, 26, LAC0); c.vline(x + 1, 9, 26, LAC1)
        c.rect(x - 1, 9, x + 2, 10, LAC0)
    for y in (13, 20):
        for k, x in enumerate(range(2, 30)):
            yy = y - (1 if 8 < k < 20 else 0)                         # the blade's curve (sori)
            c.p(x, yy, LAC1 if x > 11 else IN3); c.p(x, yy + 1, LAC2 if x > 11 else IN2)
        for x in range(3, 11, 2):
            c.p(x, y, P3)                                             # hilt wrapping
        c.rect(11, y - 2, 12, y + 2, GOLD2); c.p(11, y - 2, GOLD0)    # tsuba
        c.p(29, y, GOLD2)
    c.outline(OUT)
    return c


def wagasa():
    """Janome paper umbrella, open and leaning: red canopy, a white ring, ribs, bamboo handle (32x64, standing)."""
    import math
    c = Canvas(32, 64)
    cx, cy = 17.5, 22
    c.ellipse(cx, cy + 1, 13, 9, R3); c.ellipse(cx, cy, 13, 8.5, R1)
    for k in range(80):
        a = 2 * math.pi * k / 80
        c.p(round(cx + 7.5 * math.cos(a)), round(cy + 5 * math.sin(a)), P3)
    for k in range(16):
        a = 2 * math.pi * k / 16
        for r in (2, 4, 6, 9, 11):
            c.p(round(cx + r * math.cos(a)), round(cy + r * 0.66 * math.sin(a)), R3 if math.sin(a) > 0 else R0)
    c.rect(17, 21, 18, 22, DW3)                                       # hub
    for t in range(0, 34):                                            # handle, leaning to the lower left
        x = round(17.5 - t * 0.28)
        c.p(x, 31 + t, LW3); c.p(x + 1, 31 + t, LW4)
    c.rect(7, 63 - 1, 10, 63, DW3)
    c.outline(OUT)
    return c


def daruma():
    """Red daruma doll with one eye painted in (32x32)."""
    c = Canvas(32, 32)
    c.ellipse(15.5, 18, 11, 11, R3); c.ellipse(14.5, 17, 10, 10, R1); c.ellipse(12, 13, 4, 3, R0)
    c.ellipse(15.5, 15, 6, 5, P3); c.ellipse(15.5, 16, 5, 4, WH)
    c.rect(12, 14, 13, 15, OUT)                                       # the painted eye
    c.ellipse(18.5, 14.5, 1, 1, OUT, fill=False)                      # the empty one
    c.hline(11, 14, 11, OUT); c.hline(17, 20, 11, OUT)
    c.hline(13, 18, 19, OUT)
    c.rect(14, 23, 17, 24, GOLD1)
    c.outline(OUT)
    return c


def maneki_neko():
    """Beckoning cat: white, red collar with a gold bell, one paw raised (32x32)."""
    c = Canvas(32, 32)
    c.ellipse(15.5, 21, 8, 8, P2); c.ellipse(14.5, 20, 7, 7, WH)
    c.ellipse(15.5, 11, 7, 6, WH)
    c.pts([(9, 6), (10, 5), (11, 6)], WH); c.pts([(20, 6), (21, 5), (22, 6)], WH)
    c.p(10, 6, PK2); c.p(21, 6, PK2)
    c.p(13, 11, OUT); c.p(18, 11, OUT); c.hline(15, 16, 13, PK3)
    c.ellipse(23, 12, 2, 3, WH)                                       # raised paw
    c.hline(10, 21, 17, R1); c.rect(15, 18, 16, 19, GOLD1)
    c.ellipse(15.5, 24, 3, 2, GOLD1); c.hline(14, 17, 24, GOLD3)
    c.outline(OUT)
    return c


def tanuki():
    """Shigaraki tanuki: straw hat and a ledger (32x64, standing)."""
    c = Canvas(32, 64)
    c.ellipse(15.5, 44, 10, 12, WW4); c.ellipse(15.5, 46, 7, 8, LW1)  # body and belly
    c.ellipse(15.5, 26, 8, 7, WW4); c.ellipse(15.5, 28, 5, 4, LW1)    # head
    c.ellipse(15.5, 19, 11, 3, WW0); c.ellipse(15.5, 17, 5, 3, LW3)   # kasa hat
    c.p(12, 26, OUT); c.p(19, 26, OUT); c.rect(15, 29, 16, 30, OUT)
    c.rect(22, 40, 27, 47, P3); c.vline(22, 40, 47, LW4); c.hline(23, 26, 42, OUT)
    c.rect(9, 56, 13, 58, WW5); c.rect(18, 56, 22, 58, WW5)
    c.outline(OUT)
    return c


def taiko():
    """Drum on a wooden stand, gold tacks round the skin (32x64, standing)."""
    c = Canvas(32, 64)
    c.pts([(6 + i, 44 + i) for i in range(14)], DW3); c.pts([(25 - i, 44 + i) for i in range(14)], DW3)
    c.rect(5, 22, 26, 42, R3); c.rect(6, 22, 25, 41, R2)
    c.ellipse(15.5, 22, 10, 4, P1); c.ellipse(15.5, 21.5, 9, 3, P3)
    for x in range(6, 27, 3):
        c.p(x, 26, GOLD1); c.p(x, 39, GOLD1)
    c.vline(9, 27, 38, R1)
    c.outline(OUT)
    return c


def chochin_obake():
    """Lantern yokai: one eye and a long red tongue out of a torn slit (32x64, wall)."""
    from p_obj import chochin
    c = chochin(body=(P3, P1, P0, G4), rim=(D1, OUT))
    c.ellipse(17, 28, 3, 2.5, WH); c.rect(17, 27, 18, 29, OUT)
    c.hline(10, 21, 35, OUT); c.pts([(11, 34), (14, 36), (18, 34)], OUT)
    c.rect(14, 36, 17, 47, R1); c.vline(15, 37, 46, R0); c.hline(14, 17, 47, R3)
    c.outline(OUT)
    return c


def kasa_obake():
    """Umbrella yokai hopping on one leg and a geta (32x64, standing)."""
    c = Canvas(32, 64)
    for y in range(8, 42):
        half = (y - 6) * 0.33
        c.hline(round(15.5 - half), round(15.5 + half), y, PK4 if y % 6 else R3)
    c.ellipse(15.5, 25, 3.5, 3, WH); c.rect(15, 24, 17, 26, OUT)
    c.rect(14, 32, 17, 38, R1); c.vline(15, 33, 37, R0)
    c.vline(15, 42, 55, LW3); c.vline(16, 42, 55, LW4)
    c.rect(11, 56, 20, 57, LW2); c.vline(12, 58, 59, DW3); c.vline(19, 58, 59, DW3)
    c.outline(OUT)
    return c


def hitodama():
    """Blue spirit flame with a tail (32x32), glowing."""
    c = Canvas(32, 32)
    c.ellipse(13.5, 18, 7, 7, IN0); c.ellipse(13.5, 18, 5, 5, WA1); c.ellipse(12.5, 17, 3, 3, WA0)
    tail = [(20, 14), (21, 12), (22, 10), (23, 8), (24, 7), (25, 5)]
    for i, (x, y) in enumerate(tail):
        c.p(x, y, WA1 if i < 3 else IN0); c.p(x - 1, y + 1, IN0)
    c.p(11, 16, WH)
    return c


def kitsune_mask():
    """White fox festival mask with red markings, on a wall hook (32x32, wall)."""
    c = Canvas(32, 32)
    c.pts([(8, 6), (9, 5), (10, 6), (21, 6), (22, 5), (23, 6)], WH)
    c.ellipse(15.5, 15, 8, 8, WH); c.ellipse(15.5, 21, 4, 5, WH)
    c.p(9, 7, R1); c.p(22, 7, R1)
    c.pts([(10, 13), (11, 12), (12, 13)], R1); c.pts([(19, 13), (20, 12), (21, 13)], R1)
    c.hline(11, 13, 15, OUT); c.hline(18, 20, 15, OUT)
    c.rect(15, 24, 16, 25, OUT); c.p(14, 10, GOLD1); c.p(17, 10, GOLD1)
    c.vline(15, 1, 3, D1)
    c.outline(OUT)
    return c


def kawara_eave():
    """Row of roof tiles with round end tiles, to run along the top of an outside wall (64x32, wall)."""
    c = Canvas(64, 32)
    c.rect(0, 8, 63, 20, D2)
    for x in range(0, 64, 8):
        c.rect(x, 8, x + 5, 20, D3); c.vline(x, 8, 20, G1)
        c.ellipse(x + 3, 22, 3, 3, D1); c.ellipse(x + 2.5, 21.5, 1.5, 1.5, D3)
    c.hline(0, 63, 7, G1)
    c.outline(OUT)
    return c


def taikobashi():
    """Red arched bridge seen from above: deck and two railings with gold caps (96x64, floor)."""
    c = Canvas(96, 64)
    c.rect(4, 22, 91, 44, WW2)
    for x in range(6, 92, 6):
        c.vline(x, 22, 44, WW3)
    c.hline(4, 91, 22, WW1)
    for y0 in (16, 44):
        c.rect(2, y0, 93, y0 + 3, R1); c.hline(2, 93, y0, R0); c.hline(2, 93, y0 + 3, R3)
        for x in range(2, 94, 15):
            c.rect(x, y0 - 2, x + 2, y0 + 3, R3); c.rect(x, y0 - 3, x + 2, y0 - 2, GOLD1)
    c.outline(OUT)
    return c


def tile_ishigaki():
    """Castle stone wall, tileable (32x32 tile)."""
    c = Canvas(32, 32)
    c.rect(0, 0, 31, 31, ST4)
    stones = [(0, 0, 12, 7), (13, 0, 31, 6), (0, 8, 7, 16), (8, 8, 20, 14), (21, 7, 31, 15), (0, 17, 14, 24),
              (15, 15, 25, 23), (26, 16, 31, 24), (0, 25, 9, 31), (10, 25, 22, 31), (23, 25, 31, 31)]
    for x0, y0, x1, y1 in stones:
        c.rect(x0, y0, x1 - 1, y1 - 1, ST2); c.hline(x0, x1 - 2, y0, ST1); c.vline(x1 - 1, y0, y1 - 1, ST3)
    return c


def tile_engawa():
    """Veranda boards, tileable (32x32 tile)."""
    c = Canvas(32, 32)
    for i, y0 in enumerate(range(0, 32, 8)):
        c.rect(0, y0, 31, y0 + 6, LW1 if i % 2 else LW2)
        c.hline(0, 31, y0 + 7, LW4)
        c.p((i * 11) % 32, y0 + 3, LW3)
    return c


# ============================================================ Neo Tokyo
def neon_sign_v(text='漢字', tone='mag'):
    """Vertical neon sign box (32x64, wall), text written top to bottom."""
    core, tube, halo = NEON[tone]
    c = Canvas(32, 64)
    shade_rect(c, 5, 4, 26, 59, NV3, NV1, NV0)
    c.vline(15, 0, 3, D1)
    y = 10
    for ch in text:
        m = glyph_mask(ch)
        neon(c, m, 16 - m.width // 2, y, core, tube, halo)
        y += m.height + 6
    c.outline(OUT)
    return c


def neon_sign_h(text='部首', tone='cyan'):
    """Horizontal neon sign (64x32, wall)."""
    core, tube, halo = NEON[tone]
    c = Canvas(64, 32)
    shade_rect(c, 3, 5, 60, 27, NV3, NV1, NV0)
    m = glyph_mask(text)
    neon(c, m, 32 - m.width // 2, 16 - m.height // 2, core, tube, halo)
    for x in (6, 57):
        c.vline(x, 8, 24, NEON[tone][2])
    c.outline(OUT)
    return c


def vending():
    """Drinks vending machine with a lit window of bottles (32x64, standing)."""
    c = Canvas(32, 64)
    shade_rect(c, 3, 6, 28, 59, P2, P0, G2)
    c.rect(5, 9, 26, 36, '#dff6ff')
    cols = ['#ff5a5a', '#ffd84a', '#5ad1ff', '#7dff9a', '#ff8ad6', '#ffffff']
    for r, y in enumerate((11, 20, 29)):
        for k in range(6):
            x = 6 + k * 3 + (r % 2)
            c.rect(x, y, x + 1, y + 5, cols[(k + r) % 6]); c.p(x, y, WH)
        c.hline(5, 26, y + 7, G3)
    for k in range(6):
        c.p(7 + k * 3, 39, '#ff4040' if k % 2 else '#40ff80')
    c.rect(20, 41, 24, 44, G2); c.p(22, 42, OUT)
    c.rect(6, 49, 25, 55, D2); c.hline(6, 25, 49, OUT)
    c.outline(OUT)
    return c


def gachapon():
    """Capsule toy machine: clear dome of capsules on a red base (32x64, standing)."""
    c = Canvas(32, 64)
    c.ellipse(15.5, 22, 11, 11, '#e8f6ff'); c.ellipse(13, 18, 4, 3, WH)
    caps_ = [(10, 26, R1), (15, 28, IN1), (20, 25, GOLD1), (12, 21, GR2), (19, 20, PK3), (16, 23, '#ff9a3c')]
    for x, y, col in caps_:
        c.ellipse(x, y, 2, 2, col); c.p(x - 1, y - 1, WH)
    shade_rect(c, 5, 33, 26, 58, R0, R1, R4)
    c.ellipse(15.5, 42, 4, 4, P2); c.rect(15, 39, 16, 45, G2)
    c.rect(11, 50, 20, 55, NV2)
    c.outline(OUT)
    return c


def ramen_yatai():
    """Ramen stall with a short noren, a red lantern and a cyan strip under the roof (64x64, standing)."""
    c = Canvas(64, 64)
    c.rect(4, 6, 59, 11, DW3); c.hline(4, 59, 6, DW1); c.hline(4, 59, 11, DW4)  # roof
    c.hline(5, 58, 12, NEON['cyan'][1]); c.hline(5, 58, 13, NEON['cyan'][2])
    for i in range(5):
        x0 = 8 + i * 10
        c.rect(x0, 14, x0 + 8, 24, R1); c.hline(x0, x0 + 8, 14, R0)
        c.p(x0 + 4, 19, WH); c.p(x0 + 3, 19, WH)
    c.vline(6, 12, 50, DW2); c.vline(57, 12, 50, DW2)
    shade_rect(c, 4, 36, 59, 52, WW1, WW2, WW4)                       # counter
    for x in (14, 30, 46):
        c.ellipse(x, 34, 5, 2, WH); c.ellipse(x, 34, 3, 1, '#e8a44a')
    from p_obj import chochin
    lan = chochin()
    c.paste(lan.im.crop((6, 12, 26, 50)).resize((10, 19), Image.NEAREST), 52, 14)
    for x in (12, 28, 44):
        c.rect(x, 55, x + 6, 57, DW2); c.vline(x + 1, 58, 61, DW3); c.vline(x + 5, 58, 61, DW3)
    c.outline(OUT)
    return c


def holo_panel():
    """Floating cyan screen with 字 and lines over a small emitter (32x64, standing)."""
    core, tube, halo = NEON['cyan']
    c = Canvas(32, 64)
    c.rect(4, 8, 27, 40, '#0e3a4a'); c.box(4, 8, 27, 40, tube); c.box(3, 7, 28, 41, halo)
    m = glyph_mask('字')
    neon(c, m, 9, 12, core, tube, halo)
    for y in (32, 35):
        c.hline(7, 24, y, tube)
    for y in range(42, 52, 2):
        c.p(15, y, tube); c.p(16, y + 1, halo)
    c.rect(10, 52, 21, 56, NV2); c.hline(10, 21, 52, NV3); c.hline(12, 19, 54, tube)
    return c


def server_rack():
    """Black rack with blinking lights (32x64, standing)."""
    c = Canvas(32, 64)
    shade_rect(c, 5, 6, 26, 59, NV3, NV1, NV0)
    for k, y in enumerate(range(9, 56, 5)):
        c.rect(7, y, 24, y + 3, NV2); c.hline(7, 24, y, NV3)
        for j, col in enumerate(('#4dff8a', '#36e0ff', '#ffb84a')):
            if (k + j) % 3:
                c.p(9 + j * 3, y + 2, col)
        c.hline(18, 23, y + 2, NV0)
    c.outline(OUT)
    return c


def arcade_neo():
    """Arcade cabinet with a 漢 marquee and a lit screen (32x64, standing)."""
    c = Canvas(32, 64)
    shade_rect(c, 5, 4, 26, 59, NV3, NV2, NV0)
    c.rect(6, 5, 25, 20, NV0)
    m = glyph_mask('漢')
    neon(c, m, 8, 5, *NEON['mag'])
    c.rect(7, 23, 24, 37, '#2b1f5c'); c.rect(8, 24, 23, 36, '#4a2fa8')
    for y in range(25, 36, 3):
        c.hline(9, 22, y, '#7a5cff')
    c.rect(5, 39, 26, 44, NV3); c.rect(9, 40, 10, 41, R1); c.p(15, 41, NEON['yel'][1]); c.p(18, 41, NEON['cyan'][1])
    c.outline(OUT)
    return c


def capsule_pods():
    """Two rows of capsule-hotel pods with blue light inside (64x64, standing)."""
    c = Canvas(64, 64)
    shade_rect(c, 2, 6, 61, 59, P2, P1, G3)
    for row, y in enumerate((10, 34)):
        for k in range(2):
            x = 6 + k * 29
            c.rect(x, y, x + 22, y + 20, G4)
            c.ellipse(x + 11, y + 10, 8, 7, '#18324a'); c.ellipse(x + 11, y + 10, 6, 5, '#2f6ca8')
            c.hline(x + 6, x + 16, y + 15, NEON['cyan'][1])
    c.outline(OUT)
    return c


def holo_koi():
    """Two hologram koi swimming in a circle: head, body, fins and tail drawn as light (64x32, floor)."""
    c = Canvas(64, 32)
    core, tube, halo = NEON['cyan']
    fish = ["....######.....",
            "..##########...",
            ".############.#",
            "##############.",
            ".############.#",
            "..##########...",
            "....##..##....."]
    for ox, oy, flip in ((6, 6, False), (40, 17, True)):
        on = set()
        for y, row in enumerate(fish):
            for x, ch in enumerate(row[::-1] if flip else row):
                if ch == '#':
                    on.add((ox + x, oy + y))
        ring = {(x + dx, y + dy) for x, y in on for dx in (-1, 0, 1) for dy in (-1, 0, 1)} - on
        for x, y in ring:
            c.p(x, y, halo)
        for x, y in on:
            edge = any((x + dx, y + dy) not in on for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            c.p(x, y, tube if edge else '#7ff0ff')
        ex = ox + (11 if flip else 3)
        c.p(ex, oy + 2, core); c.p(ex, oy + 3, NV0)
        for x in range(ox + 4, ox + 10):
            c.p(x, oy + 3, core)                                      # light down the spine
    for x, y in ((24, 26), (27, 27), (36, 4), (33, 5)):
        c.p(x, y, halo)                                               # ripples
    return c


def lamp_post():
    """Street post with a chochin-shaped LED lantern (32x64, standing)."""
    c = Canvas(32, 64)
    c.vline(15, 18, 58, D2); c.vline(16, 18, 58, D1)
    c.rect(11, 58, 20, 60, D1)
    c.hline(16, 22, 17, D1)
    for y in range(20, 34):
        t = (y - 27) / 7.5
        half = 5 * (1 - t * t) ** 0.5
        c.hline(round(21 - half), round(21 + half), y, NEON['cyan'][0] if y % 3 else NEON['cyan'][1])
    c.hline(18, 24, 19, D1); c.hline(18, 24, 34, D1)
    c.outline(OUT)
    return c


def robo_neko():
    """Chrome beckoning cat with a cyan visor (32x32)."""
    c = maneki_neko()
    c.recolor({WH: G4, P2: G3, R1: NEON['cyan'][1], GOLD1: NEON['cyan'][0]})
    c.hline(12, 19, 11, NEON['mag'][1])
    return c


def drone_lantern():
    """Small drone carrying a red lantern (32x32)."""
    c = Canvas(32, 32)
    c.rect(10, 6, 21, 8, D1); c.hline(6, 25, 5, G2)
    for x in (6, 25):
        c.hline(x - 3, x + 3, 4, G3)
    c.p(15, 7, NEON['grn'][1])
    c.vline(15, 9, 12, D2)
    c.ellipse(15.5, 19, 5, 6, R1); c.ellipse(14.5, 18, 3, 4, R0)
    c.hline(12, 19, 13, D1); c.hline(12, 19, 25, D1)
    c.outline(OUT)
    return c


def tile_asphalt(reflect=False):
    c = Canvas(32, 32)
    c.rect(0, 0, 31, 31, '#23222e')
    for i in range(48):
        x, y = (i * 13 + 5) % 32, (i * 7 + 3) % 32
        c.p(x, y, '#2c2b3a' if i % 3 else '#1b1a24')
    if reflect:
        for y in range(2, 30, 2):
            c.p(9 + (y % 4 == 0), y, '#5a2650'); c.p(23, y, '#1d4a5c')
        c.p(9, 14, NEON['mag'][2]); c.p(23, 16, NEON['cyan'][2])
    return c


def tile_grating():
    c = Canvas(32, 32)
    c.rect(0, 0, 31, 31, '#3a3d4a')
    for y in range(1, 32, 4):
        for x in range(1, 32, 4):
            c.rect(x, y, x + 1, y + 1, '#1c1d26')
            c.p(x + 2, y, '#50546a')
    return c


def tile_crosswalk():
    c = tile_asphalt()
    c.rect(0, 8, 31, 23, '#d8d8de')
    for i in range(20):
        c.p((i * 11) % 32, 8 + (i * 5) % 16, '#b8b8c4')
    return c


def tile_neon_strip():
    c = tile_asphalt()
    c.hline(0, 31, 29, NEON['cyan'][2]); c.hline(0, 31, 30, NEON['cyan'][1]); c.hline(0, 31, 31, NEON['cyan'][2])
    return c


# name: (function, kind, collection name, tags, size note)
V2 = {
    'chochin_festival': (chochin_festival, 'wall', 'Chochin Lantern', ['Japanese', 'Wall', 'Lighting']),
    'zaisu_back': (zaisu_back, 'standing', 'Zaisu (back)', ['Japanese', 'Chair']),
    'tansu': (tansu, 'standing', 'Tansu Chest', ['Japanese', 'Storage']),
    'bonsai_stand': (bonsai_stand, 'standing', 'Bonsai on Stand', ['Japanese', 'Plant']),
    'chalkboard_green': (chalkboard_green, 'wall', 'School Chalkboard', ['Japanese', 'Wall', 'School']),
}
HISTORY = {
    'byobu_gold': (byobu, 'standing', 'Byobu Screen', ['History', 'Decoration']),
    'irori': (irori, 'floor', 'Irori Hearth', ['History', 'Floor']),
    'hibachi': (hibachi, 'standing', 'Hibachi Brazier', ['History']),
    'yoroi': (yoroi, 'standing', 'Yoroi Armour', ['History', 'Decoration']),
    'katana_kake': (katana_kake, 'standing', 'Katana Stand', ['History', 'Decoration']),
    'wagasa': (wagasa, 'standing', 'Wagasa Umbrella', ['History', 'Decoration']),
    'daruma': (daruma, 'standing', 'Daruma Doll', ['History', 'Decoration']),
    'maneki_neko': (maneki_neko, 'standing', 'Maneki-neko', ['History', 'Decoration']),
    'tanuki': (tanuki, 'standing', 'Tanuki Statue', ['History', 'Decoration']),
    'taiko': (taiko, 'standing', 'Taiko Drum', ['History', 'Music']),
    'chochin_obake': (chochin_obake, 'wall', 'Chochin-obake', ['Fantasy', 'Yokai']),
    'kasa_obake': (kasa_obake, 'standing', 'Kasa-obake', ['Fantasy', 'Yokai']),
    'hitodama': (hitodama, 'standing', 'Hitodama Wisp', ['Fantasy', 'Lighting']),
    'kitsune_mask': (kitsune_mask, 'wall', 'Kitsune Mask', ['Fantasy', 'Wall', 'Decoration']),
    'kawara_eave': (kawara_eave, 'wall', 'Kawara Eave', ['History', 'Wall', 'Roof']),
    'taikobashi': (taikobashi, 'floor', 'Arched Bridge', ['History', 'Outdoor']),
}
HISTORY_TILES = {'ishigaki': tile_ishigaki, 'engawa': tile_engawa}
NEO = {
    'neon_kanji_v': (lambda: neon_sign_v('漢字', 'mag'), 'wall', 'Neon Sign', ['Neo', 'Wall', 'Sign']),
    'neon_renshu_v': (lambda: neon_sign_v('練習', 'grn'), 'wall', 'Neon Sign', ['Neo', 'Wall', 'Sign']),
    'neon_bushu_h': (lambda: neon_sign_h('部首', 'cyan'), 'wall', 'Neon Sign', ['Neo', 'Wall', 'Sign']),
    'neon_gakushu_h': (lambda: neon_sign_h('学習', 'yel'), 'wall', 'Neon Sign', ['Neo', 'Wall', 'Sign']),
    'vending': (vending, 'standing', 'Vending Machine', ['Neo']),
    'gachapon': (gachapon, 'standing', 'Gachapon', ['Neo']),
    'ramen_yatai': (ramen_yatai, 'standing', 'Ramen Stall', ['Neo', 'Food']),
    'holo_panel': (holo_panel, 'standing', 'Holo Panel', ['Neo', 'Screen']),
    'server_rack': (server_rack, 'standing', 'Server Rack', ['Neo']),
    'arcade_neo': (arcade_neo, 'standing', 'Arcade Cabinet', ['Neo', 'Games']),
    'capsule_pods': (capsule_pods, 'standing', 'Capsule Pods', ['Neo']),
    'holo_koi': (holo_koi, 'floor', 'Holo Koi', ['Neo', 'Fantasy', 'Floor']),
    'lamp_post': (lamp_post, 'standing', 'Lantern Post', ['Neo', 'Lighting']),
    'robo_neko': (robo_neko, 'standing', 'Robo-neko', ['Neo', 'Decoration']),
    'drone_lantern': (drone_lantern, 'standing', 'Lantern Drone', ['Neo', 'Lighting']),
}
NEO_TILES = {'asphalt': lambda: tile_asphalt(False), 'asphalt_neon': lambda: tile_asphalt(True), 'grating': tile_grating,
             'crosswalk': tile_crosswalk, 'neon_strip': tile_neon_strip}
