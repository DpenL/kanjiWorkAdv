"""Larger pieces: torii gate, getabako shoe cabinet."""
from pxlib import *


def torii(body=(R0, R1, R3, R4)):
    """Myojin torii, 128x128 (4x4 tiles); pillars centred in tile columns 0 and 3; ground ~y=123"""
    hi, base, shade, deep = body
    c = Canvas(128, 128)
    # --- pillars (hashira) ---
    for px0 in (10, 106):
        c.rect(px0, 20, px0 + 11, 112, base)
        c.vline(px0, 20, 112, hi); c.vline(px0 + 1, 20, 112, hi)
        c.vline(px0 + 8, 20, 112, shade); c.vline(px0 + 9, 20, 112, shade); c.vline(px0 + 10, 20, 112, deep); c.vline(px0 + 11, 20, 112, deep)
        # kamaki (black sleeve)
        c.rect(px0 - 1, 104, px0 + 12, 116, D1)
        c.hline(px0 - 1, px0 + 12, 104, D3)
        c.hline(px0 - 1, px0 + 12, 105, D2)
        c.vline(px0 - 1, 105, 116, D2); c.vline(px0 + 12, 105, 116, OUT)
        c.hline(px0 - 1, px0 + 12, 110, D2)
        # stone base (daiishi)
        c.rect(px0 - 4, 117, px0 + 15, 122, ST3)
        c.hline(px0 - 4, px0 + 15, 117, ST1); c.hline(px0 - 4, px0 + 15, 118, ST2)
        c.vline(px0 + 15, 118, 122, ST4); c.hline(px0 - 4, px0 + 15, 122, ST4)
    # --- nuki (tie beam) ---
    c.rect(3, 36, 124, 41, base)
    c.hline(3, 124, 36, hi); c.hline(3, 124, 40, shade); c.hline(3, 124, 41, deep)
    c.vline(3, 36, 41, shade); c.vline(124, 36, 41, deep)
    # --- gakuzuka (central strut) + plaque (gaku) ---
    c.rect(59, 22, 68, 35, base); c.vline(59, 22, 35, hi); c.vline(67, 22, 35, shade); c.vline(68, 22, 35, deep)
    c.rect(53, 23, 74, 33, OUT)
    c.box(54, 24, 73, 32, '#e0b870')
    c.rect(55, 25, 72, 31, D1)
    c.hline(55, 72, 25, D2)
    # --- shimaki (vermilion beam under the kasagi) ---
    c.rect(6, 15, 121, 20, base)
    c.hline(6, 121, 15, deep); c.hline(6, 121, 16, hi); c.hline(6, 121, 19, shade); c.hline(6, 121, 20, deep)
    # --- kasagi (black top lintel with upswept ends) ---
    def lift(x):
        e = min(x, 127 - x)
        return 3 if e < 3 else 2 if e < 7 else 1 if e < 14 else 0
    for x in range(0, 128):
        L = lift(x)
        top = 8 - L
        c.p(x, top, D3)
        for y in range(top + 1, 14 - (1 if L >= 2 else 0)):
            c.p(x, y, D1)
        c.p(x, 13 - (1 if L >= 2 else 0), D2)
    # cut ends of the kasagi
    for x in (0, 127):
        for y in range(4, 13):
            if c.get(x, y)[3]: c.p(x, y, D2)
    c.outline(OUT)
    return c


def getabako():
    """low shoe cabinet with slatted doors, 64x64; floor contact y=60"""
    c = Canvas(64, 64)
    # top board (seen from above)
    c.rect(4, 28, 59, 33, LW1)
    c.hline(4, 59, 28, LW0)
    c.hline(4, 59, 33, LW2)
    for x, y in ((10, 30), (11, 30), (26, 31), (27, 31), (44, 30), (45, 30), (52, 32)):
        c.p(x, y, LW2)
    # front face
    c.rect(4, 34, 59, 56, LW2)
    c.hline(4, 59, 34, LW3)
    # two doors with vertical slats
    for x0 in (6, 33):
        c.rect(x0, 36, x0 + 24, 54, LW2)
        c.box(x0, 36, x0 + 24, 54, LW4)
        for sx in range(x0 + 3, x0 + 24, 3):
            c.vline(sx, 37, 53, LW3)
        c.vline(x0 + 1, 37, 53, LW1)
    # small round pulls near the centre
    for x in (28, 35):
        c.rect(x, 44, x + 1, 46, DW3); c.p(x, 44, LW4)
    # plinth
    c.rect(5, 57, 58, 59, LW4)
    c.hline(5, 58, 57, LW3)
    c.outline(OUT)
    return c


ZATAKU_PALS = {
    # top_a, top_b, accent, side, apron, apron_dark, leg
    'warm': ('#b06d4a', '#b5754d', '#af6349', '#6b5052', '#a85f46', '#6b5052', '#6b5052'),
    'charcoal': ('#6c6e85', '#676980', '#61647c', '#46465e', '#565972', '#46465e', '#46465e'),
}


def zataku(pal='charcoal'):
    """long low table (seats 6-8 on zaisu), 128x64 = 4x2 tiles; legs end at y=47 like the julio low tables"""
    a, b, acc, side, apr, aprd, leg = ZATAKU_PALS[pal]
    c = Canvas(128, 64)
    x0, x1, y0, y1 = 5, 122, 8, 39
    for y in range(y0, y1 + 1):
        c.hline(x0, x1, y, a if (y - y0) % 2 == 0 else b)
    # sparse grain accents
    for (u, v, y) in ((12, 30, 12), (44, 58, 15), (80, 101, 13), (20, 41, 21), (66, 90, 24), (96, 118, 19), (9, 22, 30), (36, 60, 33), (76, 95, 35), (104, 116, 29)):
        c.hline(u, v, y, acc)
    c.vline(x1, y0, y1, side)            # right side edge
    c.hline(x0, x1, y0, a)
    # apron (front edge)
    c.hline(x0, x1, y1 + 1, aprd)
    c.hline(x0, x1, y1 + 2, apr); c.hline(x0, x1, y1 + 3, apr)
    # legs (front pair)
    for lx in (7, 112):
        c.rect(lx, y1 + 4, lx + 8, y1 + 7, leg)
    c.outline(OUT)
    return c


PIECES = {
    'zataku_charcoal': lambda: zataku('charcoal'),
    'zataku_warm': lambda: zataku('warm'),
    'torii': torii,
    'torii_black': lambda: torii(body=(D3, D1, OUT, '#313144')),
    'getabako': getabako,
}

if __name__ == '__main__':
    import os, sys
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for k, f in PIECES.items():
        f().save(f'{out}/{k}.png')
    print('ok', list(PIECES))
