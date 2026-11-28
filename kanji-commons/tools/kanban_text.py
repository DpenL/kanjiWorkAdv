#!/usr/bin/env python3
"""Stamp 1-3 kanji/kana onto a blank kc-jp kanban plaque as crisp 1px pixel glyphs (Unifont JP, 16px).

Usage:
  python3 -I tools/kanban_text.py --text 漢字 --out tilesets/kc-jp/entities/kanban_h_kanji.png
         [--blank tilesets/kc-jp/entities/kanban_h.png] [--ink #3a3a50] [--font /path/unifont_jp.otf]

Works for the horizontal plaque (64x64 wall image, face x=8..55, y=25..44) and the standing sign
(32x64, face x=7..24, y=24..45, one glyph). Glyphs are rendered without anti-aliasing (fontmode "1")
and checked to be pure 1-bit before stamping, so the plaque stays on the integer pixel grid.
Latin text is not supported on purpose: Unifont Latin is 8x16 and too wide; use the WA room name instead.
"""
import argparse
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
K = os.path.dirname(HERE)
FONT = '/usr/share/fonts/opentype/unifont/unifont_jp.otf'
FACES = {(64, 64): (8, 25, 55, 44), (32, 64): (7, 24, 24, 45)}


def glyph_mask(text, font_path):
    f = ImageFont.truetype(font_path, 16)
    w = 16 * len(text) + 4
    m = Image.new('L', (w, 18), 0)
    d = ImageDraw.Draw(m)
    d.fontmode = '1'
    d.text((0, 0), text, font=f, fill=255)
    vals = set(m.tobytes())
    if not vals <= {0, 255}:
        raise SystemExit('glyph rendering is not 1-bit; refusing to stamp blurred text')
    bb = m.getbbox()
    if not bb:
        raise SystemExit('font has no glyphs for this text')
    return m.crop(bb)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--text', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--blank', default=os.path.join(K, 'tilesets/kc-jp/entities/kanban_h.png'))
    ap.add_argument('--ink', default='#3a3a50')
    ap.add_argument('--font', default=FONT)
    vertical = False
    a = ap.parse_args()
    base = Image.open(a.blank).convert('RGBA')
    face = FACES.get(base.size)
    if not face:
        raise SystemExit(f'unknown plaque size {base.size}')
    x0, y0, x1, y1 = face
    if base.size == (32, 64):
        vertical = True
    ink = tuple(int(a.ink.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
    chars = list(a.text)
    masks = [glyph_mask(ch, a.font) for ch in chars]
    if vertical:
        total_h = sum(m.height for m in masks) + 2 * (len(masks) - 1)
        if total_h > y1 - y0 + 1 or max(m.width for m in masks) > x1 - x0 + 1:
            raise SystemExit('text does not fit the standing sign (use 1 glyph)')
        y = y0 + (y1 - y0 + 1 - total_h) // 2
        for m in masks:
            x = x0 + (x1 - x0 + 1 - m.width) // 2
            base.paste(Image.new('RGBA', m.size, ink), (x, y), m)
            y += m.height + 2
    else:
        total_w = sum(m.width for m in masks) + 2 * (len(masks) - 1)
        if total_w > x1 - x0 + 1:
            raise SystemExit(f'text too wide for the plaque ({total_w}px > {x1 - x0 + 1}px); use at most 3 glyphs')
        x = x0 + (x1 - x0 + 1 - total_w) // 2
        for m in masks:
            y = y0 + (y1 - y0 + 1 - m.height) // 2
            base.paste(Image.new('RGBA', m.size, ink), (x, y), m)
            x += m.width + 2
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    base.save(a.out)
    print('wrote', a.out)


if __name__ == '__main__':
    main()
