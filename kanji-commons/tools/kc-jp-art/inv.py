"""Inventory contact sheets for docs/art-jp."""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pxlib import SP, K, RB
FT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 11)
FB = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15)
FH = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 20)
BG = (236, 232, 224, 255)


def checker(size, s=8):
    im = Image.new('RGBA', size, (250, 248, 244, 255)); d = ImageDraw.Draw(im)
    for y in range(0, size[1], s):
        for x in range(0, size[0], s):
            if (x // s + y // s) % 2: d.rectangle([x, y, x + s - 1, y + s - 1], fill=(228, 224, 216, 255))
    return im


def sheet(title, sections, out, width=1500, scale=2):
    rows = []
    for st, items in sections:
        rows.append(('H', st))
        line = []; lw = 0; lh = 0
        for im, label in items:
            sim = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
            w = max(sim.width, 104) + 12
            if lw + w > width - 20 and line:
                rows.append(('R', line, lh)); line = []; lw = 0; lh = 0
            line.append((sim, label, w)); lw += w; lh = max(lh, sim.height + 30)
        if line: rows.append(('R', line, lh))
    H = 50 + sum(30 if r[0] == 'H' else r[2] + 8 for r in rows) + 10
    canvas = Image.new('RGBA', (width, H), BG); d = ImageDraw.Draw(canvas)
    d.text((14, 12), title, font=FH, fill=(40, 40, 55, 255))
    y = 50
    for r in rows:
        if r[0] == 'H':
            d.text((14, y + 6), r[1], font=FB, fill=(70, 60, 90, 255)); y += 30; continue
        x = 14
        for sim, label, w in r[1]:
            ch = checker(sim.size); ch.alpha_composite(sim)
            canvas.alpha_composite(ch, (x + (w - 12 - sim.width) // 2, y))
            for i, ln in enumerate(label.split('\n')[:2]):
                d.text((x, y + sim.height + 3 + i * 12), ln[:int((w - 12) / 6.3)], font=FT, fill=(30, 30, 40, 255))
            x += w
        y += r[2] + 8
    canvas.convert('RGB').save(out)
    print(out, canvas.size)


JU = SP + '/wa-cache/lib/limezu-entities-julio.workadventu.re/'


def julio(sub):
    d = json.load(open(JU + sub + '/collection.json'))
    return d['collection'], JU + sub + '/'


def pick(sub, specs):
    col, base = julio(sub)
    out = []
    for name, color, direction in specs:
        for it in col:
            if it['name'] == name and (color is None or it['color'].upper() == color.upper()) and (direction is None or it['direction'] == direction):
                out.append((Image.open(base + it['imagePath']).convert('RGBA'), f"{name}\n{it['color']} {it['direction']}"))
                break
        else:
            print('missing', name, color, direction)
    return out


def main():
    D = K + '/docs/art-jp'
    os.makedirs(D, exist_ok=True)
    MI = 'modern-interior'
    # 1) LimeZu Japanese set (julio "LimeZu Modern Interior")
    sheet('LimeZu Modern Interior (hosted WA) - Japanese set, as entities', [
        ('Floor: tatami-style carpets, futon', pick(MI, [('Japanese Carpet 2x2', c, 'Down') for c in ('#787B69', '#7E6151', '#845156')] +
                                                [('Japanese Carpet 1x2', c, 'Down') for c in ('#787B69', '#845156')] +
                                                [('Tatami Bed', c, 'Down') for c in ('#BDA766', '#7E6151')] + [('Tatami Pillow', '#D0BE9C', 'Down')])),
        ('Seating + tables', pick(MI, [('Japanese Chair', '#B48F54', d) for d in ('Down', 'Up', 'Right', 'Left')] +
                                  [('Japanese Chair', '#ACAFBF', 'Down'), ('Japanese Chair', '#529760', 'Down'),
                                   ('Japanese Sitting Cushion', '#000000', 'Down'), ('Japanese Pillow', '#8D736D', 'Down'),
                                   ('Japanese Wood Table', '#AF6349', 'Down'), ('Japanese Wood Table', '#676980', 'Down'),
                                   ('Kotatsu Table', '#9E7968', 'Down'), ('Kotatsu Table', '#D3D3D3', 'Down'), ('Japanese Tea Table', '#B06D4A', 'Down')])),
        ('Wall + decor', pick(MI, [('Japanese Hanging Scroll', '#9C786B', 'Down'), ('Japanese Hanging Scroll', '#CCB492', 'Down'),
                                   ('Japanese Sarura Art', '#D4CEC2', 'Down'), ('Japanese Curtain', '#EBE4F2', 'Down'),
                                   ('Japanese Vase', '#D8D0E0', 'Down'), ('Japanese Vase', '#6B5052', 'Down'), ('Japanese Small Drawer', '#916662', 'Down'),
                                   ('Katana Stand', '#C78C59', 'Down'), ('Japanese Slipper', '#6C6E85', 'Down'), ('Room Heater', '#FFE57B', 'Down'),
                                   ('Bonsai Potted Plant', '#000000', 'Down'), ('Bush Potted Plant', '#465E62', 'Down')])),
    ], D + '/inventory_limezu-japanese-set.png')
    # 2) supporting LimeZu entities that read as Japanese
    sheet('LimeZu entities that also suit Japanese rooms (julio collections, hosted WA)', [
        ('Interior', pick(MI, [('Lotus Plant', '#63A650', 'Down'), ('Museum Pond', '#000000', 'Down'), ('Museum Garden Fence', '#916662', 'Down'),
                               ('Standing Lamp', '#E0D0B2', 'Down'), ('Wall Lamp Rect', '#B5754D', 'Down'), ('Vase', None, 'Down'),
                               ('Drawer Small', None, 'Down'), ('Wood Container Small Empty', None, 'Down'), ('Rice Cooker', None, 'Down'),
                               ('Cat Sleeping', None, 'Down'), ('Book Pile', None, 'Down'), ('Plate', None, 'Down')])),
        ('Exterior / garden', pick('modern-exterior', [('Rock', None, 'Down'), ('Stone Tile', None, 'Down'), ('Water Plant', None, 'Down'),
                                                     ('Lotus Plant', None, 'Down'), ('Stone Statue in Water', None, 'Down'),
                                                     ('Wooden Pier', None, 'Left'), ('Wood Log', None, 'Down'), ('Tree Stump', None, 'Down'),
                                                     ('Garden Bush (regular)', '#4E8B2D', 'Down'), ('Wooden Garden Stand (small)', None, None)])),
    ], D + '/inventory_limezu-supporting.png')
    # 3) room builder walls + floors
    rb = Image.open(RB).convert('RGBA')
    def crop(tx, ty, w, h): return rb.crop((tx * 32, ty * 32, (tx + w) * 32, (ty + h) * 32))
    walls = [((15, 12), 'cream plaster (shikkui)'), ((35, 12), 'pale vertical wood (hinoki)'), ((4, 36), 'beige plain, wood skirting'),
             ((4, 48), 'khaki textured (juraku/earth)'), ((16, 50), 'brown earth plaster'), ((4, 52), 'warm wood boards'),
             ((4, 54), 'dark wood boards'), ((4, 46), 'grey concrete (modern)')]
    floors = [((0, 34, 3), 'pale planks (engawa)'), ((31, 13, 2), 'mid wood planks'), ((12, 54, 3), 'dark wood (temple)'),
              ((19, 54, 3), 'golden straw planks'), ((12, 52, 3), 'olive stripes (old tatami)'), ((22, 13, 2), 'basketweave'),
              ((0, 48, 3), 'grey stone (doma/genkan)'), ((0, 56, 3), 'light stone')]
    sheet('walls_floor_tileset (LimeZu room builder): pieces that pass as Japanese - tile (col,row) of the top-left', [
        ('Wall faces (2 tiles tall: upper + lower face; cap row above)', [(crop(x, y, 3, 2), f'({x},{y})-({x + 2},{y + 1})\n{n}') for (x, y), n in walls]),
        ('Floors (3x2 kit: col 0 = left-wall shadow, row 0 = top-wall shadow, (1,1) = plain)', [(crop(x, y, w, 2), f'({x},{y}) {n}') for (x, y, w), n in floors]),
    ], D + '/inventory_roombuilder-walls-floors.png', scale=2)
    # 4) the new kc-jp pieces
    man = json.load(open(K + '/tilesets/kc-jp/pieces.json'))
    items = []
    for k, p in man['pieces'].items():
        if 'image' not in p: continue
        im = Image.open(K + '/tilesets/kc-jp/' + p['image']).convert('RGBA')
        lic = 'WA licence' if p['licence'].startswith('derived') else 'original'
        items.append((im, f"{k}\n{lic}"))
    big = [t for t in items if t[0].width >= 128]
    small = [t for t in items if t[0].width < 128]
    sheet('kc-jp: new pieces (entity images; also packed in tilesets/kc-jp/kc-jp*.png)', [
        ('Wall-mounted, lights, furniture, garden', small), ('Large', big)], D + '/kc-jp_pieces.png', width=1500, scale=2)


if __name__ == '__main__':
    main()
