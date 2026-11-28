#!/usr/bin/env python3
"""Second polish pass after the blind check of 26 Nov. Idempotent: running it twice changes nothing more.

Fixes, by finding:
- Floor chairs read as vents        -> Japanese Chair recoloured to the wooden variant (#529760) in every room.
- Round grey cushions read as stones -> Japanese Pillow (a square zabuton).
- Western lamps in Japanese rooms    -> our andon lamp (traditional rooms) or akari paper lamp (practice room).
- Scroll with meaningless glyphs     -> our enso scroll.
- Two low tables pushed together     -> one long low table (common room B), side chairs moved out.
- Western lectern in common room B   -> standing wooden sign.
- Unreadable white exhibit (gallery) -> the same desk-with-computer the other stand uses.
- Thin sofas next to bold chairs     -> sofas from the same (bold) family; rugs narrower than their sofas removed.
- Café chairs thinner than tables    -> canteen chairs from the tables' family.
- Seminar palette clashes            -> cream lamp, light-blue lounge chair; benches in the empty back third.
- Office: plant over the window, coat rack on the wall -> plant removed, rack moved up.
- Empty mats in the practice room    -> a pair of cushions on each.
- Pale tatami in the washitsu        -> the fresh tatami tiles the other rooms use.
- Detached lines at door stubs       -> plain wall bar at the gap ends (common rooms and offices).
"""
import json, os, sys, uuid
from PIL import Image

K = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SP = os.path.dirname(K)
IDX = json.load(open(os.path.join(SP, "tools/prefab_index.json")))
KC_COLL = {"url": "https://REPLACE-WITH-MAP-STORAGE-HOST/REPLACE-WITH-UPLOAD-DIR/kc-jp-entities/collection.json", "type": "file"}
LMI = "LimeZu Modern Interior"
_vis = {}


def vis(pid):
    if pid not in _vis:
        im = Image.open(IDX[pid]).convert("RGBA")
        _vis[pid] = im.getbbox()
    return _vis[pid]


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
        if align == "bottom":
            e["y"] = round(e["y"] + oy1 - ny1)
        elif align == "top":
            e["y"] = round(e["y"] + oy0 - ny0)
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


def move(w, pid, at_x, at_y, **new):
    n = 0
    for e in w["entities"].values():
        if e["prefabRef"]["id"] == pid and e["x"] == at_x and e["y"] == at_y:
            e.update(new)
            n += 1
    return n


log = []
JP_ROOMS = ("common-jp", "office-jp", "washitsu", "gallery", "lobby", "practice")
PILLOW = f"{LMI}:Japanese Pillow:#8D736D:Down"
ANDON = "KC Japanese:Andon Lamp:#FFE57B:Down"
AKARI = "KC Japanese:Paper Floor Lamp:#FFF59A:Down"
LAMP = f"{LMI}:Standing Lamp:#E0D0B2:Down"
SCROLL_OLD = f"{LMI}:Japanese Hanging Scroll:#CCB492:Down"
ENSO = "KC Japanese:Enso Scroll:#566279:Down"

for r in JP_ROOMS:
    w = load(r)
    for d in ("Down", "Up", "Left", "Right"):
        n = swap(w, f"{LMI}:Japanese Chair:#B48F54:{d}", f"{LMI}:Japanese Chair:#529760:{d}", align="bottom")
        if n:
            log.append((r, f"chairs {d}", n))
    n = swap(w, f"{LMI}:Japanese Sitting Cushion:#000000:Down", PILLOW)
    if n:
        log.append((r, "cushions -> zabuton", n))
    n = swap(w, SCROLL_OLD, ENSO, align="top")
    if n:
        log.append((r, "scroll -> enso", n))
    if r in ("common-jp", "office-jp", "gallery"):
        n = swap(w, LAMP, ANDON)
    elif r == "practice":
        n = swap(w, LAMP, AKARI)
    elif r == "lobby":
        n = swap(w, LAMP, ANDON, where=lambda e: e["y"] < 120)   # the two lamps in the practice alcove
    if n:
        log.append((r, "lamps", n))
    save(r, w)

# Common room B: one long low table instead of two pushed together; the guest-book lectern becomes a standing sign.
w = load("common-jp")
T = f"{LMI}:Japanese Wood Table:#AF6349:Down"
if remove(w, T, where=lambda e: e["y"] == 165 and e["x"] in (519, 565)) == 2:
    add(w, "KC Japanese:Zataku Long Table:#B06D4A:Down", 512, 164)
    move(w, f"{LMI}:Japanese Chair:#529760:Right", 505, 151, x=489)
    move(w, f"{LMI}:Japanese Chair:#529760:Left", 615, 168, x=631)
    log.append(("common-jp", "long table", 1))
log.append(("common-jp", "lectern -> sign", swap(w, f"{LMI}:Book Stand Full:#4280DD:Down", "KC Japanese:Standing Kanban:#D9A16A:Down")))
save("common-jp", w)

# Gallery: stand 5 shows a desk with a computer, like stand 3, instead of an unreadable white case.
w = load("gallery")
desk = next((e["prefabRef"]["id"] for e in w["entities"].values() if e["prefabRef"]["id"].split(":")[1] == "Desk with Computer"), None)
if desk and swap(w, f"{LMI}:Museum Souvenir Stand:#B2AECB:Down", desk):
    remove(w, "LimeZu Modern Office:Laptop:#C4CDD5:Down", where=lambda e: e["x"] == 992 and e["y"] == 448)
    remove(w, f"{LMI}:Laptop:#C4CDD5:Down", where=lambda e: e["x"] == 992 and e["y"] == 448)
    log.append(("gallery", "stand 5 desk", 1))
save("gallery", w)

# Lobby: café chairs and the lounge sofa from the same bold family as the tables and lounge chairs.
w = load("lobby")
for d in ("Right", "Left"):
    log.append(("lobby", f"cafe chairs {d}", swap(w, f"{LMI}:Dining Chair:#B99E86:{d}", f"{LMI}:Canteen chair:#BCD4D9:{d}")))
log.append(("lobby", "sofa", swap(w, f"{LMI}:Sofa Large:#B5B5B5:Down", f"{LMI}:Couch:#A7A7A7:Down")))
save("lobby", w)

# Common room A: sofa from the lounge chairs' family; the narrow grey mat goes.
w = load("common-studio")
log.append(("common-studio", "sofa", swap(w, f"{LMI}:Sofa Large:#B5B5B5:Down", f"{LMI}:Couch:#A7A7A7:Down")))
log.append(("common-studio", "mat removed", remove(w, f"{LMI}:Gym Mat 3x3:#6C6E85:Down")))
save("common-studio", w)

# Office A: mat removed, plant off the window, coat rack off the wall.
w = load("office-studio")
log.append(("office-studio", "mat removed", remove(w, f"{LMI}:Gym Mat 3x3:#6C6E85:Down")))
log.append(("office-studio", "plant removed", remove(w, f"{LMI}:Pachira Aquatica Potted Plant Medium:#000000:Down", where=lambda e: e["x"] == 352 and e["y"] == 40)))
log.append(("office-studio", "rack moved", move(w, f"{LMI}:Cloth Rack (Stand):#8B8BAB:Down", 224, 236, y=212)))
save("office-studio", w)

# Seminar: calmer lamp and lounge chair; benches in the empty back third.
w = load("seminar")
log.append(("seminar", "lamp", swap(w, f"{LMI}:Floor lamp:#468BD1:Down", LAMP)))
log.append(("seminar", "lounge chair", swap(w, f"{LMI}:Lounge chair:#D4A23A:Left", f"{LMI}:Lounge chair:#ACC2CE:Left")))
log.append(("seminar", "benches", add(w, f"{LMI}:Museum Bench:#A85F46:Down", 6 * 32, 17 * 32) + add(w, f"{LMI}:Museum Bench:#A85F46:Down", 22 * 32, 17 * 32)))
save("seminar", w)

# Practice room: a pair of cushions on each empty mat.
w = load("practice")
n = 0
for mx, my in ((64, 96), (544, 416)):
    for k in (0, 1):
        n += add(w, PILLOW, mx + 32 * k, my)
log.append(("practice", "cushions on mats", n))
save("practice", w)

# Washitsu: fresh tatami tiles instead of the pale aged ones.
p = f"{K}/maps/washitsu/washitsu.tmj"
m = json.load(open(p))
pieces = json.load(open(f"{K}/tilesets/kc-jp/pieces.json"))["tiles"]
fg = next(t["firstgid"] for t in m["tilesets"] if t["name"] == "kc-jp")


def tid(v):
    return v["id"] if isinstance(v, dict) and "id" in v else (v if isinstance(v, int) else None)


amap = {}
for name, v in pieces.items():
    if name.startswith("tatami_aged_"):
        fresh = pieces.get(name.replace("tatami_aged_", "tatami_fresh_"))
        if tid(v) is not None and tid(fresh) is not None:
            amap[fg + tid(v)] = fg + tid(fresh)
n = 0
for layer in m["layers"]:
    if layer["type"] == "tilelayer":
        for i, g in enumerate(layer["data"]):
            base = g & 0x0FFFFFFF
            if base in amap:
                layer["data"][i] = (g & ~0x0FFFFFFF) | amap[base]
                n += 1
json.dump(m, open(p, "w"))
log.append(("washitsu", "tatami tiles", n))

# Door stubs: plain bar at the gap ends of the bottom wall (rooms built from the preset shell).
for r in ("common-studio", "common-jp", "office-studio", "office-jp"):
    p = f"{K}/maps/{r}/{r}.tmj"
    m = json.load(open(p))
    W, H = m["width"], m["height"]
    walls = next(l for l in m["layers"] if l["name"] == "walls")["data"]
    row = [walls[(H - 1) * W + x] & 0x0FFFFFFF for x in range(W)]
    nz = [g for g in row if g]
    bar = max(set(nz), key=nz.count) if nz else 0
    n = 0
    for x in range(1, W - 1):
        if row[x] and row[x] != bar and (row[x - 1] == 0 or row[x + 1] == 0) and abs(row[x] - bar) == 1:
            walls[(H - 1) * W + x] = bar
            n += 1
    json.dump(m, open(p, "w"))
    log.append((r, "door stub ends", n))

for entry in log:
    print(entry)
