"""Pieces derived from LimeZu pixels (recolour / composite) -> WA asset licence applies."""
import json
from collections import deque
from PIL import Image
from pxlib import *

EXT = SP + '/wa-cache/lib/limezu-entities-julio.workadventu.re/modern-exterior/'


def _swing_tree():
    d = json.load(open(EXT + 'collection.json'))
    for it in d['collection']:
        if it['name'] == 'Swinging Tree':
            return Image.open(EXT + it['imagePath']).convert('RGBA')


def _remove_swing(im):
    px = im.load()
    W, H = im.size
    rope = {C('#c3ac90')[:3], C('#b99e86')[:3]}
    tire = {C('#565972')[:3], C('#46465e')[:3], C('#6c6e85')[:3], C('#3a3a50')[:3]}
    # rope: thin light line right of the trunk
    for y in range(H):
        for x in range(W):
            if px[x, y][3] and px[x, y][:3] in rope and x >= 120:
                px[x, y] = (0, 0, 0, 0)
    # tire: flood fill over tire colours from a seed found in the lower-right area
    seed = None
    for y in range(H - 1, 120, -1):
        for x in range(116, 145):
            if px[x, y][3] and px[x, y][:3] in {C('#565972')[:3], C('#6c6e85')[:3]}:
                seed = (x, y); break
        if seed: break
    if seed:
        q = deque([seed]); seen = {seed}
        while q:
            x, y = q.popleft()
            px[x, y] = (0, 0, 0, 0)
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < W and 0 <= ny < H and (nx, ny) not in seen and px[nx, ny][3] and px[nx, ny][:3] in tire and ny > 118:
                    seen.add((nx, ny)); q.append((nx, ny))
    # leftover rope stub + knot (identified by pixel inspection)
    for y in range(124, 128):
        px[125, y] = (0, 0, 0, 0)
    for y in range(134, 140):
        for x in (126, 127):
            px[x, y] = (0, 0, 0, 0)
    return im


GREENS = ['#14655a', '#17704b', '#268b49', '#21983d', '#2da233', '#49a92f']   # dark -> light


def _recolor(im, targets):
    px = im.load()
    mp = {C(g)[:3]: C(t) for g, t in zip(GREENS, targets)}
    for y in range(im.height):
        for x in range(im.width):
            q = px[x, y]
            if q[3] and q[:3] in mp:
                px[x, y] = mp[q[:3]]
    return im


def _petals(im, pts, col):
    px = im.load()
    for x, y in pts:
        if 0 <= x < im.width and 0 <= y < im.height and px[x, y][3] == 0:
            px[x, y] = C(col)


def sakura_tree():
    im = _remove_swing(_swing_tree())
    im = _recolor(im, ['#b95d72', '#d6779d', '#e88dad', '#eea5b8', '#f8c7cf', '#fde7ea'])
    _petals(im, [(150, 120), (163, 131), (141, 141), (171, 112), (25, 140), (40, 150), (60, 146), (156, 150)], '#f8c7cf')
    _petals(im, [(151, 120), (164, 131)], '#eea5b8')
    c = Canvas(*im.size); c.im = im; c.px = im.load()
    return c


def momiji_tree():
    im = _remove_swing(_swing_tree())
    im = _recolor(im, ['#a82b2d', '#cb2a2a', '#e63f38', '#fc5c46', '#ed931e', '#f2b22b'])
    c = Canvas(*im.size); c.im = im; c.px = im.load()
    return c


def genkan_step(wood=(1, 35), stone=(1, 49)):
    """floor tile: raised wooden floor (top 15px) -> step edge -> stone doma (composited from room-builder floors)"""
    rbim = Image.open(RB).convert('RGBA')
    wt = rbim.crop((wood[0] * 32, wood[1] * 32, wood[0] * 32 + 32, wood[1] * 32 + 32))
    st = rbim.crop((stone[0] * 32, stone[1] * 32, stone[0] * 32 + 32, stone[1] * 32 + 32))
    c = Canvas(32, 32)
    c.im.alpha_composite(st, (0, 0)); c.px = c.im.load()
    top = wt.crop((0, 0, 32, 15))
    c.im.alpha_composite(top, (0, 0)); c.px = c.im.load()
    # agari-kamachi: polished edge beam + riser
    c.hline(0, 31, 15, LW1)
    c.hline(0, 31, 16, LW2)
    c.hline(0, 31, 17, LW2)
    c.hline(0, 31, 18, LW3)
    c.hline(0, 31, 19, LW4)
    c.hline(0, 31, 20, DW3)
    c.hline(0, 31, 21, OUT)
    # soft shadow on the stone below the step (2 rows darker)
    px = c.px
    for y in (22, 23):
        for x in range(32):
            r, g, b, a = px[x, y]
            px[x, y] = (int(r * 0.86), int(g * 0.86), int(b * 0.86), a)
    return c


def _edge(c, side, y0):
    """vertical riser where the raised wood floor meets the sunken stone floor"""
    xs = (0, 1, 2) if side == 'L' else (31, 30, 29)
    for y in range(y0, 32):
        c.p(xs[0], y, DW3); c.p(xs[1], y, OUT)
        r, g, b, a = c.px[xs[2], y]
        c.px[xs[2], y] = (int(r * 0.86), int(g * 0.86), int(b * 0.86), a)


def genkan_tile(kind, side):
    if kind == 'step':
        c = genkan_step()
        _edge(c, side, 22)
    else:
        rbim = Image.open(RB).convert('RGBA')
        st = rbim.crop((1 * 32, 49 * 32, 1 * 32 + 32, 49 * 32 + 32))
        c = Canvas(32, 32); c.im.alpha_composite(st, (0, 0)); c.px = c.im.load()
        _edge(c, side, 0)
    return c


PIECES = {
    'sakura_tree': sakura_tree,
    'momiji_tree': momiji_tree,
    'genkan_step': genkan_step,
}

if __name__ == '__main__':
    import os, sys
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for k, f in PIECES.items():
        f().save(f'{out}/{k}.png')
    print('ok', list(PIECES))
