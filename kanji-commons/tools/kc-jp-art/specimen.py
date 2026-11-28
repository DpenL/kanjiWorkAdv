"""Build the Japanese-modern specimen room: $K/maps/jp-specimen/jp-specimen.tmj + .wam
Shell (walls, floors, tatami, genkan) = tiles; every object = a WA entity (editor-movable)."""
import json, os, sys, uuid
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pxlib import K, SP
import tatami_layout as tl

ROOM = 'jp-specimen'
OUTD = f'{K}/maps/{ROOM}'
W, H = 14, 11
VARIANT = {'wall': os.environ.get('JP_WALL', 'woodpale'), 'tatami': os.environ.get('JP_TATAMI', 'aged'),
           'chair': os.environ.get('JP_CHAIR', '#B48F54'), 'table': os.environ.get('JP_TABLE', 'warm')}

man = json.load(open(f'{K}/tilesets/kc-jp/pieces.json'))
tsj_own = json.load(open(f'{K}/tilesets/kc-jp/kc-jp.tsj'))
tsj_der = json.load(open(f'{K}/tilesets/kc-jp/kc-jp-derived.tsj'))

# ---------------- tilesets (embedded, WA-style) ----------------
FG_RB, FG_SZ = 1, 1 + 40 * 58                       # walls_floor_tileset: 40x58
FG_OWN = FG_SZ + 12                                 # special_zones: 6x2
FG_DER = FG_OWN + tsj_own['tilecount']


def rb(tx, ty):
    return FG_RB + ty * 40 + tx


def own(name):
    return FG_OWN + man['tiles'][name]['id']


def der(name):
    return FG_DER + man['tiles'][name]['id']


tilesets = [
    {'firstgid': FG_RB, 'name': 'walls_floor_tileset', 'image': '../../tilesets/limezu/walls_floor_tileset.png',
     'imagewidth': 1280, 'imageheight': 1856, 'columns': 40, 'tilecount': 40 * 58, 'tilewidth': 32, 'tileheight': 32,
     'margin': 0, 'spacing': 0,
     'properties': [{'name': 'tilesetCopyright', 'type': 'string', 'value': 'LimeZu (limezu.itch.io) - WorkAdventure specific resources license'}]},
    {'firstgid': FG_SZ, 'name': 'special_zones', 'image': '../../tilesets/limezu/special_zones.png',
     'imagewidth': 192, 'imageheight': 64, 'columns': 6, 'tilecount': 12, 'tilewidth': 32, 'tileheight': 32,
     'margin': 0, 'spacing': 0, 'tiles': [{'id': 0, 'properties': [{'name': 'collides', 'type': 'bool', 'value': True}]}]},
]
for fg, t in ((FG_OWN, tsj_own), (FG_DER, tsj_der)):
    e = {k: v for k, v in t.items() if k not in ('tiledversion', 'type', 'version')}
    e['firstgid'] = fg
    e['image'] = '../../tilesets/kc-jp/' + t['image']
    tilesets.append(e)

# ---------------- tile layers ----------------
def layer():
    return [0] * (W * H)


floor, walls, coll = layer(), layer(), layer()


def setl(L, x, y, gid):
    L[y * W + x] = gid


WALL_FACE = {'cream': ((16, 12), (16, 13)), 'woodpale': ((36, 12), (36, 13)), 'khaki': ((5, 48), (5, 49))}[VARIANT['wall']]
PLANK_SH_T, PLANK, PLANK_SH_L, PLANK_SH_TL = rb(1, 34), rb(1, 35), rb(0, 35), rb(0, 34)
STONE = rb(1, 49)
DOOR = (6, 7)

# walls: caps + faces
for x in range(W):
    setl(walls, x, 0, own('cap_TL') if x == 0 else own('cap_TR') if x == W - 1 else own('cap_T'))
for x in range(1, W - 1):
    setl(walls, x, 1, rb(*WALL_FACE[0]))
    setl(walls, x, 2, rb(*WALL_FACE[1]))
setl(walls, 0, 1, own('cap_L_face')); setl(walls, W - 1, 1, own('cap_R_face'))
for y in range(2, H - 1):
    setl(walls, 0, y, own('cap_LR')); setl(walls, W - 1, y, own('cap_LR'))
setl(walls, 0, H - 1, own('cap_BL')); setl(walls, W - 1, H - 1, own('cap_BR'))
for x in range(1, W - 1):
    if x in DOOR:
        continue
    g = own('cap_TB_endR') if x == DOOR[0] - 1 else own('cap_TB_endL') if x == DOOR[1] + 1 else own('cap_TB')
    setl(walls, x, H - 1, g)

# floor: pale planks with wall shadows
for y in range(3, H - 1):
    for x in range(1, W - 1):
        g = PLANK
        if y == 3 and x == 1: g = PLANK_SH_TL
        elif y == 3: g = PLANK_SH_T
        elif x == 1: g = PLANK_SH_L
        setl(floor, x, y, g)

# tatami block: cols 1..8, rows 3..6 (8x4, no four-way joints), pinwheel under the table
sols = tl.solutions(8, 4)
lay = tl.to_tiles(sorted(sols, key=tl.score, reverse=True)[1])
TX, TY = 1, 3
for j, row in enumerate(lay):
    for i, n in enumerate(row):
        x, y = TX + i, TY + j
        sfx = ''
        top = (y == 3) and n in ('H_L', 'H_R', 'V_T')
        left = (x == 1) and n in ('H_L', 'V_T', 'V_B')
        if top and left: sfx = '_shTL' if n in ('H_L', 'V_T') else '_shT'
        elif top: sfx = '_shT'
        elif left: sfx = '_shL'
        setl(floor, x, y, own(f"tatami_{VARIANT['tatami']}_{n}{sfx}"))

# genkan: step row 8, stone row 9, door gap row 10
setl(floor, 6, 8, der('genkan_step_L')); setl(floor, 7, 8, der('genkan_step_R'))
setl(floor, 6, 9, der('genkan_stone_L')); setl(floor, 7, 9, der('genkan_stone_R'))
for x in DOOR:
    setl(floor, x, H - 1, STONE)

# collisions: all wall tiles except the noren doorway passage (cols 10-11, row 2) and the door gap
for y in range(H):
    for x in range(W):
        if walls[y * W + x] and not (y == 2 and x in (10, 11)):
            setl(coll, x, y, FG_SZ)

tmj = {
    'compressionlevel': -1, 'height': H, 'width': W, 'infinite': False, 'orientation': 'orthogonal',
    'renderorder': 'right-down', 'tiledversion': '1.10.2', 'tileheight': 32, 'tilewidth': 32, 'type': 'map',
    'version': '1.10', 'nextlayerid': 6, 'nextobjectid': 1, 'backgroundcolor': '#1e1e2e',
    'properties': [
        {'name': 'mapName', 'type': 'string', 'value': 'Japanese modern specimen'},
        {'name': 'mapDescription', 'type': 'string', 'value': 'Style specimen: washitsu meeting room (tatami, tokonoma, shoji, noren) in LimeZu 32px style.'},
        {'name': 'mapCopyright', 'type': 'string', 'value': 'Map: CC-BY-SA 3.0. Tiles: LimeZu (WA resources licence) + kc-jp (see docs/ART-JP.md).'},
    ],
    'tilesets': tilesets,
    'layers': [
        {'id': 1, 'name': 'collisions', 'type': 'tilelayer', 'width': W, 'height': H, 'x': 0, 'y': 0, 'opacity': 1, 'visible': True, 'data': coll},
        {'id': 2, 'name': 'floor', 'type': 'tilelayer', 'width': W, 'height': H, 'x': 0, 'y': 0, 'opacity': 1, 'visible': True, 'data': floor},
        {'id': 3, 'name': 'walls', 'type': 'tilelayer', 'width': W, 'height': H, 'x': 0, 'y': 0, 'opacity': 1, 'visible': True, 'data': walls},
        {'id': 4, 'name': 'floorLayer', 'type': 'objectgroup', 'draworder': 'topdown', 'objects': [], 'x': 0, 'y': 0, 'opacity': 1, 'visible': True},
    ],
}

# ---------------- entities ----------------
JU = 'LimeZu Modern Interior'
KC = man['collectionName']
ents = {}


def ent(coll_name, pid, x, y):
    i = str(uuid.uuid5(uuid.NAMESPACE_URL, f'{ROOM}:{pid}:{x}:{y}'))
    ents[i] = {'prefabRef': {'id': pid, 'collectionName': coll_name}, 'x': x, 'y': y, 'properties': [], 'id': i}


def kc(key, x, y):
    ent(KC, man['pieces'][key]['entity_id'], x, y)


def ju(name, color, direction, x, y):
    ent(JU, f'{JU}:{name}:{color}:{direction}', x, y)


F = 32  # top of the wall-face rows
# back wall, left -> right
kc('tokonoma', 32, F)
kc('kakejiku_enso', 38, F)
kc('ikebana_sakura', 62, F)
kc('shoji_wall', 96, F)
kc('shoji_wall', 160, F)
kc('hashira_end', 224, F)
kc('kanban_h_kanji', 228, F)
kc('bamboo_planter', 288, F)
kc('noren_doorway', 320, F)
# a single cushion facing the tokonoma (quiet corner)
ju('Japanese Sitting Cushion', '#000000', 'Down', 48, 100)
# lights
kc('akari_lamp', 384, 64)
kc('andon', 32, 256)
# meeting table + 8 zaisu
tbl = 'zataku_' + VARIANT['table']
kc(tbl, 128, 128)
ch = VARIANT['chair']
for cx in (152, 192, 232):
    ju('Japanese Chair', ch, 'Down', cx - 16, 84)       # north side, facing the table
    ju('Japanese Chair', ch, 'Up', cx - 16, 147)        # south side, backs to the viewer
ju('Japanese Chair', ch, 'Right', 96, 111)              # west end
ju('Japanese Chair', ch, 'Left', 256, 128)              # east end
# fallback sign (plain video link) next to the meeting zone
kc('standing_kanban_video', 288, 128)
# genkan: slippers on the raised floor, shoe cabinet beside the step
ju('Japanese Slipper', '#6C6E85', 'Down', 192, 245)
ju('Japanese Slipper', '#AB9078', 'Down', 224, 245)
kc('getabako', 256, 256)
ju('Bonsai Potted Plant', '#000000', 'Down', 272, 225)          # on the getabako
# tea corner (own time / serenity): low tea table with kettle, two zaisu
ju('Japanese Tea Table', '#B06D4A', 'Down', 64, 224)
ju('Japanese Chair', ch, 'Right', 40, 209)
ju('Japanese Chair', ch, 'Left', 122, 226)
# tall potted pine in the far corner
ju('Bush Potted Plant', '#465E62', 'Down', 384, 224)

wam = {
    'version': '2.0.0',
    'mapUrl': f'./{ROOM}.tmj',
    'entities': ents,
    'areas': [],
    'entityCollections': [
        {'url': 'https://limezu-entities-julio.workadventu.re/modern-interior/collection.json', 'type': 'file'},
        # MUST be absolute (WA front fetch()es it as-is and resolves imagePath against it).
        # Replace with the map-storage URL of the uploaded project's public/kc-jp-entities/ folder:
        {'url': 'https://REPLACE-WITH-MAP-STORAGE-HOST/REPLACE-WITH-UPLOAD-DIR/kc-jp-entities/collection.json', 'type': 'file'},
    ],
    'metadata': {'name': 'Japanese modern specimen', 'description': 'Style specimen for the Japanese skins.',
                 'copyright': 'CC-BY-SA 3.0 map; assets see docs/ART-JP.md'},
    'settings': {},
}


def area(name, x, y, w, h, props):
    i = str(uuid.uuid5(uuid.NAMESPACE_URL, f'{ROOM}:area:{name}'))
    pr = []
    for p in props:
        p = dict(p)
        p['id'] = str(uuid.uuid5(uuid.NAMESPACE_URL, f'{ROOM}:area:{name}:{p["type"]}'))
        pr.append(p)
    wam['areas'].append({'id': i, 'name': name, 'x': x, 'y': y, 'width': w, 'height': h, 'visible': True, 'properties': pr})


area('arrival', 192, 288, 64, 32, [{'type': 'start', 'isDefault': True}])
area('exit-lobby', 192, 320, 64, 32, [{'type': 'exit', 'url': '../lobby/lobby.wam', 'areaName': ''}])
area('exit-cafe', 320, 64, 64, 32, [{'type': 'exit', 'url': '../cafe/cafe.wam', 'areaName': ''}])
area('meet-table', 96, 96, 192, 96, [{'type': 'jitsiRoomProperty', 'roomName': f'kc-{ROOM}-table', 'closable': True,
                                       'jitsiRoomConfig': {}, 'hideButtonLabel': True}])
area('fallback-table', 288, 160, 64, 64, [])
area('quiet', 32, 96, 64, 64, [{'type': 'silent', 'hideButtonLabel': True}])

os.makedirs(OUTD, exist_ok=True)
json.dump(tmj, open(f'{OUTD}/{ROOM}.tmj', 'w'), indent=1)
json.dump(wam, open(f'{OUTD}/{ROOM}.wam', 'w'), indent=1, ensure_ascii=False)
print('wrote', OUTD, VARIANT, len(ents), 'entities')
