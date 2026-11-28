"""Small helpers for editing a .wam's furniture in place and checking the result (my working tools).

- load/save keep key order and formatting (indent 1, ensure_ascii False) like the existing files
- swap(): change one entity's prefab and position, keeping its key and its place in the file
- info(): size / opaque bbox / depthOffset / collision grid for LimeZu and KC Japanese prefabs
- walk_check(): reachability over tmj collisions + entity collision grids (WA rules)
"""
import json
import os
import sys
import uuid
from collections import deque

from PIL import Image

K = "/tmp/claude-0/-home-user-KanKyouKen/c7ffb529-6d00-5a67-943b-eb0431a6c49a/scratchpad/kc-world"
sys.path.insert(0, K + "/tools")
import kckit as kc  # noqa: E402

T = 32
KJ_DIR = K + "/public/kc-jp-entities"
KJ_URL = "https://REPLACE-WITH-MAP-STORAGE-HOST/REPLACE-WITH-UPLOAD-DIR/kc-jp-entities/collection.json"
_kj = None


def kj():
    global _kj
    if _kj is None:
        c = json.load(open(KJ_DIR + "/collection.json", encoding="utf-8"))
        _kj = {}
        for it in c["collection"]:
            pid = f"{c['collectionName']}:{it['name']}:{it['color']}:{it['direction']}"
            _kj[pid] = dict(id=pid, collection=c["collectionName"], name=it["name"], color=it["color"],
                            direction=it["direction"], image=os.path.join(KJ_DIR, it["imagePath"]),
                            depthOffset=it.get("depthOffset", 0) or 0, collisionGrid=it.get("collisionGrid"))
    return _kj


def info(pid):
    """dict(id, collection, w, h, bbox, depthOffset, collisionGrid) for a prefab id."""
    it = kj().get(pid) or kc.catalog().items.get(pid)
    if it is None:
        raise KeyError(pid)
    im = Image.open(it["image"]).convert("RGBA")
    return dict(id=pid, collection=it["collection"], w=im.width, h=im.height, bbox=im.getbbox(),
                depthOffset=it["depthOffset"], collisionGrid=it["collisionGrid"], name=it["name"])


def load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def save(w, path):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(w, fh, ensure_ascii=False, indent=1)


def find(w, name_part, x=None, y=None):
    """Key of the one entity whose prefab id contains name_part (and sits at x, y if given)."""
    hits = [k for k, e in w["entities"].items()
            if name_part in e["prefabRef"]["id"] and (x is None or e["x"] == x) and (y is None or e["y"] == y)]
    if len(hits) != 1:
        raise LookupError(f"{name_part!r} at {x},{y}: {len(hits)} matches")
    return hits[0]


def ent(pid, x, y):
    i = info(pid)
    return {"prefabRef": {"id": pid, "collectionName": i["collection"]}, "x": int(round(x)), "y": int(round(y)),
            "properties": []}


def swap(w, key, pid, x, y):
    """Replace entity `key` in place (same key, same position in the file)."""
    old = w["entities"][key]
    new = ent(pid, x, y)
    for k in old:                      # keep any extra fields the entity carried (e.g. "id", "name")
        if k not in new:
            new[k] = old[k]
    w["entities"][key] = new
    return key


def move(w, key, x, y):
    w["entities"][key]["x"], w["entities"][key]["y"] = int(round(x)), int(round(y))


def centre_xy(pid, cx, cy):
    """Top-left so that the centre of the visible pixels lands on (cx, cy)."""
    x0, y0, x1, y1 = info(pid)["bbox"]
    return int(round(cx - (x0 + x1) / 2)), int(round(cy - (y0 + y1) / 2))


def new_key(room, tag):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"kc-room/{room}/polish/{tag}"))


def insert_after(w, after_key, key, e):
    """Insert a new entity right after `after_key` (file order = draw order on depth ties)."""
    out = {}
    for k, v in w["entities"].items():
        out[k] = v
        if k == after_key:
            out[key] = e
    if key not in out:
        raise LookupError(after_key)
    w["entities"] = out


def depth(e):
    i = info(e["prefabRef"]["id"])
    return e["y"] + i["h"] + i["depthOffset"]


def vis(e):
    """Visible pixel box (x0, y0, x1, y1) of a placed entity."""
    i = info(e["prefabRef"]["id"])
    b = i["bbox"]
    return (e["x"] + b[0], e["y"] + b[1], e["x"] + b[2], e["y"] + b[3])


def blocked(tmj_path, w):
    """Set of blocked tiles: tmj collisions (tiles with the collides property on any layer) + entity grids."""
    m = load(tmj_path)
    W, H = m["width"], m["height"]
    coll = set()
    for ts in m["tilesets"]:
        for t in ts.get("tiles", []) or []:
            if any(p.get("name") == "collides" and p.get("value") for p in t.get("properties", [])):
                coll.add(ts["firstgid"] + t["id"])
    blk = set()
    for L in m["layers"]:
        if L["type"] != "tilelayer":
            continue
        for i, g in enumerate(L["data"]):
            if (g & 0x0FFFFFFF) in coll:
                blk.add((i % W, i // W))
    eb = set()
    for e in w["entities"].values():
        g = info(e["prefabRef"]["id"])["collisionGrid"]
        if g:
            tx, ty = e["x"] // T, e["y"] // T
            for r, row in enumerate(g):
                for c, v in enumerate(row):
                    if v:
                        eb.add((tx + c, ty + r))
    return W, H, blk, eb


def walk_check(tmj_path, w, seats=()):
    """Flood from every start area; report unreachable areas / seats and blocked start tiles."""
    W, H, blk, eb = blocked(tmj_path, w)
    allb = blk | eb
    probs = []
    seen = set()
    q = deque()
    for a in w["areas"]:
        if any(p["type"] == "start" for p in a["properties"]):
            for ty in range(a["y"] // T, -(-(a["y"] + a["height"]) // T)):
                for tx in range(a["x"] // T, -(-(a["x"] + a["width"]) // T)):
                    if (tx, ty) in allb:
                        probs.append(f"start area {a['name']} has blocked tile {(tx, ty)}")
                    elif (tx, ty) not in seen:
                        seen.add((tx, ty))
                        q.append((tx, ty))
    while q:
        x, y = q.popleft()
        for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= n[0] < W and 0 <= n[1] < H and n not in allb and n not in seen:
                seen.add(n)
                q.append(n)
    for a in w["areas"]:
        cells = [(tx, ty) for ty in range(a["y"] // T, -(-(a["y"] + a["height"]) // T))
                 for tx in range(a["x"] // T, -(-(a["x"] + a["width"]) // T))]
        if not any(c in seen for c in cells):
            probs.append(f"area {a['name']} cannot be reached")
    for (tx, ty, label) in seats:
        if (tx, ty) not in seen:
            probs.append(f"seat {label} at {(tx, ty)} cannot be reached")
    free = {(x, y) for x in range(W) for y in range(H)} - allb
    lost = sorted(free - seen)
    if lost:
        probs.append(f"{len(lost)} free tiles unreachable, e.g. {lost[:6]}")
    return probs, seen, blk, eb


def render(room, wam_path, out_prefix, tmj_path=None):
    import subprocess
    SP = os.path.dirname(K)
    tmj_path = tmj_path or f"{K}/maps/{room}/{room}.tmj"
    cmd = [sys.executable, "-I", f"{K}/tools/render_tiled.py", "--map", tmj_path, "--root", K, "--wam", wam_path,
           "--collections", f"{SP}/wa-cache/lib", f"{K}/public/kc-jp-entities", "--out", out_prefix,
           "--preview", "1400", "--overlay"]
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=K)
    out = (r.stdout + r.stderr).strip()
    if r.returncode or "missing': 0" not in out or "gid_err=0" not in out:
        print("RENDER PROBLEM:", out)
    return out
