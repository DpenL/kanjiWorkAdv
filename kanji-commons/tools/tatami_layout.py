#!/usr/bin/env python3
"""Check and re-lay tatami so that no four mats meet at one point.

Four mat corners meeting at one point (a straight grid) is the layout used for funerals and is avoided in
ordinary rooms; three corners meeting (a T) is the normal, auspicious layout. Tatami here are kc-jp floor
tiles: a horizontal mat is tatami_*_H_L + tatami_*_H_R, a vertical mat tatami_*_V_T above tatami_*_V_B,
with shadow variants (_shT, _shL, _shTL) along walls.

Usage: python3 -I tools/tatami_layout.py [--fix] ROOM ...
Without --fix it only reports. With --fix it re-lays every tatami area that has a four-corner point, keeping
the area's shape, its fresh or aged colour and the wall shadows of each cell.
"""
import argparse, json, os, sys

K = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PIECES = json.load(open(f"{K}/tilesets/kc-jp/pieces.json"))["tiles"]
ID = {n: (v["id"] if isinstance(v, dict) else v) for n, v in PIECES.items()}
NAME = {i: n for n, i in ID.items()}


def parse(name):
    """tatami_fresh_H_L_shT -> ('fresh', 'H_L', 'shT')"""
    p = name.split("_")
    return p[1], p[2] + "_" + p[3], (p[4] if len(p) > 4 else "")


def piece(age, part, shadow):
    for sh in (shadow, shadow.replace("TL", "T"), shadow.replace("TL", "L"), ""):
        n = f"tatami_{age}_{part}" + (f"_{sh}" if sh else "")
        if n in ID:
            return ID[n]
    raise KeyError(age, part, shadow)


def dominoes(cells):
    """Pair the current tiles into mats: cell -> mat id."""
    mat, n = {}, 0
    for (x, y), (age, part, sh) in sorted(cells.items(), key=lambda c: (c[0][1], c[0][0])):
        if (x, y) in mat:
            continue
        if part == "H_L" and cells.get((x + 1, y), ("", "", ""))[1] == "H_R":
            mat[(x, y)] = mat[(x + 1, y)] = n
        elif part == "V_T" and cells.get((x, y + 1), ("", "", ""))[1] == "V_B":
            mat[(x, y)] = mat[(x, y + 1)] = n
        else:
            mat[(x, y)] = n
        n += 1
    return mat


def cross_points(region, mat):
    pts = []
    for (x, y) in region:
        quad = [(x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)]
        if all(q in region for q in quad) and len({mat[q] for q in quad}) == 4:
            pts.append((x + 1, y + 1))
    return pts


def tile(region):
    """Backtracking domino tiling of the region with no four-corner point. Prefers horizontal mats."""
    order = sorted(region, key=lambda c: (c[1], c[0]))
    mat = {}

    def ok_around(cs):
        for (cx, cy) in cs:
            for x, y in ((cx - 1, cy - 1), (cx, cy - 1), (cx - 1, cy), (cx, cy)):
                quad = [(x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)]
                if all(q in mat for q in quad) and len({mat[q][0] for q in quad}) == 4:
                    return False
        return True

    count = [0]

    def rec(i):
        while i < len(order) and order[i] in mat:
            i += 1
        if i == len(order):
            return True
        x, y = order[i]
        for dx, dy, a, b in ((1, 0, "H_L", "H_R"), (0, 1, "V_T", "V_B")):
            o = (x + dx, y + dy)
            if o in region and o not in mat:
                count[0] += 1
                mat[(x, y)], mat[o] = (count[0], a), (count[0], b)
                if ok_around([(x, y), o]) and rec(i + 1):
                    return True
                del mat[(x, y)], mat[o]
        return False

    sys.setrecursionlimit(10000)
    return {c: part for c, (_, part) in mat.items()} if rec(0) else None


def regions(cells):
    seen, out = set(), []
    for c in cells:
        if c in seen:
            continue
        comp, todo = set(), [c]
        while todo:
            p = todo.pop()
            if p in comp or p not in cells:
                continue
            comp.add(p)
            todo += [(p[0] + 1, p[1]), (p[0] - 1, p[1]), (p[0], p[1] + 1), (p[0], p[1] - 1)]
        seen |= comp
        out.append(comp)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fix", action="store_true")
    ap.add_argument("rooms", nargs="+")
    a = ap.parse_args()
    for room in a.rooms:
        p = f"{K}/maps/{room}/{room}.tmj"
        m = json.load(open(p))
        W = m["width"]
        ts = next((t for t in m["tilesets"] if t["name"] == "kc-jp"), None)
        if not ts:
            print(f"{room}: no kc-jp tatami")
            continue
        fg = ts["firstgid"]
        changed = 0
        for layer in m["layers"]:
            if layer["type"] != "tilelayer":
                continue
            data = layer["data"]
            cells = {}
            for i, g in enumerate(data):
                n = NAME.get((g & 0x0FFFFFFF) - fg, "")
                if n.startswith("tatami_"):
                    cells[(i % W, i // W)] = parse(n)
            if not cells:
                continue
            mat = dominoes(cells)
            for reg in regions(cells):
                bad = cross_points(reg, mat)
                xs, ys = [c[0] for c in reg], [c[1] for c in reg]
                where = f"cols {min(xs)}-{max(xs)}, rows {min(ys)}-{max(ys)}"
                if not bad:
                    print(f"{room}: {layer['name']} {where}: fine ({len(reg)} cells)")
                    continue
                print(f"{room}: {layer['name']} {where}: {len(bad)} four-corner point(s) at {bad}")
                if not a.fix:
                    continue
                new = tile(reg)
                if not new:
                    print("   no layout without four-corner points for this shape; left as it was")
                    continue
                for (x, y), part in new.items():
                    age, _, sh = cells[(x, y)]
                    data[y * W + x] = fg + piece(age, part, sh)
                    changed += 1
                print(f"   re-laid: {sum(1 for v in new.values() if v.startswith('V_T'))} vertical, "
                      f"{sum(1 for v in new.values() if v == 'H_L')} horizontal mats")
        if a.fix and changed:
            json.dump(m, open(p, "w"))


if __name__ == "__main__":
    main()
