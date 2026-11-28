#!/usr/bin/env python3
"""Render a Tiled JSON map (.tmj/.json) the way WorkAdventure draws it, plus .wam entities when
their images are available locally. Read-only on the map repo; writes only to --out paths.

Usage:
  python3 -I render_tiled.py --map MAP --root REPO_ROOT --out OUT_PREFIX
         [--wam WAM] [--collections DIR ...] [--mode wa|tiled] [--preview 1600] [--log LOG.json]
         [--overlay] (also write OUT_PREFIX__overlay_preview.png with entity markers + .wam areas)

Semantics (mode "wa", the default, mirrors play/src/front/Phaser/Game/GameMap/GameMapFrontWrapper.ts):
  * group layers are flattened; the group's own visible/opacity are ignored (WA uses each child's values)
  * tile layers: drawn in order with layer.visible / layer.opacity; tiles bottom-aligned in their cell
  * object layers: text objects are drawn; tile objects (gid) and image layers are NOT drawn by WA
  * .wam entities are drawn between the layers below the "floorLayer" object layer and those above it,
    top-left anchored, sorted by y + height (+ depthOffset), like play/src/front/Phaser/ECS/Entity.ts
Mode "tiled" follows Tiled: group visibility/opacity combine, tile objects and image layers are drawn.
"""
import argparse
import base64
import gzip
import json
import os
import sys
import zlib
import xml.etree.ElementTree as ET

from PIL import Image, ImageDraw, ImageFont

FLIP_H = 0x80000000
FLIP_V = 0x40000000
FLIP_D = 0x20000000
ROT_HEX = 0x10000000
GID_MASK = 0x0FFFFFFF

FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
]
FONT_BOLD_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]


def load_font(size, bold=False):
    for p in (FONT_BOLD_CANDIDATES if bold else FONT_CANDIDATES):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


class Log:
    def __init__(self):
        self.d = {"warnings": [], "missing_images": [], "fallback_images": [], "layers": [],
                  "gid_errors": 0, "gid_error_samples": [], "skipped": [], "entities": {}, "text_objects": 0,
                  "tile_objects": 0, "image_layers": 0, "animated_tiles_used": 0, "flipped_tiles": 0}

    def warn(self, msg):
        if msg not in self.d["warnings"]:
            self.d["warnings"].append(msg)


def find_by_basename(root, name, cache={}):
    key = (root, name)
    if key in cache:
        return cache[key]
    hits = []
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if d not in (".git", "node_modules", "dist")]
        if name in fn:
            hits.append(os.path.join(dp, name))
    cache[key] = hits
    return hits


def resolve_image(base_dir, rel, root, log):
    p = os.path.normpath(os.path.join(base_dir, rel))
    if os.path.isfile(p):
        return p
    hits = find_by_basename(root, os.path.basename(rel))
    if len(hits) >= 1:
        log.d["fallback_images"].append({"wanted": rel, "used": os.path.relpath(hits[0], root), "candidates": len(hits)})
        return hits[0]
    log.d["missing_images"].append(rel)
    return None


def open_rgba(path, trans=None):
    im = Image.open(path)
    im.load()
    if trans:
        im = im.convert("RGBA")
        r, g, b = int(trans[0:2], 16), int(trans[2:4], 16), int(trans[4:6], 16)
        px = im.load()
        for y in range(im.height):
            for x in range(im.width):
                if px[x, y][:3] == (r, g, b):
                    px[x, y] = (0, 0, 0, 0)
        return im
    return im.convert("RGBA")


def parse_tsx(path):
    """Minimal external tileset (.tsx XML or .tsj/.json) loader -> dict shaped like an embedded tileset."""
    if path.endswith((".tsj", ".json")):
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    root = ET.parse(path).getroot()
    ts = {k: root.get(k) for k in ("name",)}
    for k in ("tilewidth", "tileheight", "tilecount", "columns", "margin", "spacing"):
        if root.get(k) is not None:
            ts[k] = int(root.get(k))
    off = root.find("tileoffset")
    if off is not None:
        ts["tileoffset"] = {"x": int(off.get("x", 0)), "y": int(off.get("y", 0))}
    img = root.find("image")
    if img is not None:
        ts["image"] = img.get("source")
        ts["imagewidth"] = int(img.get("width", 0) or 0)
        ts["imageheight"] = int(img.get("height", 0) or 0)
        if img.get("trans"):
            ts["transparentcolor"] = "#" + img.get("trans")
    tiles = []
    for t in root.findall("tile"):
        td = {"id": int(t.get("id"))}
        ti = t.find("image")
        if ti is not None:
            td["image"] = ti.get("source")
            td["imagewidth"] = int(ti.get("width", 0) or 0)
            td["imageheight"] = int(ti.get("height", 0) or 0)
        an = t.find("animation")
        if an is not None:
            td["animation"] = [{"tileid": int(f.get("tileid")), "duration": int(f.get("duration"))}
                               for f in an.findall("frame")]
        tiles.append(td)
    if tiles:
        ts["tiles"] = tiles
    return ts


class Tileset:
    def __init__(self, ts, base_dir, root, log):
        self.firstgid = ts["firstgid"]
        self.name = ts.get("name")
        if "source" in ts and "image" not in ts and "tiles" not in ts:
            src = os.path.normpath(os.path.join(base_dir, ts["source"]))
            if not os.path.isfile(src):
                hits = find_by_basename(root, os.path.basename(ts["source"]))
                src = hits[0] if hits else None
            if not src:
                log.d["missing_images"].append("external tileset " + ts["source"])
                ext = {}
            else:
                ext = parse_tsx(src)
                base_dir = os.path.dirname(src)
            ext["firstgid"] = self.firstgid
            ts = ext
            self.name = ts.get("name")
        self.tw = ts.get("tilewidth", 32)
        self.th = ts.get("tileheight", 32)
        self.margin = ts.get("margin", 0) or 0
        self.spacing = ts.get("spacing", 0) or 0
        self.columns = ts.get("columns", 0) or 0
        self.tilecount = ts.get("tilecount", 0) or 0
        off = ts.get("tileoffset") or {}
        self.offx, self.offy = off.get("x", 0), off.get("y", 0)
        self.image = None
        self.tiles = {}
        for t in ts.get("tiles", []) or []:
            self.tiles[t["id"]] = t
        self.collection = "image" not in ts
        self.coll_images = {}
        if not self.collection:
            p = resolve_image(base_dir, ts["image"], root, log)
            if p:
                self.image = open_rgba(p, (ts.get("transparentcolor") or "").lstrip("#") or None)
                iw, ih = ts.get("imagewidth"), ts.get("imageheight")
                if iw and ih and (self.image.width, self.image.height) != (iw, ih):
                    log.warn(f"tileset {self.name}: image is {self.image.size}, map expects {iw}x{ih}")
                if not self.columns:
                    self.columns = max(1, (self.image.width - 2 * self.margin + self.spacing) // (self.tw + self.spacing))
        else:
            for tid, t in self.tiles.items():
                if "image" in t:
                    p = resolve_image(base_dir, t["image"], root, log)
                    if p:
                        im = open_rgba(p)
                        # sub-rectangle support (Tiled >= 1.9)
                        if any(k in t for k in ("x", "y", "width", "height")):
                            x, y = t.get("x", 0), t.get("y", 0)
                            w, h = t.get("width", im.width), t.get("height", im.height)
                            im = im.crop((x, y, x + w, y + h))
                        self.coll_images[tid] = im

    def contains(self, gid):
        return gid >= self.firstgid

    def tile_image(self, local_id, log, anim=True):
        t = self.tiles.get(local_id)
        if anim and t and t.get("animation"):
            local_id = t["animation"][0]["tileid"]
            log.d["animated_tiles_used"] += 1
        if self.collection:
            return self.coll_images.get(local_id)
        if self.image is None:
            return None
        if self.tilecount and local_id >= self.tilecount:
            return None
        col = local_id % self.columns
        row = local_id // self.columns
        x = self.margin + col * (self.tw + self.spacing)
        y = self.margin + row * (self.th + self.spacing)
        if x + self.tw > self.image.width or y + self.th > self.image.height:
            return None
        return self.image.crop((x, y, x + self.tw, y + self.th))


def apply_flips(im, raw):
    # Tiled: diagonal flip first (x/y swap), then horizontal, then vertical.
    if raw & FLIP_D:
        im = im.transpose(Image.Transpose.TRANSPOSE)
    if raw & FLIP_H:
        im = im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    if raw & FLIP_V:
        im = im.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    return im


class TileSource:
    def __init__(self, tilesets, log):
        self.tilesets = sorted(tilesets, key=lambda t: t.firstgid)
        self.cache = {}
        self.log = log

    def get(self, raw):
        if raw in self.cache:
            return self.cache[raw]
        gid = raw & GID_MASK
        ts = None
        for t in self.tilesets:
            if t.firstgid <= gid:
                ts = t
            else:
                break
        im = None
        if ts is not None:
            im = ts.tile_image(gid - ts.firstgid, self.log)
            if im is not None and (raw & (FLIP_H | FLIP_V | FLIP_D)):
                im = apply_flips(im, raw)
        if im is None:
            self.log.d["gid_errors"] += 1
            if len(self.log.d["gid_error_samples"]) < 10:
                self.log.d["gid_error_samples"].append({"gid": gid, "tileset": ts.name if ts else None})
        self.cache[raw] = (im, ts)
        return self.cache[raw]


def decode_data(layer, log):
    data = layer.get("data")
    if isinstance(data, list):
        return data
    if isinstance(data, str):
        raw = base64.b64decode(data)
        comp = layer.get("compression")
        if comp == "zlib":
            raw = zlib.decompress(raw)
        elif comp == "gzip":
            raw = gzip.decompress(raw)
        elif comp:
            log.warn(f"layer {layer.get('name')}: unsupported compression {comp}")
            return []
        return [int.from_bytes(raw[i:i + 4], "little") for i in range(0, len(raw), 4)]
    return []


def flatten(layers, mode, prefix="", vis=True, op=1.0, ox=0.0, oy=0.0):
    out = []
    for L in layers:
        if L.get("type") == "group":
            if mode == "tiled":
                out += flatten(L.get("layers", []), mode, prefix + L.get("name", "") + "/",
                               vis and L.get("visible", True), op * L.get("opacity", 1),
                               ox + L.get("offsetx", 0), oy + L.get("offsety", 0))
            else:  # WA ignores group visibility/opacity (LayersFlattener.ts + setVisible(layer.visible))
                out += flatten(L.get("layers", []), mode, prefix + L.get("name", "") + "/", True, 1.0, 0, 0)
        else:
            out.append((prefix + L.get("name", ""), L, vis and L.get("visible", True), op * L.get("opacity", 1),
                        ox + L.get("offsetx", 0), oy + L.get("offsety", 0)))
    return out


def paste(canvas, im, x, y, opacity=1.0):
    """alpha-composite im at (x, y) with clipping."""
    x, y = int(round(x)), int(round(y))
    if opacity < 1.0:
        a = im.getchannel("A").point(lambda v: int(v * opacity))
        im = im.copy()
        im.putalpha(a)
    sx, sy = 0, 0
    if x < 0:
        sx = -x
        x = 0
    if y < 0:
        sy = -y
        y = 0
    if sx >= im.width or sy >= im.height or x >= canvas.width or y >= canvas.height:
        return
    w = min(im.width - sx, canvas.width - x)
    h = min(im.height - sy, canvas.height - y)
    if w <= 0 or h <= 0:
        return
    if (sx, sy, w, h) != (0, 0, im.width, im.height):
        im = im.crop((sx, sy, sx + w, sy + h))
    canvas.alpha_composite(im, (x, y))


def draw_text_object(canvas, o):
    t = o.get("text") or {}
    s = t.get("text", "")
    if not s:
        return
    size = int(t.get("pixelsize", 16))
    font = load_font(size, bool(t.get("bold")))
    col = t.get("color", "#000000")
    if col.startswith("#") and len(col) == 9:  # #AARRGGBB in Tiled
        a = int(col[1:3], 16)
        rgb = tuple(int(col[i:i + 2], 16) for i in (3, 5, 7))
        fill = rgb + (a,)
    else:
        c = col.lstrip("#")
        fill = tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    x0, y0, w = o.get("x", 0), o.get("y", 0), o.get("width", 0)
    lines = []
    for para in s.split("\n"):
        if t.get("wrap") and w:
            cur = ""
            for word in para.split(" "):
                trial = (cur + " " + word).strip()
                if d.textlength(trial, font=font) <= w or not cur:
                    cur = trial
                else:
                    lines.append(cur)
                    cur = word
            lines.append(cur)
        else:
            lines.append(para)
    y = y0
    for ln in lines:
        tw = d.textlength(ln, font=font)
        x = x0
        if t.get("halign") == "center" and w:
            x = x0 + (w - tw) / 2
        elif t.get("halign") == "right" and w:
            x = x0 + w - tw
        d.text((x, y), ln, font=font, fill=fill)
        y += int(size * 1.2)
    canvas.alpha_composite(layer)


def load_collections(dirs, log):
    """Index local entity-collection JSONs: prefab id -> absolute image path (+ depthOffset)."""
    idx = {}
    for d in dirs or []:
        for dp, dn, fn in os.walk(d):
            for f in fn:
                if not f.endswith(".json"):
                    continue
                p = os.path.join(dp, f)
                try:
                    with open(p, encoding="utf-8") as fh:
                        c = json.load(fh)
                except Exception:
                    continue
                if not isinstance(c, dict) or "collectionName" not in c:
                    continue
                for it in c.get("collection", []):
                    pid = f"{c['collectionName']}:{it.get('name')}:{it.get('color')}:{it.get('direction')}"
                    idx[pid] = {"image": os.path.join(dp, it.get("imagePath", "")),
                                "depthOffset": it.get("depthOffset", 0) or 0}
    return idx


CATS = [
    ("seat", ("chair", "couch", "sofa", "stool", "bench", "armchair", "footstool", "pouf", "seat", "beanbag")),
    ("table", ("table", "desk", "counter", "bar")),
    ("plant", ("plant", "palm", "ficus", "strelitzia", "yucca", "tree", "flower", "bush", "cactus", "monstera")),
    ("tech", ("laptop", "monitor", "computer", "tv", "screen", "projector", "printer", "phone", "speaker", "board")),
]
CAT_COL = {"seat": (255, 196, 0), "table": (64, 160, 255), "plant": (60, 200, 90), "tech": (230, 80, 230),
           "other": (240, 240, 240)}


def category(name):
    n = name.lower()
    for c, keys in CATS:
        if any(k in n for k in keys):
            return c
    return "other"


def preview(im, width):
    if im.width <= width:
        return im
    h = round(im.height * width / im.width)
    return im.resize((width, h), Image.LANCZOS)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--map", required=True)
    ap.add_argument("--root", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--wam")
    ap.add_argument("--collections", nargs="*", default=[])
    ap.add_argument("--mode", default="wa", choices=["wa", "tiled"])
    ap.add_argument("--preview", type=int, default=1600)
    ap.add_argument("--log")
    ap.add_argument("--bg", default=None, help="background #rrggbb for empty cells (default: map backgroundcolor or #000000)")
    ap.add_argument("--overlay", action="store_true")
    a = ap.parse_args()

    log = Log()
    with open(a.map, encoding="utf-8") as fh:
        m = json.load(fh)
    base = os.path.dirname(os.path.abspath(a.map))
    root = os.path.abspath(a.root)
    if m.get("orientation", "orthogonal") != "orthogonal":
        log.warn("non-orthogonal map; rendered as orthogonal")
    if m.get("infinite"):
        log.warn("infinite map: chunks are rendered relative to (0,0); negative chunks are clipped")
    TW, TH = m["tilewidth"], m["tileheight"]
    W, H = m["width"] * TW, m["height"] * TH
    tilesets = [Tileset(ts, base, root, log) for ts in m.get("tilesets", [])]
    src = TileSource(tilesets, log)

    flat = flatten(m.get("layers", []), a.mode)
    floor_idx = next((i for i, (n, L, *_r) in enumerate(flat)
                      if L.get("type") == "objectgroup" and L.get("name") == "floorLayer"), None)

    # entities
    ents_draw, ents_missing = [], []
    wam = None
    if a.wam and os.path.isfile(a.wam):
        with open(a.wam, encoding="utf-8") as fh:
            wam = json.load(fh)
        cidx = load_collections(a.collections, log)
        ents = wam.get("entities", {})
        items = ents.items() if isinstance(ents, dict) else enumerate(ents)
        bycoll = {}
        for _k, e in items:
            pr = e.get("prefabRef") or {}
            pid, coll = pr.get("id", ""), pr.get("collectionName", "")
            st = bycoll.setdefault(coll, {"total": 0, "rendered": 0, "missing": 0})
            st["total"] += 1
            info = cidx.get(pid)
            if info and os.path.isfile(info["image"]):
                im = open_rgba(info["image"])
                ents_draw.append((e["y"] + im.height + info["depthOffset"], e["x"], e["y"], im))
                st["rendered"] += 1
            else:
                name = pid.split(":")[1] if pid.count(":") >= 3 else pid
                ents_missing.append({"x": e.get("x", 0), "y": e.get("y", 0), "name": name, "id": pid})
                st["missing"] += 1
        log.d["entities"] = bycoll
        ents_draw.sort(key=lambda t: t[0])

    bgc = a.bg or m.get("backgroundcolor") or "#000000"
    bgc = bgc.lstrip("#")
    if len(bgc) == 8:
        bgc = bgc[2:]
    bg_rgb = tuple(int(bgc[i:i + 2], 16) for i in (0, 2, 4))
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    def draw_entities():
        for _d, x, y, im in ents_draw:
            paste(canvas, im, x, y)

    entities_done = False
    for i, (name, L, vis, op, ox, oy) in enumerate(flat):
        if floor_idx is not None and i == floor_idx and not entities_done:
            draw_entities()
            entities_done = True
        t = L.get("type")
        rec = {"name": name, "type": t, "visible": vis, "opacity": op}
        if t == "tilelayer":
            if not vis or op <= 0:
                rec["drawn"] = False
                log.d["layers"].append(rec)
                continue
            target = canvas if op >= 1 else Image.new("RGBA", (W, H), (0, 0, 0, 0))
            n = 0
            chunks = L.get("chunks")
            parts = []
            if chunks:
                for c in chunks:
                    parts.append((c["x"], c["y"], c["width"], decode_data(c, log)))
            else:
                parts.append((0, 0, L.get("width", m["width"]), decode_data(L, log)))
            lx = (L.get("x", 0) or 0) * TW + ox
            ly = (L.get("y", 0) or 0) * TH + oy
            for cx, cy, cw, data in parts:
                for k, raw in enumerate(data):
                    if not raw:
                        continue
                    im, ts = src.get(raw)
                    if im is None:
                        continue
                    if raw & (FLIP_H | FLIP_V | FLIP_D):
                        log.d["flipped_tiles"] += 1
                    col, row = cx + k % cw, cy + k // cw
                    x = lx + col * TW + (ts.offx if ts else 0)
                    y = ly + row * TH + TH - im.height + (ts.offy if ts else 0)
                    paste(target, im, x, y)
                    n += 1
            if target is not canvas:
                paste(canvas, target, 0, 0, op)
            rec["drawn"] = True
            rec["tiles"] = n
        elif t == "objectgroup":
            texts = 0
            tobjs = 0
            for o in L.get("objects", []):
                if o.get("visible", True) is False or not vis:
                    continue
                if o.get("text"):
                    draw_text_object(canvas, o)
                    texts += 1
                elif o.get("gid"):
                    tobjs += 1
                    if a.mode == "tiled":
                        im, ts = src.get(o["gid"])
                        if im is not None:
                            w, h = int(o.get("width", im.width)), int(o.get("height", im.height))
                            if (w, h) != im.size and w > 0 and h > 0:
                                im = im.resize((w, h), Image.NEAREST)
                            if o.get("rotation"):
                                log.warn(f"tile object rotation ignored in {name}")
                            paste(canvas, im, o["x"], o["y"] - im.height, op)
            log.d["text_objects"] += texts
            log.d["tile_objects"] += tobjs
            rec.update({"objects": len(L.get("objects", [])), "texts": texts, "tile_objects": tobjs})
        elif t == "imagelayer":
            log.d["image_layers"] += 1
            if a.mode == "tiled" and vis and L.get("image"):
                p = resolve_image(base, L["image"], root, log)
                if p:
                    paste(canvas, open_rgba(p), ox, oy, op)
            rec["drawn"] = a.mode == "tiled"
        log.d["layers"].append(rec)
    if not entities_done and ents_draw:
        log.warn("no floorLayer object layer: entities drawn on top of all layers")
        draw_entities()

    flat_img = Image.new("RGBA", (W, H), bg_rgb + (255,))
    flat_img.alpha_composite(canvas)
    out_full = a.out + "__32px.png"
    out_prev = a.out + "__preview.png"
    flat_img.convert("RGB").save(out_full, optimize=True)
    preview(flat_img, a.preview).convert("RGB").save(out_prev, optimize=True)
    log.d["outputs"] = [out_full, out_prev]
    log.d["size_px"] = [W, H]
    log.d["size_tiles"] = [m["width"], m["height"]]

    if a.overlay and wam is not None:
        ov = flat_img.copy()
        # dim the shell a little so markers read
        dim = Image.new("RGBA", ov.size, (0, 0, 0, 70))
        ov.alpha_composite(dim)
        ov = ov.convert("RGB")  # ImageDraw only blends RGBA fills onto RGB images
        d = ImageDraw.Draw(ov, "RGBA")
        f_area = load_font(22, True)
        for ar in wam.get("areas", []) or []:
            x, y, w, h = ar.get("x", 0), ar.get("y", 0), ar.get("width", 0), ar.get("height", 0)
            kinds = [p.get("type", "") for p in ar.get("properties", []) or []]
            colr = (0, 220, 255) if "jitsiRoomProperty" in kinds else (255, 120, 0) if any(
                "egaphone" in k for k in kinds) else (200, 200, 200)
            d.rectangle([x, y, x + w, y + h], outline=colr + (255,), width=4, fill=colr + (28,))
            label = (ar.get("name") or "").strip() or "(unnamed)"
            short = ",".join(sorted(set(k.replace("Property", "").replace("Megaphone", "Mega") for k in kinds)))
            d.text((x + 6, y + 4), f"{label} [{short}]", font=f_area, fill=(255, 255, 255, 255),
                   stroke_width=3, stroke_fill=(0, 0, 0, 255))
        for e in ents_missing:
            c = CAT_COL[category(e["name"])]
            d.rectangle([e["x"] + 4, e["y"] + 4, e["x"] + 28, e["y"] + 28], fill=c + (210,), outline=(0, 0, 0, 255),
                        width=2)
        # legend
        f_leg = load_font(26, True)
        lx, ly = 12, 12
        d.rectangle([lx - 6, ly - 6, lx + 760, ly + 40], fill=(0, 0, 0, 190))
        xx = lx
        for c in ("seat", "table", "plant", "tech", "other"):
            d.rectangle([xx, ly + 4, xx + 24, ly + 28], fill=CAT_COL[c] + (255,), outline=(0, 0, 0, 255))
            d.text((xx + 30, ly), c, font=f_leg, fill=(255, 255, 255, 255))
            xx += 30 + int(d.textlength(c, font=f_leg)) + 26
        d.text((xx, ly), "= entity position (image not available)", font=load_font(20), fill=(255, 255, 255, 255))
        out_ov = a.out + "__overlay_preview.png"
        preview(ov, a.preview).convert("RGB").save(out_ov, optimize=True)
        ov.convert("RGB").save(a.out + "__overlay_32px.png", optimize=True)
        log.d["outputs"] += [out_ov, a.out + "__overlay_32px.png"]
        log.d["entities_missing_names"] = sorted({e["name"] for e in ents_missing})

    if a.log:
        with open(a.log, "w", encoding="utf-8") as fh:
            json.dump(log.d, fh, indent=1)
    s = log.d
    print(f"{a.map}: {W}x{H}px layers={sum(1 for r in s['layers'] if r.get('drawn'))} drawn, "
          f"gid_err={s['gid_errors']} missing_img={len(s['missing_images'])} fallback={len(s['fallback_images'])} "
          f"texts={s['text_objects']} tileobjs={s['tile_objects']} imagelayers={s['image_layers']} "
          f"entities={s['entities']} warnings={s['warnings']}")


if __name__ == "__main__":
    main()
