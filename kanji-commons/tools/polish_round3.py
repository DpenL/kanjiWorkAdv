#!/usr/bin/env python3
"""Third polish pass, after the independent image-only review of 28 Nov (scratchpad/roomqa2/report.md).
Idempotent: it writes exact values, so running it twice changes nothing more.

Fixes, by finding:
- Noren used as wall decoration read as doors -> painted fusuma (washitsu), shoji window (common room B).
- The practice entrance had no sign            -> its noren in the lobby reads 練|習, the washitsu's 和|室 (lobby_plaques.py).
- The scroll's only glyph read as "0"          -> the scroll shows 山 with a small red seal (entity image and kc-jp tiles).
- Offices hallway doors unlabelled             -> standing signs Ａ and Ｂ beside the two doors; the hallway's bottom mat moves to the exit.
- Gallery seats beside exhibits faced away     -> the five "seats" (museum book stands) become standing signs marked 展.
- Blank easel in common room B                 -> its standing sign at the stamp spot shows the room's seal kanji 談.
- Lobby: appliances parked in front of doors   -> the café's appliances move between and beside the doors; the stand by the desk goes.
- Seminar: two blank screens read as doors     -> rolled-up projector screens.
- Office A: a prop read as a pineapple         -> the coat rack goes.
- Team room: kitchenette floated off the wall  -> counter, coffee machine and cup move up to the wall.
- Practice room: gravel read as concrete       -> warmer, raked gravel with a stone edge.
"""
import json, os, subprocess, sys, uuid
from PIL import Image

K = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SP = os.path.dirname(K)
PUB = f"{K}/public/kc-jp-entities"
SRC = f"{K}/tilesets/kc-jp/entities"
IDX = json.load(open(os.path.join(SP, "tools/prefab_index.json")))
KC_COLL = {"url": "https://REPLACE-WITH-MAP-STORAGE-HOST/REPLACE-WITH-UPLOAD-DIR/kc-jp-entities/collection.json", "type": "file"}
LMI = "LimeZu Modern Interior"
INK = (58, 58, 80, 255)
SHU = (178, 58, 38, 255)
log = []


# ---------------------------------------------------------------- collection items
def image_path(pid):
    if pid.startswith("KC Japanese:"):
        coll = json.load(open(f"{PUB}/collection.json", encoding="utf-8"))["collection"]
        item = next(x for x in coll if x["id"] == pid)
        return f"{PUB}/{item['imagePath']}"
    return IDX[pid]


def vis(pid):
    return Image.open(image_path(pid)).convert("RGBA").getbbox()


def add_item(name, color, image, like):
    """Add a KC Japanese collection item that copies the settings of an existing one."""
    p = f"{PUB}/collection.json"
    c = json.load(open(p, encoding="utf-8"))
    pid = f"KC Japanese:{name}:{color}:Down"
    if not any(x["id"] == pid for x in c["collection"]):
        base = next(x for x in c["collection"] if x["id"] == like)
        item = dict(base, id=pid, color=color, imagePath=image)
        c["collection"].append(item)
        json.dump(c, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return pid


def standing_sign(glyph, out):
    for d in (SRC, PUB):
        subprocess.run([sys.executable, "-I", f"{K}/tools/kanban_text.py", "--text", glyph, "--blank", f"{SRC}/standing_kanban.png",
                        "--out", f"{d}/{out}"], check=True, capture_output=True)


SIGN = "KC Japanese:Standing Kanban:#D9A16A:Down"
signs = {}
for glyph, color, fname in (("展", "#C9915A", "standing_kanban_ten.png"), ("談", "#B9814A", "standing_kanban_dan.png"),
                            ("Ａ", "#A9713A", "standing_kanban_a.png"), ("Ｂ", "#99612A", "standing_kanban_b.png")):
    standing_sign(glyph, fname)
    signs[glyph] = add_item("Standing Kanban", color, fname, SIGN)


# ---------------------------------------------------------------- the scroll: 山 and a seal
def scroll_image(im):
    """Paint over the circle on the scroll's paper (x 13-20, y 22-41) and write 山 with a small red seal."""
    im = im.copy()
    paper = (242, 239, 228, 255)
    for y in range(22, 42):
        for x in range(13, 21):
            im.putpixel((x, y), paper)
    yama = ["..##..", "..##..", "#.##.#", "#.##.#", "#.##.#", "#.##.#", "######"]
    for dy, row in enumerate(yama):
        for dx, ch in enumerate(row):
            if ch == "#":
                im.putpixel((14 + dx, 27 + dy), INK)
    for x, y in ((18, 37), (19, 37), (18, 38), (19, 38)):
        im.putpixel((x, y), SHU)
    return im


orig = f"{SRC}/kakejiku_enso_ring.png"
if not os.path.exists(orig):
    Image.open(f"{SRC}/kakejiku_enso.png").save(orig)
ring = Image.open(orig).convert("RGBA")
new = scroll_image(ring)
for d in (SRC, PUB):
    new.save(f"{d}/kakejiku_enso.png")
# the same scroll as two tiles in the kc-jp tileset
ts_path = f"{K}/tilesets/kc-jp/kc-jp.png"
ts = Image.open(ts_path).convert("RGBA")
cols = ts.width // 32
top, bottom = ring.crop((0, 0, 32, 32)).tobytes(), ring.crop((0, 32, 32, 64)).tobytes()
n = 0
for i in range(cols * (ts.height // 32)):
    box = ((i % cols) * 32, (i // cols) * 32, (i % cols) * 32 + 32, (i // cols) * 32 + 32)
    t = ts.crop(box).tobytes()
    if t == top:
        ts.paste(new.crop((0, 0, 32, 32)), box[:2]); n += 1
    elif t == bottom:
        ts.paste(new.crop((0, 32, 32, 64)), box[:2]); n += 1
ts.save(ts_path)
log.append(("kc-jp", "scroll tiles repainted", n))


# ---------------------------------------------------------------- entity helpers
def load(r):
    return json.load(open(f"{K}/maps/{r}/{r}.wam", encoding="utf-8"))


def save(r, w):
    json.dump(w, open(f"{K}/maps/{r}/{r}.wam", "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def ensure_kc(w):
    if not any("kc-jp-entities" in c["url"] for c in w["entityCollections"]):
        w["entityCollections"].append(dict(KC_COLL))


def swap(w, old, new, align="bottom", where=None):
    ox0, oy0, ox1, oy1 = vis(old)
    nx0, ny0, nx1, ny1 = vis(new)
    n = 0
    for e in w["entities"].values():
        if e["prefabRef"]["id"] != old or (where and not where(e)):
            continue
        cx = e["x"] + (ox0 + ox1) / 2
        e["y"] = round(e["y"] + (oy1 - ny1 if align == "bottom" else oy0 - ny0))
        e["x"] = round(cx - (nx0 + nx1) / 2)
        e["prefabRef"] = {"id": new, "collectionName": new.split(":")[0]}
        n += 1
    if new.startswith("KC Japanese") and n:
        ensure_kc(w)
    return n


def remove(w, pid, where=None):
    keys = [k for k, e in w["entities"].items() if e["prefabRef"]["id"] == pid and (not where or where(e))]
    for k in keys:
        del w["entities"][k]
    return len(keys)


def add(w, pid, x, y):
    if any(e["prefabRef"]["id"] == pid and e["x"] == x and e["y"] == y for e in w["entities"].values()):
        return 0
    tmpl = next(iter(w["entities"].values()))
    e = {k: v for k, v in tmpl.items() if k not in ("name",)}
    e.update(prefabRef={"id": pid, "collectionName": pid.split(":")[0]}, x=x, y=y, properties=[])
    if "id" in e:
        e["id"] = str(uuid.uuid4())
    w["entities"][str(uuid.uuid4())] = e
    if pid.startswith("KC Japanese"):
        ensure_kc(w)
    return 1


def move(w, pid, at, to):
    n = 0
    for e in w["entities"].values():
        if e["prefabRef"]["id"] == pid and (e["x"], e["y"]) == at:
            e["x"], e["y"] = to
            n += 1
    return n


# ---------------------------------------------------------------- rooms
w = load("lobby")
log.append(("lobby", "stand by the desk removed", remove(w, f"{LMI}:Museum Book Stand:#D0BE9C:Down", where=lambda e: (e["x"], e["y"]) == (320, 256))))
log.append(("lobby", "cake displays between doors", move(w, f"{LMI}:Cake Display (Small):#B68E79:Down", (896, 184), (928, 184))
            + move(w, f"{LMI}:Cake Display (Small):#D8696B:Down", (928, 184), (960, 184))))
log.append(("lobby", "water cooler and coffee beside the gallery door", move(w, "LimeZu Modern Office:Water Cooler:#6C6E85:Down", (800, 216), (1024, 216))
            + move(w, "LimeZu Modern Office:Coffee Machine On Table:#D0BE9C:Down", (832, 192), (1052, 192))))
save("lobby", w)

w = load("washitsu")
log.append(("washitsu", "noren on the wall -> painted fusuma", swap(w, "KC Japanese:Noren Doorway:#416095:Down", "KC Japanese:Fusuma Wall:#B8ADA2:Down", align="top")))
save("washitsu", w)

w = load("common-jp")
log.append(("common-jp", "standing sign at the stamp spot shows 談", swap(w, SIGN, signs["談"], where=lambda e: (e["x"], e["y"]) == (433, 381))))
save("common-jp", w)

w = load("gallery")
log.append(("gallery", "stands by the exhibits -> signs marked 展", swap(w, f"{LMI}:Museum Book Stand:#D0BE9C:Down", signs["展"])))
save("gallery", w)

w = load("offices")
log.append(("offices", "andon -> sign Ｂ", swap(w, "KC Japanese:Andon Lamp:#FFE57B:Down", signs["Ｂ"], where=lambda e: (e["x"], e["y"]) == (384, 32))))
log.append(("offices", "sign Ａ", add(w, signs["Ａ"], 96, 32)))
log.append(("offices", "bottom mat at the exit", move(w, f"{LMI}:Bedroom Carpet 2x1:#C78C59:Down", (224, 160), (224, 192))))
save("offices", w)

w = load("seminar")
log.append(("seminar", "screens rolled up", swap(w, f"{LMI}:Screen Projector (Open):#D8D0E0:Down", f"{LMI}:Screen Projector (Close):#D8D0E0:Down", align="top")))
save("seminar", w)

w = load("office-studio")
log.append(("office-studio", "coat rack removed", remove(w, f"{LMI}:Cloth Rack (Stand):#8B8BAB:Down")))
save("office-studio", w)

w = load("team-room")
log.append(("team-room", "kitchenette to the wall", move(w, f"{LMI}:Kitchen Table:#E0B870:Down", (640, 96), (640, 83))
            + move(w, f"{LMI}:Coffee machine:#82829E:Down", (640, 64), (640, 51))
            + move(w, f"{LMI}:Coffee cup:#A0A0B5:Down", (712, 100), (712, 87))))
save("team-room", w)

# ---------------------------------------------------------------- tiles
# Common room B: the noren behind the kitchen counter becomes a second shoji window (tiles copied from the window beside it).
p = f"{K}/maps/common-jp/common-jp.tmj"
m = json.load(open(p))
W = m["width"]
L = next(l for l in m["layers"] if l["name"] == "walls-jp")["data"]
n = 0
for y in (1, 2):
    for dx in (0, 1):
        src = L[y * W + 5 + dx]
        if L[y * W + 2 + dx] != src:
            L[y * W + 2 + dx] = src
            n += 1
json.dump(m, open(p, "w"))
log.append(("common-jp", "noren behind the counter -> shoji window", n))

# Practice room: warmer raked gravel with a stone edge, as tiles in practice-frame.png (gravel is floor tile 11181).
p = f"{K}/maps/practice/practice.tmj"
m = json.load(open(p))
W = m["width"]
fr = next(t for t in m["tilesets"] if t["name"] == "practice-frame")
sheet = Image.open(f"{K}/maps/practice/practice-frame.png").convert("RGBA")
wf = next(t for t in m["tilesets"] if t["name"] == "walls_floor_tileset")
wim = Image.open(os.path.join(K, "maps/practice", wf["image"])).convert("RGBA")
GRAVEL = 11181
i = GRAVEL - wf["firstgid"]
g = wim.crop(((i % wf["columns"]) * 32, (i // wf["columns"]) * 32, (i % wf["columns"]) * 32 + 32, (i // wf["columns"]) * 32 + 32))


def warm(px):
    r, gg, b, a = px
    return (min(255, r + 18), min(255, gg + 10), max(0, b - 6), a)


base = Image.new("RGBA", (32, 32))
for y in range(32):
    for x in range(32):
        base.putpixel((x, y), warm(g.getpixel((x, y))))
light = (206, 196, 178, 255)
shade = (150, 140, 124, 255)
for y in (3, 11, 19, 27):                      # rake lines: a light ridge over a soft shadow
    for x in range(32):
        base.putpixel((x, y), light)
        base.putpixel((x, (y + 1) % 32), shade)
EDGE, EDGE_D = (176, 160, 136, 255), (120, 108, 92, 255)


def edged(sides):
    t = base.copy()
    for s in sides:
        for k in range(32):
            for d, col in ((0, EDGE_D), (1, EDGE), (2, EDGE)):
                xy = {"T": (k, d), "B": (k, 31 - d), "L": (d, k), "R": (31 - d, k)}[s]
                t.putpixel(xy, col)
    return t


variants = {"": None, "T": None, "B": None, "L": None, "R": None, "TL": None, "TR": None, "BL": None, "BR": None}
tiles = [sheet.crop((k * 32, 0, k * 32 + 32, 32)) for k in range(3)] + [edged(v) for v in variants]
out = Image.new("RGBA", (32 * len(tiles), 32))
for k, t in enumerate(tiles):
    out.paste(t, (k * 32, 0))
out.save(f"{K}/maps/practice/practice-frame.png")
fr.update(columns=len(tiles), tilecount=len(tiles), imagewidth=32 * len(tiles))
vid = {v: fr["firstgid"] + 3 + k for k, v in enumerate(variants)}
fl = next(l for l in m["layers"] if l["name"] == "floor")["data"]
cells = [(x, y) for y in range(m["height"]) for x in range(W) if (fl[y * W + x] & 0x0FFFFFFF) in (GRAVEL, *vid.values())]
xs, ys = [c[0] for c in cells], [c[1] for c in cells]
n = 0
for x, y in cells:
    side = ("T" if y == min(ys) else "B" if y == max(ys) else "") + ("L" if x == min(xs) else "R" if x == max(xs) else "")
    fl[y * W + x] = vid[side]
    n += 1
json.dump(m, open(p, "w"))
log.append(("practice", "raked gravel tiles", n))

for entry in log:
    print(entry)
