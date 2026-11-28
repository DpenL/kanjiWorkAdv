#!/usr/bin/env python3
"""Check that the rooms fit together before an upload.

Usage: python3 -I tools/check_world.py [--rooms ROOM ...]     (default: the ship list in maps/ROOMS.txt)

For every room it checks:
- there is exactly one default start area, and it is called "arrival"
- every door (exit area) leads to a room in the set, and that room has the start area the door names
- every room can be reached from the lobby, and the lobby can be reached from every room
- every meeting zone (meet-*) has a video-link spot (fallback-*) in the same room, with a description
- every info-, stamp- and step- zone has its text, written as "English || 日本語" where a language pair is expected
- practice steps are numbered 1..n without gaps
- zones lie inside the map, and doors and start areas are on walkable tiles
It prints the door graph and a list of placeholder links that still need real addresses.
"""
import argparse, json, os, re, sys

K = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(room):
    d = os.path.join(K, "maps", room)
    return json.load(open(os.path.join(d, f"{room}.wam"), encoding="utf-8")), json.load(open(os.path.join(d, f"{room}.tmj"), encoding="utf-8"))


def props(a):
    return {p["type"]: p for p in a.get("properties", [])}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rooms", nargs="+")
    a = ap.parse_args()
    rooms = a.rooms
    if not rooms:
        rooms = [ln.split("#")[0].split()[0] for ln in open(os.path.join(K, "maps", "ROOMS.txt"), encoding="utf-8") if ln.split("#")[0].split()]
    errors, warnings, placeholders, graph = [], [], [], {}
    data = {r: load(r) for r in rooms}

    for r, (w, m) in data.items():
        W, H = m["width"], m["height"]
        col = next((l["data"] for l in m["layers"] if l.get("name") == "collisions"), [0] * (W * H))
        areas = w.get("areas", [])
        names = [x["name"] for x in areas]
        for n in set(names):
            if n and names.count(n) > 1:
                errors.append(f"{r}: zone name used twice: {n}")
        defaults = [x["name"] for x in areas if props(x).get("start", {}).get("isDefault")]
        if defaults != ["arrival"]:
            errors.append(f"{r}: default start areas are {defaults}, expected ['arrival']")
        graph[r] = []
        for x in areas:
            p = props(x)
            tx, ty, tw, th = x["x"] // 32, x["y"] // 32, max(1, x["width"] // 32), max(1, x["height"] // 32)
            if x["x"] < 0 or x["y"] < 0 or x["x"] + x["width"] > W * 32 or x["y"] + x["height"] > H * 32:
                errors.append(f"{r}: zone {x['name']} lies outside the map")
                continue
            walk = sum(1 for yy in range(ty, ty + th) for xx in range(tx, tx + tw) if col[yy * W + xx] == 0)
            if ("exit" in p or "start" in p) and walk == 0:
                errors.append(f"{r}: {x['name']} has no walkable tile")
            desc = p.get("areaDescriptionProperties", {}).get("description", "")
            if "exit" in p:
                url, target_area = p["exit"].get("url", ""), p["exit"].get("areaName", "")
                mt = re.match(r"^\.\./([^/]+)/\1\.wam$", url)
                if not mt:
                    errors.append(f"{r}: door {x['name']} has an unexpected address: {url}")
                    continue
                target = mt.group(1)
                graph[r].append(target)
                if target not in data:
                    errors.append(f"{r}: door {x['name']} leads to '{target}', which is not in this set")
                else:
                    tnames = [y["name"] for y in data[target][0]["areas"] if "start" in props(y)]
                    if target_area not in tnames:
                        errors.append(f"{r}: door {x['name']} names start area '{target_area}' in {target}; it has {tnames}")
            n = x["name"]
            if n.startswith("fallback-") and not re.search(r"https?://", desc):
                errors.append(f"{r}: {n} has no video link in its description")
            if n.startswith(("info-", "step-")) and "||" not in desc:
                errors.append(f"{r}: {n} needs text written as 'English || 日本語'")
            if n.startswith("stamp-") and "||" not in desc:
                warnings.append(f"{r}: {n} has no bilingual stamp name")
            for src in (desc, p.get("openWebsite", {}).get("link") or ""):
                for u in re.findall(r"https?://example\.org/\S+", src):
                    placeholders.append(f"{r}: {n} -> {u}")
        if any(n.startswith("meet-") for n in names) and not any(n.startswith("fallback-") for n in names):
            errors.append(f"{r}: has a meeting zone but no video-link spot (fallback-*)")
        steps = sorted(int(n.split("-")[1]) for n in names if re.match(r"^step-\d+", n))
        if steps and steps != list(range(1, len(steps) + 1)):
            errors.append(f"{r}: practice steps are numbered {steps}")
        if not any(pr.get("name") == "script" for pr in m.get("properties", [])):
            warnings.append(f"{r}: no script property in the .tmj (the build adds the shared script)")

    def reach(start, g):
        seen, todo = {start}, [start]
        while todo:
            for t in g.get(todo.pop(), []):
                if t in g and t not in seen:
                    seen.add(t)
                    todo.append(t)
        return seen

    if "lobby" in data:
        out = reach("lobby", graph)
        for r in data:
            if r not in out:
                errors.append(f"{r}: cannot be reached from the lobby")
            if "lobby" not in reach(r, graph):
                errors.append(f"{r}: has no way back to the lobby")
    else:
        warnings.append("no lobby in this set, so reachability was not checked")

    print("Doors:")
    for r in rooms:
        print(f"  {r:<16} -> {', '.join(sorted(set(graph[r]))) or '(none)'}")
    if placeholders:
        print(f"\nPlaceholder links still to replace ({len(placeholders)}):")
        for p in placeholders:
            print("  " + p)
    for wmsg in warnings:
        print("warning:", wmsg)
    for e in errors:
        print("ERROR:", e)
    print(f"\n{len(rooms)} rooms, {len(errors)} errors, {len(warnings)} warnings")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
