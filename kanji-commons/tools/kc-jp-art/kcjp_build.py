"""Build the kc-jp tilesets (PNG + Tiled .tsj) and the WA entity collection from the piece scripts.

Outputs ($K/tilesets/kc-jp/):
  kc-jp.png / kc-jp.tsj                 original pixel art (no third-party pixels)
  kc-jp-derived.png / kc-jp-derived.tsj recoloured/composited LimeZu pixels -> WA asset licence
  entities/<name>.png + entities/collection.json   WA entity collection "KC Japanese"
  pieces.json                           manifest (tile rects, entity ids, licence) used by the docs
"""
import json, os, sys
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pxlib import K
import p_wall, p_obj, p_big, p_derived, p_floor, caps

OUT = K + '/tilesets/kc-jp'
COLL_NAME = 'KC Japanese'

W_ = 'wall'      # placed on the 2 wall-face rows
F_ = 'floor'
S_ = 'standing'

# key: (display name, tags, colour, depthOffset, collisionGrid, licence, placement)
META = {
    'shoji_wall':            ('Shoji Wall', ['Japanese', 'Wall', 'Shoji'], '#F8F8F8', -64, None, 'own', W_),
    'shoji_wall_koshi':      ('Shoji Wall', ['Japanese', 'Wall', 'Shoji'], '#D0BE9C', -64, None, 'own', W_),
    'fusuma_wall':           ('Fusuma Wall', ['Japanese', 'Wall', 'Fusuma'], '#EEE1C9', -64, None, 'own', W_),
    'fusuma_wall_painted':   ('Fusuma Wall', ['Japanese', 'Wall', 'Fusuma'], '#B8ADA2', -64, None, 'own', W_),
    'hashira_end':           ('Hashira Post', ['Japanese', 'Wall'], '#D0BE9C', -64, None, 'own', W_),
    'tokonoma':              ('Tokonoma Alcove', ['Japanese', 'Wall', 'Decoration'], '#E0DDD0', -64, None, 'own', W_),
    'kakejiku_enso':         ('Enso Scroll', ['Japanese', 'Wall', 'Decoration'], '#566279', -64, None, 'own', W_),
    'ikebana_sakura':        ('Sakura Ikebana', ['Japanese', 'Decoration', 'Plant'], '#EEA5B8', -64, None, 'own', W_),
    'noren_doorway':         ('Noren Doorway', ['Japanese', 'Wall', 'Door'], '#416095', -64, None, 'own', W_),
    'noren_doorway_kakishibu': ('Noren Doorway', ['Japanese', 'Wall', 'Door'], '#9B6151', -64, None, 'own', W_),
    'kanban_h':              ('Kanban Sign', ['Japanese', 'Wall', 'Sign'], '#D9A16A', -64, None, 'own', W_),
    'kanban_h_kanji':        ('Kanban Sign', ['Japanese', 'Wall', 'Sign'], '#3A3A50', -64, None, 'own', W_),
    'standing_kanban':       ('Standing Kanban', ['Japanese', 'Sign'], '#D9A16A', -8, [[0], [1]], 'own', S_),
    'standing_kanban_video': ('Standing Kanban', ['Japanese', 'Sign'], '#3A3A50', -8, [[0], [1]], 'own', S_),
    'chochin_red':           ('Chochin Lantern', ['Japanese', 'Wall', 'Lighting'], '#E63F38', -64, None, 'own', W_),
    'chochin_white':         ('Chochin Lantern', ['Japanese', 'Wall', 'Lighting'], '#F2EFE4', -64, None, 'own', W_),
    'andon':                 ('Andon Lamp', ['Japanese', 'Lighting'], '#FFE57B', -8, [[0], [1]], 'own', S_),
    'akari_lamp':            ('Paper Floor Lamp', ['Japanese', 'Lighting'], '#FFF59A', -8, [[0], [1]], 'own', S_),
    'toro_lantern':          ('Stone Lantern', ['Japanese', 'Outdoor', 'Lighting'], '#C3BAAF', -8, [[0], [1]], 'own', S_),
    'toro_lantern_unlit':    ('Stone Lantern', ['Japanese', 'Outdoor', 'Lighting'], '#A29087', -8, [[0], [1]], 'own', S_),
    'bamboo_planter':        ('Bamboo Planter', ['Japanese', 'Plant'], '#74B453', -8, [[0], [0], [1]], 'own', S_),
    'bamboo_fence':          ('Bamboo Fence', ['Japanese', 'Outdoor', 'Fence'], '#C8C27E', -8, [[0, 0], [1, 1]], 'own', S_),
    'tsukubai':              ('Tsukubai Basin', ['Japanese', 'Outdoor', 'Water'], '#6FA0BC', -8, [[0, 0], [1, 1]], 'own', S_),
    'getabako':              ('Getabako Shoe Cabinet', ['Japanese', 'Storage'], '#E0D0B2', -8, [[0, 0], [1, 1]], 'own', S_),
    'zataku_charcoal':       ('Zataku Long Table', ['Japanese', 'Table'], '#676980', -64, [[1, 1, 1, 1], [0, 0, 0, 0]], 'own', S_),
    'zataku_warm':           ('Zataku Long Table', ['Japanese', 'Table'], '#B06D4A', -64, [[1, 1, 1, 1], [0, 0, 0, 0]], 'own', S_),
    'tatami_h_fresh':        ('Tatami Mat', ['Japanese', 'Floor', 'Carpet'], '#C8C27E', -32, None, 'own', F_),
    'tatami_v_fresh':        ('Tatami Mat', ['Japanese', 'Floor', 'Carpet'], '#C8C27E', -64, None, 'own', F_),
    'tatami_h_aged':         ('Tatami Mat', ['Japanese', 'Floor', 'Carpet'], '#D0BE9C', -32, None, 'own', F_),
    'tatami_v_aged':         ('Tatami Mat', ['Japanese', 'Floor', 'Carpet'], '#D0BE9C', -64, None, 'own', F_),
    'torii':                 ('Torii Gate', ['Japanese', 'Outdoor'], '#E63F38', -8, [[0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0], [1, 0, 0, 1]], 'own', S_),
    'sakura_tree':           ('Sakura Tree', ['Japanese', 'Outdoor', 'Tree'], '#EEA5B8', -32, [[0] * 6, [0] * 6, [0] * 6, [0] * 6, [0, 0, 1, 1, 1, 0]], 'derived', S_),
    'momiji_tree':           ('Momiji Tree', ['Japanese', 'Outdoor', 'Tree'], '#E63F38', -32, [[0] * 6, [0] * 6, [0] * 6, [0] * 6, [0, 0, 1, 1, 1, 0]], 'derived', S_),
}
DIRECTION = {'tatami_v_fresh': 'Left', 'tatami_v_aged': 'Left'}   # vertical mats = the rotated variant

# entity-only variants that are tilesets' tiles anyway are fine; tatami as entities too.
ALL = {}
for mod in (p_wall, p_obj, p_big, p_derived, p_floor):
    for k, f in mod.PIECES.items():
        ALL[k] = f

SKIP_ENTITY = {'genkan_step', 'torii_black'}
SKIP_TILES = {'torii_black', 'tatami_h_fresh', 'tatami_v_fresh', 'tatami_h_aged', 'tatami_v_aged'}


def pack(items, cols=16, start_row=0):
    """shelf-pack (key, w_tiles, h_tiles) -> {key: (col,row)}; returns placements and total rows"""
    pos = {}
    row, col, shelf_h = start_row, 0, 0
    for key, w, h in items:
        if col + w > cols:
            row += shelf_h; col = 0; shelf_h = 0
        pos[key] = (col, row)
        col += w; shelf_h = max(shelf_h, h)
    return pos, row + shelf_h


def main():
    os.makedirs(OUT + '/entities', exist_ok=True)
    imgs = {k: f() for k, f in ALL.items()}

    # ---------------- tilesets ----------------
    manifest = {'collectionName': COLL_NAME, 'pieces': {}, 'tiles': {}}
    tiles_own, tiles_der = [], []
    # floor tiles + caps first (named single tiles)
    named_own = []
    for pal in ('aged', 'fresh'):
        for n, t in p_floor.tiles(pal).items():
            named_own.append((f'tatami_{pal}_{n}', t))
    for n, f in caps.CAPS.items():
        named_own.append((n, f()))
    objs_own, objs_der = [], []
    for k, c in imgs.items():
        if k in SKIP_TILES or k == 'genkan_step':
            continue
        w, h = c.w // 32, c.h // 32
        (objs_der if META.get(k, ('',) * 6)[5] == 'derived' else objs_own).append((k, w, h))

    def build(named, objs, fname, tsname, licence_note):
        cols = 16
        nrows_named = (len(named) + cols - 1) // cols
        pos, rows = pack(sorted(objs, key=lambda t: (-t[2], -t[1], t[0])), cols, nrows_named)
        H = max(rows, nrows_named)
        sheet = Image.new('RGBA', (cols * 32, H * 32), (0, 0, 0, 0))
        tiles_meta = []
        for i, (n, t) in enumerate(named):
            cx, cy = i % cols, i // cols
            sheet.alpha_composite(t.im, (cx * 32, cy * 32))
            manifest['tiles'][n] = {'tileset': tsname, 'id': cy * cols + cx}
        for k, w, h in objs:
            cx, cy = pos[k]
            sheet.alpha_composite(imgs[k].im, (cx * 32, cy * 32))
            meta = META.get(k)
            manifest['pieces'].setdefault(k, {})['tiles'] = {'tileset': tsname, 'col': cx, 'row': cy, 'w': w, 'h': h,
                                                              'first_id': cy * cols + cx}
            grid = meta[4] if meta else None
            if grid:
                for gy, rowv in enumerate(grid):
                    for gx, v in enumerate(rowv):
                        if v:
                            tid = (cy + gy) * cols + cx + gx
                            tiles_meta.append({'id': tid, 'properties': [{'name': 'collides', 'type': 'bool', 'value': True}]})
        sheet.save(f'{OUT}/{fname}.png', optimize=True)
        tsj = {
            'columns': cols, 'image': f'{fname}.png', 'imageheight': H * 32, 'imagewidth': cols * 32,
            'margin': 0, 'name': tsname, 'spacing': 0, 'tilecount': cols * H, 'tiledversion': '1.10.2',
            'tileheight': 32, 'tilewidth': 32, 'type': 'tileset', 'version': '1.10',
            'properties': [{'name': 'tilesetCopyright', 'type': 'string', 'value': licence_note}],
            'tiles': sorted(tiles_meta, key=lambda t: t['id']),
        }
        json.dump(tsj, open(f'{OUT}/{fname}.tsj', 'w'), indent=1)
        return H

    h1 = build(named_own, objs_own, 'kc-jp', 'kc-jp',
               'Original pixel art made for Kanji Commons in the LimeZu 32px style (no third-party pixels). Licence: owner to choose (suggest CC-BY 4.0).')
    named_der = [('genkan_step', imgs['genkan_step'])] + [(f'genkan_{k}_{s}', p_derived.genkan_tile(k, s)) for k in ('step', 'stone') for s in ('L', 'R')]
    h2 = build(named_der, objs_der, 'kc-jp-derived', 'kc-jp-derived',
               'Recoloured/composited LimeZu pixels (WorkAdventure resources). WorkAdventure specific resources license: use only inside WorkAdventure maps.')

    # ---------------- entity collection ----------------
    coll = {'collectionName': COLL_NAME, 'tags': ['Japanese', 'KC Japanese'], 'collection': []}
    for k, c in imgs.items():
        if k in SKIP_ENTITY or k not in META or k == 'kanban_h_kanji':
            continue
        name, tags, color, depth, grid, lic, place = META[k]
        direction = DIRECTION.get(k, 'Down')
        fn = f'{k}.png'
        c.im.save(f'{OUT}/entities/{fn}', optimize=True)
        e = {'id': f'{COLL_NAME}:{name}:{color}:{direction}', 'name': name, 'tags': tags, 'imagePath': fn,
             'direction': direction, 'color': color, 'depthOffset': depth}
        if grid:
            e['collisionGrid'] = grid
        coll['collection'].append(e)
        manifest['pieces'].setdefault(k, {}).update({'entity_id': e['id'], 'image': f'entities/{fn}', 'size': [c.w, c.h],
                                                     'licence': lic, 'placement': place, 'depthOffset': depth,
                                                     'collisionGrid': grid})
    # text variant of the plaque, made with tools/kanban_text.py (Unifont JP glyphs, 1-bit)
    import subprocess
    subprocess.run([sys.executable, '-I', K + '/tools/kanban_text.py', '--text', '\u6f22\u5b57',
                    '--blank', f'{OUT}/entities/kanban_h.png', '--out', f'{OUT}/entities/kanban_h_kanji.png'], check=True)
    name, tags, color, depth, grid, lic, place = META['kanban_h_kanji']
    e = {'id': f'{COLL_NAME}:{name}:{color}:Down', 'name': name, 'tags': tags, 'imagePath': 'kanban_h_kanji.png',
         'direction': 'Down', 'color': color, 'depthOffset': depth}
    coll['collection'].append(e)
    manifest['pieces']['kanban_h_kanji'] = {'entity_id': e['id'], 'image': 'entities/kanban_h_kanji.png', 'size': [64, 64],
                                            'licence': lic + ' (+ 2 rendered Unifont JP glyphs: GPL-2+, upstream also OFL-1.1)', 'placement': place,
                                            'depthOffset': depth, 'collisionGrid': None}
    ids = [e['id'] for e in coll['collection']]
    assert len(ids) == len(set(ids)), 'duplicate prefab ids'
    json.dump(coll, open(f'{OUT}/entities/collection.json', 'w'), indent=1)
    json.dump(manifest, open(f'{OUT}/pieces.json', 'w'), indent=1)
    # shipped copy: public/ is copied to dist/ by vite and uploaded with the project
    import shutil
    pub = K + '/public/kc-jp-entities'
    if os.path.isdir(pub):
        shutil.rmtree(pub)
    shutil.copytree(OUT + '/entities', pub)
    print('tilesets rows:', h1, h2, '| entities:', len(coll['collection']), '| mirrored to', pub)


if __name__ == '__main__':
    main()
