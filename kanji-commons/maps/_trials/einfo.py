"""einfo.py REGEX... -- size, opaque bbox, depthOffset, collision grid for LimeZu + kc-jp entities."""
import sys, re, json
from PIL import Image
K = "/tmp/claude-0/-home-user-KanKyouKen/c7ffb529-6d00-5a67-943b-eb0431a6c49a/scratchpad/kc-world"
sys.path.insert(0, K + "/tools")
import kckit as kc
cat = kc.catalog()
kj = json.load(open(K + "/public/kc-jp-entities/collection.json"))
for pat in sys.argv[1:]:
    rx = re.compile(pat, re.I)
    for it in sorted(cat.items.values(), key=lambda i: (i["name"], i["color"], i["direction"])):
        if it["limezu"] and rx.search(it["name"]):
            w, h = cat.size(it)
            print(f"{it['id']:66s} {w}x{h} bbox={cat.bbox(it)} d={it['depthOffset']} cg={it['collisionGrid']}")
    for it in kj["collection"]:
        if rx.search(it["name"]):
            im = Image.open(K + "/public/kc-jp-entities/" + it["imagePath"]).convert("RGBA")
            print(f"{it['id']:66s} {im.width}x{im.height} bbox={im.getbbox()} d={it.get('depthOffset',0)} cg={it.get('collisionGrid')}")
