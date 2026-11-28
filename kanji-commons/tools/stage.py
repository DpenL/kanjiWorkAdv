#!/usr/bin/env python3
"""Stage rooms into a clean build folder, build them with the starter kit, and add their .wam files.

Usage: python3 -I tools/stage.py [--rooms ROOM ...] [--reset-wam ROOM ...] [--out STAGE_DIR] [--no-build]

- By default the rooms listed in maps/ROOMS.txt are staged (the ship list). This matters: an upload wipes
  its directory on the server, so a room that is missing from the upload is DELETED there.
  --rooms stages another set, for tests only.
- Copies only what the upload needs (maps, tilesets, src, public, build config) into STAGE_DIR,
  so kit tests and renders never get uploaded.
- Every room's .tmj gets script = ../../src/kc-room.ts unless it already names a script.
- After `vite build`, each room's .wam is copied next to its built .tmj with mapUrl "./<room>.tmj",
  then checked against the WAM schema. The result in STAGE_DIR/dist is what gets uploaded.
- An uploaded .wam REPLACES the one on the server, including links and texts people set in the browser
  editor. Rooms marked "live" in maps/ROOMS.txt are already uploaded: their .wam is left out, so the
  server keeps its own. Name a room in --reset-wam to overwrite it on purpose.
- Rooms that place our own Japanese pieces as editor objects reference public/kc-jp-entities/collection.json.
  WorkAdventure needs that address in full, so such rooms write a placeholder and --storage-base fills it in.
"""
import argparse, json, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
K = os.path.dirname(HERE)
SP = os.path.dirname(K)
SCHEMA = os.path.join(SP, "ref/wa-docs/docs/schema/2.0.0/wam.json")
# Rooms that use our own furniture (tilesets/kc-jp as editor objects) write this prefix in entityCollections.
PLACEHOLDER = "https://REPLACE-WITH-MAP-STORAGE-HOST/REPLACE-WITH-UPLOAD-DIR"


def run(cmd, cwd):
    print("$", " ".join(cmd))
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    out = (r.stdout + r.stderr).strip().splitlines()
    print("\n".join(out[-25:]))
    if r.returncode != 0:
        sys.exit(f"command failed: {' '.join(cmd)}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rooms", nargs="+", help="subset of rooms (tests only: an upload deletes rooms it lacks)")
    ap.add_argument("--reset-wam", nargs="*", default=[], metavar="ROOM",
                    help="live rooms whose .wam is uploaded anyway, overwriting browser edits")
    ap.add_argument("--out", default=os.path.join(SP, "kc-deploy"))
    ap.add_argument("--no-build", action="store_true")
    ap.add_argument("--storage-base", metavar="URL",
                    help="public address of the upload directory on the map storage, e.g. https://<host>/kc. "
                         "Needed by rooms that use our own furniture collection (kc-jp-entities)")

    a = ap.parse_args()

    all_rooms = sorted(d for d in os.listdir(os.path.join(K, "maps"))
                       if not d.startswith("_") and os.path.isfile(os.path.join(K, "maps", d, f"{d}.tmj")))
    # maps/ROOMS.txt is the ship list: one room id per line, followed by "live" once it has been uploaded.
    ship, live = [], set()
    list_file = os.path.join(K, "maps", "ROOMS.txt")
    if os.path.isfile(list_file):
        for ln in open(list_file, encoding="utf-8"):
            parts = ln.split("#")[0].split()
            if parts:
                ship.append(parts[0])
                if "live" in parts[1:]:
                    live.add(parts[0])
    rooms = a.rooms or ship or all_rooms
    unknown = sorted(set(rooms) - set(all_rooms))
    if unknown:
        sys.exit("no such room: " + ", ".join(unknown))
    gone = sorted(live - set(rooms))
    if gone:
        print("WARNING: uploading this build would DELETE these live rooms on the server:", ", ".join(gone))
    held = sorted(set(all_rooms) - set(rooms))
    if held:
        print("not in this build:", ", ".join(held))
    a.rooms = rooms
    a.no_wam = sorted((live & set(rooms)) - set(a.reset_wam))

    st = a.out
    if os.path.exists(st):
        shutil.rmtree(st)
    os.makedirs(st)
    for f in ("package.json", "package-lock.json", "tsconfig.json", "buildmap.vite.config.ts",
              "LICENSE.assets", "LICENSE.code", "LICENSE.map"):
        shutil.copy(os.path.join(K, f), st)
    for d in ("src", "public", "tilesets"):
        if os.path.isdir(os.path.join(K, d)):
            shutil.copytree(os.path.join(K, d), os.path.join(st, d))
    os.symlink(os.path.join(K, "node_modules"), os.path.join(st, "node_modules"))

    wams = []
    for room in a.rooms:
        src = os.path.join(K, "maps", room)
        dst = os.path.join(st, "maps", room)
        os.makedirs(dst)
        tmj = os.path.join(src, f"{room}.tmj")
        if not os.path.isfile(tmj):
            sys.exit(f"missing {tmj}")
        m = json.load(open(tmj, encoding="utf-8"))
        props = m.setdefault("properties", [])
        if not any(p.get("name") == "script" for p in props):
            props.append({"name": "script", "type": "string", "value": "../../src/kc-room.ts"})
        json.dump(m, open(os.path.join(dst, f"{room}.tmj"), "w", encoding="utf-8"))
        for f in os.listdir(src):
            if f.endswith((".png", ".json", ".tsj")) and not f.startswith("_"):
                shutil.copy(os.path.join(src, f), dst)
        wam = os.path.join(src, f"{room}.wam")
        if room in a.no_wam:
            print(f"wam left out: {room} (the server keeps its own)")
        elif os.path.isfile(wam):
            wams.append((room, wam))

    if a.no_build:
        print("staged (no build):", st)
        return
    run(["npx", "tsc", "--noEmit"], st)
    run(["npx", "vite", "build", "--config", "buildmap.vite.config.ts"], st)

    import jsonschema
    schema = json.load(open(SCHEMA))
    for room, wam in wams:
        raw = open(wam, encoding="utf-8").read()
        if PLACEHOLDER in raw:
            # WorkAdventure fetches entityCollections[].url as written, so it must be absolute.
            if not a.storage_base:
                sys.exit(f"{room}.wam uses our own furniture collection: pass --storage-base https://<host>/<directory>")
            raw = raw.replace(PLACEHOLDER, a.storage_base.rstrip("/"))
        w = json.loads(raw)
        w["mapUrl"] = f"./{room}.tmj"
        # The published JSON schema is stricter than the server's zod parser, which strips unknown keys
        # (official presets carry "id" and "modifyProperties"). So only real errors fail the build.
        errs = [e for e in jsonschema.Draft7Validator(schema).iter_errors(w) if e.validator != "additionalProperties"]
        if errs:
            for e in errs[:8]:
                print("WAM ERROR", room, list(e.path)[:4], e.message[:160])
            sys.exit(f"{room}.wam has {len(errs)} schema errors")
        out = os.path.join(st, "dist", "maps", room, f"{room}.wam")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        json.dump(w, open(out, "w", encoding="utf-8"), ensure_ascii=False)
        print(f"wam ok: {room} ({len(w.get('entities', {}))} entities, {len(w.get('areas', []))} areas)")

    total = 0
    for dp, _dn, fn in os.walk(os.path.join(st, "dist")):
        for f in fn:
            total += os.path.getsize(os.path.join(dp, f))
    print(f"dist ready: {os.path.join(st, 'dist')} ({total / 1e6:.1f} MB)")
    for dp, _dn, fn in os.walk(os.path.join(st, "dist", "maps")):
        for f in sorted(fn):
            print("  ", os.path.relpath(os.path.join(dp, f), os.path.join(st, "dist")))


if __name__ == "__main__":
    main()
