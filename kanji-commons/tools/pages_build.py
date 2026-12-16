#!/usr/bin/env python3
"""Build the GitHub Pages edition of the rooms: plain Tiled maps that any web host can serve.

The hosted world reads furniture and zones from each room's .wam file (map storage). A map loaded from
github.io only gets its .tmj, so this script bakes the .wam into the .tmj:
- furniture is drawn into two tile layers: below the players, and above them for the upper part of tall
  pieces (the part a player can walk behind); their collision grids go into the collisions layer
- every zone becomes a Tiled "area" object with its settings: description, exitUrl (to the other room's
  .tmj and entry), jitsiRoom for meeting tables, silent, openWebsite (openTab when the zone opens its
  site in a new browser tab: some sites, such as excalidraw.com, refuse to run inside the room)
- every start zone becomes an invisible entry layer of the same name (the default one also named "start")
Then the normal build runs on that copy. The browser map editor, WorkAdventure's own meeting rooms and
the megaphone need map storage and are not part of this edition.

Usage: python3 -I tools/pages_build.py OUT_DIR [world|public]   (OUT_DIR/stage/dist is what GitHub Pages serves)
"""
import glob, json, os, shutil, subprocess, sys
from PIL import Image

K = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SP = os.path.dirname(K)
OUT = os.path.abspath(sys.argv[1])
# Doors: "world" (default) links sibling rooms of a private world, which must be added in the world's admin
# under the room ids as their names (lobby, team-room, ...). "public" links the map files, for /_/ links.
EXITS = sys.argv[2] if len(sys.argv) > 2 else "world"
SRC = os.path.join(OUT, "src-copy")
IDX = json.load(open(f"{SP}/tools/prefab_index.json"))


def prefabs():
    """id -> (image path, collision grid, depthOffset) from the cached WA collections and our own."""
    out = {}
    # some of WA's collections have other file names (LimeZu_Modern_Office.json), so look at every .json
    for coll in glob.glob(f"{SP}/wa-cache/lib/**/*.json", recursive=True) + glob.glob(f"{K}/public/*/collection.json"):
        c = json.load(open(coll, encoding="utf-8"))
        if not isinstance(c, dict) or "collectionName" not in c:
            continue
        for e in c.get("collection", []):
            pid = e.get("id") or f"{c['collectionName']}:{e['name']}:{e['color']}:{e['direction']}"
            out[pid] = (os.path.join(os.path.dirname(coll), e["imagePath"]), e.get("collisionGrid"), e.get("depthOffset", 0))
    for pid, path in IDX.items():
        if pid not in out:
            out[pid] = (path, None, 0)
        elif not os.path.exists(out[pid][0]):
            out[pid] = (path, *out[pid][1:])
    return out


def bake(room, P):
    d = f"{SRC}/maps/{room}"
    m = json.load(open(f"{d}/{room}.tmj", encoding="utf-8"))
    w = json.load(open(f"{d}/{room}.wam", encoding="utf-8"))
    W, H = m["width"], m["height"]
    below, above = Image.new("RGBA", (W * 32, H * 32)), Image.new("RGBA", (W * 32, H * 32))
    coll_layer = next(l for l in m["layers"] if l.get("name") == "collisions")
    collide_gid = next((g for g in coll_layer["data"] if g), 0)
    missing, ents = 0, []
    for e in w["entities"].values():
        pid = e["prefabRef"]["id"]
        if pid not in P or not os.path.exists(P[pid][0]):
            missing += 1
            continue
        im = Image.open(P[pid][0]).convert("RGBA")
        ents.append((e["y"] + im.height + (P[pid][2] or 0), e, im, P[pid][1]))
    for _, e, im, grid in sorted(ents, key=lambda t: t[0]):
        x, y = round(e["x"]), round(e["y"])
        split = 0
        if grid and any(any(r) for r in grid):
            split = next(i for i, r in enumerate(grid) if any(r)) * 32
            tx0, ty0 = round(x / 32), round(y / 32)
            for r, row in enumerate(grid):
                for c, v in enumerate(row):
                    if v and 0 <= tx0 + c < W and 0 <= ty0 + r < H:
                        coll_layer["data"][(ty0 + r) * W + tx0 + c] = collide_gid
        if split:
            above.alpha_composite(im.crop((0, 0, im.width, split)), (x, y))
        below.alpha_composite(im.crop((0, split, im.width, im.height)), (x, y + split))
    # cut both images into deduplicated tiles of one tileset
    tiles, index = [], {}

    def layer_from(img):
        data = []
        for ty in range(H):
            for tx in range(W):
                t = img.crop((tx * 32, ty * 32, tx * 32 + 32, ty * 32 + 32))
                if not t.getbbox():
                    data.append(0)
                    continue
                key = t.tobytes()
                if key not in index:
                    index[key] = len(tiles)
                    tiles.append(t)
                data.append(index[key])
        return data

    raw_below, raw_above = layer_from(below), layer_from(above)
    cols = 16
    rows = max(1, (len(tiles) + cols - 1) // cols)
    sheet = Image.new("RGBA", (cols * 32, rows * 32))
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i % cols) * 32, (i // cols) * 32))
    sheet.save(f"{d}/{room}-furniture.png")
    fg = max(t["firstgid"] + t.get("tilecount", 0) for t in m["tilesets"])
    m["tilesets"].append({"columns": cols, "firstgid": fg, "image": f"{room}-furniture.png", "imageheight": rows * 32,
                          "imagewidth": cols * 32, "margin": 0, "name": f"{room}-furniture", "spacing": 0,
                          "tilecount": cols * rows, "tileheight": 32, "tilewidth": 32})
    nid = m.get("nextlayerid", 100)

    def tile_layer(name, data, visible=True, props=None):
        nonlocal nid
        nid += 1
        L = {"data": data, "height": H, "id": nid, "name": name, "opacity": 1, "type": "tilelayer", "visible": visible,
             "width": W, "x": 0, "y": 0}
        if props:
            L["properties"] = props
        return L

    fi = next(i for i, l in enumerate(m["layers"]) if l.get("name") == "floorLayer")
    m["layers"].insert(fi, tile_layer("furniture-baked", [0] * (W * H)))
    m["layers"][fi]["data"] = [0] * (W * H)
    for i in range(W * H):
        tx, ty = i % W, i // W
        if below.crop((tx * 32, ty * 32, tx * 32 + 32, ty * 32 + 32)).getbbox():
            m["layers"][fi]["data"][i] = fg + raw_below[i]
    above_data = [0] * (W * H)
    for i in range(W * H):
        tx, ty = i % W, i // W
        if above.crop((tx * 32, ty * 32, tx * 32 + 32, ty * 32 + 32)).getbbox():
            above_data[i] = fg + raw_above[i]
    m["layers"].append(tile_layer("furniture-above", above_data))
    # zones -> Tiled area objects; start zones -> entry layers
    floor_gid = next((g for l in m["layers"] if l.get("name") == "floor" for g in l["data"] if g), 1)
    objs, oid = [], m.get("nextobjectid", 1)
    for a in w["areas"]:
        props = {p["type"]: p for p in a.get("properties", [])}
        tp = []
        desc = props.get("areaDescriptionProperties", {}).get("description", "")
        if desc:
            tp.append({"name": "description", "type": "string", "value": desc})
        if "exit" in props:
            url = props["exit"].get("url", "")
            entry = "#" + props["exit"]["areaName"] if props["exit"].get("areaName") else ""
            if EXITS == "world":
                # a sibling room of the private world: /@/org/world/lobby -> /@/org/world/team-room
                target = os.path.basename(url).rsplit(".", 1)[0]
                tp.append({"name": "exitUrl", "type": "string", "value": target + entry})
            else:
                tp.append({"name": "exitUrl", "type": "string", "value": url.replace(".wam", ".tmj") + entry})
        if "livekitRoomProperty" in props or "jitsiRoomProperty" in props:
            tp.append({"name": "jitsiRoom", "type": "string", "value": f"kanji-commons-{room}-{a['name']}"})
        if "silent" in props:
            tp.append({"name": "silent", "type": "bool", "value": True})
        if "openWebsite" in props and props["openWebsite"].get("link"):
            site = "openTab" if props["openWebsite"].get("newTab") else "openWebsite"
            tp.append({"name": site, "type": "string", "value": props["openWebsite"]["link"]})
            tp.append({"name": "openWebsiteTrigger", "type": "string", "value": "onaction"})
        objs.append({"id": oid, "name": a["name"], "type": "area", "class": "area", "x": a["x"], "y": a["y"], "width": a["width"],
                     "height": a["height"], "rotation": 0, "visible": True, "properties": tp})
        oid += 1
        if a["name"].startswith("meet-"):
            # an entry at the table, for invitation links such as .../team-room#table
            entry = a["name"][len("meet-"):]
            coll = next(l for l in m["layers"] if l.get("name") == "collisions")["data"]
            cells = [0] * (W * H)
            for ty in range(a["y"] // 32, (a["y"] + a["height"]) // 32):
                for tx in range(a["x"] // 32, (a["x"] + a["width"]) // 32):
                    if 0 <= tx < W and 0 <= ty < H and not coll[ty * W + tx]:
                        cells[ty * W + tx] = floor_gid
            if any(cells) and not any(l.get("name") == entry for l in m["layers"]):
                m["layers"].insert(0, tile_layer(entry, cells, visible=False, props=[{"name": "startLayer", "type": "bool", "value": True}]))
        if "start" in props:
            cells = [0] * (W * H)
            for ty in range(a["y"] // 32, (a["y"] + a["height"] + 31) // 32):
                for tx in range(a["x"] // 32, (a["x"] + a["width"] + 31) // 32):
                    if 0 <= tx < W and 0 <= ty < H:
                        cells[ty * W + tx] = floor_gid
            m["layers"].insert(0, tile_layer(a["name"], cells, visible=False, props=[{"name": "startLayer", "type": "bool", "value": True}]))
            if props["start"].get("isDefault"):
                old = next((l for l in m["layers"] if l.get("name") == "start"), None)
                if old:
                    old["data"] = cells
                else:
                    m["layers"].insert(0, tile_layer("start", list(cells), visible=False))
    nid += 1
    m["layers"].append({"draworder": "topdown", "id": nid, "name": "zones", "objects": objs, "opacity": 1, "type": "objectgroup",
                        "visible": True, "x": 0, "y": 0})
    m["nextlayerid"], m["nextobjectid"] = nid + 1, oid
    json.dump(m, open(f"{d}/{room}.tmj", "w", encoding="utf-8"), ensure_ascii=False)
    os.remove(f"{d}/{room}.wam")
    return len(ents), missing, len(tiles), len(objs)


def main():
    if os.path.exists(SRC):
        shutil.rmtree(SRC)
    shutil.copytree(K, SRC, ignore=shutil.ignore_patterns("node_modules", "_qa", "renders", ".env", "dist", "__pycache__"), symlinks=True)
    os.symlink(f"{K}/node_modules", f"{SRC}/node_modules")
    P = prefabs()
    rooms = [ln.split("#")[0].split()[0] for ln in open(f"{SRC}/maps/ROOMS.txt", encoding="utf-8") if ln.split("#")[0].split()]
    for r in rooms:
        print(r, "entities, missing, tiles, zones:", bake(r, P))
    subprocess.run([sys.executable, "-I", f"{SRC}/tools/stage.py", "--out", f"{OUT}/stage"], check=True)
    print("built:", f"{OUT}/stage/dist")


if __name__ == "__main__":
    main()
