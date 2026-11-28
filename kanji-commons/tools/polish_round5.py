#!/usr/bin/env python3
"""Fifth polish pass, after the Japanese-interior review of 28 Nov (scratchpad/jpqa). Idempotent.

- Plain white chochin flanking the practice alcove read as mourning lanterns -> removed.
- One 山 scroll everywhere, two of them outside an alcove -> one glyph per room (washitsu 山, practice 一,
  common room B 川, library 月), the scrolls outside an alcove removed; signature and seal at the lower left.
- A wooden plaque reading ビデオ (practice) -> removed; the camera sign marks the spot.
- "和室" inside the washitsu -> a framed calligraphy plaque 一字千金; the potted bamboo (a cliché) goes.
- The tall lectern in the practice room read as a chapel stand -> a standing sign marked 習 at the stamp spot.
- Practice garden: potted plants on the gravel -> a stone lantern and a tsukubai; three of five floor lamps go;
  the gravel becomes pale raked sand.
- Shoji paper had the colour of the empty map -> warm washi.
- Fusuma handles sat at the meeting edges -> moved out, a hand's width from the outer edges.
- 漢 on the 漢字 plaque had a stray stroke -> removed.
"""
import json, os, subprocess, sys, uuid
from PIL import Image

K = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUB, SRC = f"{K}/public/kc-jp-entities", f"{K}/tilesets/kc-jp/entities"
KCJP = f"{K}/tilesets/kc-jp/kc-jp.png"
LMI = "LimeZu Modern Interior"
INK, SHU, GREY, PAPER = (58, 58, 80, 255), (178, 58, 38, 255), (130, 130, 142, 255), (242, 239, 228, 255)
WASHI = (240, 234, 216, 255)
log = []


def tiles_of(im):
    return [im.crop((x, y, x + 32, y + 32)) for y in range(0, im.height, 32) for x in range(0, im.width, 32)]


def kc_replace(pairs):
    """In kc-jp.png, replace every tile equal to an old tile by its new version. pairs: [(old, new)]."""
    ts = Image.open(KCJP).convert("RGBA")
    cols, n = ts.width // 32, 0
    lut = {o.tobytes(): nw for o, nw in pairs if o.tobytes() != nw.tobytes()}
    for i in range(cols * (ts.height // 32)):
        box = ((i % cols) * 32, (i // cols) * 32)
        t = ts.crop(box + (box[0] + 32, box[1] + 32)).tobytes()
        if t in lut:
            ts.paste(lut[t], box)
            n += 1
    ts.save(KCJP)
    return n


def kc_find(images):
    """gids-relative indices of kc-jp tiles equal to any 32 px tile of the given images."""
    ts = Image.open(KCJP).convert("RGBA")
    cols = ts.width // 32
    want = {t.tobytes() for im in images for t in tiles_of(im) if t.getbbox()}
    return {i for i in range(cols * (ts.height // 32))
            if ts.crop(((i % cols) * 32, (i // cols) * 32, (i % cols) * 32 + 32, (i // cols) * 32 + 32)).tobytes() in want}


# ---------------------------------------------------------------- scrolls, one glyph per room
GLYPHS = {
    "yama": ["..##..", "..##..", "#.##.#", "#.##.#", "#.##.#", "#.##.#", "######"],
    "kawa": [".#...#", ".#.#.#", ".#.#.#", ".#.#.#", ".#.#.#", "#..#.#", "#....#", ".....#"],
    "ichi": ["######", "#...##"],
    "tsuki": [".#####", ".#...#", ".#####", ".#...#", ".#####", ".#...#", "#....#", "#...##"],
}
TOP = {"yama": 27, "kawa": 27, "ichi": 30, "tsuki": 26}
ring = Image.open(f"{SRC}/kakejiku_enso_ring.png").convert("RGBA")


def scroll(name):
    im = ring.copy()
    for y in range(22, 42):
        for x in range(13, 21):
            im.putpixel((x, y), PAPER)
    for dy, row in enumerate(GLYPHS[name]):
        for dx, ch in enumerate(row):
            if ch == "#":
                im.putpixel((14 + dx, TOP[name] + dy), INK)
    for xy in ((14, 36), (14, 37)):                       # signature, then the seal, at the lower left
        im.putpixel(xy, GREY)
    for xy in ((14, 39), (15, 39), (14, 40), (15, 40)):
        im.putpixel(xy, SHU)
    return im


old_yama = Image.open(f"{SRC}/kakejiku_enso.png").convert("RGBA")
new = {n: scroll(n) for n in GLYPHS}
for d in (SRC, PUB):
    new["yama"].save(f"{d}/kakejiku_enso.png")
    new["kawa"].save(f"{d}/kakejiku_kawa.png")
    new["tsuki"].save(f"{d}/kakejiku_tsuki.png")
log.append(("kc-jp", "山 scroll tiles redrawn", kc_replace(list(zip(tiles_of(old_yama), tiles_of(new["yama"]))))))


def add_item(name, color, image, like):
    p = f"{PUB}/collection.json"
    c = json.load(open(p, encoding="utf-8"))
    pid = f"KC Japanese:{name}:{color}:Down"
    if not any(x["id"] == pid for x in c["collection"]):
        base = next(x for x in c["collection"] if x["id"] == like)
        c["collection"].append(dict(base, id=pid, name=name, color=color, imagePath=image))
        json.dump(c, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return pid


ENSO = "KC Japanese:Enso Scroll:#566279:Down"
KAWA = add_item("Hanging Scroll", "#3A3A50", "kakejiku_kawa.png", ENSO)
TSUKI = add_item("Hanging Scroll", "#4A4A60", "kakejiku_tsuki.png", ENSO)


# ---------------------------------------------------------------- helpers
def load(r):
    return json.load(open(f"{K}/maps/{r}/{r}.wam", encoding="utf-8"))


def save(r, w):
    json.dump(w, open(f"{K}/maps/{r}/{r}.wam", "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def ents(w, pid, at=None):
    return [(k, e) for k, e in w["entities"].items() if e["prefabRef"]["id"] == pid and (at is None or (e["x"], e["y"]) == at)]


def recolour(w, pid, at, new_id, dx=0, dy=0):
    n = 0
    for _, e in ents(w, pid, at):
        e["prefabRef"] = {"id": new_id, "collectionName": new_id.split(":")[0]}
        e["x"] += dx
        e["y"] += dy
        n += 1
    return n


def delete(w, pid, at=None):
    ks = [k for k, _ in ents(w, pid, at)]
    for k in ks:
        del w["entities"][k]
    return len(ks)


def add(w, pid, x, y):
    if ents(w, pid, (x, y)):
        return 0
    tmpl = next(iter(w["entities"].values()))
    e = {k: v for k, v in tmpl.items() if k != "name"}
    e.update(prefabRef={"id": pid, "collectionName": pid.split(":")[0]}, x=x, y=y, properties=[])
    if "id" in e:
        e["id"] = str(uuid.uuid4())
    w["entities"][str(uuid.uuid4())] = e
    return 1


def tmj(r):
    p = f"{K}/maps/{r}/{r}.tmj"
    return p, json.load(open(p))


# ---------------------------------------------------------------- practice room
p, m = tmj("practice")
W = m["width"]
kc = next(t for t in m["tilesets"] if t["name"] == "kc-jp")
fr = next(t for t in m["tilesets"] if t["name"] == "practice-frame")
lantern = kc_find([Image.open(f"{SRC}/chochin_white.png").convert("RGBA")])
video_ts = next((t for t in m["tilesets"] if t["name"] == "kc-kanban-video"), None)
cleared = video = 0
for layer in m["layers"]:
    if layer["type"] != "tilelayer":
        continue
    d = layer["data"]
    for i, g in enumerate(d):
        b = g & 0x0FFFFFFF
        if kc["firstgid"] <= b < kc["firstgid"] + kc["tilecount"] and (b - kc["firstgid"]) in lantern:
            d[i] = 0
            cleared += 1
        elif video_ts and video_ts["firstgid"] <= b < video_ts["firstgid"] + video_ts["tilecount"]:
            d[i] = 0
            video += 1
# the alcove scroll (山 tiles at column 15) shows 一; tiles 12-13 of practice-frame.png
sheet = Image.open(f"{K}/maps/practice/practice-frame.png").convert("RGBA")
sheet.paste(new["ichi"].crop((0, 0, 32, 32)), (12 * 32, 0))
sheet.paste(new["ichi"].crop((0, 32, 32, 64)), (13 * 32, 0))
# pale raked sand on the gravel tiles (3-11): keep the stone edge, turn the rest into sand with rake lines
for t in range(3, 12):
    for y in range(32):
        for x in range(32):
            px = sheet.getpixel((t * 32 + x, y))
            if px[:3] in ((176, 160, 136), (120, 108, 92)):
                continue                                   # the stone edge
            sheet.putpixel((t * 32 + x, y), (200, 195, 184, 255) if y in (3, 11, 19, 27) else (220, 216, 206, 255))
sheet.save(f"{K}/maps/practice/practice-frame.png")
yama_idx = kc_find([new["yama"]])
alcove = 0
for layer in m["layers"]:
    if layer["type"] != "tilelayer":
        continue
    d = layer["data"]
    for y in range(m["height"] - 1):
        b = d[y * W + 15] & 0x0FFFFFFF
        if kc["firstgid"] <= b < kc["firstgid"] + kc["tilecount"] and (b - kc["firstgid"]) in yama_idx:
            d[y * W + 15], d[(y + 1) * W + 15] = fr["firstgid"] + 12, fr["firstgid"] + 13
            alcove += 1
            break
json.dump(m, open(p, "w"))
log.append(("practice", "white chochin tiles removed", cleared))
log.append(("practice", "ビデオ plaque tiles removed", video))
log.append(("practice", "alcove scroll shows 一", alcove))

w = load("practice")
log.append(("practice", "scroll outside the alcove removed", delete(w, KAWA, (352, 0)) + delete(w, ENSO, (352, 0))))
log.append(("practice", "three floor lamps removed", sum(delete(w, "KC Japanese:Paper Floor Lamp:#FFF59A:Down", at) for at in ((127, 51), (287, 51), (607, 371)))))
log.append(("practice", "potted plants on the gravel removed", delete(w, f"{LMI}:Bush Potted Plant:#465E62:Down", (128, 160)) + delete(w, f"{LMI}:Potted Plant:#465E62:Down", (320, 192))))
coll = {x["id"]: x for x in json.load(open(f"{PUB}/collection.json", encoding="utf-8"))["collection"]}


def place(pid, cx, bottom):
    """Entity position that puts the image's visible bottom centre at (cx, bottom)."""
    bb = Image.open(f"{PUB}/{coll[pid]['imagePath']}").convert("RGBA").getbbox()
    return round(cx - (bb[0] + bb[2]) / 2), bottom - bb[3]


LANTERN, BASIN = "KC Japanese:Stone Lantern:#C3BAAF:Down", "KC Japanese:Tsukubai Basin:#6FA0BC:Down"
log.append(("practice", "stone lantern and tsukubai in the garden", add(w, LANTERN, *place(LANTERN, 144, 236)) + add(w, BASIN, *place(BASIN, 354, 276))))
subprocess.run([sys.executable, "-I", f"{K}/tools/kanban_text.py", "--text", "習", "--blank", f"{SRC}/standing_kanban.png", "--out", f"{PUB}/standing_kanban_narau.png"], check=True, capture_output=True)
subprocess.run([sys.executable, "-I", f"{K}/tools/kanban_text.py", "--text", "習", "--blank", f"{SRC}/standing_kanban.png", "--out", f"{SRC}/standing_kanban_narau.png"], check=True, capture_output=True)
NARAU = add_item("Standing Kanban", "#89512A", "standing_kanban_narau.png", "KC Japanese:Standing Kanban:#D9A16A:Down")
log.append(("practice", "lectern -> sign 習 at the stamp spot", recolour(w, f"{LMI}:Book Stand Full:#E63F38:Down", (544, 320), NARAU, dx=17, dy=20)))
for a in w["areas"]:
    if a["name"] == "step-6-card":
        for pr in a.get("properties", []):
            if pr["type"] == "areaDescriptionProperties":
                pr["description"] = ("Walk to the sign marked 習, then open 'My card' in the apps menu to see your stamps. || "
                                     "「習」の看板の前まで歩き、アプリメニューの「マイカード」を開いて、スタンプを見てみましょう。")
save("practice", w)

# ---------------------------------------------------------------- lobby: no scroll on the alcove lattice
p, m = tmj("lobby")
W = m["width"]
kc = next(t for t in m["tilesets"] if t["name"] == "kc-jp")
idx = kc_find([new["yama"]])
n = 0
for layer in m["layers"]:
    if layer["type"] == "tilelayer":
        for i, g in enumerate(layer["data"]):
            b = g & 0x0FFFFFFF
            if kc["firstgid"] <= b < kc["firstgid"] + kc["tilecount"] and (b - kc["firstgid"]) in idx:
                layer["data"][i] = 0
                n += 1
json.dump(m, open(p, "w"))
log.append(("lobby", "scroll on the lattice removed (tiles)", n))

# ---------------------------------------------------------------- one glyph per room
w = load("common-jp")
log.append(("common-jp", "alcove scroll shows 川", recolour(w, ENSO, (328, 30), KAWA)))
save("common-jp", w)
w = load("gallery")
log.append(("gallery", "library scroll shows 月", recolour(w, ENSO, (256, 0), TSUKI)))
save("gallery", w)

# ---------------------------------------------------------------- washitsu: calligraphy plaque, no potted bamboo
sys.path.insert(0, f"{K}/tools")
import lobby_plaques as LP  # noqa: E402
blank = Image.open(f"{SRC}/kanban_h.png").convert("RGBA")
plaque = LP.widen(blank, 88)
font = LP.ImageFont.truetype(LP.FONT, 16)
gl = [LP.glyph(c, font)[0] for c in "一字千金"]
total = sum(g.width for g in gl) + 3 * 2
x = 8 + (88 - 17 - total) // 2
for g in gl:
    bb = g.getbbox()
    g2 = g.crop((0, bb[1], g.width, bb[3])) if g.getbbox() else g
    plaque.paste(Image.new("RGBA", g2.size, INK), (x, 25 + (20 - g2.height) // 2), g2)
    x += g.width + 2
for d in (SRC, PUB):
    plaque.save(f"{d}/kanban_h_ichiji.png")
HENGAKU = add_item("Kanban Sign", "#7C4A1B", "kanban_h_ichiji.png", "KC Japanese:Kanban Sign:#8C5A2B:Down")
w = load("washitsu")
log.append(("washitsu", "potted bamboo removed", delete(w, "KC Japanese:Bamboo Planter:#74B453:Down", (288, 32))))
log.append(("washitsu", "plaque 和室 -> 一字千金", recolour(w, "KC Japanese:Kanban Sign:#8C5A2B:Down", (228, 32), HENGAKU, dx=2)))
save("washitsu", w)

# ---------------------------------------------------------------- 漢: remove the stray stroke in 口
for d in (SRC, PUB):
    f = f"{d}/kanban_h_kanji.png"
    im = Image.open(f).convert("RGBA")
    face = im.getpixel((10, 30))
    fixed = 0
    for xy in ((26, 32), (26, 33)):
        if sum(im.getpixel(xy)[:3]) < 300:
            im.putpixel(xy, face)
            fixed += 1
    im.save(f)
log.append(("kc-jp", "漢 stray pixels removed", fixed))

# ---------------------------------------------------------------- shoji: warm washi instead of the void colour
pairs = []
for f in ("shoji_wall.png", "shoji_wall_koshi.png"):
    for d in (SRC, PUB):
        im = Image.open(f"{d}/{f}").convert("RGBA")
        old = im.copy()
        px = im.load()
        for y in range(im.height):
            for x in range(im.width):
                if px[x, y] == (248, 248, 248, 255):
                    px[x, y] = WASHI
        im.save(f"{d}/{f}")
        if d == SRC:
            pairs += list(zip(tiles_of(old), tiles_of(im)))
log.append(("kc-jp", "shoji tiles in washi", kc_replace(pairs)))

# ---------------------------------------------------------------- fusuma: handles out from the meeting edges
pairs = []
for f in ("fusuma_wall.png", "fusuma_wall_painted.png"):
    for d in (SRC, PUB):
        im = Image.open(f"{d}/{f}").convert("RGBA")
        old = im.copy()
        moved = 0
        for x0, x1, dx, side in ((27, 31, -17, 25), (38, 42, 17, 43)):   # handle columns, shift, where to sample the panel
            dark = [(x, y) for y in range(33, 40) for x in range(x0, x1) if sum(old.getpixel((x, y))[:3]) < 330]
            if not dark:
                continue
            for (x, y) in dark:
                im.putpixel((x, y), old.getpixel((side, y)))
            for (x, y) in dark:
                im.putpixel((x + dx, y), old.getpixel((x, y)))
            moved += 1
        im.save(f"{d}/{f}")
        if d == SRC:
            pairs += list(zip(tiles_of(old), tiles_of(im)))
            log.append(("kc-jp", f"{f}: handles moved", moved))
log.append(("kc-jp", "fusuma tiles updated", kc_replace(pairs)))

for entry in log:
    print(entry)
