#!/usr/bin/env python3
"""Fourth polish pass: details of the Japanese rooms from the independent review of 28 Nov.
Idempotent: it writes exact values. Tatami layouts are handled by tools/tatami_layout.py.

- Slate-blue low tables among warm wood -> the wooden variant (practice room, common room B).
- Slippers beside the doorway, or far from the step -> in front of the doorway, at the step.
- A zaisu that faced away from a small chest -> removed (common room B).
- Zaisu hanging off the tatami edge -> moved onto the mat (office B, gallery study).
- A bonsai on the back edge of the shoe cabinet -> onto the cabinet's top (washitsu).
- Two identical 山 scrolls on one wall -> the one outside the alcove shows 川 (practice room).
"""
import json, os
from PIL import Image

K = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LMI = "LimeZu Modern Interior"
INK, SHU, PAPER = (58, 58, 80, 255), (178, 58, 38, 255), (242, 239, 228, 255)
log = []


def load(r):
    return json.load(open(f"{K}/maps/{r}/{r}.wam", encoding="utf-8"))


def save(r, w):
    json.dump(w, open(f"{K}/maps/{r}/{r}.wam", "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def setpos(w, pid, at, to=None, new_id=None, delete=False):
    """Move, recolour or delete the entity of prefab pid at position at (or already at to)."""
    for k, e in list(w["entities"].items()):
        if e["prefabRef"]["id"] in (pid, new_id) and (e["x"], e["y"]) in (at, to):
            if delete:
                del w["entities"][k]
                return 1
            if to:
                e["x"], e["y"] = to
            if new_id:
                e["prefabRef"] = {"id": new_id, "collectionName": new_id.split(":")[0]}
            return 1
    return 0


SLATE, WOOD = f"{LMI}:Japanese Wood Table:#676980:Down", f"{LMI}:Japanese Wood Table:#AF6349:Down"

w = load("practice")
log.append(("practice", "writing desk in wood", setpos(w, SLATE, (128, 352), new_id=WOOD)))
log.append(("practice", "slippers at the step", setpos(w, f"{LMI}:Japanese Slipper:#AB9078:Down", (320, 352), (320, 376))
            + setpos(w, f"{LMI}:Japanese Slipper:#74AABF:Down", (352, 352), (352, 376))))
save("practice", w)

w = load("common-jp")
log.append(("common-jp", "low table in wood", setpos(w, SLATE, (544, 336), new_id=WOOD)))
log.append(("common-jp", "zaisu by the chest removed", setpos(w, f"{LMI}:Japanese Chair:#529760:Down", (64, 306), delete=True)))
log.append(("common-jp", "slippers in front of the doorway", setpos(w, f"{LMI}:Japanese Slipper:#AB9078:Down", (448, 452), (368, 452))))
save("common-jp", w)

w = load("office-jp")
log.append(("office-jp", "zaisu onto the tatami", setpos(w, f"{LMI}:Japanese Chair:#529760:Up", (272, 206), (272, 200))))
log.append(("office-jp", "slippers in front of the doorway", setpos(w, f"{LMI}:Japanese Slipper:#AB9078:Down", (132, 292), (176, 292))))
save("office-jp", w)

w = load("washitsu")
log.append(("washitsu", "bonsai onto the cabinet top", setpos(w, f"{LMI}:Bonsai Potted Plant:#000000:Down", (272, 225), (272, 232))))
save("washitsu", w)

w = load("gallery")
log.append(("gallery", "zaisu onto the tatami", setpos(w, f"{LMI}:Japanese Chair:#529760:Up", (304, 560), (304, 552))
            + setpos(w, f"{LMI}:Japanese Chair:#529760:Up", (432, 560), (432, 552))))
save("gallery", w)

# Practice room: the scroll outside the alcove shows 川, as two tiles in practice-frame.png.
ring = Image.open(f"{K}/tilesets/kc-jp/entities/kakejiku_enso_ring.png").convert("RGBA")
kawa = ring.copy()
for y in range(22, 42):
    for x in range(13, 21):
        kawa.putpixel((x, y), PAPER)
strokes = [(14, y) for y in range(27, 32)] + [(13, 32), (13, 33)] + [(16, y) for y in range(28, 33)] + [(19, y) for y in range(27, 35)]
for xy in strokes:
    kawa.putpixel(xy, INK)
for xy in ((14, 37), (15, 37), (14, 38), (15, 38)):
    kawa.putpixel(xy, SHU)
p = f"{K}/maps/practice/practice.tmj"
m = json.load(open(p))
W = m["width"]
fr = next(t for t in m["tilesets"] if t["name"] == "practice-frame")
sheet = Image.open(f"{K}/maps/practice/practice-frame.png").convert("RGBA")
n_old = sheet.width // 32
KAWA_AT = 12                                   # tiles 0-2 frame, 3-11 gravel, 12-13 the 川 scroll
if n_old < KAWA_AT + 2:
    grown = Image.new("RGBA", ((KAWA_AT + 2) * 32, 32))
    grown.paste(sheet, (0, 0))
    sheet = grown
sheet.paste(kawa.crop((0, 0, 32, 32)), (KAWA_AT * 32, 0))
sheet.paste(kawa.crop((0, 32, 32, 64)), ((KAWA_AT + 1) * 32, 0))
sheet.save(f"{K}/maps/practice/practice-frame.png")
fr.update(columns=sheet.width // 32, tilecount=sheet.width // 32, imagewidth=sheet.width)
kc = next(t for t in m["tilesets"] if t["name"] == "kc-jp")
kcim = Image.open(f"{K}/tilesets/kc-jp/kc-jp.png").convert("RGBA")
cols = kc["columns"]
scroll = Image.open(f"{K}/tilesets/kc-jp/entities/kakejiku_enso.png").convert("RGBA")
top_b, bot_b = scroll.crop((0, 0, 32, 32)).tobytes(), scroll.crop((0, 32, 32, 64)).tobytes()


def kc_tile(g):
    i = g - kc["firstgid"]
    return kcim.crop(((i % cols) * 32, (i // cols) * 32, (i % cols) * 32 + 32, (i // cols) * 32 + 32)).tobytes()


found = []
for layer in m["layers"]:
    if layer["type"] != "tilelayer":
        continue
    d = layer["data"]
    for i, g in enumerate(d):
        b = g & 0x0FFFFFFF
        if kc["firstgid"] <= b < kc["firstgid"] + kc["tilecount"] and kc_tile(b) == top_b:
            found.append((layer["name"], i % W, i // W))
# the alcove scroll stays 山; the scroll furthest from the alcove's ikebana (leftmost) becomes 川
n = 0
if len(found) >= 2:
    lname, x, y = min(found, key=lambda f: f[1])
    d = next(l for l in m["layers"] if l["name"] == lname)["data"]
    d[y * W + x] = fr["firstgid"] + KAWA_AT
    d[(y + 1) * W + x] = fr["firstgid"] + KAWA_AT + 1
    n = 1
json.dump(m, open(p, "w"))
log.append(("practice", f"川 scroll as tiles (scrolls found: {[(f[1], f[2]) for f in found]})", n))
# In the practice room the scroll outside the alcove is an editor object, so 川 is also a collection item.
PUB, SRC = f"{K}/public/kc-jp-entities", f"{K}/tilesets/kc-jp/entities"
for d in (SRC, PUB):
    kawa.save(f"{d}/kakejiku_kawa.png")
cp = f"{PUB}/collection.json"
c = json.load(open(cp, encoding="utf-8"))
KAWA_ID = "KC Japanese:Hanging Scroll:#3A3A50:Down"
if not any(x["id"] == KAWA_ID for x in c["collection"]):
    base = next(x for x in c["collection"] if x["id"] == "KC Japanese:Enso Scroll:#566279:Down")
    c["collection"].append(dict(base, id=KAWA_ID, name="Hanging Scroll", color="#3A3A50", imagePath="kakejiku_kawa.png"))
    json.dump(c, open(cp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
w = load("practice")
n = 0
for e in w["entities"].values():
    if e["prefabRef"]["id"] in ("KC Japanese:Enso Scroll:#566279:Down", KAWA_ID) and e["x"] < 420:
        e["prefabRef"] = {"id": KAWA_ID, "collectionName": "KC Japanese"}
        n += 1
save("practice", w)
log.append(("practice", "川 scroll as an editor object", n))

for entry in log:
    print(entry)
