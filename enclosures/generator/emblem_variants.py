"""Render the four raven emblem designs side by side (docs/img/emblem_variants.png).

    PYOPENGL_PLATFORM=osmesa python emblem_variants.py
Pick one per board with `logo=` in boards.py.
"""
import os
from PIL import Image, ImageDraw, ImageFont
import raven, render as R

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, '..', '..', 'docs', 'img', 'emblem_variants.png'))
VARIANTS = [('perched', 'A · perched (default)'), ('flight', 'B · in flight'), ('head', 'C · head'), ('origami', 'D · origami')]
GOLD, BG = (0.50, 0.36, 0.16), (0.11, 0.11, 0.13)


def main():
    tiles = []
    for name, label in VARIANTS:
        man = raven.relief_mesh_design(name, 40.0)[0]
        tmp = f'/tmp/emblem_{name}.png'
        R.render([(man, GOLD, 0.6, 0.15)], tmp, elev=48, azim=-72, size=(900, 760), bg=BG)
        im = Image.open(tmp).convert('RGB')
        d = ImageDraw.Draw(im)
        try:
            font = ImageFont.truetype('DejaVuSans-Bold.ttf', 44)
        except OSError:
            font = ImageFont.load_default()
        d.text((36, 26), label, fill=(226, 190, 110), font=font)
        tiles.append(im)
    w, h = tiles[0].size
    sheet = Image.new('RGB', (w * len(tiles), h))
    for i, t in enumerate(tiles):
        sheet.paste(t, (i * w, 0))
    sheet.thumbnail((2400, 2400))
    sheet.save(OUT, optimize=True)
    print(OUT, sheet.size)


if __name__ == '__main__':
    main()
