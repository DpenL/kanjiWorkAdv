"""Preview scenes: real LimeZu room-builder wall + floor, with sprites placed on top."""
from PIL import Image, ImageDraw, ImageFont
from pxlib import RB

_RB = None


def rb():
    global _RB
    if _RB is None:
        _RB = Image.open(RB).convert('RGBA')
    return _RB


def tile(tx, ty):
    return rb().crop((tx * 32, ty * 32, tx * 32 + 32, ty * 32 + 32))


WALLS = {  # name: (upper face tile, lower face tile)
    'cream': ((16, 12), (16, 13)),
    'woodpale': ((36, 12), (36, 13)),
    'beige': ((5, 36), (5, 37)),
    'khaki': ((5, 48), (5, 49)),
    'grey': ((5, 46), (5, 47)),
    'woodwarm': ((5, 52), (5, 53)),
    'wooddark': ((5, 54), (5, 55)),
    'earth': ((16, 50), (16, 51)),
}
FLOORS = {  # name: (top-shadow tile, plain tile)
    'plank': ((1, 34), (1, 35)),
    'beige': ((1, 42), (1, 43)),
    'stone': ((1, 48), (1, 49)),
    'darkwood': ((13, 54), (13, 55)),
    'woodmid': ((32, 13), (32, 14)),
    'straw': ((20, 54), (20, 55)),
}


def backdrop(w, h, wall='cream', floor='plank', floor_tiles=None):
    """w x h tiles; rows 0 cap, 1-2 wall face, 3.. floor"""
    im = Image.new('RGBA', (w * 32, h * 32), (30, 30, 46, 255))
    up, lo = WALLS[wall]
    for x in range(w):
        im.alpha_composite(tile(25, 30), (x * 32, 0))
        im.alpha_composite(tile(*up), (x * 32, 32))
        im.alpha_composite(tile(*lo), (x * 32, 64))
        for y in range(3, h):
            if floor_tiles and (x, y) in floor_tiles:
                im.alpha_composite(floor_tiles[(x, y)], (x * 32, y * 32))
                continue
            sh, pl = FLOORS[floor]
            im.alpha_composite(tile(*(sh if y == 3 else pl)), (x * 32, y * 32))
    return im


def place(im, sprite, x, y):
    im.alpha_composite(sprite, (x, y))


def zoom(im, s):
    return im.resize((im.width * s, im.height * s), Image.NEAREST)


def label(im, text, size=14):
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', size)
    out = Image.new('RGBA', (im.width, im.height + size + 8), (236, 232, 224, 255))
    out.alpha_composite(im, (0, 0))
    ImageDraw.Draw(out).text((4, im.height + 3), text, font=f, fill=(30, 30, 40, 255))
    return out
