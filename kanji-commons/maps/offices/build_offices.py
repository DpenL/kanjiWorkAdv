"""Builds maps/offices: the hallway that leads to the informant offices. Run: python3 -I maps/offices/build_offices.py"""
import json, os, sys, uuid
K = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SP = os.path.dirname(K)
sys.path.insert(0, K + "/tools")
import kckit as kc

W, H = 16, 8
r = kc.Room("offices", W, H, title="Offices", script="../../src/kc-room.ts",
            description="Kanji Commons offices: a hallway with a door per informant office.")
s = r.walls((0, 0, W, H), "linen", floor="planks-pale", doors=[("S", 7), ("N", 4), ("N", 10)])
for y in range(H):                                   # no raw black outside the walls
    r.tile("floor", 0, y, "walls_floor_tileset", 67)
    r.tile("floor", W - 1, y, "walls_floor_tileset", 67)
for x in range(W):
    if x not in (7, 8):
        r.tile("floor", x, H - 1, "walls_floor_tileset", 67)

# Door mats make the three doors read at a glance.
for x, y in ((4, 2), (10, 2), (7, 5)):
    r.place("Bedroom Carpet 2x1", color="#C78C59", x=x, y=y)
r.against_wall("Museum Bench", 7, s, color="#A85F46")
r.wall_item("Painting", 7, s, color="#4A7778")
r.wall_item("Painting", 8, s, color="#92683F")
r.against_wall("Potted ficus", 1, s)
r.against_wall("Potted ficus", 14, s)
r.against_wall("Bonsai Potted Plant", 13, s)

r.arrival((7, 5, 2, 1))
r.exit("lobby", (7, 7, 2, 1), area_name="from-offices")
r.exit("office-studio", (4, 0, 2, 1), area_name="arrival")
r.exit("office-jp", (10, 0, 2, 1), area_name="arrival")
r.area("from-office-studio", (4, 2, 2, 1), [kc.prop_start(False)])
r.area("from-office-jp", (10, 2, 2, 1), [kc.prop_start(False)])
r.area("door-sign", (6, 4, 4, 2), [kc.prop_tooltip("Offices · オフィス")])
r.area("sign-office-studio", (3, 2, 4, 1), [kc.prop_tooltip("Office A · オフィス A")])
r.area("sign-office-jp", (9, 2, 4, 1), [kc.prop_tooltip("Office B · オフィス B")])
r.save()
print("check:", r.check())

# Our own pieces: a noren over the Japanese office's doorway and an andon lamp beside it.
p = K + "/maps/offices/offices.wam"
w = json.load(open(p, encoding="utf-8"))
w["entityCollections"].append({"url": "https://REPLACE-WITH-MAP-STORAGE-HOST/REPLACE-WITH-UPLOAD-DIR/kc-jp-entities/collection.json", "type": "file"})
tmpl = next(iter(w["entities"].values()))
for pid, x, y in (("KC Japanese:Noren Doorway:#416095:Down", 10 * 32, 0), ("KC Japanese:Andon Lamp:#FFE57B:Down", 12 * 32, 32)):
    e = {k: v for k, v in tmpl.items() if k not in ("name",)}
    e.update(prefabRef={"id": pid, "collectionName": "KC Japanese"}, x=x, y=y, properties=[])
    w["entities"][str(uuid.uuid4())] = e
json.dump(w, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
