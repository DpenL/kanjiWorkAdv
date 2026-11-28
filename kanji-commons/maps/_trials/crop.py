"""crop.py IMG OUT x0 y0 x1 y1 (tiles, floats ok) [scale=2]  -- nearest-neighbour crop for eye checks.
crop.py --side OUT scale IMG_A IMG_B [x0 y0 x1 y1]            -- two renders side by side (before | after)."""
import sys
from PIL import Image


def crop(path, x0, y0, x1, y1, s):
    im = Image.open(path).convert("RGBA")
    c = im.crop((int(x0 * 32), int(y0 * 32), int(x1 * 32), int(y1 * 32)))
    return c.resize((c.width * s, c.height * s), Image.NEAREST)


if sys.argv[1] == "--side":
    out, s = sys.argv[2], int(sys.argv[3])
    a, b = sys.argv[4], sys.argv[5]
    if len(sys.argv) > 6:
        r = list(map(float, sys.argv[6:10]))
    else:
        w, h = Image.open(a).size
        r = [0, 0, w / 32, h / 32]
    ia, ib = crop(a, *r, s), crop(b, *r, s)
    gap = 12
    c = Image.new("RGBA", (ia.width + ib.width + gap, max(ia.height, ib.height)), (255, 0, 255, 255))
    c.paste(ia, (0, 0))
    c.paste(ib, (ia.width + gap, 0))
    c.save(out)
    print(out, c.size)
else:
    img, out = sys.argv[1], sys.argv[2]
    x0, y0, x1, y1 = map(float, sys.argv[3:7])
    s = int(sys.argv[7]) if len(sys.argv) > 7 else 2
    c = crop(img, x0, y0, x1, y1, s)
    c.save(out)
    print(out, c.size)
