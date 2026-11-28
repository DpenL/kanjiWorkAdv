"""Two small scenes that show the new sets in context (not maps): docs/art-sets/scene_*_2x.png."""
import os, sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pxlib import K, Canvas, C  # noqa: E402
import p_sets as S  # noqa: E402

PUB = K + '/public'
DOCS = K + '/docs/art-sets'
W, H = 20 * 32, 12 * 32


def img(folder, key):
    return Image.open(f'{PUB}/{folder}/{key}.png').convert('RGBA')


def put(scene, im, x, bottom):
    """Paste with the image's visible bottom at y=bottom (standing pieces) and its left at x."""
    bb = im.getbbox()
    scene.alpha_composite(im, (x - bb[0], bottom - bb[3]))


def tiles(scene, tile, x0, y0, x1, y1):
    for y in range(y0, y1, 32):
        for x in range(x0, x1, 32):
            scene.alpha_composite(tile, (x, y))


def neo():
    s = Image.new('RGBA', (W, H), C('#23222e'))
    tiles(s, S.tile_asphalt().im, 0, 96, W, H)
    tiles(s, S.tile_asphalt(True).im, 0, 128, W, 192)
    tiles(s, S.tile_crosswalk().im, 0, 288, W, 320)
    tiles(s, S.tile_neon_strip().im, 0, 96, W, 128)
    wall = Canvas(W, 96)
    wall.rect(0, 0, W - 1, 95, S.NV1)
    for x in range(0, W, 64):
        wall.vline(x, 0, 95, S.NV0); wall.vline(x + 1, 0, 95, S.NV2)
    wall.hline(0, W - 1, 92, S.NEON['mag'][2]); wall.hline(0, W - 1, 93, S.NEON['mag'][1])
    s.alpha_composite(wall.im, (0, 0))
    N = 'kc-neo-entities'
    s.alpha_composite(img(N, 'neon_kanji_v'), (40, 18))
    s.alpha_composite(img(N, 'neon_bushu_h'), (104, 30))
    s.alpha_composite(img(N, 'neon_gakushu_h'), (440, 30))
    s.alpha_composite(img(N, 'neon_renshu_v'), (584, 18))
    for key, x in (('vending', 182), ('vending', 214), ('gachapon', 246), ('arcade_neo', 300), ('arcade_neo', 334), ('server_rack', 520), ('holo_panel', 552)):
        put(s, img(N, key), x, 124)
    put(s, img(N, 'ramen_yatai'), 380, 236)
    put(s, img(N, 'robo_neko'), 398, 200)
    put(s, img(N, 'lamp_post'), 16, 280); put(s, img(N, 'lamp_post'), 604, 280)
    s.alpha_composite(img(N, 'holo_koi'), (230, 210))
    put(s, img(N, 'drone_lantern'), 120, 176); put(s, img(N, 'drone_lantern'), 500, 150)
    put(s, img(N, 'capsule_pods'), 80, 280)
    return s


def history():
    s = Image.new('RGBA', (W, H), C('#d0be9c'))
    tiles(s, S.tile_engawa().im, 0, 96, W, 160)
    tat = img('kc-jp-entities', 'tatami_h_fresh')
    for y in range(160, 288, 32):
        for x in range(32 * (y // 32 % 2), 384, 64):
            s.alpha_composite(tat, (x, y))
    s.alpha_composite(Image.new('RGBA', (256, 224), C('#89bcc6')), (384, 160))     # pond
    tiles(s, S.tile_ishigaki().im, 384, 320, W, H)
    tiles(s, S.tile_engawa().im, 0, 288, 384, H)
    wall = Canvas(W, 96)
    wall.rect(0, 24, W - 1, 95, (206, 184, 146))
    for x in range(0, W, 64):
        wall.rect(x, 24, x + 2, 95, (126, 97, 81)); wall.vline(x, 24, 95, (156, 120, 107))
    wall.rect(0, 46, W - 1, 48, (126, 97, 81))
    s.alpha_composite(wall.im, (0, 0))
    Hh = 'kc-history-entities'
    eave = img(Hh, 'kawara_eave')
    for x in range(0, W, 64):
        s.alpha_composite(eave, (x, 0))
    s.alpha_composite(img(Hh, 'kitsune_mask'), (150, 52))
    s.alpha_composite(img(Hh, 'chochin_obake'), (330, 30))
    s.alpha_composite(img('kc-jp-entities', 'chochin_festival'), (420, 30))
    put(s, img(Hh, 'byobu_gold'), 164, 158)
    put(s, img(Hh, 'yoroi'), 20, 156); put(s, img(Hh, 'katana_kake'), 60, 150)
    put(s, img(Hh, 'taiko'), 280, 156)
    s.alpha_composite(img(Hh, 'irori'), (160, 176))
    put(s, img(Hh, 'hibachi'), 96, 250)
    put(s, img(Hh, 'daruma'), 40, 240); put(s, img(Hh, 'maneki_neko'), 296, 238)
    put(s, img(Hh, 'wagasa'), 340, 300)
    s.alpha_composite(img(Hh, 'taikobashi'), (448, 228))
    put(s, img(Hh, 'kasa_obake'), 400, 330)
    put(s, img(Hh, 'tanuki'), 600, 330)
    put(s, img('kc-jp-entities', 'toro_lantern'), 590, 228)
    for x, y in ((420, 176), (560, 196), (604, 172)):
        s.alpha_composite(img(Hh, 'hitodama'), (x, y))
    return s


def main():
    for name, fn in (('neo', neo), ('history', history)):
        sc = fn()
        sc.resize((W * 2, H * 2), Image.NEAREST).convert('RGB').save(f'{DOCS}/scene_{name}_2x.png')
        print('scene', name)


if __name__ == '__main__':
    main()
