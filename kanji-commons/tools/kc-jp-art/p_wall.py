"""Wall-mounted pieces (overlay the 2-tile LimeZu wall face; rows 0-11 stay transparent so the
wall cap and its dark edge line remain visible; rows 62-63 are the 2px floor-contact line)."""
from pxlib import *


def kamoi(c, x0, x1, y=12):
    """lintel: lit top, mid face, shadow line"""
    c.hline(x0, x1, y, LW1); c.hline(x0, x1, y + 1, LW2); c.hline(x0, x1, y + 2, LW2); c.hline(x0, x1, y + 3, LW4)


def sill(c, x0, x1, y=58):
    c.hline(x0, x1, y, LW4); c.hline(x0, x1, y + 1, LW1); c.hline(x0, x1, y + 2, LW2); c.hline(x0, x1, y + 3, LW3)
    c.hline(x0, x1, 62, OUT); c.hline(x0, x1, 63, OUT)


def post(c, x, y0=12, light=LW1, mid=LW2, dark=LW3, outline_right=False):
    """4px hashira: dark outline at x, lit, mid, shade (+ optional right outline at x+4)"""
    c.vline(x, y0, 63, OUT)
    c.vline(x + 1, y0, 61, light)
    c.vline(x + 2, y0, 61, mid)
    c.vline(x + 3, y0, 61, dark)
    c.hline(x, x + 3, 62, OUT); c.hline(x, x + 3, 63, OUT)
    if outline_right:
        c.vline(x + 4, y0, 63, OUT)


def shoji_panel(c, x0, last=False, koshi=False, paper=WH, bar=LW3):
    """30px wide panel between y=16 and y=57"""
    # stiles
    c.vline(x0, 16, 57, LW4)
    c.vline(x0 + 1, 16, 57, LW1)
    c.vline(x0 + 28, 16, 57, LW2)
    c.vline(x0 + 29, 16, 57, LW4 if last else LW3)
    # top rail
    c.hline(x0 + 1, x0 + 28, 16, LW1)
    # paper
    c.rect(x0 + 2, 17, x0 + 27, 55, paper)
    # soft shade under the top rail
    c.hline(x0 + 2, x0 + 27, 17, P2)
    # kumiko: verticals
    for bx in (x0 + 2 + 8, x0 + 2 + 17):
        c.vline(bx, 17, 55, bar)
    # horizontals
    for by in (24, 32, 40, 48):
        c.hline(x0 + 2, x0 + 27, by, bar)
    if koshi:
        # wooden kick panel replaces the two lowest rows of paper
        c.hline(x0 + 1, x0 + 28, 40, LW3)
        c.hline(x0 + 1, x0 + 28, 41, LW1)
        c.rect(x0 + 2, 42, x0 + 27, 54, LW2)
        # simple board joints + grain
        for gx in (x0 + 10, x0 + 19):
            c.vline(gx, 42, 54, LW3)
            c.vline(gx + 1, 42, 54, LW1)
        for gx, gy0, gy1 in ((x0 + 5, 44, 50), (x0 + 14, 46, 53), (x0 + 23, 43, 48)):
            c.vline(gx, gy0, gy1, '#c8b494')
        c.hline(x0 + 2, x0 + 27, 55, LW3)
    # bottom rail
    c.hline(x0 + 1, x0 + 28, 56, LW2)
    c.hline(x0 + 1, x0 + 28, 57, LW3)


def shoji_wall(koshi=False):
    c = Canvas(64, 64)
    kamoi(c, 0, 63)
    shoji_panel(c, 4, koshi=koshi)
    shoji_panel(c, 34, last=True, koshi=koshi)
    sill(c, 0, 63)
    post(c, 0)
    return c


def fusuma_panel(c, x0, last=False, paper='#eee1c9', motif='#dbd1bd', pull_right=True, pattern=True):
    c.vline(x0, 16, 57, LW4)
    c.vline(x0 + 1, 16, 57, D1)          # black-lacquer frame (fuchi)
    c.vline(x0 + 28, 16, 57, D1)
    c.vline(x0 + 29, 16, 57, LW4 if last else LW3)
    c.hline(x0 + 1, x0 + 28, 16, D1)
    c.rect(x0 + 2, 17, x0 + 27, 55, paper)
    if pattern:
        # kara-kami: small lozenge print on a 6px lattice, offset every other row
        for j, yy in enumerate(range(20, 54, 6)):
            off = 3 if j % 2 else 0
            for xx in range(x0 + 4 + off, x0 + 27, 6):
                c.p(xx, yy, motif); c.p(xx - 1, yy + 1, motif); c.p(xx + 1, yy + 1, motif); c.p(xx, yy + 2, motif)
    c.hline(x0 + 2, x0 + 27, 17, '#dbd1bd')
    c.hline(x0 + 1, x0 + 28, 56, D1)
    c.hline(x0 + 1, x0 + 28, 57, D2)
    # hikite (recessed round pull) near the meeting edge
    hx = x0 + 23 if pull_right else x0 + 4
    c.rect(hx, 34, hx + 2, 37, OUT)
    c.p(hx + 1, 35, '#e0b870'); c.p(hx + 1, 36, '#b5754d')
    c.p(hx - 1, 35, LW4); c.p(hx - 1, 36, LW4); c.p(hx + 3, 35, LW1); c.p(hx + 3, 36, LW1)


def fusuma_wall(painted=False):
    c = Canvas(64, 64)
    kamoi(c, 0, 63)
    fusuma_panel(c, 4, pull_right=True, pattern=not painted)
    fusuma_panel(c, 34, last=True, pull_right=False, pattern=not painted)
    if painted:
        paint_fusuma(c)
    sill(c, 0, 63)
    post(c, 0)
    return c


def paint_fusuma(c):
    """ink-wash mountains + gold moon, spanning both panels (only on paper pixels)"""
    okc = [C('#eee1c9'), C('#dbd1bd'), C('#d4cec2'), C('#c3baaf')]
    def on_paper(x, y):
        return c.get(x, y) in okc
    # moon
    for y in range(20, 30):
        for x in range(43, 54):
            if (x - 48) ** 2 + (y - 24.5) ** 2 <= 17 and on_paper(x, y):
                c.p(x, y, '#f1ce8e')
    for x, y in ((46, 22), (47, 22), (45, 23)):
        if on_paper(x, y): c.p(x, y, '#fff59a')
    # far range (light)
    far = [(6, 46), (10, 42), (14, 39), (18, 41), (22, 37), (26, 34), (30, 36), (34, 40), (38, 38), (42, 41), (46, 44), (50, 40), (54, 37), (58, 41), (62, 45)]
    near = [(6, 52), (10, 49), (14, 50), (18, 47), (22, 49), (26, 51), (30, 46), (34, 43), (38, 46), (42, 50), (46, 52), (50, 49), (54, 51), (58, 53), (62, 50)]
    def ridge(pts, col, top_col):
        for i in range(len(pts) - 1):
            (x0, y0), (x1, y1) = pts[i], pts[i + 1]
            for x in range(x0, x1):
                t = (x - x0) / (x1 - x0)
                yy = round(y0 + (y1 - y0) * t)
                for y in range(yy, 56):
                    if on_paper(x, y): c.p(x, y, col)
                if on_paper(x, yy): c.p(x, yy, top_col)
    ridge(far, '#d4cec2', '#c3baaf')
    ridge(near, '#b8ada2', '#a29087')
    # mist band
    for x in range(0, 64):
        for y in (50, 51):
            if c.get(x, y) in (C('#b8ada2'),) and (x // 3) % 2 == 0:
                c.p(x, y, '#c3baaf')


def noren_doorway(crest=True, cloth=(IN0, IN1, IN2, IN3), mark=(WH, P2)):
    hi, lit, base, dark = cloth
    c = Canvas(64, 64)
    # dark opening + a glimpse of the floor beyond
    c.rect(4, 12, 59, 61, OUT)
    c.rect(4, 12, 59, 15, '#313144')
    c.rect(5, 55, 58, 58, D1)
    c.hline(5, 58, 55, D2)
    # threshold
    c.hline(0, 63, 59, LW4); c.hline(0, 63, 60, LW1); c.hline(0, 63, 61, LW3)
    c.hline(0, 63, 62, OUT); c.hline(0, 63, 63, OUT)
    kamoi(c, 0, 63)
    # noren pole
    c.hline(5, 58, 16, LW4); c.hline(5, 58, 17, LW3)
    # two cloth panels, split at the centre
    for (x0, x1) in ((6, 31), (33, 57)):
        c.rect(x0, 18, x1, 41, base)
        c.hline(x0, x1, 18, dark); c.hline(x0, x1, 19, dark); c.hline(x0, x1, 20, base); c.hline(x0, x1, 21, dark)
        c.vline(x0, 22, 41, lit)
        c.vline(x1, 22, 41, dark)
        c.hline(x0, x1, 41, dark)
        c.hline(x0 + 1, x1 - 1, 40, base)
    if crest:
        cx, cy = 31.5, 30.5
        for y in range(22, 40):
            for x in range(24, 40):
                if c.get(x, y) == C(base) or c.get(x, y) == C(lit) or c.get(x, y) == C(dark):
                    d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
                    if 4.5 <= d <= 6.7 and 22 <= y <= 39:
                        c.p(x, y, mark[0] if d > 5.4 else mark[1])
    post(c, 0)
    post(c, 60)
    c.vline(63, 12, 63, OUT)
    return c


def tokonoma():
    c = Canvas(64, 64)
    # recessed back wall of the alcove (a touch darker/cooler than room plaster)
    c.rect(5, 15, 58, 51, '#e0ddd0')
    c.hline(5, 58, 15, '#c3baaf'); c.hline(5, 58, 16, '#d4cec2')      # shadow under the beam
    c.vline(5, 17, 51, '#d4cec2'); c.vline(6, 17, 51, '#dcd7ce')       # inner side walls
    c.vline(58, 17, 51, '#c3baaf'); c.vline(57, 17, 51, '#d4cec2')
    # otoshigake beam (same height as the shoji kamoi)
    kamoi(c, 5, 58)
    # toko-za: tatami top seen in depth + black lacquer front (toko-gamachi)
    c.rect(5, 52, 58, 56, TA1)
    c.hline(5, 58, 52, '#c3b08c')
    for x in range(6, 58):
        if x % 3 == 0: c.p(x, 54, TA2)
    c.hline(5, 58, 57, D2)
    c.rect(5, 58, 58, 60, D1)
    c.hline(5, 58, 61, OUT)
    c.hline(0, 63, 62, OUT); c.hline(0, 63, 63, OUT)
    # toko-bashira: natural, slightly irregular post (left)
    c.vline(0, 12, 63, OUT)
    c.vline(1, 12, 61, LW1); c.vline(2, 12, 61, '#c8b494'); c.vline(3, 12, 61, LW3); c.vline(4, 12, 63, OUT)
    for y in (17, 18, 29, 41, 42, 52):
        c.p(2, y, LW4)
    for y in (24, 35, 47):
        c.p(1, y, LW2)
    # plain right post
    post(c, 59)
    c.vline(63, 12, 63, OUT)
    return c


def kakejiku_enso():
    """hanging scroll sized for the tokonoma alcove: indigo-grey mount, cream paper, ink enso"""
    c = Canvas(32, 64)
    # cord + hook
    c.p(15, 15, D2); c.p(16, 15, D2); c.p(14, 16, D2); c.p(17, 16, D2)
    # top stick
    c.hline(10, 21, 17, OUT); c.hline(10, 21, 18, LW4)
    # mount (hyogu)
    c.rect(10, 19, 21, 46, '#566279')
    c.vline(10, 19, 46, '#596781'); c.vline(21, 19, 46, '#42485c')
    # ichimonji bands
    c.hline(11, 20, 22, '#c8b494'); c.hline(11, 20, 41, '#c8b494')
    # paper
    c.rect(12, 23, 19, 40, '#f2efe4')
    # enso: open brush circle
    ring = [(14,26),(15,26),(16,26),(17,26),(18,27),(18,28),(19,29),(19,30),(19,31),(18,32),(18,33),(17,34),(16,34),(15,34),(14,33),(13,32),(13,31),(13,30),(13,29),(14,28)]
    for x, y in ring:
        c.p(x, y, OUT)
    c.p(17, 27, D2); c.p(14, 27, D2)   # brush taper
    # bottom roller with knobs
    c.hline(9, 22, 47, OUT); c.hline(10, 21, 48, LW4)
    c.p(8, 47, OUT); c.p(23, 47, OUT)
    c.outline(OUT)
    return c


KB_FACE, KB_GRAIN, KB_HI = '#d9a16a', '#c78c59', '#e0b870'


def kanban_h():
    """64x64 wall image: framed plaque, face x=8..55, y=25..44 (room for 16px glyphs)"""
    c = Canvas(64, 64)
    x0, y0, x1, y1 = 4, 21, 59, 48
    c.rect(x0, y0, x1, y1, DW3)
    c.hline(x0, x1, y0, DW1); c.vline(x0, y0, y1, DW2)
    c.hline(x0 + 1, x1 - 1, y0 + 1, DW2)
    c.rect(x0 + 3, y0 + 3, x1 - 3, y1 - 3, KB_FACE)
    c.hline(x0 + 3, x1 - 3, y0 + 3, KB_HI)
    c.hline(x0 + 3, x1 - 3, y1 - 3, KB_GRAIN)
    for (a, b, y) in ((10, 21, 28), (30, 44, 27), (14, 27, 34), (37, 52, 37), (9, 17, 40), (24, 36, 42), (46, 53, 31)):
        c.hline(a, b, y, '#d29a62')
    c.box(x0 - 1, y0 - 1, x1 + 1, y1 + 1, OUT)
    # two short hanging cords + nail heads under the kamoi line
    for x in (16, 47):
        c.vline(x, 16, 19, D2)
        c.p(x, 15, OUT)
    return c


def kanban_v():
    """32x64 wall image: vertical plaque, face x=8..23, y=17..56"""
    c = Canvas(32, 64)
    x0, y0, x1, y1 = 5, 14, 26, 59
    c.rect(x0, y0, x1, y1, DW3)
    c.hline(x0, x1, y0, DW1); c.vline(x0, y0, y1, DW2)
    c.rect(x0 + 3, y0 + 3, x1 - 3, y1 - 3, KB_FACE)
    c.hline(x0 + 3, x1 - 3, y0 + 3, KB_HI)
    c.vline(x0 + 3, y0 + 3, y1 - 3, '#e0ad72' if False else KB_HI)
    for (x, a, b) in ((11, 20, 31), (15, 36, 50), (19, 22, 35), (12, 44, 54), (21, 41, 53)):
        c.vline(x, a, b, '#d29a62')
    c.box(x0 - 1, y0 - 1, x1 + 1, y1 + 1, OUT)
    c.vline(15, 10, 12, D2); c.vline(16, 10, 12, D2)
    c.p(15, 9, OUT); c.p(16, 9, OUT)
    return c


def standing_kanban(icon=None):
    """free-standing sign on two legs with a little roof, 32x64; feet at y=59"""
    c = Canvas(32, 64)
    # legs (behind the board)
    for x in (8, 22):
        c.vline(x, 22, 58, DW2); c.vline(x + 1, 22, 58, DW3)
    c.hline(10, 21, 53, DW3)
    # roof
    c.hline(4, 27, 18, DW1); c.rect(3, 19, 28, 20, DW3); c.hline(3, 28, 21, OUT)
    # board
    x0, y0, x1, y1 = 5, 22, 26, 47
    c.rect(x0, y0, x1, y1, DW3)
    c.hline(x0, x1, y0, DW1); c.vline(x0, y0, y1, DW2)
    c.rect(x0 + 2, y0 + 2, x1 - 2, y1 - 2, KB_FACE)
    c.hline(x0 + 2, x1 - 2, y0 + 2, KB_HI)
    for (a, b, y) in ((9, 15, 30), (16, 23, 38), (10, 17, 43)):
        c.hline(a, b, y, '#d29a62')
    if icon == 'video':
        # camera pictogram: body + lens triangle, dark ink
        c.rect(10, 31, 17, 37, OUT)
        c.rect(11, 32, 16, 36, D1)
        c.p(12, 33, D3)
        for i, (yy0, yy1) in enumerate(((33, 35), (32, 36), (31, 37))):
            c.vline(18 + i, yy0, yy1, OUT)
    c.outline(OUT)
    return c


def hashira_end():
    """closing post for the right end of a shoji/fusuma run (32x64, post at x=0..4)"""
    c = Canvas(32, 64)
    c.vline(0, 12, 63, OUT); c.vline(1, 12, 61, LW1); c.vline(2, 12, 61, LW2); c.vline(3, 12, 61, LW3)
    c.vline(4, 12, 63, OUT); c.hline(0, 4, 62, OUT); c.hline(0, 4, 63, OUT)
    return c


PIECES = {
    'shoji_wall': lambda: shoji_wall(False),
    'shoji_wall_koshi': lambda: shoji_wall(True),
    'fusuma_wall': lambda: fusuma_wall(False),
    'fusuma_wall_painted': lambda: fusuma_wall(True),
    'noren_doorway': noren_doorway,
    'noren_doorway_kakishibu': lambda: noren_doorway(cloth=('#c57f68', '#b57462', '#9b6151', '#6b383b'), mark=(P3, ST1)),
    'tokonoma': tokonoma,
    'kakejiku_enso': kakejiku_enso,
    'kanban_h': kanban_h,
    'hashira_end': hashira_end,
    'standing_kanban': lambda: standing_kanban(None),
    'standing_kanban_video': lambda: standing_kanban('video'),
}

if __name__ == '__main__':
    import os, sys
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for k, f in PIECES.items():
        f().save(f'{out}/{k}.png')
    print('ok', list(PIECES))
