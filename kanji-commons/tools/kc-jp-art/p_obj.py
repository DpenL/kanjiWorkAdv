"""Free-standing / hanging objects: lights and garden pieces (shadowless, like the julio entities)."""
from pxlib import *


def andon(lit=True):
    """floor paper lantern, 32x64; feet end at y=59"""
    c = Canvas(32, 64)
    frame_l, frame_m, frame_d = DW1, DW2, DW3
    # top rim (open top showing the inner glow)
    c.rect(8, 25, 23, 27, frame_m)
    c.hline(9, 22, 25, frame_l)
    c.rect(10, 26, 21, 26, GL0 if lit else P1)
    # paper body
    x0, x1, y0, y1 = 8, 23, 28, 51
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if lit:
                dx = abs(x - 15.5)
                col = GL0 if dx < 3 else GL1 if dx < 5 else GL2 if dx < 6.5 else GL3
                if y > 47 and dx >= 3: col = GL2 if dx < 6.5 else GL3
            else:
                col = P3 if x < 16 else P1
            c.p(x, y, col)
    # corner posts + rails
    c.vline(8, 25, 55, frame_l); c.vline(9, 28, 51, frame_m)
    c.vline(22, 28, 51, frame_m); c.vline(23, 25, 55, frame_d)
    c.hline(8, 23, 28, frame_m)
    c.hline(10, 21, 39, frame_m)          # cross rail
    c.hline(8, 23, 52, frame_m); c.hline(8, 23, 53, frame_d)
    # lower shelf + feet
    c.rect(9, 54, 22, 55, frame_d)
    c.hline(9, 22, 54, frame_m)
    c.rect(8, 56, 9, 58, frame_d); c.rect(22, 56, 23, 58, frame_d)
    c.outline(OUT)
    return c


def akari(lit=True):
    """modern paper floor lamp (ovoid shade on wire legs), 32x64"""
    c = Canvas(32, 64)
    cx = 15.5
    # shade: rows 12..43
    prof = {}
    for y in range(12, 44):
        t = (y - 27.5) / 16.2
        half = 7.6 * (1 - t * t) ** 0.5 if abs(t) < 1 else 0
        if y in (12, 43): half = 3.2
        prof[y] = half
        for x in range(0, 32):
            d = x + 0.5 - (cx + 0.5)
            if abs(d) <= half:
                if lit:
                    rel = abs(d) / max(half, 1)
                    col = GL0 if rel < 0.35 else GL1 if rel < 0.65 else GL2 if rel < 0.88 else GL3
                else:
                    col = WH if d < 0 else P1
                c.p(x, y, col)
    # spiral ribs
    for y in range(14, 43, 3):
        for x in range(0, 32):
            if c.get(x, y)[3]:
                c.p(x, y, GL3 if lit else P0)
    # inner bright core
    if lit:
        for y in range(24, 34):
            c.p(15, y, '#ffffff'); c.p(16, y, '#ffffff')
    # wire top loop
    c.p(15, 10, D1); c.p(16, 10, D1); c.p(15, 11, D1); c.p(16, 11, D1)
    shade = Canvas(32, 64); shade.im = c.im.copy(); shade.px = shade.im.load()
    shade.outline(OUT)
    c = shade
    # stand: rod + three legs
    c.vline(15, 45, 52, D1); c.vline(16, 45, 52, D2)
    for (x, y) in ((14, 53), (13, 54), (12, 55), (11, 56), (10, 57), (9, 58)):
        c.p(x, y, D1)
    for (x, y) in ((17, 53), (18, 54), (19, 55), (20, 56), (21, 57), (22, 58)):
        c.p(x, y, D1)
    c.vline(15, 53, 57, D1)
    c.p(9, 59, OUT); c.p(22, 59, OUT); c.p(15, 58, OUT)
    return c


def chochin(body=(R0, R1, R3, R4), rim=(D1, OUT), mark=None):
    """hanging paper lantern on a wall hook, 32x64 wall image"""
    hi, base, shade, deep = body
    c = Canvas(32, 64)
    # hook + cord under the kamoi line
    c.hline(14, 17, 13, OUT); c.vline(15, 14, 17, D1); c.vline(16, 14, 17, D2)
    # top cap
    c.rect(11, 18, 20, 20, rim[0]); c.hline(11, 20, 18, D2)
    # body (ovoid) rows 21..42
    for y in range(21, 43):
        t = (y - 31.5) / 11.8
        half = 8.4 * (1 - t * t) ** 0.5
        half = max(half, 4.6)
        for x in range(0, 32):
            d = x + 0.5 - 16
            if abs(d) <= half:
                rel = d / half
                col = hi if rel < -0.55 else base if rel < 0.45 else shade
                c.p(x, y, col)
    # ribs
    for y in range(23, 42, 3):
        for x in range(0, 32):
            q = c.get(x, y)
            if q[3]:
                c.p(x, y, shade if q[:3] != C(shade)[:3] else deep)
    if mark:
        cx, cy = 15.5, 31.5
        for y in range(25, 39):
            for x in range(8, 24):
                dd = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
                if 3.6 <= dd <= 5.4:
                    c.p(x, y, mark)
    # bottom cap + tassel
    c.rect(11, 43, 20, 45, rim[0]); c.hline(11, 20, 45, rim[1])
    c.vline(15, 46, 49, base); c.vline(16, 46, 49, shade)
    c.outline(OUT)
    return c


def toro(lit=True):
    """Kasuga-style stone lantern, 32x64; base ends at y=59"""
    c = Canvas(32, 64)
    # hoju (jewel) + ukebana
    c.hline(15, 16, 4, ST1)
    c.hline(14, 17, 5, ST1); c.p(17, 5, ST2)
    c.hline(14, 17, 6, ST2); c.p(14, 6, ST1)
    c.hline(15, 16, 7, ST3)
    c.hline(13, 18, 8, ST2); c.p(13, 8, ST1); c.p(18, 8, ST3)
    # kasa (roof): top surface widening downward
    roof = {9: (11, 20), 10: (9, 22), 11: (7, 24), 12: (5, 26), 13: (3, 28)}
    for y, (a, b) in roof.items():
        c.hline(a, b, y, ST1)
        c.hline(a, a + 2, y, ST0)
        c.hline(b - 2, b, y, ST2)
    # ridge lines (hexagonal roof facets)
    for y, x in ((10, 13), (11, 12), (12, 10)):
        c.p(x, y, ST2)
    for y, x in ((10, 18), (11, 19), (12, 21)):
        c.p(x, y, ST3)
    # curled eave tips (2px so the outline stays clean)
    c.hline(2, 3, 12, ST1); c.hline(28, 29, 12, ST2)
    # roof thickness (front edge) + underside
    c.hline(3, 28, 14, ST3); c.hline(4, 27, 15, ST4)
    c.hline(2, 3, 13, ST2); c.hline(28, 29, 13, ST3)
    # moss
    for x, y in ((8, 12), (9, 12), (9, 11), (21, 11), (22, 12), (23, 12), (15, 9)):
        c.p(x, y, GR3)
    c.p(9, 11, GR2); c.p(22, 11, GR2)
    # hibukuro (fire box)
    c.rect(9, 16, 22, 27, ST2)
    c.vline(9, 16, 27, ST1); c.vline(22, 16, 27, ST4); c.vline(21, 16, 27, ST3)
    c.hline(9, 22, 16, ST4)
    if lit:
        c.rect(12, 18, 19, 25, GL3); c.rect(13, 19, 18, 24, GL2); c.rect(14, 20, 17, 23, GL1); c.rect(15, 21, 16, 22, GL0)
    else:
        c.rect(12, 18, 19, 25, D1); c.hline(12, 19, 18, OUT); c.rect(13, 19, 18, 20, D2)
    c.box(11, 17, 20, 26, ST4)
    # chudai (platform)
    c.hline(7, 24, 28, ST0); c.hline(7, 24, 29, ST1)
    c.rect(7, 30, 24, 31, ST3); c.hline(7, 24, 32, ST4)
    c.p(7, 30, ST2); c.p(24, 30, ST4)
    # sao (post)
    c.rect(12, 33, 19, 48, ST2)
    c.vline(12, 33, 48, ST1); c.vline(13, 33, 48, ST1); c.vline(18, 33, 48, ST3); c.vline(19, 33, 48, ST4)
    c.hline(12, 19, 33, ST4)
    c.rect(11, 39, 20, 40, ST3); c.hline(11, 20, 39, ST1); c.p(20, 40, ST4); c.p(11, 40, ST2)
    # kiso (base)
    c.hline(8, 23, 49, ST0); c.hline(7, 24, 50, ST1)
    c.rect(6, 51, 25, 58, ST3)
    c.vline(6, 51, 58, ST2); c.vline(7, 51, 58, ST2); c.vline(25, 51, 58, ST4); c.vline(24, 51, 58, ST4)
    c.hline(6, 25, 51, ST2)
    for x, y in ((10, 54), (11, 55), (20, 53), (16, 44), (14, 36), (17, 55)):
        c.p(x, y, ST4)
    c.outline(OUT)
    # moss tufts at the foot
    for x, y in ((5, 58), (6, 58), (7, 58), (24, 58), (25, 58), (26, 58)):
        c.p(x, y, GR3)
    for x in range(4, 9): c.p(x, 59, OUT)
    for x in range(23, 28): c.p(x, 59, OUT)
    c.p(4, 58, OUT); c.p(27, 58, OUT); c.p(6, 57, GR2); c.p(25, 57, GR2)
    return c


def _stalk(c, x, ytop, ybot, nodes_every=9, phase=0):
    c.vline(x, ytop, ybot, GR1)
    c.vline(x + 1, ytop, ybot, GR2)
    for y in range(ybot - 3 - phase, ytop + 2, -nodes_every):
        c.p(x, y, GR0); c.p(x + 1, y, GR1)
        c.p(x, y + 1, GR3); c.p(x + 1, y + 1, GR3)


LEAF_R = [(0, 0), (1, 0), (2, 1), (3, 1), (4, 2)]
LEAF_L = [(-x, y) for x, y in LEAF_R]


def _leaf(c, x, y, right=True, col=GR3, tip=GR2, length=5):
    shape = (LEAF_R if right else LEAF_L)[:length]
    for i, (dx, dy) in enumerate(shape):
        c.p(x + dx, y + dy, tip if i == len(shape) - 1 else col)
        c.p(x + dx, y + dy - 1, GR2 if i < 2 else col) if i < 3 else None


def bamboo_planter():
    """modern indoor bamboo in a charcoal planter with white pebbles, 32x96"""
    c = Canvas(32, 96)
    # stalks (kept below the wall-cap line when the planter stands against the back wall)
    _stalk(c, 9, 22, 76, 10, 0)
    _stalk(c, 15, 15, 76, 11, 4)
    _stalk(c, 21, 25, 76, 9, 2)
    # leaf sprays (pairs of drooping leaves)
    sprays = [(9, 22, False), (11, 30, True), (8, 40, False), (15, 15, True), (17, 21, True), (14, 28, False),
              (21, 25, True), (23, 33, True), (20, 42, False), (16, 37, True), (10, 51, False), (22, 53, True)]
    for x, y, right in sprays:
        _leaf(c, x, y, right, GR3, GR2, 5)
        _leaf(c, x + (1 if right else -1), y + 2, right, GR4, GR3, 4)
        _leaf(c, x + (-1 if right else 1), y + 1, not right, GR3, GR1, 3)
    # planter
    c.rect(6, 75, 25, 79, ST1)
    for x, y in ((7, 76), (9, 77), (12, 76), (14, 78), (17, 76), (19, 77), (22, 76), (24, 78), (10, 78), (20, 78)):
        c.p(x, y, ST2)
    for x, y in ((8, 77), (13, 77), (18, 78), (23, 77), (16, 77)):
        c.p(x, y, ST0)
    c.hline(5, 26, 80, G1)
    c.rect(5, 81, 26, 90, D2)
    c.vline(5, 81, 90, D3); c.vline(26, 81, 90, D1)
    c.hline(5, 26, 90, D1)
    c.outline(OUT)
    return c


def bamboo_fence():
    """yotsume-gaki garden fence, 64x64, tiles horizontally; posts at x=0..3 and x=32..35"""
    c = Canvas(64, 64)
    DRY0, DRY1, DRY2, DRY3 = '#ccc890', '#c8c27e', '#bda766', '#a69050'
    # thin verticals
    for x in (10, 21, 42, 53):
        c.vline(x, 26, 58, DRY1); c.vline(x + 1, 26, 58, DRY3)
        c.p(x, 26, DRY0); c.p(x + 1, 26, DRY2)
    # rails (3 horizontal culms)
    for y in (31, 41, 51):
        c.hline(0, 63, y, DRY0); c.hline(0, 63, y + 1, DRY1); c.hline(0, 63, y + 2, DRY3)
        for x in range(5, 64, 16):
            c.p(x, y, DRY2); c.p(x, y + 1, DRY3)
    # posts (thicker, darker culms)
    for x in (0, 32):
        c.rect(x, 22, x + 3, 60, DRY2)
        c.vline(x, 22, 60, DRY1); c.vline(x + 3, 22, 60, DRY3)
        c.hline(x, x + 3, 22, DRY0)
        for y in (30, 44, 55):
            c.hline(x, x + 3, y, DRY3)
    # black twine knots at post/rail crossings
    for x in (0, 32):
        for y in (31, 41, 51):
            c.rect(x + 1, y, x + 2, y + 2, OUT)
            c.p(x - 1, y + 1, OUT); c.p(x + 4, y + 1, OUT)
    c.outline(OUT)
    return c


def tsukubai():
    """stone water basin with a bamboo spout (kakei) and a ladle, 64x64; ground contact ~y=60"""
    c = Canvas(64, 64)
    # low companion boulder (left)
    rock = Canvas(64, 64)
    rock.ellipse(11, 54, 7, 4.5, ST3)
    for y in range(48, 60):
        for x in range(3, 20):
            if rock.get(x, y)[3]:
                rock.p(x, y, ST1 if y < 52 and x < 12 else ST2 if x < 11 else ST3 if x < 15 else ST4)
    rock.outline(OUT)
    c.paste(rock, 0, 0)
    # basin: squat, round natural stone with a carved hollow
    body = Canvas(64, 64)
    body.ellipse(31, 47, 13, 7.5, ST3)
    body.ellipse(31, 42, 12, 5, ST3)
    for y in range(36, 56):
        for x in range(17, 46):
            q = body.get(x, y)
            if q[3]:
                body.p(x, y, ST2 if x < 25 else ST3 if x < 37 else ST4)
    body.ellipse(31, 41, 11, 4, ST1)
    body.ellipse(31, 41, 8, 2.6, ST4)
    body.ellipse(31, 41.5, 7, 2, WA2)
    body.hline(26, 31, 41, WA1); body.hline(27, 29, 42, WA0)
    for x, y in ((21, 47), (22, 48), (40, 50), (41, 49), (35, 52), (20, 43)):
        body.p(x, y, GR3)
    body.p(22, 47, GR2)
    body.outline(OUT)
    c.paste(body, 0, 0)
    # kakei: bamboo post + pipe from the right, dripping into the basin
    k = Canvas(64, 64)
    k.rect(51, 26, 53, 57, GR2); k.vline(51, 26, 57, GR1); k.vline(53, 26, 57, GR3)
    for y in (34, 44): k.hline(51, 53, y, GR0)
    k.hline(51, 53, 26, GR0)
    k.hline(36, 50, 29, GR1); k.hline(36, 50, 30, GR2); k.hline(36, 50, 31, GR3)
    k.p(43, 29, GR0); k.p(43, 30, GR1)
    k.p(35, 30, LW2); k.p(35, 31, LW3)
    k.outline(OUT)
    c.paste(k, 0, 0)
    c.vline(36, 33, 39, WA1); c.p(36, 35, WA0)
    # ladle across the rim
    lad = Canvas(64, 64)
    for i, x in enumerate(range(23, 31)):
        lad.p(x, 38 + (1 if i > 3 else 0), LW2)
    lad.rect(20, 37, 23, 39, LW3); lad.hline(20, 23, 37, LW1)
    lad.outline(OUT)
    c.paste(lad, 0, 0)
    # front stepping stone
    st = Canvas(64, 64)
    st.ellipse(31, 59.5, 9, 2.5, ST2)
    st.hline(25, 36, 58, ST1)
    st.outline(OUT)
    c.paste(st, 0, 0)
    return c


def ikebana_sakura():
    """sakura branch in a slender celadon vase, 32x64; vase foot at y=55 (fits the tokonoma platform)"""
    c = Canvas(32, 64)
    # branch (dark bark) arching up and to the left, with a short right twig
    br = [(16, 44), (16, 43), (15, 42), (15, 41), (15, 40), (14, 39), (14, 38), (13, 37), (13, 36), (12, 35), (11, 34),
          (10, 33), (9, 32), (8, 31), (7, 30), (6, 29)]
    tw = [(15, 39), (16, 38), (17, 37), (18, 36), (19, 35), (20, 34), (21, 33), (22, 32), (22, 31), (23, 30)]
    up = [(14, 37), (14, 36), (14, 35), (15, 34), (15, 33), (15, 32), (16, 31), (16, 30), (16, 29), (16, 28), (17, 27), (17, 26), (17, 25), (18, 24), (18, 23)]
    for x, y in br + tw + up:
        c.p(x, y, DW3)
    # blossom clusters
    def cluster(cx, cy, r):
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r - 1, cx + r + 2):
                d = ((x - cx) ** 2) / ((r + 1.2) ** 2) + ((y - cy) ** 2) / ((r + 0.4) ** 2)
                if d <= 1.0:
                    c.p(x, y, PK2 if (x + y) % 3 else PK1)
        c.p(cx - 1, cy - 1, PK0); c.p(cx, cy - 1, PK1); c.p(cx + 1, cy + 1, PK3)
    for cx, cy, r in ((6, 28, 2), (10, 32, 1), (18, 22, 2), (16, 28, 1), (23, 29, 2), (20, 34, 1), (13, 34, 1)):
        cluster(cx, cy, r)
    # vase
    c.rect(14, 44, 17, 45, '#a4bbd5')
    c.rect(13, 46, 18, 47, '#bad2e0')
    c.rect(12, 48, 19, 54, '#bad2e0')
    c.vline(12, 48, 54, '#cce6ec'); c.vline(13, 48, 54, '#cce6ec'); c.vline(19, 48, 54, '#8fa1c8'); c.vline(18, 48, 54, '#a4bbd5')
    c.hline(13, 18, 55, '#8fa1c8')
    c.hline(14, 17, 44, '#8fa1c8')
    c.outline(OUT)
    return c


PIECES = {
    'ikebana_sakura': ikebana_sakura,
    'andon': lambda: andon(True),
    'akari_lamp': lambda: akari(True),
    'chochin_red': lambda: chochin(),
    'chochin_white': lambda: chochin(body=(WH, P3, ST1, ST3)),
    'toro_lantern': lambda: toro(True),
    'toro_lantern_unlit': lambda: toro(False),
    'bamboo_planter': bamboo_planter,
    'bamboo_fence': bamboo_fence,
    'tsukubai': tsukubai,
}

if __name__ == '__main__':
    import os, sys
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for k, f in PIECES.items():
        f().save(f'{out}/{k}.png')
    print('ok', list(PIECES))
