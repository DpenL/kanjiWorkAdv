"""Tatami floor: seamless 1x2 mats (horizontal + vertical) with heri on the long sides,
plus wall-shadow variants matching the LimeZu room-builder floors (14px top / 12px left)."""
from pxlib import *

PALS = {
    # base, line, light, seam, heri_light, heri_dark
    'aged': ('#d0be9c', '#c8b494', '#e0d0b2', '#c3b08c', '#787b69', '#6d755e'),
    'fresh': ('#c8c27e', '#bda766', '#ccc890', '#a69050', '#565972', '#46465e'),
}


def mat(pal='aged', vertical=False):
    base, line, light, seam, hl, hd = PALS[pal]
    w, h = (32, 64) if vertical else (64, 32)
    c = Canvas(w, h)
    for y in range(h):
        for x in range(w):
            a = x if vertical else y      # across the mat (perpendicular to rushes)
            along = y if vertical else x
            n = (32 if vertical else 32)
            # heri on the long sides
            if a == 0 or a == n - 1:
                col = hd
            elif a == 1 or a == n - 2:
                col = hl
            else:
                k = a % 3
                col = line if k == 0 else base
                # sparse sheen flecks along the rushes (hash, so no visible diagonals)
                hsh = (along * 73856093 ^ a * 19349663 ^ (along // 3) * 83492791) & 0xffff
                if k == 1 and hsh % 41 == 0:
                    col = light
            c.p(x, y, col)
    # short-end seams
    if vertical:
        c.hline(2, 29, 0, seam); c.hline(2, 29, 63, seam)
    else:
        c.vline(0, 2, 29, seam); c.vline(63, 2, 29, seam)
    return c


def darken(c, box, f=0.86):
    x0, y0, x1, y1 = box
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            r, g, b, a = c.px[x, y]
            c.px[x, y] = (int(r * f), int(g * f), int(b * f), a)


def tiles(pal='aged'):
    """returns dict name -> 32x32 Canvas"""
    H = mat(pal, False)
    V = mat(pal, True)
    def crop(src, x, y):
        t = Canvas(32, 32); t.im = src.im.crop((x, y, x + 32, y + 32)); t.px = t.im.load(); return t
    out = {
        'H_L': crop(H, 0, 0), 'H_R': crop(H, 32, 0),
        'V_T': crop(V, 0, 0), 'V_B': crop(V, 0, 32),
    }
    def var(name, top, left):
        t = crop(H if name[0] == 'H' else V, *({'H_L': (0, 0), 'H_R': (32, 0), 'V_T': (0, 0), 'V_B': (0, 32)}[name]))
        if top: darken(t, (0, 0, 31, 13))
        if left: darken(t, (0, 14 if top else 0, 11, 31))
        return t
    for n in ('H_L', 'H_R', 'V_T'):
        out[n + '_shT'] = var(n, True, False)
    for n in ('H_L', 'V_T', 'V_B'):
        out[n + '_shL'] = var(n, False, True)
    for n in ('H_L', 'V_T'):
        out[n + '_shTL'] = var(n, True, True)
    return out


PIECES = {
    'tatami_h_aged': lambda: mat('aged', False),
    'tatami_v_aged': lambda: mat('aged', True),
    'tatami_h_fresh': lambda: mat('fresh', False),
    'tatami_v_fresh': lambda: mat('fresh', True),
}

if __name__ == '__main__':
    import os, sys
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for k, f in PIECES.items():
        f().save(f'{out}/{k}.png')
    print('ok', list(PIECES))
