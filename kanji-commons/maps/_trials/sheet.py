"""sheet.py OUT SCALE BG REGEX [REGEX...] -- contact sheet of LimeZu + kc-jp entities on a flat background (my QA only)."""
import sys, re, json, os
from PIL import Image, ImageDraw, ImageFont
K = "/tmp/claude-0/-home-user-KanKyouKen/c7ffb529-6d00-5a67-943b-eb0431a6c49a/scratchpad/kc-world"
sys.path.insert(0, K + "/tools")
import kckit as kc
out, scale, bg = sys.argv[1], int(sys.argv[2]), sys.argv[3]
bgc = tuple(int(bg.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
cat = kc.catalog()
items = []
for pat in sys.argv[4:]:
    rx = re.compile(pat, re.I)
    its = [it for it in cat.items.values() if it["limezu"] and rx.search(it["name"])]
    its.sort(key=lambda i: (i["name"], i["direction"], i["color"]))
    items += its
    # kc-jp
    c = json.load(open(K + "/public/kc-jp-entities/collection.json"))
    for it in c["collection"]:
        if rx.search(it["name"]):
            items.append(dict(name=it["name"], color=it["color"], direction=it["direction"], collection="KC Japanese",
                              image=K + "/public/kc-jp-entities/" + it["imagePath"], depthOffset=it.get("depthOffset", 0),
                              collisionGrid=it.get("collisionGrid")))
f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 10)
cells = [(it, Image.open(it["image"]).convert("RGBA")) for it in items]
cw = max(max(im.width for _, im in cells) * scale + 8, 118)
cols = max(1, min(10, 1200 // cw))
rows = [cells[i:i + cols] for i in range(0, len(cells), cols)]
hs = [max(im.height for _, im in r) * scale + 44 for r in rows]
sheet = Image.new("RGB", (cw * cols, sum(hs)), bgc)
d = ImageDraw.Draw(sheet)
y = 0
for r, h in zip(rows, hs):
    for j, (it, im) in enumerate(r):
        big = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
        sheet.paste(big, (j * cw + 4, y + 40), big)
        d.rectangle([j * cw, y, j * cw + cw - 2, y + 38], fill=(30, 30, 30))
        d.text((j * cw + 3, y + 1), it["name"][:20], font=f, fill=(255, 255, 0))
        d.text((j * cw + 3, y + 13), f"{it['color']} {it['direction'][0]} {im.width}x{im.height}", font=f, fill=(200, 255, 200))
        bb = im.getbbox()
        d.text((j * cw + 3, y + 25), f"bb{bb} d{it['depthOffset']} {'cg' if it['collisionGrid'] else ''}", font=f, fill=(180, 180, 255))
    y += h
sheet.save(out)
print(out, sheet.size, len(cells))
