"""Re-render the documentation images in docs/img/ from the current models.

    PYOPENGL_PLATFORM=osmesa python docs_images.py            # all
    PYOPENGL_PLATFORM=osmesa python docs_images.py overview   # one of: overview, closeup, cap, ribs, lid

The raven emblem sheet has its own script (emblem_variants.py).
"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import enclosure as E, render as R
from boards import BOARDS

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.normpath(os.path.join(HERE, '..', '..', 'docs', 'img'))
BG = (0.91, 0.90, 0.87)
SHELL, PANEL, PCB, GOLD, LIGHT = (0.17, 0.17, 0.18), (0.25, 0.25, 0.26), (0.16, 0.42, 0.62), (0.70, 0.55, 0.25), (0.62, 0.62, 0.64)
LABEL = {'nrf5340dk_nrf7002ek': 'nRF5340 DK + nRF7002 EK', 'nrf52840dk': 'nRF52840 DK', 'nrf54l15dk': 'nRF54L15 DK',
         'nucleo_f446re': 'NUCLEO-F446RE', 'f3discovery': 'STM32F3DISCOVERY', 'ppk2': 'Power Profiler Kit II', 'imx8mp_frdm': 'FRDM-IMX8MPLUS'}


def _font(size):
    try:
        return ImageFont.truetype('DejaVuSans-Bold.ttf', size)
    except OSError:
        return ImageFont.load_default()


def _assembled(key):
    bx = E.Box(BOARDS[key])
    frame, snaps = bx.frame()
    items = [(bx.base(), SHELL, 0.7), (frame + snaps, SHELL, 0.7), (bx.panel(), PANEL, 0.75),
             (bx.pcb_dummy(), PCB, 0.6), (bx.raven(), GOLD, 0.35, 0.6)]
    return bx, items + [(c, PANEL, 0.75) for c in bx.plungers()]


def _autocrop(im, pad=36):
    a = np.asarray(im).astype(int)
    bg = np.array([round(v * 255) for v in BG])
    ys, xs = np.where(np.abs(a - bg).sum(axis=2) > 12)
    return im.crop((max(xs.min() - pad, 0), max(ys.min() - pad, 0), min(xs.max() + pad, im.width), min(ys.max() + pad, im.height)))


def overview():
    order = ['nrf5340dk_nrf7002ek', 'nrf52840dk', 'nrf54l15dk', 'imx8mp_frdm', 'nucleo_f446re', 'f3discovery', 'ppk2']
    tiles = []
    for k in order:
        _, items = _assembled(k)
        R.render(items, f'/tmp/ov_{k}.png', elev=32, azim=-58, size=(1400, 1050), bg=BG)
        tiles.append(_autocrop(Image.open(f'/tmp/ov_{k}.png').convert('RGB')))
    head, cols = 80, (4 if len(tiles) > 6 else 3 if len(tiles) > 4 else 2)
    rows = (len(tiles) + cols - 1) // cols
    cw, ch = max(t.width for t in tiles), max(t.height for t in tiles) + head
    sheet = Image.new('RGB', (cw * cols, ch * rows), tuple(round(v * 255) for v in BG))
    d = ImageDraw.Draw(sheet)
    for i, (k, t) in enumerate(zip(order, tiles)):
        r, c = divmod(i, cols)
        in_row = min(cols, len(tiles) - r * cols)              # centre a shorter last row
        x0, y0 = (c + (cols - in_row) / 2) * cw, r * ch
        x0 = int(x0)
        d.text((x0 + 30, y0 + 24), LABEL[k], fill=(30, 30, 32), font=_font(44))
        sheet.paste(t, (x0 + (cw - t.width) // 2, y0 + head + (ch - head - t.height) // 2))
    sheet.thumbnail((2400, 2400))
    sheet.save(os.path.join(IMG, 'enclosures_overview.png'), optimize=True)


def closeup():
    """Intentional close-up: raven, button caps and LED window of the nRF52840 DK."""
    bx, items = _assembled('nrf52840dk')
    gx, gy = bx.g(112.0, 24.0)
    R.render(items, os.path.join(IMG, 'panel_closeup.png'), elev=42, azim=-62, size=(1200, 900), bg=BG,
             center=(gx, gy, bx.z_face), radius=34)


def cap():
    """One gateway cap, seen across the split: closed window under the head, solid lower shaft."""
    bx = E.Box(BOARDS['nrf5340dk_nrf7002ek'])
    c = bx.plungers()[0]
    R.render([(c, LIGHT, 0.6)], '/tmp/cap.png', elev=10, azim=-90, size=(700, 1100), bg=BG)
    _autocrop(Image.open('/tmp/cap.png').convert('RGB'), pad=30).save(os.path.join(IMG, 'gateway_cap_section.png'), optimize=True)


def ribs():
    """F3 and Nucleo panels as printed (face down), ribs on top along the narrow strips."""
    f3 = E.print_orient(E.Box(BOARDS['f3discovery']).panel(), flip=True)
    nu = E.print_orient(E.Box(BOARDS['nucleo_f446re']).panel(), flip=True)
    b = f3.bounding_box()
    R.render([(f3, LIGHT, 0.7), (nu.translate([b[3] - b[0] + 14, 0, 0]), LIGHT, 0.7)], '/tmp/ribs.png',
             elev=40, azim=-75, size=(1500, 1000), bg=BG)
    _autocrop(Image.open('/tmp/ribs.png').convert('RGB')).save(os.path.join(IMG, 'stm_panels_ribs.png'), optimize=True)


def lid():
    """Transport lid: lifted above the nRF52840 DK enclosure, and upside down (print orientation)
    so the crush ribs and the rim that rests on the bezel are visible."""
    bx, items = _assembled('nrf52840dk')
    body, ribs = bx.lid()
    lid = body + E.Manifold.batch_boolean(ribs, E.m3.OpType.Add)
    R.render(items + [(lid.translate([0, 0, 24]), SHELL, 0.7)], '/tmp/lid_a.png', elev=30, azim=-58, size=(1400, 1050), bg=BG)
    R.render([(E.print_orient(lid, flip=True), LIGHT, 0.7)], '/tmp/lid_b.png', elev=48, azim=-62, size=(1400, 1050), bg=BG)
    a, b = (_autocrop(Image.open(f).convert('RGB')) for f in ('/tmp/lid_a.png', '/tmp/lid_b.png'))
    sheet = Image.new('RGB', (a.width + b.width, max(a.height, b.height)), tuple(round(v * 255) for v in BG))
    sheet.paste(a, (0, (sheet.height - a.height) // 2))
    sheet.paste(b, (a.width, (sheet.height - b.height) // 2))
    sheet.thumbnail((2000, 2000))
    sheet.save(os.path.join(IMG, 'transport_lid.png'), optimize=True)


JOBS = {'overview': overview, 'closeup': closeup, 'cap': cap, 'ribs': ribs, 'lid': lid}

if __name__ == '__main__':
    for name in sys.argv[1:] or JOBS:
        JOBS[name]()
        print('ok', name)
