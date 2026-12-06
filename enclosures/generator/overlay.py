"""Top-view check: board silkscreen (from the maker's Gerbers) + enclosure features in PCB coords."""
import os, io, glob, sys, warnings
warnings.filterwarnings('ignore')
import numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon as MPoly
from gerbonara import GerberFile
import cairosvg
from PIL import Image
import enclosure as E, raven as rv
from boards import BOARDS

# Manufacturer design files (Gerbers, pick-and-place) are NOT in the repo - download them from
# Nordic / ST and point RAVEN_HW_DIR at the folder (layout: see docs in enclosures/README.md).
HW = os.environ.get('RAVEN_HW_DIR', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'hardware-files'))
SRC = {
    'nrf52840dk': ([f'{HW}/nrf52840-development/**/PCA10056*/Production files/GERBER/400236.{e}' for e in ('GM1', 'GTP', 'GTO')], (0, 0)),
    'nrf5340dk_nrf7002ek': ([f'{HW}/nrf5340-development/**/PCA10095*/Production files/GERBER/400432.{e}' for e in ('GM1', 'GTP', 'GTO')], (0, 0)),
    'f3discovery': ([f'{HW}/st/mb1035_manufacturing/MB1035E/Gerber/MB1035E.{e}' for e in ('GG1', 'GTL', 'GTO')], (0, 0)),
    'nrf54l15dk': ([f'{HW}/nrf54l15-dk/**/Production files/GERBER/400708.{e}' for e in ('GM1', 'GTP', 'GTO')], (0, 0)),
    'ppk2': ([f'{HW}/ppk2/**/Production files/GERBER/400491.{e}' for e in ('GM1', 'GTP', 'GTO')], (0, 0)),
    'nucleo_f446re': ([f'{HW}/st/mb1136_manufacturing/MB1136C/Gerber/{e}.gbr' for e in ('top_layer', 'top_paste_mask', 'top_silkscreen')], (10.85, 5.03)),
    # NXP design files: FRDM-IMX8MPLUS-DESIGNFILES/Layout/GRB-95022_B1.zip unpacked next to it (Allegro .art)
    'imx8mp_frdm': ([f'{HW}/frdm-imx8mplus/**/GRB-95022_B1/{e}.art' for e in ('L1_PS', 'psp', 'pss')], (-20.94, -4.93)),
}
COLS = ['#222222', '#c89a3a', '#2a64b8']

def background(key, pad=4.0, px_per_mm=12):
    files, (ox, oy) = SRC[key]
    L, W = BOARDS[key]['pcb']
    b0 = (-pad - ox, -pad - oy); b1 = (L + pad - ox, W + pad - oy)
    out = None
    for f, col in zip(files, COLS):
        f = glob.glob(f, recursive=True)[0]
        g = GerberFile.open(f)
        svg = str(g.to_svg(fg=col if 'GTL' not in f and 'top_layer' not in f and 'L1_PS' not in f else '#e6dcc0', bg='none', force_bounds=(b0, b1)))
        png = cairosvg.svg2png(bytestring=svg.encode(), output_width=int((b1[0] - b0[0]) * px_per_mm))
        im = Image.open(io.BytesIO(png)).convert('RGBA')
        if out is None: out = Image.new('RGBA', im.size, (255, 255, 255, 255))
        out.alpha_composite(im.resize(out.size))
    return np.array(out.convert('RGB')), (-pad, L + pad, -pad, W + pad)

def overlay(key, path):
    b = BOARDS[key]; bx = E.Box(b); o = bx.off
    img, ext = background(key)
    L, W = b['pcb']
    fig, ax = plt.subplots(figsize=(16, 16 * (ext[3] - ext[2]) / (ext[1] - ext[0]) + 0.6), dpi=110)
    ax.imshow(img, extent=ext, origin='upper', alpha=0.75)
    def poly(cs, **kw):
        for p in cs.to_polygons():
            P = np.array(p) - o
            ax.add_patch(MPoly(P, closed=True, **kw))
    # panel plateau edge (bezel opening) and cavity
    poly(bx.cav, fill=False, ec='k', lw=1.2, ls='--')
    poly(bx.cav.offset(-E.P['bez_lip'], E.JoinType.Miter), fill=False, ec='#555', lw=1.0)
    for (x0, y0, x1, y1) in b.get('windows', []):
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc=(0.1, 0.8, 0.9, 0.18), ec='#0aa', lw=2))
    for pt in b['ports']:
        s, pos, w = pt['side'], pt['pos'], pt['w']
        d = 3.0
        if s == 'W': r = Rectangle((-d, pos - w / 2), d, w)
        elif s == 'E': r = Rectangle((L, pos - w / 2), d, w)
        elif s == 'S': r = Rectangle((pos - w / 2, -d), w, d)
        else: r = Rectangle((pos - w / 2, W), w, d)
        r.set(fc=(0.9, 0.1, 0.1, 0.55), ec='r'); ax.add_patch(r)
    for t in b.get('tabs', []):
        poly(bx.tab_footprint(t), fc=(1, 0.5, 0, 0.6), ec='#c60', lw=1)
    for (x, y) in b.get('screws', []):
        ax.add_patch(Circle((x, y), b.get('screw_post_r', 3.0), fc=(0.1, 0.7, 0.2, 0.35), ec='g', lw=1.5))
        ax.add_patch(Circle((x, y), 1.6, fill=False, ec='g', lw=1))
    for (x, y) in b.get('supports', []):
        ax.add_patch(Circle((x, y), b.get('post_r', 3.0), fc=(0.1, 0.7, 0.2, 0.35), ec='g', lw=1.5, ls=':'))
    for bt in b.get('buttons', []):
        ax.add_patch(Circle((bt[0] + bt[2], bt[1] + bt[3]), E.P['btn_hole'] / 2, fc=(0.8, 0.1, 0.8, 0.35), ec='m', lw=1.5))
        ax.add_patch(Circle((bt[0] + bt[2], bt[1] + bt[3]), E.P['btn_cap'] / 2, fill=False, ec='m', lw=1, ls='--'))
    # raven footprint
    ex, ey, ew = b['emblem']
    fp = rv.footprint(ew) if b.get('logo', 'perched') == 'perched' else None
    man = bx.raven()
    cs = man.slice(bx.z_face + 0.05)
    poly(cs, fc=(0.85, 0.65, 0.2, 0.55), ec='#a70', lw=0.8)
    ax.set_xlim(ext[0], ext[1]); ax.set_ylim(ext[2], ext[3]); ax.set_aspect('equal')
    ax.set_title(f"{b['label']}: windows (teal), ports (red), tabs (orange), posts (green), buttons (purple), raven", fontsize=11)
    plt.savefig(path, bbox_inches='tight'); plt.close(fig)

if __name__ == '__main__':
    for k in sys.argv[1:] or list(BOARDS):
        overlay(k, f'overlay_{k}.png'); print(k)
