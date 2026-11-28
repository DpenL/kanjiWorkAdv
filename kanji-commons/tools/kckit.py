#!/usr/bin/env python3
"""kckit - authoring kit for Kanji Commons rooms (WorkAdventure, LimeZu style).

    import sys; sys.path.insert(0, "<K>/tools"); import kckit as kc
    r = kc.Room("meeting-a", 12, 10, title="Meeting room A")
    s = r.walls((0, 0, 12, 10), "linen", floor="planks-pale", doors=[("S", 5)], windows=[("N", 2), ("N", 8)])
    r.table_set("Table 224x96", 2.5, 4, "Conference Chair", north=4, south=4, west=1, east=1)
    r.arrival((5, 8, 2, 1))
    r.save(); r.check(); r.render()

Tiled .tmj holds floors, walls, collisions, the start layer and floorLayer; the .wam holds furniture
entities and areas. Coordinates are tiles (32 px) unless a parameter says px. Rectangles are
(x, y, w, h). See docs/KIT.md for the guide and `python3 -I kckit.py --help` for the CLI.
"""
import argparse
import difflib
import json
import math
import os
import re
import subprocess
import sys
import uuid
from collections import deque

HERE = os.path.dirname(os.path.abspath(__file__))
K = os.path.dirname(HERE)
SP = os.path.dirname(K)
LIB = os.environ.get("KCKIT_COLLECTIONS", os.path.join(SP, "wa-cache", "lib"))
SCHEMA_DIR = os.environ.get("KCKIT_SCHEMAS", os.path.join(SP, "ref", "wa-docs", "docs", "schema"))
TILESET_DIR = os.path.join(K, "tilesets", "limezu")
RENDERER = os.path.join(HERE, "render_tiled.py")
MAPS_DIR = os.path.join(K, "maps")
RENDERS_DIR = os.path.join(K, "renders")
CATALOG_DIR = os.path.join(K, "docs", "catalog")
TILE = 32
WAM_VERSION = "2.0.0"   # what the presets use; map-storage migrates it to 2.1.0 on load
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

# --------------------------------------------------------------------------------------------
# Tilesets: identical names, order, firstgids and tile properties to wam-preset-small-workshop
# --------------------------------------------------------------------------------------------
#          name                                   file                                      cols count  w    h     firstgid
TILESETS = [
    ("modern_interiors_1", "modern_interiors_1.png", 19, 4351, 608, 7328, 1),
    ("modern_interiors_2", "modern_interiors_2.png", 19, 4180, 608, 7040, 4352),
    ("office_interiors", "office_interiors.png", 22, 528, 704, 768, 8532),
    ("walls_floor_tileset", "walls_floor_tileset.png", 40, 2320, 1280, 1856, 9060),
    ("wordings", "wordings.png", 3, 24, 96, 256, 11380),
    ("special_zones", "special_zones.png", 6, 12, 192, 64, 11404),
    ("LimeZu_24_User_Interface_32x32_edited", "LimeZu_24_User_Interface_32x32_edited.png", 18, 252, 576, 448, 11416),
    ("posters", "posters.png", 5, 110, 160, 704, 11668),
    ("WA_User_Interface", "WA_User_Interface.png", 13, 273, 416, 672, 11778),
]
TILE_PROPS = {  # exactly what the preset declares: tiles that collide wherever they are drawn
    "walls_floor_tileset": [{"id": 1468, "properties": [{"name": "collides", "type": "bool", "value": True}]}],
    "special_zones": [{"id": 0, "properties": [{"name": "collides", "type": "bool", "value": True}]}],
}
FIRSTGID = {t[0]: t[6] for t in TILESETS}
MAXGID = TILESETS[-1][6] + TILESETS[-1][3] - 1
WF = "walls_floor_tileset"


def gid(tileset, tile_id):
    """Global tile id for tile `tile_id` (0-based, row-major) of a tileset."""
    return FIRSTGID[tileset] + tile_id


BLOCK = gid("special_zones", 0)   # "BLOCK" tile, collides (collisions layer)
START = gid("special_zones", 1)   # "START" tile (start layer)

# --------------------------------------------------------------------------------------------
# LimeZu room builder (walls_floor_tileset.png, 40 columns)
#
# Walls are LimeZu "thin" walls: a 14 px white bar hugging the room, drawn inside the wall tile:
#   west wall  = bar in the right part of its column (VR), east wall = left part (VL),
#   south wall = bar in the top 12 px of its row (H), north wall = 2-tile face whose top 12 px
#   are the bar. Junctions are small boxes (LimeZu's own corner pieces).
# --------------------------------------------------------------------------------------------
BARS_DARK = dict(TL=1260, TR=1262, VR=1300, VL=1302, BOX_R=1340, H=1341, BOX_L=1342, H_END_R=1664, H_END_L=1665)
BARS_TWOTONE = dict(TL=1240, TR=1242, VR=1280, VL=1282, BOX_R=1320, H=1321, BOX_L=1322, H_END_R=None, H_END_L=None)


def _upper_bars(block):
    """Bar set of an upper sheet block (two-tone outlines). Blocks are 10x10 tiles, 4 per row."""
    bx, by = (block % 4) * 10, (block // 4) * 10

    def o(r, c):
        return (by + r) * 40 + bx + c
    return dict(TL=o(1, 0), TR=o(1, 3), VR=o(2, 0), VL=o(2, 3), BOX_R=o(5, 0), H=o(5, 1), BOX_L=o(5, 3),
                H_END_R=None, H_END_L=None)


# name: (face top Middle, Left end, Right end, bar set, note). Face bottoms are the tile below (+40).
_WALL_TABLE = {
    # plain / contemporary (dark outlines)
    "linen":        (1261, 1307, 1227, None, "beige check wallpaper, warm neutral"),
    "sand":         (1243, 1287, 1207, "A", "plain sand beige"),
    "sage":         (1763, 1848, 1768, None, "grey-green, calm contemporary"),
    "steel":        (1801, 1847, 1767, None, "cool blue-grey"),
    "taupe":        (1813, 1859, 1779, None, "warm grey-brown"),
    "sky":          (1323, 1288, 1208, "A", "light blue"),
    "teal":         (1303, 1309, 1229, None, "deep teal (small-workshop lobby)"),
    "coral":        (1241, 1289, 1209, "A", "salmon red"),
    "crimson":      (1383, 1310, 1230, None, "dark red"),
    "rose-check":   (1223, 1308, 1228, None, "pink check wallpaper"),
    "cocoa":        (1935, 1861, 1781, None, "plain brown"),
    # stripes / panels / wood (dark outlines)
    "mauve-stripe": (1855, 1860, 1780, None, "fine vertical pink-brown stripes"),
    "cocoa-stripe": (1251, 1297, 1217, None, "brown with orange pin stripes"),
    "lattice":      (1213, 1299, 1219, None, "dark wood lattice"),
    "oak":          (1923, 1850, 1770, None, "orange oak planks"),
    "red-wood":     (1843, 1849, 1769, None, "red-brown planks"),
    "walnut":       (2003, 1851, 1771, None, "dark walnut planks"),
    "driftwood":    (1775, 1862, 1782, None, "horizontal grey-brown planks"),
    # classic LimeZu wallpapers (upper sheet blocks, two-tone outlines)
    "mint":         (51, 139, 59, 1, "mint wallpaper with ornament band"),
    "terracotta":   (61, 149, 69, 2, "terracotta wallpaper with key-pattern band"),
    "violet":       (71, 159, 79, 3, "violet wallpaper with band"),
    "blush":        (441, 528, 448, 4, "pink vertical stripes"),
    "ivory":        (451, 538, 458, 5, "ivory plaster, plain"),
    "butter":       (461, 548, 468, 6, "pale yellow with band"),
    "birch":        (471, 558, 478, 7, "light birch panels"),
    "red-panel":    (841, 928, 848, 8, "red wood panelling"),
    "shoji-dark":   (851, 938, 858, 9, "dark wood frame panels (Japanese feel)"),
    "shoji-orange": (861, 948, 868, 10, "orange wood frame panels (Japanese feel)"),
}
WALL_STYLES = {}
for _n, (_m, _l, _r, _blk, _note) in _WALL_TABLE.items():
    if _blk is None:
        _bars, _fam = BARS_DARK, "dark"
    elif _blk == "A":
        _bars, _fam = BARS_TWOTONE, "two-tone"
    else:
        _bars, _fam = _upper_bars(_blk), "two-tone"
    WALL_STYLES[_n] = dict(M=_m, L=_l, R=_r, bars=_bars, note=_note, family=_fam)

# Floors: top-left tile A of a 2x2 shadow block: A corner shadow, A+1 top shadow, A+40 left shadow, A+41 plain.
_FLOOR_TABLE = {
    "planks-pale": (1360, "pale vertical planks"),
    "wood-honey": (2179, "honey horizontal planks"),
    "wood-dark": (2172, "dark vertical planks"),
    "planks-light": (931, "light planks, classic"),
    "planks-orange": (941, "orange planks, classic"),
    "herringbone": (921, "red herringbone parquet"),
    "parquet-light": (541, "light basket-weave parquet"),
    "wood-grey": (551, "weathered grey planks"),
    "tatami": (2092, "olive straw, tatami-like"),
    "plain-beige": (1680, "plain beige (small-workshop floor)"),
    "plain-cream": (2184, "plain cream"),
    "plain-taupe": (2160, "plain taupe"),
    "plain-slate": (2240, "plain slate grey"),
    "plain-mint": (2104, "plain mint"),
    "plain-lavender": (1944, "plain lavender"),
    "plain-terracotta": (2024, "plain terracotta"),
    "concrete": (1932, "smooth grey concrete"),
    "carpet-grey": (2080, "grey textured carpet"),
    "carpet-taupe": (2000, "taupe textured carpet"),
    "carpet-mocha": (1920, "mocha textured carpet"),
    "square-beige": (1440, "beige square pattern"),
    "square-tan": (1520, "tan square pattern"),
    "square-brown": (1370, "brown ornate squares"),
    "diagonal-beige": (1600, "beige diagonal weave"),
    "check-rose": (1460, "rose check"),
    "check-blue": (1380, "blue check"),
    "checker-brown": (1610, "brown/grey checkerboard"),
    "maze-grey": (1540, "grey maze pattern"),
    "circle-rose": (1620, "rose circles"),
    "circle-brown": (1700, "brown circles"),
    "tile-rose": (2252, "large rose tiles"),
    "tiles-cream": (121, "cream tiles, classic"),
    "tiles-mint": (131, "mint ornament tiles, classic"),
    "tiles-terracotta": (141, "terracotta tiles, classic"),
    "ornament-violet": (151, "violet ornament tiles, classic"),
    "ornament-pink": (521, "pink ornament tiles, classic"),
    "stripe-cream": (531, "cream/orange stripes, classic"),
}
FLOOR_STYLES = {n: dict(A=a, note=note) for n, (a, note) in _FLOOR_TABLE.items()}

# 2x2 windows from modern_interiors_1 (tile ids TL, TR, BL, BR) that sit exactly on a 2-tile wall face
WINDOWS = {
    "wood-light": (4210, 4211, 4229, 4230),
    "wood-dark": (4208, 4209, 4227, 4228),
    "wood-red": (4244, 4245, 4263, 4264),
    "wood-pale": (4246, 4247, 4265, 4266),
}

ENTITY_COLLECTIONS = [  # copied from wam-preset-small-workshop/map.wam (WA loads them in this order, last wins)
    "https://play.workadventu.re/collections/FurnitureCollection.json",
    "https://play.workadventu.re/collections/OfficeCollection.json",
    "https://limezu.workadventu.re/LimeZu_Modern_Exterior.json",
    "https://limezu.workadventu.re/LimeZu_Modern_Interior.json",
    "https://limezu.workadventu.re/LimeZu_Modern_Office.json",
    "https://limezu-entities-julio.workadventu.re/modern-office/collection.json",
    "https://limezu-entities-julio.workadventu.re/modern-interior/collection.json",
    "https://limezu-entities-julio.workadventu.re/modern-exterior/collection.json",
]

TILE_LAYERS = ["start", "collisions", "floor", "walls", "walls2", "belowFurniture", "furniture",
               "abovePlayer1", "abovePlayer2"]
_UUID_NS = uuid.UUID("6b1d3c2e-8f4a-4e7b-9a51-4b2c0de0a7c1")


class KitError(Exception):
    pass


class UnknownEntity(KitError):
    def __init__(self, name, suggestions):
        self.name, self.suggestions = name, suggestions
        msg = f"unknown entity {name!r}"
        if suggestions:
            msg += "; closest: " + ", ".join(repr(s) for s in suggestions)
        super().__init__(msg)


def _rect_cells(rect):
    x, y, w, h = rect
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            yield (xx, yy)


def _close(name, choices, n=8):
    low = {c.lower(): c for c in choices}
    out = [low[m] for m in difflib.get_close_matches(name.lower(), list(low), n=n, cutoff=0.55)]
    words = [w for w in re.split(r"\W+", name.lower()) if len(w) > 2]
    for c in sorted(choices):
        if len(out) >= n:
            break
        if c not in out and any(w in c.lower() for w in words):
            out.append(c)
    return out[:n]


# --------------------------------------------------------------------------------------------
# Entity catalog (local mirror of the hosted collections)
# --------------------------------------------------------------------------------------------
class Catalog:
    """Index of every entity prefab in the local mirror, in the order WA loads them."""

    def __init__(self, lib=LIB):
        self.lib = lib
        self.items = {}        # prefab id -> item (last definition wins, like WA)
        self.shadowed = set()  # prefab ids defined twice with different images
        self._sizes = {}
        for url in ENTITY_COLLECTIONS:
            host_path = url.split("://", 1)[1]
            path = os.path.join(lib, host_path)
            if not os.path.isfile(path):
                continue
            with open(path, encoding="utf-8") as fh:
                c = json.load(fh)
            cname = c["collectionName"]
            base = os.path.dirname(path)
            limezu = "limezu" in url
            for it in c.get("collection", []):
                pid = f"{cname}:{it['name']}:{it['color']}:{it['direction']}"
                item = dict(id=pid, collection=cname, name=it["name"], color=it["color"],
                            direction=it["direction"], tags=list(it.get("tags", [])) + list(c.get("tags", [])),
                            image=os.path.join(base, it.get("imagePath", "")),
                            collisionGrid=it.get("collisionGrid"), depthOffset=it.get("depthOffset", 0) or 0,
                            source=url, limezu=limezu)
                old = self.items.get(pid)
                if old is not None and not _same_file(old["image"], item["image"]):
                    self.shadowed.add(pid)
                self.items[pid] = item
        self.names = sorted({it["name"] for it in self.items.values()})

    def size(self, item):
        """Pixel size (w, h) of an item's image."""
        p = item["image"]
        if p not in self._sizes:
            from PIL import Image
            with Image.open(p) as im:
                self._sizes[p] = im.size
        return self._sizes[p]

    def bbox(self, item):
        """Opaque pixel bounding box (x0, y0, x1, y1) of an item's image."""
        p = item["image"]
        key = ("bbox", p)
        if key not in self._sizes:
            from PIL import Image
            with Image.open(p) as im:
                self._sizes[key] = im.convert("RGBA").getbbox() or (0, 0) + im.size
        return self._sizes[key]

    def variants(self, name, collection=None):
        n = name.lower()
        return [it for it in self.items.values()
                if it["name"].lower() == n and (collection is None or it["collection"] == collection)]

    def resolve(self, name, color=None, direction="Down", collection=None, limezu_only=True):
        """Return the catalog item for name/color/direction, or raise UnknownEntity / KitError."""
        cands = self.variants(name, collection)
        if limezu_only:
            cands = [c for c in cands if c["limezu"]] or cands
        if not cands:
            raise UnknownEntity(name, _close(name, self.names))
        dirs = sorted({c["direction"] for c in cands})
        by_dir = [c for c in cands if c["direction"].lower() == str(direction).lower()]
        if not by_dir:
            raise KitError(f"{name!r} has no direction {direction!r}; available: {', '.join(dirs)}")
        if color:
            want = color.lower().lstrip("#")
            by_col = [c for c in by_dir if c["color"].lower().lstrip("#") == want]
            if not by_col:
                cols = sorted({c["color"] for c in by_dir})
                raise KitError(f"{name!r} {direction} has no color {color!r}; available: {', '.join(cols)}")
            by_dir = by_col
        cols = {c["collection"] for c in by_dir}
        if len(cols) > 1 and collection is None:
            by_dir = [c for c in by_dir if c["collection"] == sorted(cols)[-1]]
        return by_dir[0]

    def search(self, pattern, tags=None, limezu_only=True):
        """Items whose name matches regex `pattern` (case-insensitive) or carry one of `tags`."""
        rx = re.compile(pattern, re.I) if pattern else None
        tagset = {t.lower() for t in (tags or [])}
        out = []
        for it in self.items.values():
            if limezu_only and not it["limezu"]:
                continue
            ok = bool(rx and rx.search(it["name"]))
            if not ok and tagset:
                ok = any(t.lower() in tagset for t in it["tags"])
            if ok:
                out.append(it)
        return out


def _same_file(a, b):
    if a == b:
        return True
    try:
        if os.path.getsize(a) != os.path.getsize(b):
            return False
        with open(a, "rb") as fa, open(b, "rb") as fb:
            return fa.read() == fb.read()
    except OSError:
        return False


_CATALOG = None


def catalog():
    global _CATALOG
    if _CATALOG is None:
        _CATALOG = Catalog()
    return _CATALOG


def footprint(name, color=None, direction="Down", collection=None):
    """Pixel size and collision info of an entity: dict(w, h, tiles_w, tiles_h, collisionGrid, depthOffset, id)."""
    cat = catalog()
    it = cat.resolve(name, color, direction, collection)
    w, h = cat.size(it)
    return dict(id=it["id"], w=w, h=h, tiles_w=math.ceil(w / TILE), tiles_h=math.ceil(h / TILE),
                collisionGrid=it["collisionGrid"], depthOffset=it["depthOffset"], color=it["color"],
                image=it["image"])


# --------------------------------------------------------------------------------------------
# Area property helpers (exact JSON shapes of the WAM schema / presets)
# --------------------------------------------------------------------------------------------
def _pid():
    return str(uuid.uuid4())


def prop_start(default=True):
    return {"id": _pid(), "type": "start", "isDefault": bool(default)}


def prop_jitsi(room_name, trigger=None, width=None, closable=True):
    p = {"id": _pid(), "type": "jitsiRoomProperty", "closable": closable, "jitsiRoomConfig": {},
         "hideButtonLabel": True, "roomName": room_name}
    if trigger:
        p["trigger"] = trigger          # "onenter" | "onaction" | "onicon"
    if width:
        p["width"] = width
    return p


def prop_livekit(room_name, muted=True):
    """Hosted "Meeting room" (preferred over Jitsi in the hosted world)."""
    return {"id": _pid(), "type": "livekitRoomProperty", "roomName": room_name,
            "livekitRoomConfig": {"startWithAudioMuted": bool(muted), "startWithVideoMuted": False}}


def prop_highlight():
    return {"id": _pid(), "type": "highlight"}


def prop_website(link, trigger=None, trigger_message=None, new_tab=False, width=None, closable=True):
    p = {"id": _pid(), "type": "openWebsite", "closable": closable, "link": link, "newTab": bool(new_tab),
         "hideButtonLabel": True}
    if trigger:
        p["trigger"] = trigger
    if trigger_message:
        p["triggerMessage"] = trigger_message
    if width:
        p["width"] = width
    return p


def prop_silent():
    return {"id": _pid(), "hideButtonLabel": True, "type": "silent"}


def prop_exit(url, area_name=""):
    return {"id": _pid(), "type": "exit", "url": url, "areaName": area_name}


def prop_tooltip(content, duration=4):
    """duration is in SECONDS (WA multiplies by 1000); 0 keeps the text up while you stand in the area."""
    return {"id": _pid(), "type": "tooltipPropertyData", "content": content, "duration": duration}


def prop_focusable(zoom_margin=None):
    p = {"id": _pid(), "hideButtonLabel": True, "type": "focusable"}
    if zoom_margin is not None:
        p["zoom_margin"] = zoom_margin
    return p


def prop_description(text, searchable=False):
    return {"id": _pid(), "type": "areaDescriptionProperties", "description": text, "searchable": searchable}


# --------------------------------------------------------------------------------------------
# Room
# --------------------------------------------------------------------------------------------
class Shell:
    """What walls() built: outer rect, interior (walkable) rect and the face rows."""

    def __init__(self, rect, style):
        self.x, self.y, self.w, self.h = rect
        self.rect = rect
        self.style = style
        self.interior = (self.x + 1, self.y + 2, self.w - 2, self.h - 3)
        self.face_y = self.y              # face top row (bar at its top 12 px)
        self.floor_y = self.y + 2         # first walkable row
        self.left, self.right = self.x + 1, self.x + self.w - 2      # first/last walkable column
        self.bottom = self.y + self.h - 2  # last walkable row

    def __repr__(self):
        return f"Shell(rect={self.rect}, interior={self.interior})"


class Room:
    """One WorkAdventure map (.tmj + .wam). Sizes and positions are in tiles."""

    def __init__(self, room_id, w, h, title=None, description="", script=None, out_dir=None):
        if not re.match(r"^[a-z0-9][a-z0-9_-]*$", room_id):
            raise KitError("room id must be lowercase letters, digits, - or _")
        self.id, self.w, self.h = room_id, int(w), int(h)
        self.title = title or room_id
        self.description = description
        self.script = script
        self.out_dir = out_dir or os.path.join(MAPS_DIR, room_id)
        self.copyright = ("Map: Kanji Commons. Tiles and entities: LimeZu (Modern Interiors/Office), "
                          "WorkAdventure resources license, see LICENSE.assets.")
        self.raw = {n: {} for n in TILE_LAYERS}   # user tiles: layer -> {(x, y): gid}
        self._floor = {}
        self._face = {}
        self._vr, self._vl, self._hb = {}, {}, {}
        self._gaps = {}
        self._windows = {}
        self._user_collide, self._user_free = set(), set()
        self.shells = []
        self.entities = {}
        self._ent_items = {}
        self.areas = []
        self._n = 0
        self.warnings = []
        self.tmj_path = self.wam_path = None
        self._built = None

    # ---- small utilities ------------------------------------------------------------------
    def _uid(self, kind):
        self._n += 1
        return str(uuid.uuid5(_UUID_NS, f"{self.id}:{kind}:{self._n}"))

    def inside(self, x, y):
        return 0 <= x < self.w and 0 <= y < self.h

    def _check_rect(self, rect, what):
        x, y, w, h = rect
        if w <= 0 or h <= 0 or x < 0 or y < 0 or x + w > self.w or y + h > self.h:
            raise KitError(f"{what} rect {rect} is outside the {self.w}x{self.h} map")

    def warn(self, msg):
        if msg not in self.warnings:
            self.warnings.append(msg)

    # ---- floors & walls -------------------------------------------------------------------
    def floor(self, style, rect):
        """Paint floor `style` (see FLOOR_STYLES) on rect. Wall shadows are added automatically."""
        if style not in FLOOR_STYLES:
            raise KitError(f"unknown floor style {style!r}; closest: {_close(style, FLOOR_STYLES)}")
        self._check_rect(rect, "floor")
        for c in _rect_cells(rect):
            self._floor[c] = style
        self._built = None

    def walls(self, rect, style, doors=(), windows=(), floor=None):
        """Enclose rect (outer bounds, tiles) with LimeZu walls of `style`.

        Layout: north wall = rows y, y+1 (2-tile face), west wall = column x, east wall = column x+w-1,
        south wall = row y+h-1. Walkable interior = (x+1, y+2, w-2, h-3).
        doors:   ("N"|"S", at, width=2) with `at` = column offset from x (opening x+at .. x+at+width-1),
                 ("W"|"E", at, width=2) with `at` = row offset from y.
        windows: ("N", at, kind="wood-light") 2-tile window on the north face at column x+at.
        floor:   floor style for the interior and the door openings.
        Rooms that share a wall overlap by one tile (B.x = A.x + A.w - 1, or B.y = A.y + A.h - 1).
        """
        if style not in WALL_STYLES:
            raise KitError(f"unknown wall style {style!r}; closest: {_close(style, WALL_STYLES)}")
        self._check_rect(rect, "walls")
        x, y, w, h = rect
        if w < 4 or h < 5:
            raise KitError("a walled room needs at least 4x5 tiles (2 face rows + 1 walkable row + walls)")
        st = WALL_STYLES[style]
        bars = st["bars"]
        for cx in range(x + 1, x + w - 1):
            self._face[(cx, y)] = (style, "T")
            self._face[(cx, y + 1)] = (style, "B")
        for cy in range(y, y + h):
            self._vr[(x, cy)] = bars
            self._vl[(x + w - 1, cy)] = bars
        for cx in range(x, x + w):
            self._hb[(cx, y + h - 1)] = bars
        shell = Shell(rect, style)
        if floor:
            self.floor(floor, shell.interior)
        for d in doors:
            self._door(shell, d, floor)
        for win in windows:
            self._window(shell, win)
        self.shells.append(shell)
        self._built = None
        return shell

    def _door(self, shell, d, floor_style):
        if isinstance(d, dict):
            side, at, width = d["side"], d["at"], d.get("width", 2)
        else:
            side, at = d[0], d[1]
            width = d[2] if len(d) > 2 else 2
        side = side.upper()
        x, y, w, h = shell.rect
        if side in ("N", "S"):
            if at < 1 or at + width > w - 1:
                raise KitError(f"door {d}: must lie within columns 1..{w - 2} of the room")
            rows = [y, y + 1] if side == "N" else [y + h - 1]
            cells = [(x + at + i, r) for i in range(width) for r in rows]
            if side == "N" and (at == 2 or at + width == w - 3):
                self.warn(f"door {d} in room at {shell.rect} leaves a 1-tile face stub; move it by one tile")
        elif side in ("W", "E"):
            if at < 2 or at + width > h - 1:
                raise KitError(f"door {d}: must lie within rows 2..{h - 2} of the room (below the face)")
            col = x if side == "W" else x + w - 1
            cells = [(col, y + at + i) for i in range(width)]
        else:
            raise KitError(f"door side must be N, S, W or E, got {side!r}")
        if width < 2:
            self.warn(f"door {d} is 1 tile wide; 2 tiles read better and avoid jams")
        for c in cells:
            self._gaps[c] = floor_style or self._floor.get(c)

    def _window(self, shell, win):
        side, at = win[0].upper(), win[1]
        kind = win[2] if len(win) > 2 else "wood-light"
        if side != "N":
            raise KitError("windows go on the north wall (the only wall with a visible face)")
        if kind not in WINDOWS:
            raise KitError(f"unknown window {kind!r}; choose from {sorted(WINDOWS)}")
        x, y, w, h = shell.rect
        if at < 1 or at + 2 > w - 1:
            raise KitError(f"window {win}: must lie within columns 1..{w - 2}")
        tl, tr, bl, br = WINDOWS[kind]
        for (dx, dy), t in zip(((0, 0), (1, 0), (0, 1), (1, 1)), (tl, tr, bl, br)):
            self._windows[(x + at + dx, y + dy)] = gid("modern_interiors_1", t)

    def partition(self, x, y, length, direction="down", style="linen"):
        """Thin interior wall. direction "down": bar in the right part of column x, rows y..y+length-1
        (start it on the face top row to join the north wall). direction "right": bar in the top of row y,
        columns x..x+length-1 (a low divider; for a full wall build two rooms that share it)."""
        bars = WALL_STYLES[style]["bars"]
        if direction == "down":
            cells = [(x, y + i) for i in range(length)]
            target = self._vr
        elif direction == "right":
            cells = [(x + i, y) for i in range(length)]
            target = self._hb
        else:
            raise KitError("direction must be 'down' or 'right'")
        for c in cells:
            if not self.inside(*c):
                raise KitError(f"partition cell {c} outside the map")
            target[c] = bars
        self._built = None

    def tile(self, layer, x, y, tileset, tile_id):
        """Raw tile on any tile layer (posters, rugs, ...). tile_id is 0-based in that tileset."""
        if layer not in TILE_LAYERS:
            raise KitError(f"layer must be one of {TILE_LAYERS}")
        self.raw[layer][(x, y)] = gid(tileset, tile_id) if tile_id is not None else 0
        self._built = None

    def collide(self, rect):
        """Mark tiles as blocked in the collisions layer."""
        self._check_rect(rect, "collide")
        self._user_collide.update(_rect_cells(rect))
        self._built = None

    def free(self, rect):
        """Force tiles walkable (overrides automatic collisions)."""
        self._check_rect(rect, "free")
        self._user_free.update(_rect_cells(rect))
        self._built = None

    # ---- furniture -------------------------------------------------------------------------
    def place(self, name, color=None, direction="Down", x=0, y=0, *, px=False, collection=None,
              collide=None, label=None):
        """Add a furniture entity. x, y = top-left of the image in tiles (floats ok) or pixels (px=True).
        collide: None = rely on the prefab's collisionGrid (if it has one);
                 True = block the whole footprint in the tmj; (dx, dy, w, h) = block that tile rect
                 relative to the entity's top-left tile; False = never.
        Returns the entity id."""
        cat = catalog()
        it = cat.resolve(name, color, direction, collection)
        if it["id"] in cat.shadowed:
            self.warn(f"{it['id']} is defined twice in the collections with different images; "
                      "WA shows the last one (renders match WA)")
        X, Y = (int(round(x)), int(round(y))) if px else (int(round(x * TILE)), int(round(y * TILE)))
        eid = self._uid("entity")
        ent = {"prefabRef": {"id": it["id"], "collectionName": it["collection"]}, "x": X, "y": Y, "properties": []}
        if label:
            ent["name"] = label
        self.entities[eid] = ent
        self._ent_items[eid] = it
        w, h = cat.size(it)
        if X % TILE or Y % TILE:
            if it["collisionGrid"]:
                self.warn(f"{name} at px ({X},{Y}) is not tile-aligned; WA snaps its collisionGrid to the tile grid")
        if collide is True:
            self.collide((X // TILE, Y // TILE, math.ceil((X % TILE + w) / TILE), math.ceil((Y % TILE + h) / TILE)))
        elif isinstance(collide, (tuple, list)):
            dx, dy, cw, ch = collide
            self.collide((X // TILE + dx, Y // TILE + dy, cw, ch))
        self._built = None
        return eid

    def footprint(self, name, color=None, direction="Down"):
        return footprint(name, color, direction)

    def wall_item(self, name, x, shell, color=None, direction="Down", **kw):
        """Hang a wall-mounted item (painting, scroll, clock, whiteboard...) on shell's north face:
        its visible pixels are centred vertically between the bar and the baseboard. x = left edge (tiles)."""
        cat = catalog()
        it = cat.resolve(name, color, direction)
        bx0, by0, bx1, by1 = cat.bbox(it)
        top, bottom = shell.face_y * TILE + 13, shell.face_y * TILE + 2 * TILE - 5
        bh = by1 - by0
        y = top + (bottom - top - bh) // 2 - by0 if bh <= bottom - top else bottom - by1
        return self.place(name, it["color"], direction, x * TILE, y, px=True, **kw)

    def against_wall(self, name, x, shell, color=None, direction="Down", **kw):
        """Floor furniture backed against shell's north wall (bookshelves, plants, vending machines):
        the visible bottom sits on the first walkable row. x = left edge (tiles)."""
        cat = catalog()
        it = cat.resolve(name, color, direction)
        by1 = cat.bbox(it)[3]
        y = (shell.floor_y + 1) * TILE - by1
        return self.place(name, it["color"], direction, x * TILE, y, px=True, **kw)

    def row(self, name, x, y, n, step=1.0, color=None, direction="Down", **kw):
        """n copies of an item in a row, left edges at x, x+step, ... (tiles). Returns entity ids."""
        return [self.place(name, color, direction, x + i * step, y, **kw) for i in range(n)]

    def table_set(self, table, x, y, chair, north=0, south=0, west=0, east=0, *, table_color=None,
                  chair_color=None, table_direction="Down", overlap=12):
        """A table at tile (x, y) with chairs tucked around it: `north` chairs facing Down along the top
        edge, `south` facing Up along the bottom, `west`/`east` facing Right/Left at the ends. Positions
        come from the sprites' visible bounding boxes; draw order is kept correct (north chairs behind
        the table, south chairs in front). Returns dict(table=id, chairs=[ids], seats=[(tx, ty)])."""
        cat = catalog()
        tit = cat.resolve(table, table_color, table_direction)
        tw, th = cat.size(tit)
        tb = cat.bbox(tit)
        X, Y = int(round(x * TILE)), int(round(y * TILE))
        tid = self.place(table, tit["color"], table_direction, X, Y, px=True)
        t_sort = Y + th + tit["depthOffset"]
        tx0, ty0, tx1, ty1 = X + tb[0], Y + tb[1], X + tb[2], Y + tb[3]
        chairs, seats = [], []

        def put(direction, n, horizontal):
            cit = cat.resolve(chair, chair_color, direction)
            cw, ch = cat.size(cit)
            cb = cat.bbox(cit)
            for i in range(n):
                if horizontal:
                    slot = (tx1 - tx0) / n
                    cx = int(round(tx0 + slot * (i + 0.5) - (cb[0] + cb[2]) / 2))
                    if direction == "Down":
                        cy = ty0 + overlap - cb[3]
                        if cy + ch + cit["depthOffset"] >= t_sort:
                            cy = t_sort - ch - cit["depthOffset"] - 1
                    else:
                        cy = ty1 - overlap + 2 - cb[1]
                        if cy + ch + cit["depthOffset"] <= t_sort:
                            cy = t_sort - ch - cit["depthOffset"] + 1
                else:
                    slot = (ty1 - ty0) / n
                    cy = int(round(ty0 + slot * (i + 0.5) - (cb[1] + cb[3]) / 2))
                    cx = tx0 - cb[2] - 2 if direction == "Right" else tx1 - cb[0] + 2
                chairs.append(self.place(chair, cit["color"], direction, cx, cy, px=True))
                seats.append(((cx + (cb[0] + cb[2]) // 2) // TILE, (cy + cb[3] - 6) // TILE))
        put("Down", north, True)
        put("Up", south, True)
        put("Right", west, False)
        put("Left", east, False)
        return dict(table=tid, chairs=chairs, seats=seats)

    # ---- areas -----------------------------------------------------------------------------
    def area(self, name, rect, props=(), *, px=False):
        """Add a WAM area. rect in tiles (or px=True). props: list of prop_* dicts."""
        if isinstance(props, dict):
            props = [props]
        x, y, w, h = rect
        if not px:
            x, y, w, h = x * TILE, y * TILE, w * TILE, h * TILE
        if x < 0 or y < 0 or x + w > self.w * TILE or y + h > self.h * TILE:
            raise KitError(f"area {name!r} {rect} is outside the map")
        a = {"id": self._uid("area"), "x": x, "y": y, "width": w, "height": h, "visible": True,
             "name": name, "properties": list(props)}
        if any(o["name"] == name for o in self.areas):
            self.warn(f"area name {name!r} used twice")
        self.areas.append(a)
        return a

    # conventions from BRIEF.md -------------------------------------------------------------
    def arrival(self, rect):
        return self.area("arrival", rect, [prop_start(True)])

    def meeting(self, mid, rect, kind="livekit", muted=True):
        """meet-<mid>: LiveKit meeting room kc-<room>-<mid> + highlight (kind="jitsi" for the old Jitsi zone)."""
        name = f"kc-{self.id}-{mid}"
        props = [prop_livekit(name, muted), prop_highlight()] if kind == "livekit" else [prop_jitsi(name)]
        return self.area(f"meet-{mid}", rect, props)

    def fallback(self, mid, rect, video_url=None):
        """fallback-<mid>; video_url goes into the area description (read by src/kc-room.ts)."""
        return self.area(f"fallback-{mid}", rect, [prop_description(video_url)] if video_url else [])

    def board(self, bid, rect, link="https://example.org/configure-board"):
        return self.area(f"board-{bid}", rect, [prop_website(link, trigger="onaction")])

    def quiet(self, rect, name="quiet"):
        return self.area(name, rect, [prop_silent()])

    def cafe(self, rect):
        return self.area("cafe", rect, [])

    def exit(self, target, rect, url=None, area_name="arrival"):
        return self.area(f"exit-{target}", rect, [prop_exit(url or f"../{target}/{target}.wam", area_name)])

    def info(self, iid, rect, tooltip=None):
        return self.area(f"info-{iid}", rect, [prop_tooltip(tooltip)] if tooltip else [])

    # ---- build -----------------------------------------------------------------------------
    def _build(self):
        if self._built is not None:
            return self._built
        W, H = self.w, self.h
        face, vr, vl, hb = dict(self._face), dict(self._vr), dict(self._vl), dict(self._hb)
        gaps = dict(self._gaps)
        for c in gaps:
            for d in (face, vr, vl, hb):
                d.pop(c, None)
        # shared vertical wall: keep the bar of the east room; the west room's face runs on under it
        for c in list(vl):
            if c in vr:
                del vl[c]
                west = (c[0] - 1, c[1])
                if c not in face and west in face:
                    face[c] = face[west]
        for c in list(hb):
            if c in face:
                del hb[c]
        for (cx, cy) in vl:
            if (cx + 1, cy) in vr:
                self.warn(f"double wall at columns {cx}/{cx + 1}, row {cy}: overlap the rooms by one tile")
        for (cx, cy) in hb:
            if (cx, cy + 1) in face and face[(cx, cy + 1)][1] == "T":
                self.warn(f"double wall at rows {cy}/{cy + 1}, column {cx}: overlap the rooms by one tile")

        def hline(c):
            return c in hb or (c in face and face[c][1] == "T")

        walls, walls2 = {}, {}

        def put(c, base, top=None):
            if base is None:
                walls[c] = gid(WF, top)
            else:
                walls[c] = base
                if top is not None:
                    walls2[c] = gid(WF, top)

        def face_gid(c):
            style, part = face[c]
            st = WALL_STYLES[style]
            lc, rc = (c[0] - 1, c[1]), (c[0] + 1, c[1])
            lo = lc not in face and lc not in vr
            ro = rc not in face and rc not in vl
            key = "M"
            if lo and not ro:
                key = "L"
            elif ro and not lo:
                key = "R"
            elif lo and ro:
                self.warn(f"1-tile wide face at {c}: widen it or remove it")
            return gid(WF, st[key] + (40 if part == "B" else 0))

        caps = {}
        for c, bars in vr.items():
            x, y = c
            down, up = (x, y + 1) in vr, (x, y - 1) in vr
            if hline(c) or hline((x + 1, y)):
                j = bars["TL"] if down else bars["BOX_R"]
            else:
                j = bars["VR"] if up else bars["TL"]
            if c in face:
                base = face_gid(c)
            elif hline(c) and hline((x - 1, y)):
                base = gid(WF, bars["H"])
            else:
                base = None
            put(c, base, j)
            if not down and j != bars["BOX_R"]:
                caps[(x, y + 1)] = ("R", bars)
        for c, bars in vl.items():
            x, y = c
            down, up = (x, y + 1) in vl, (x, y - 1) in vl
            if hline(c) or hline((x - 1, y)):
                j = bars["TR"] if down else bars["BOX_L"]
            else:
                j = bars["VL"] if up else bars["TR"]
            if c in face:
                base = face_gid(c)
            elif hline(c) and hline((x + 1, y)):
                base = gid(WF, bars["H"])
            else:
                base = None
            put(c, base, j)
            if not down and j != bars["BOX_L"]:
                caps[(x, y + 1)] = ("L", bars)
        for c, bars in hb.items():
            if c in vr or c in vl:
                continue
            x, y = c
            lc, rc = (x - 1, y), (x + 1, y)
            cl = hline(lc) or lc in vr
            cr = hline(rc) or rc in vl
            over = None
            if cl and cr:
                t = bars["H"]
            elif cr:
                t = bars["H_END_L"] or bars["H"]
                over = None if bars["H_END_L"] else bars["BOX_L"]
            elif cl:
                t = bars["H_END_R"] or bars["H"]
                over = None if bars["H_END_R"] else bars["BOX_R"]
            else:
                t = bars["H"]
                self.warn(f"isolated 1-tile bar at {c}")
            above = (x, y - 1)
            if above in vr:
                over = vr[above]["BOX_R"]
            elif above in vl:
                over = vl[above]["BOX_L"]
            put(c, gid(WF, t), over)
        for c in face:
            if c in vr or c in vl:
                continue
            x, y = c
            base = face_gid(c)
            over = None
            if face[c][1] == "T":
                above = (x, y - 1)
                if above in vr:
                    over = vr[above]["BOX_R"]
                elif above in vl:
                    over = vl[above]["BOX_L"]
            walls[c] = base
            if over is not None:
                walls2[c] = gid(WF, over)
            elif c in self._windows:
                walls2[c] = self._windows[c]
        wall_cells = set(face) | set(vr) | set(vl) | set(hb)
        for c, (side, bars) in caps.items():
            if not self.inside(*c) or c in wall_cells:
                continue
            walls[c] = gid(WF, bars["BOX_R"] if side == "R" else bars["BOX_L"])

        def fstyle(c):
            return gaps.get(c) or self._floor.get(c)

        def shade(st, c):
            a = FLOOR_STYLES[st]["A"]
            x, y = c
            top = (x, y - 1) in face and face[(x, y - 1)][1] == "B"
            left = (x - 1, y) in vr
            return gid(WF, a if top and left else a + 1 if top else a + 40 if left else a + 41)

        floor = {}
        for yy in range(H):
            for xx in range(W):
                c = (xx, yy)
                if c in face:
                    continue
                if c in wall_cells:
                    src = (xx - 1, yy) if c in vr else (xx + 1, yy) if c in vl else (xx, yy + 1)
                    st = None if src in wall_cells else fstyle(src)
                    if st is None and c in vr and (xx, yy + 1) not in wall_cells and c in hb:
                        st = fstyle((xx, yy + 1))
                    if st:
                        floor[c] = shade(st, c)
                else:
                    st = fstyle(c)
                    if st:
                        floor[c] = shade(st, c)
        walkable = set()
        for yy in range(H):
            for xx in range(W):
                c = (xx, yy)
                if c in floor and c not in wall_cells and c not in self._user_collide:
                    walkable.add(c)
        walkable |= self._user_free
        layers = {n: [0] * (W * H) for n in TILE_LAYERS}

        def setl(name, c, g):
            if self.inside(*c):
                layers[name][c[1] * W + c[0]] = g
        for c, g in floor.items():
            setl("floor", c, g)
        for c, g in walls.items():
            setl("walls", c, g)
        for c, g in walls2.items():
            setl("walls2", c, g)
        for yy in range(H):
            for xx in range(W):
                if (xx, yy) not in walkable:
                    setl("collisions", (xx, yy), BLOCK)
        for a in self.areas:
            if any(p["type"] == "start" and p.get("isDefault") for p in a["properties"]):
                for yy in range(a["y"] // TILE, (a["y"] + a["height"]) // TILE):
                    for xx in range(a["x"] // TILE, (a["x"] + a["width"]) // TILE):
                        setl("start", (xx, yy), START)
        for name, cells in self.raw.items():
            for c, g in cells.items():
                setl(name, c, g)
        self._built = dict(layers=layers, walkable=walkable, wall_cells=wall_cells, face=face, vr=vr, vl=vl, hb=hb)
        return self._built

    # ---- output ----------------------------------------------------------------------------
    def tmj(self, map_dir=None):
        b = self._build()
        map_dir = map_dir or self.out_dir
        layers, lid = [], 1
        for name in TILE_LAYERS[:7]:
            layers.append(self._tl(name, b["layers"][name], lid))
            lid += 1
        layers.append({"draworder": "topdown", "id": lid, "name": "floorLayer", "objects": [], "opacity": 1,
                       "type": "objectgroup", "visible": True, "x": 0, "y": 0})
        lid += 1
        for name in TILE_LAYERS[7:]:
            layers.append(self._tl(name, b["layers"][name], lid))
            lid += 1
        tilesets = []
        for name, fn, cols, count, iw, ih, first in TILESETS:
            ts = {"columns": cols, "firstgid": first,
                  "image": os.path.relpath(os.path.join(TILESET_DIR, fn), map_dir).replace(os.sep, "/"),
                  "imageheight": ih, "imagewidth": iw, "margin": 0, "name": name, "spacing": 0,
                  "tilecount": count, "tileheight": TILE, "tilewidth": TILE}
            if name in TILE_PROPS:
                ts["tiles"] = TILE_PROPS[name]
            tilesets.append(ts)
        props = [{"name": "mapCopyright", "type": "string", "value": self.copyright},
                 {"name": "mapDescription", "type": "string", "value": self.description},
                 {"name": "mapName", "type": "string", "value": self.title}]
        if self.script:
            props.append({"name": "script", "type": "string", "value": self.script})
        return {"compressionlevel": -1, "height": self.h, "infinite": False, "layers": layers,
                "nextlayerid": lid, "nextobjectid": 1, "orientation": "orthogonal", "properties": props,
                "renderorder": "right-down", "tiledversion": "1.9.2", "tileheight": TILE, "tilesets": tilesets,
                "tilewidth": TILE, "type": "map", "version": "1.9", "width": self.w}

    def _tl(self, name, data, lid):
        hidden = name in ("start", "collisions")   # still used by WA; hidden so BLOCK/START never show
        return {"data": data, "height": self.h, "id": lid, "name": name, "opacity": 1, "type": "tilelayer",
                "visible": not hidden, "width": self.w, "x": 0, "y": 0}

    def wam(self, tmj_name=None):
        tmj_name = tmj_name or f"{self.id}.tmj"
        return {"version": WAM_VERSION, "mapUrl": f"./{tmj_name}",
                "metadata": {"name": self.title, "description": self.description, "copyright": self.copyright},
                "entities": self.entities, "areas": self.areas,
                "entityCollections": [{"url": u, "type": "file"} for u in ENTITY_COLLECTIONS]}

    def save(self, out_dir=None, name=None, validate=True):
        """Write <out_dir>/<name>.tmj and .wam (default maps/<id>/<id>.*) and validate both."""
        out_dir = out_dir or self.out_dir
        name = name or self.id
        os.makedirs(out_dir, exist_ok=True)
        self.tmj_path = os.path.join(out_dir, name + ".tmj")
        self.wam_path = os.path.join(out_dir, name + ".wam")
        with open(self.tmj_path, "w", encoding="utf-8") as fh:
            json.dump(self.tmj(out_dir), fh, indent=1)
        with open(self.wam_path, "w", encoding="utf-8") as fh:
            json.dump(self.wam(name + ".tmj"), fh, indent=1)
        if validate:
            errs = validate_tmj(self.tmj_path) + validate_wam(self.wam_path)
            if errs:
                raise KitError("validation failed:\n  " + "\n  ".join(errs))
        for wmsg in self.warnings:
            print("warning:", wmsg, file=sys.stderr)
        return self.tmj_path, self.wam_path

    def render(self, out_prefix=None, overlay=True, preview=1400, quiet=False):
        """Render with tools/render_tiled.py (WA semantics, entities included). Saves first if needed."""
        if not self.tmj_path:
            self.save()
        out_prefix = out_prefix or os.path.join(RENDERS_DIR, self.id)
        return render(self.tmj_path, self.wam_path, out_prefix, overlay=overlay, preview=preview, quiet=quiet)

    # ---- checks ----------------------------------------------------------------------------
    def check(self, verbose=True):
        """Lint the room: reachability from the arrival area, furniture on walls, areas on walls,
        doors and seats. Returns a list of problem strings (also printed)."""
        b = self._build()
        cat = catalog()
        problems = []
        blocked = {(x, y) for y in range(self.h) for x in range(self.w)} - b["walkable"]
        ent_block = set()
        for eid, e in self.entities.items():
            it = self._ent_items[eid]
            grid = it["collisionGrid"]
            if grid:
                tx, ty = e["x"] // TILE, e["y"] // TILE
                for gy, row in enumerate(grid):
                    for gx, v in enumerate(row):
                        if v == 1:
                            ent_block.add((tx + gx, ty + gy))
        free = b["walkable"] - ent_block
        starts = [a for a in self.areas if any(p["type"] == "start" for p in a["properties"])]
        if not starts:
            problems.append("no start area (call arrival(rect))")
        seen = set()
        for a in starts:
            cells = self._area_cells(a)
            bad = [c for c in cells if c not in free]
            if bad:
                problems.append(f"start area {a['name']!r} has blocked tiles {bad[:4]}")
            q = deque(c for c in cells if c in free)
            seen |= set(q)
            while q:
                x, y = q.popleft()
                for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if n in free and n not in seen:
                        seen.add(n)
                        q.append(n)
        if starts:
            unreached = b["walkable"] - ent_block - seen
            if unreached:
                problems.append(f"{len(unreached)} walkable tiles unreachable from the arrival, e.g. "
                                f"{sorted(unreached)[:6]}")
        for a in self.areas:
            cells = self._area_cells(a)
            if cells and not any(c in seen for c in cells) and starts:
                problems.append(f"area {a['name']!r} cannot be reached from the arrival")
        for eid, e in self.entities.items():
            it = self._ent_items[eid]
            w, h = cat.size(it)
            feet = {(xx // TILE, (e["y"] + h - 4) // TILE) for xx in range(e["x"] + 4, e["x"] + w - 4, 8)}
            onface = all(c in b["face"] for c in feet)
            if onface:
                continue   # wall-mounted
            if any(c in b["vr"] or c in b["vl"] or c in b["hb"] for c in feet):
                problems.append(f"{it['name']} at px ({e['x']},{e['y']}) stands on a wall bar")
            elif any(c in b["face"] for c in feet):
                problems.append(f"{it['name']} at px ({e['x']},{e['y']}) half on the north wall face")
            elif not any(self.inside(*c) and (c in b["walkable"] or c in ent_block) for c in feet):
                problems.append(f"{it['name']} at px ({e['x']},{e['y']}) is outside the floor")
            if _is_seat(it) and starts:
                cx, cy = (e["x"] + w // 2) // TILE, (e["y"] + h - 4) // TILE
                if (cx, cy) not in seen and not any(n in seen for n in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1))):
                    problems.append(f"seat {it['name']} at tile ({cx},{cy}) is unreachable")
        if verbose:
            print(f"check {self.id}: " + ("OK" if not problems else f"{len(problems)} problem(s)"))
            for p in problems:
                print("  -", p)
            for wmsg in self.warnings:
                print("  warning:", wmsg)
        return problems

    def _area_cells(self, a):
        return [(x, y) for y in range(a["y"] // TILE, -(-(a["y"] + a["height"]) // TILE))
                for x in range(a["x"] // TILE, -(-(a["x"] + a["width"]) // TILE))]


def _is_seat(it):
    n = it["name"].lower()
    return any(k in n for k in ("chair", "stool", "sofa", "couch", "bench", "cushion", "armchair"))


# --------------------------------------------------------------------------------------------
# Validation
# --------------------------------------------------------------------------------------------
def validate_wam(path, version=None):
    """Validate a .wam against the WAM JSON schema (docs/schema/<version>/wam.json). Returns errors."""
    import jsonschema
    with open(path, encoding="utf-8") as fh:
        w = json.load(fh)
    version = version or w.get("version", WAM_VERSION)
    sp = os.path.join(SCHEMA_DIR, version, "wam.json")
    if not os.path.isfile(sp):
        return [f"{path}: no schema for WAM version {version} at {sp}"]
    with open(sp, encoding="utf-8") as fh:
        schema = json.load(fh)
    errs = []
    for e in jsonschema.Draft7Validator(schema).iter_errors(w):
        errs.append(f"{os.path.basename(path)}: {'/'.join(map(str, e.absolute_path))}: {e.message[:200]}")
    for k, e in (w.get("entities") or {}).items():
        if not re.match(r"^[0-9a-f-]{36}$", k):
            errs.append(f"{os.path.basename(path)}: entity key {k!r} is not a uuid")
    names = [a["name"] for a in w.get("areas", [])]
    for n in set(names):
        if n and names.count(n) > 1:
            errs.append(f"{os.path.basename(path)}: area name {n!r} used {names.count(n)} times")
    return errs


def validate_tmj(path):
    """Checks mirroring map-storage's MapValidator (libs/map-editor/src/GameMap/MapValidator.ts) plus
    gid/data sanity. Returns a list of errors."""
    errs = []
    bn = os.path.basename(path)
    with open(path, encoding="utf-8") as fh:
        m = json.load(fh)
    base = os.path.dirname(os.path.abspath(path))
    if m.get("infinite"):
        errs.append(f"{bn}: infinite maps are not supported")
    if m.get("orientation") != "orthogonal":
        errs.append(f"{bn}: orientation must be orthogonal")
    if m.get("tilewidth") != 32 or m.get("tileheight") != 32:
        errs.append(f"{bn}: tiles must be 32x32")
    top = m.get("layers", [])
    if not any(L.get("name") == "floorLayer" and L.get("type") == "objectgroup" for L in top):
        errs.append(f"{bn}: needs a top-level object layer named floorLayer")
    if not any(L.get("name") == "start" for L in top):
        errs.append(f"{bn}: no layer named start (warning in WA)")
    maxgid = 0
    ranges = []
    for ts in m.get("tilesets", []):
        if "source" in ts:
            errs.append(f"{bn}: tileset {ts.get('source')} must be embedded")
            continue
        if "image" not in ts:
            errs.append(f"{bn}: tileset {ts.get('name')} is an image collection (unsupported)")
            continue
        if not os.path.isfile(os.path.join(base, ts["image"])):
            errs.append(f"{bn}: tileset image {ts['image']} not found")
        for t in ts.get("tiles", []):
            for p in t.get("properties", []):
                if p.get("name") != "collides" or p.get("type") != "bool":
                    errs.append(f"{bn}: tileset {ts['name']} tile {t['id']} has property {p.get('name')}")
        ranges.append((ts["firstgid"], ts["firstgid"] + ts["tilecount"] - 1))
        maxgid = max(maxgid, ts["firstgid"] + ts["tilecount"] - 1)
    ranges.sort()
    for (a1, b1), (a2, b2) in zip(ranges, ranges[1:]):
        if a2 <= b1:
            errs.append(f"{bn}: tileset gid ranges overlap ({a1}-{b1} / {a2}-{b2})")
    n = m["width"] * m["height"]

    def walk(layers):
        for L in layers:
            if L.get("type") == "group":
                yield from walk(L.get("layers", []))
            else:
                yield L
    for L in walk(top):
        if L.get("type") == "tilelayer":
            d = L.get("data", [])
            if not isinstance(d, list) or len(d) != n:
                errs.append(f"{bn}: layer {L.get('name')} data must be a list of {n} gids")
                continue
            bad = [g for g in d if (g & 0x0FFFFFFF) > maxgid]
            if bad:
                errs.append(f"{bn}: layer {L.get('name')} uses gids beyond the tilesets, e.g. {bad[:3]}")
        for p in L.get("properties", []) or []:
            if p.get("name") in ("exitUrl", "openWebsite") and not p.get("value"):
                errs.append(f"{bn}: layer {L.get('name')} has an empty {p['name']} (warning in WA)")
    return errs


def render(tmj, wam, out_prefix, overlay=True, preview=1400, quiet=False):
    """Run render_tiled.py. Collections are passed in WA load order so duplicate prefabs resolve like WA."""
    dirs = []
    for url in ENTITY_COLLECTIONS:
        d = os.path.dirname(os.path.join(LIB, url.split("://", 1)[1]))
        if os.path.isdir(d) and d not in dirs:
            dirs.append(d)
    os.makedirs(os.path.dirname(os.path.abspath(out_prefix)), exist_ok=True)
    cmd = [sys.executable, "-I", RENDERER, "--map", tmj, "--root", K, "--wam", wam,
           "--collections", *dirs, "--out", out_prefix, "--preview", str(preview)]
    if overlay:
        cmd.append("--overlay")
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise KitError("render failed:\n" + res.stderr[-2000:])
    if not quiet:
        print(res.stdout.strip()[-600:])
    outs = [out_prefix + "__32px.png", out_prefix + "__preview.png"]
    if overlay:
        outs += [out_prefix + "__overlay_preview.png", out_prefix + "__overlay_32px.png"]
    return outs


def zoom(png, rect, scale=3, out=None):
    """Crop a tile rect (x, y, w, h) out of a __32px render and upscale it for eye-checking."""
    from PIL import Image
    x, y, w, h = rect
    im = Image.open(png)
    crop = im.crop((x * TILE, y * TILE, (x + w) * TILE, (y + h) * TILE))
    crop = crop.resize((crop.width * scale, crop.height * scale), Image.NEAREST)
    out = out or png.replace("__32px.png", f"__zoom_{x}_{y}.png")
    crop.save(out)
    return out


# --------------------------------------------------------------------------------------------
# Catalog sheets
# --------------------------------------------------------------------------------------------
SHEETS = {   # name: (title, name regex, tags, exclude regex)
    "japanese": ("Japanese items", r"japanese|kotatsu|tatami|katana|bonsai|lotus|sarura", None, None),
    "seats": ("Seats", r"chair|stool|sofa|couch|bench|armchair|cushion|seat|pouf|bleacher", ["Seat"],
              r"wheelchair|toilet|halloween|prison|volleyball|umbrella|gym bench|hospital bed|tire seat"),
    "tables": ("Tables and desks", r"table|desk|counter", ["Table"],
               r"halloween|prison|surgical|x-ray|witch|fish cleaning|chemicals|switch|retro chair"),
    "office-electronics": ("Office and electronics",
                           r"computer|monitor|laptop|printer|phone|screen|television|\btv\b|projector|server|"
                           r"copier|whiteboard|keyboard|board|speaker|camera|microphone|cctv|clock|lamp switch",
                           ["Electronics", "Office", "Computer", "Equipment"],
                           r"halloween|prison|surgical|mri|blood|ice cream|meat|fryer|freezer|skateboard|surfing"),
    "plants": ("Plants", r"plant|palm|cactus|bonsai|flower|tree|bush|fern|lotus|aloe|monstera|pachira|agave|succulent",
               ["Plants", "natural"], r"christmas|halloween|flower stall|flower stand|shop|display|tree house|trunk"),
    "decor-wall": ("Wall decoration (frames, posters, clocks, scrolls, mirrors)",
                   r"poster|painting|wall art|frame|scroll|clock|mirror|wall shelf|wall lamp|wall trophy|calendar|"
                   r"map\b|world map|banner|curtain|certificate|sign\b",
                   None, r"halloween|christmas|blood|prison|wig|broken|exit sign|wet floor|toilet|shop|ice cream|cashier"),
    "decor-small": ("Small decoration (vases, ornaments, books, toys)",
                    r"vase|ornament|figure|globe|trophy|medal|book|candle|basket|doll|toy|plush|cat|aquascape|"
                    r"fish tank|music|guitar|statue|sculpture|art slim|bowl",
                    None, r"halloween|christmas|blood|prison|bookshelf|cupboard|book stand|ritual|skull|witch|coffin"),
    "decor-seasonal": ("Seasonal / novelty (avoid in neutral rooms)", r"halloween|christmas|pumpkin|witch|coffin|skull|ghost|blood|santa",
                       None, None),
    "kitchen-cafe": ("Kitchen and cafe",
                     r"coffee|cofee|espresso|cafe|cup\b|cup of|cake|donut|pastry|bakery|bread|fridge|refrigerator|"
                     r"stove|oven|sink|microwave|kettle|toaster|blender|ice cream|dining|counter|food|plate|tea|"
                     r"vending|water dispenser|kitchen|rice cooker|moka|dishwasher",
                     ["Kitchen", "Coffee"], r"bathroom|surgical|halloween|christmas|meat|fish|prison"),
    "library-museum": ("Library, museum and display pieces",
                       r"book|shelf|cupboard|display|museum|easel|statue|frame|painting|pillar|podium|globe|fossil|"
                       r"artifact|relic|gem|cabinet|archive|showcase",
                       None, r"halloween|christmas|bathroom|ice cream|meat|fish|donut|cake|dessert|bakery|flower|"
                       r"shoe|prison|hospital|patient|kids|toys|wig|frog"),
    "lighting": ("Lighting", r"lamp|light|lantern|chandelier|sconce|candle", ["Lighting"],
                 r"halloween|christmas|ritual|blood|switch"),
    "rugs-carpets": ("Rugs, carpets and mats", r"carpet|rug\b|rug |mat\b|mat |tatami bed", None,
                     r"halloween|christmas|prison|gym|yoga|bath|cardboard|doormat"),
}


def contact_sheet(items, out, title, variants=False, cell=120, cols=10):
    """PNG contact sheet. variants=False: one cell per name (Down first), label lists colors/directions."""
    from PIL import Image, ImageDraw, ImageFont
    cat = catalog()
    groups = {}
    for it in items:
        key = it["id"] if variants else (it["collection"], it["name"])
        groups.setdefault(key, []).append(it)
    entries = []
    for key, its in groups.items():
        dirs = sorted({i["direction"] for i in its}, key=lambda d: ["Down", "Left", "Right", "Up"].index(d)
                      if d in ("Down", "Left", "Right", "Up") else 9)
        down = [i for i in its if i["direction"] == "Down"] or its
        rep = sorted(down, key=lambda i: i["color"])[0]
        ncol = len({i["color"] for i in its})
        entries.append((rep["name"].lower(), rep, ncol, dirs))
    entries.sort(key=lambda e: (e[0], e[1]["color"]))
    font = ImageFont.truetype(FONT, 11) if os.path.exists(FONT) else ImageFont.load_default()
    fontb = ImageFont.truetype(FONT_BOLD, 22) if os.path.exists(FONT_BOLD) else font
    lab_h = 40
    cols = max(1, min(cols, len(entries)))
    rows = max(1, math.ceil(len(entries) / cols))
    W = cols * cell + 16
    Hh = rows * (cell + lab_h) + 56
    sheet = Image.new("RGB", (W, Hh), (34, 36, 42))
    d = ImageDraw.Draw(sheet)
    d.text((8, 12), f"{title}  ({len(entries)} {'items' if variants else 'names'}; label: name / colors / directions / px)",
           font=fontb, fill=(255, 230, 140))
    for i, (_, it, ncol, dirs) in enumerate(entries):
        cx, cy = 8 + (i % cols) * cell, 48 + (i // cols) * (cell + lab_h)
        d.rectangle([cx + 2, cy + 2, cx + cell - 3, cy + cell - 3], fill=(58, 62, 70))
        try:
            im = Image.open(it["image"]).convert("RGBA")
        except OSError:
            continue
        w, h = im.size
        s = max(1, min(3, (cell - 10) // max(w, h))) if max(w, h) <= cell - 10 else None
        if s:
            im = im.resize((w * s, h * s), Image.NEAREST)
        else:
            im.thumbnail((cell - 10, cell - 10), Image.NEAREST)
        sheet.paste(im, (cx + (cell - im.width) // 2, cy + (cell - im.height) // 2), im)
        name = it["name"]
        lines = _wrap(d, name, font, cell - 6)[:2]
        meta = (f"{it['color']} {it['direction'][0]}" if variants else
                f"{ncol} col · {''.join(x[0] for x in dirs)}") + f" · {w}x{h}"
        if it["collisionGrid"]:
            meta += " ▪"
        for k, ln in enumerate(lines):
            d.text((cx + 3, cy + cell + 1 + k * 12), ln, font=font, fill=(235, 235, 235))
        d.text((cx + 3, cy + cell + 1 + len(lines) * 12), meta, font=font, fill=(150, 200, 255))
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    sheet.save(out, optimize=True)
    return out, len(entries)


def _wrap(d, text, font, width):
    words, lines, cur = text.split(), [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if d.textlength(t, font=font) <= width or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def sheet_items(name):
    title, rx, tags, excl = SHEETS[name]
    items = catalog().search(rx, tags)
    if excl:
        ex = re.compile(excl, re.I)
        items = [i for i in items if not ex.search(i["name"])]
    return title, items


def styles_sheet(out=None):
    """docs/catalog/walls_floors.png: every wall style as a mini room and every floor style, labelled."""
    from PIL import Image, ImageDraw, ImageFont
    out = out or os.path.join(CATALOG_DIR, "walls_floors.png")
    wf = Image.open(os.path.join(TILESET_DIR, "walls_floor_tileset.png")).convert("RGBA")
    mi = Image.open(os.path.join(TILESET_DIR, "modern_interiors_1.png")).convert("RGBA")

    def T(t, sheet=wf, cols=40):
        r, c = divmod(t, cols)
        return sheet.crop((c * 32, r * 32, c * 32 + 32, r * 32 + 32))
    font = ImageFont.truetype(FONT_BOLD, 15)
    small = ImageFont.truetype(FONT, 12)
    big = ImageFont.truetype(FONT_BOLD, 22)
    wall_names = list(WALL_STYLES)
    floor_names = list(FLOOR_STYLES)
    cw, ch = 6 * 32 + 20, 5 * 32 + 44
    per = 7
    wrows = math.ceil(len(wall_names) / per)
    fw, fh = 4 * 32 + 20, 3 * 32 + 44
    fper = 10
    frows = math.ceil(len(floor_names) / fper)
    win_h = 2 * 32 + 60
    W = max(per * cw, fper * fw) + 20
    Hh = 50 + wrows * ch + 50 + frows * fh + 50 + win_h
    sheet = Image.new("RGBA", (W, Hh), (30, 32, 38, 255))
    d = ImageDraw.Draw(sheet)
    d.text((10, 12), "Wall styles  -  r.walls(rect, '<name>')   (mini room: 6x5 tiles, floor plain-beige)",
           font=big, fill=(255, 230, 140))
    for i, n in enumerate(wall_names):
        st = WALL_STYLES[n]
        b = st["bars"]
        ox, oy = 10 + (i % per) * cw, 50 + (i // per) * ch
        d.text((ox, oy), n, font=font, fill=(255, 255, 255))
        d.text((ox, oy + 17), st["family"], font=small, fill=(150, 200, 255))
        oy += 36
        grid = [
            [b["TL"], st["M"], st["M"], st["M"], st["M"], b["TR"]],
            [b["VR"], st["M"] + 40, st["M"] + 40, st["M"] + 40, st["M"] + 40, b["VL"]],
            [b["VR"], 1680, 1681, 1681, 1681, b["VL"]],
            [b["VR"], 1720, 1721, 1721, 1721, b["VL"]],
            [b["BOX_R"], b["H"], b["H"], b["H"], b["H"], b["BOX_L"]],
        ]
        for gy, row in enumerate(grid):
            for gx, t in enumerate(row):
                sheet.alpha_composite(T(t), (ox + gx * 32, oy + gy * 32))
        # door-gap demo in the face: R end, gap, L end on columns 2..4
        sheet.alpha_composite(T(1681), (ox + 3 * 32, oy))
        sheet.alpha_composite(T(1721), (ox + 3 * 32, oy + 32))
        sheet.alpha_composite(T(st["R"]), (ox + 2 * 32, oy))
        sheet.alpha_composite(T(st["R"] + 40), (ox + 2 * 32, oy + 32))
        sheet.alpha_composite(T(st["L"]), (ox + 4 * 32, oy))
        sheet.alpha_composite(T(st["L"] + 40), (ox + 4 * 32, oy + 32))
    y0 = 50 + wrows * ch + 10
    d.text((10, y0), "Floor styles  -  r.floor('<name>', rect)   (shadow tiles under walls are automatic)",
           font=big, fill=(255, 230, 140))
    for i, n in enumerate(floor_names):
        a = FLOOR_STYLES[n]["A"]
        ox, oy = 10 + (i % fper) * fw, y0 + 40 + (i // fper) * fh
        d.text((ox, oy), n, font=font, fill=(255, 255, 255))
        oy += 22
        for gy in range(3):
            for gx in range(4):
                t = a if (gx == 0 and gy == 0) else a + 1 if gy == 0 else a + 40 if gx == 0 else a + 41
                sheet.alpha_composite(T(t), (ox + gx * 32, oy + gy * 32))
    y1 = y0 + 40 + frows * fh + 10
    d.text((10, y1), "Windows  -  walls(..., windows=[('N', at, '<kind>')])  (2x2, north face only)",
           font=big, fill=(255, 230, 140))
    for i, (n, ids) in enumerate(WINDOWS.items()):
        ox, oy = 10 + i * 4 * 32 + i * 20, y1 + 36
        d.text((ox, oy), n, font=font, fill=(255, 255, 255))
        oy += 20
        for gx in range(4):
            sheet.alpha_composite(T(1261), (ox + gx * 32, oy))
            sheet.alpha_composite(T(1301), (ox + gx * 32, oy + 32))
        for (dx, dy), t in zip(((1, 0), (2, 0), (1, 1), (2, 1)), ids):
            sheet.alpha_composite(T(t, mi, 19), (ox + dx * 32, oy + dy * 32))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    sheet.convert("RGB").save(out, optimize=True)
    return out


# --------------------------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------------------------
def _slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:40] or "sheet"


def _cli(argv=None):
    ap = argparse.ArgumentParser(prog="kckit.py", description="Kanji Commons room kit")
    sub = ap.add_subparsers(dest="cmd")
    c = sub.add_parser("catalog", help="search entities / make contact sheets")
    c.add_argument("--search", help="regex on entity names; prints variants and writes a sheet")
    c.add_argument("--sheet", help="sheet name (" + ", ".join(SHEETS) + "), a tag, or a name regex")
    c.add_argument("--all-sheets", action="store_true", help="(re)generate every predefined sheet")
    c.add_argument("--variants", action="store_true", help="one cell per color/direction")
    c.add_argument("--all-collections", action="store_true", help="include the non-LimeZu WA basic sets")
    f = sub.add_parser("footprint", help="pixel size / collision grid of an entity")
    f.add_argument("name")
    f.add_argument("--color")
    f.add_argument("--direction", default="Down")
    sub.add_parser("styles", help="write docs/catalog/walls_floors.png and list style names")
    v = sub.add_parser("validate", help="validate .tmj/.wam files")
    v.add_argument("files", nargs="+")
    a = ap.parse_args(argv)
    if a.cmd == "catalog":
        cat = catalog()
        if a.search:
            items = cat.search(a.search, limezu_only=not a.all_collections)
            if not items:
                print("no match; closest names:", _close(a.search, cat.names))
                return 1
            groups = {}
            for it in items:
                groups.setdefault((it["collection"], it["name"]), []).append(it)
            for (coll, name), its in sorted(groups.items(), key=lambda kv: kv[0][1].lower()):
                w, h = cat.size(its[0])
                dirs = sorted({i["direction"] for i in its})
                cols = sorted({i["color"] for i in its})
                grid = "collisionGrid" if any(i["collisionGrid"] for i in its) else "no grid"
                print(f"{name!r:44} {coll:24} {w}x{h}px  dirs={','.join(dirs)}  {grid}  colors={' '.join(cols)}")
            out = os.path.join(CATALOG_DIR, "search-" + _slug(a.search) + ".png")
            print("sheet:", contact_sheet(items, out, f"search: {a.search}", variants=True)[0])
        if a.sheet:
            if a.sheet in SHEETS:
                title, items = sheet_items(a.sheet)
            else:
                items = cat.search(a.sheet, tags=[a.sheet], limezu_only=not a.all_collections)
                title = a.sheet
            out = os.path.join(CATALOG_DIR, "sheet-" + _slug(a.sheet) + ".png")
            path, n = contact_sheet(items, out, title, variants=a.variants)
            print(f"sheet: {path} ({n} cells)")
        if a.all_sheets:
            for name in SHEETS:
                title, items = sheet_items(name)
                path, n = contact_sheet(items, os.path.join(CATALOG_DIR, f"sheet-{name}.png"), title)
                print(f"{path}: {n} names")
        return 0
    if a.cmd == "footprint":
        print(json.dumps(footprint(a.name, a.color, a.direction), indent=1))
        return 0
    if a.cmd == "styles":
        print("walls:", ", ".join(WALL_STYLES))
        print("floors:", ", ".join(FLOOR_STYLES))
        print("windows:", ", ".join(WINDOWS))
        print("sheet:", styles_sheet())
        return 0
    if a.cmd == "validate":
        bad = 0
        for p in a.files:
            errs = validate_wam(p) if p.endswith(".wam") else validate_tmj(p)
            print(p, "OK" if not errs else "\n  " + "\n  ".join(errs))
            bad += bool(errs)
        return 1 if bad else 0
    ap.print_help()
    return 0


if __name__ == "__main__":
    try:
        sys.exit(_cli())
    except KitError as exc:
        print("error:", exc, file=sys.stderr)
        sys.exit(2)
