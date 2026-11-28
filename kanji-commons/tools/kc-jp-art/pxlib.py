"""Tiny pixel-art helper library (integer grid, no anti-aliasing) + LimeZu palette.
All coordinates are inclusive pixel coords. Colours are '#rrggbb' strings or RGBA tuples."""
from PIL import Image

SP = '/tmp/claude-0/-home-user-KanKyouKen/c7ffb529-6d00-5a67-943b-eb0431a6c49a/scratchpad'
K = SP + '/kc-world'
RB = K + '/tilesets/limezu/walls_floor_tileset.png'


def C(h, a=255):
    if isinstance(h, tuple):
        return h if len(h) == 4 else h + (a,)
    h = h.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


T = (0, 0, 0, 0)
# --- LimeZu palette (sampled from the julio "LimeZu Modern Interior" entities) ---
OUT = '#3a3a50'      # universal outline
D1, D2, D3 = '#46465e', '#565972', '#6c6e85'
G1, G2, G3, G4 = '#838897', '#8b8bab', '#9da3b7', '#acafbf'
P0, P1, P2, P3, WH = '#c6bdd5', '#d8d0e0', '#ebe4f2', '#f2efe4', '#f8f8f8'
# light wood (hinoki / ash)
LW0, LW1, LW2, LW3, LW4, LW5 = '#eee1b7', '#e0d0b2', '#d0be9c', '#b99e86', '#9c786b', '#6b5052'
# warm wood (keyaki / cedar)
WW0, WW1, WW2, WW3, WW4, WW5 = '#e0b870', '#daa463', '#c78c59', '#b5754d', '#a85f46', '#6b4c2c'
# dark wood
DW1, DW2, DW3, DW4 = '#916662', '#7e6151', '#6b5052', '#5c4a44'
# tatami
TA0, TA1, TA2, TA3 = '#e0d0b2', '#d0be9c', '#ceb797', '#b8ada2'
TG0, TG1, TG2, TG3 = '#ccc890', '#c8c27e', '#bda766', '#a69050'
HERI1, HERI2 = '#787b69', '#6d755e'
# glow
GL0, GL1, GL2, GL3 = '#fffbd4', '#fff59a', '#ffe57b', '#f1ce8e'
# reds / vermilion
R0, R1, R2, R3, R4 = '#fc5c46', '#e63f38', '#d93232', '#b53e3e', '#a82b2d'
# indigo
IN0, IN1, IN2, IN3 = '#738ca8', '#5085b4', '#416095', '#2d4275'
# greens
GR0, GR1, GR2, GR3, GR4, GR5 = '#bcd279', '#9bc246', '#74b453', '#568d61', '#4e6e61', '#32675a'
# pinks
PK0, PK1, PK2, PK3, PK4 = '#fde7ea', '#f8c7cf', '#eea5b8', '#e88dad', '#b95d72'
# stone (warm grey)
ST0, ST1, ST2, ST3, ST4, ST5 = '#f2efe4', '#d4cec2', '#c3baaf', '#b8ada2', '#a29087', '#79746f'
# water
WA0, WA1, WA2, WA3 = '#cce6ec', '#89bcc6', '#6fa0bc', '#5085b4'


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.im = Image.new('RGBA', (w, h), T)
        self.px = self.im.load()

    def p(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = C(c) if c is not None else T

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return T

    def rect(self, x0, y0, x1, y1, c):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.p(x, y, c)

    def box(self, x0, y0, x1, y1, c):
        self.hline(x0, x1, y0, c); self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c); self.vline(x1, y0, y1, c)

    def hline(self, x0, x1, y, c):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.p(x, y, c)

    def vline(self, x, y0, y1, c):
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.p(x, y, c)

    def pts(self, lst, c):
        for x, y in lst:
            self.p(x, y, c)

    def ellipse(self, cx, cy, rx, ry, c, fill=True):
        """integer ellipse: cx,cy may be .5 for even widths"""
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                dx = (x - cx) / (rx + 0.01)
                dy = (y - cy) / (ry + 0.01)
                if dx * dx + dy * dy <= 1.0:
                    self.p(x, y, c)

    def mask(self):
        return [[self.px[x, y][3] > 0 for x in range(self.w)] for y in range(self.h)]

    def outline(self, c=OUT, diag=False):
        """add a 1px outline OUTSIDE the current silhouette"""
        m = self.mask()
        add = []
        for y in range(self.h):
            for x in range(self.w):
                if m[y][x]:
                    continue
                nb = [(1, 0), (-1, 0), (0, 1), (0, -1)]
                if diag:
                    nb += [(1, 1), (1, -1), (-1, 1), (-1, -1)]
                for dx, dy in nb:
                    xx, yy = x + dx, y + dy
                    if 0 <= xx < self.w and 0 <= yy < self.h and m[yy][xx]:
                        add.append((x, y)); break
        for x, y in add:
            self.p(x, y, c)

    def recolor(self, mapping):
        mp = {C(k)[:3]: C(v) for k, v in mapping.items()}
        for y in range(self.h):
            for x in range(self.w):
                q = self.px[x, y]
                if q[3] and q[:3] in mp:
                    self.px[x, y] = mp[q[:3]]

    def paste(self, other, x, y):
        im = other.im if isinstance(other, Canvas) else other
        self.im.alpha_composite(im, (x, y))
        self.px = self.im.load()

    def save(self, path):
        self.im.save(path)


def rb_tile(tx, ty):
    im = Image.open(RB).convert('RGBA')
    return im.crop((tx * 32, ty * 32, tx * 32 + 32, ty * 32 + 32))
