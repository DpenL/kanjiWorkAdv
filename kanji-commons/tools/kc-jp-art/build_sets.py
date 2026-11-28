"""Build the new art sets (28 Nov 2026) from p_sets.py.

Outputs, all additive (existing kc-jp pieces are not changed):
  public/kc-jp-entities/   + v2 pieces (improved versions; the originals stay), in collection "KC Japanese"
  public/kc-history-entities/  collection "KC History" (Japanese history and fantasy)
  public/kc-neo-entities/      collection "KC Neo" (Neo Tokyo)
  tilesets/kc-history/, tilesets/kc-neo/   floor tiles as Tiled tilesets (.png + .tsj)
  docs/art-sets/*.png      preview sheets at 2x, and v1 against v2
"""
import json, os, sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pxlib import K, SP  # noqa: E402
import p_sets as S  # noqa: E402
import inv  # noqa: E402

DOCS = K + '/docs/art-sets'
DEPTH = {'wall': -64, 'floor': -64, 'standing': -8}


def grid(im):
    """Collision grid for a standing piece: the bottom tile row blocks."""
    cols, rows = max(1, im.width // 32), max(1, im.height // 32)
    return [[0] * cols for _ in range(rows - 1)] + [[1] * cols]


def colour(name, i):
    h = (abs(hash(name)) % 0xFFFFFF) if False else (0x30 + 7 * i) % 256
    return '#%02X%02X%02X' % (0x80 + (i * 37) % 120, 0x40 + (i * 53) % 150, 0x30 + (i * 71) % 180)


def build(pieces, coll_name, folder, extra_tags):
    out = f'{K}/public/{folder}'
    os.makedirs(out, exist_ok=True)
    p = f'{out}/collection.json'
    coll = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {'collectionName': coll_name, 'tags': extra_tags, 'collection': []}
    images = []
    for i, (key, (fn, kind, name, tags)) in enumerate(pieces.items()):
        im = fn().im
        im.save(f'{out}/{key}.png')
        images.append((im, f'{name}\n{key}'))
        col = next((x['color'] for x in coll['collection'] if x['imagePath'] == f'{key}.png'), None) or colour(key, i + len(coll['collection']))
        item = {'id': f'{coll_name}:{name}:{col}:Down', 'name': name, 'tags': tags, 'imagePath': f'{key}.png',
                'direction': 'Down', 'color': col, 'depthOffset': DEPTH[kind]}
        if kind == 'standing':
            item['collisionGrid'] = grid(im)
        coll['collection'] = [x for x in coll['collection'] if x['imagePath'] != f'{key}.png'] + [item]
    json.dump(coll, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return images


def tileset(tiles, name):
    d = f'{K}/tilesets/{name}'
    os.makedirs(d, exist_ok=True)
    ims = [(fn().im, key) for key, fn in tiles.items()]
    sheet = Image.new('RGBA', (32 * len(ims), 32))
    for i, (im, _) in enumerate(ims):
        sheet.paste(im, (32 * i, 0))
    sheet.save(f'{d}/{name}.png')
    tsj = {'columns': len(ims), 'image': f'{name}.png', 'imageheight': 32, 'imagewidth': 32 * len(ims), 'margin': 0,
           'name': name, 'spacing': 0, 'tilecount': len(ims), 'tiledversion': '1.10.2', 'tileheight': 32, 'tilewidth': 32,
           'type': 'tileset', 'version': '1.10',
           'tiles': [{'id': i, 'properties': [{'name': 'label', 'type': 'string', 'value': key}]} for i, (_, key) in enumerate(ims)]}
    json.dump(tsj, open(f'{d}/{name}.tsj', 'w'), indent=1)
    # a 3x3 patch of each tile shows whether it repeats without seams
    patches = []
    for im, key in ims:
        p = Image.new('RGBA', (96, 96))
        for y in range(3):
            for x in range(3):
                p.paste(im, (32 * x, 32 * y))
        patches.append((p, f'{key} (3x3)'))
    return patches


def main():
    os.makedirs(DOCS, exist_ok=True)
    v2 = build(S.V2, 'KC Japanese', 'kc-jp-entities', ['Japanese', 'KC Japanese'])
    for key in S.V2:                                     # keep the sources next to the other kc-jp pieces
        Image.open(f'{K}/public/kc-jp-entities/{key}.png').save(f'{K}/tilesets/kc-jp/entities/{key}.png')
    hist = build(S.HISTORY, 'KC History', 'kc-history-entities', ['History', 'Fantasy', 'KC History'])
    neo = build(S.NEO, 'KC Neo', 'kc-neo-entities', ['Neo', 'Cyberpunk', 'KC Neo'])
    ht = tileset(S.HISTORY_TILES, 'kc-history')
    nt = tileset(S.NEO_TILES, 'kc-neo')
    inv.sheet('KC History: Japanese history and fantasy (2x)', [('Pieces', hist), ('Tiles', ht)], f'{DOCS}/history_2x.png')
    inv.sheet('KC Neo: Neo Tokyo (2x)', [('Pieces', neo), ('Tiles', nt)], f'{DOCS}/neo_2x.png')
    # v1 against v2
    E = f'{K}/public/kc-jp-entities'
    IDX = json.load(open(f'{SP}/tools/prefab_index.json'))
    lz = lambda pid: Image.open(IDX[pid]).convert('RGBA')
    pairs = [(Image.open(f'{E}/chochin_white.png').convert('RGBA'), 'v1 chochin, white\n(mourning lantern)'), (v2[0][0], 'v2 festival chochin\nred bands, crest'),
             (lz('LimeZu Modern Interior:Japanese Chair:#529760:Up'), 'v1 zaisu from behind\n(reads as a crate)'), (v2[1][0], 'v2 zaisu (back)\ncushion + lacquer back'),
             (lz('LimeZu Modern Interior:Book Cupboard 2x3:#D0BE9C:Down'), 'v1 western bookshelf'), (v2[2][0], 'v2 tansu chest'),
             (lz('LimeZu Modern Interior:Bonsai Potted Plant:#000000:Down'), 'v1 bonsai on the floor'), (v2[3][0], 'v2 bonsai on a stand'),
             (v2[4][0], 'new: green school board')]
    inv.sheet('KC Japanese: improved pieces, v1 against v2 (2x)', [('Pairs', pairs)], f'{DOCS}/v2_compare_2x.png')


if __name__ == '__main__':
    main()
