"""Extra print plates (3MF, Bambu Lab A1 256x256) that mix parts of several enclosures.

    python plates.py              # -> ../plates/*.3mf

ravens_A1.3mf               all raven inlays, labelled with the enclosure they fit
nrf5340_caps_A1.3mf         the four long snap caps for the nRF5340 DK gateway
stm_petg_reprint_A1.3mf     NUCLEO base + frame + panel, F3 panel, gateway caps (one night; any material)
lids_A1.3mf                 transport lids: nRF52840 DK, nRF5340 DK gateway, F3 Discovery, Nucleo
lids_nrf54_ppk2_A1.3mf      transport lids: nRF54L15 DK, PPK II
lid_fit_test_A1.3mf         nRF52840 DK lid rim without the top: print first to check the grip
lids_all_A1.3mf             all six transport lids on one plate
nrf54_ppk2_A1.3mf           nRF54L15 DK + PPK II enclosures complete (base, frame, panel, caps)
ravens_nrf54_ppk2_A1.3mf    the nRF54L15 and PPK II ravens
ravens_new_A1.3mf           ravens for nRF54L15 DK, PPK II and FRDM-IMX8MPLUS (one contrasting colour)
"""
import os, argparse
import enclosure as E
from boards import BOARDS

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_OUT = os.path.normpath(os.path.join(HERE, '..', 'plates'))
BED = 256.0


def _wh(m):
    b = m.bounding_box()
    return b[3] - b[0], b[4] - b[1]


def ravens(out):
    """Ravens differ per enclosure (Nordic 28 mm, nRF54L15 25 mm, F3 32 mm, Nucleo / PPK II 26 mm) - names tell which is which."""
    rv = [('raven nRF52840 DK (28 mm)', 'nrf52840dk'), ('raven nRF5340 DK gateway (28 mm)', 'nrf5340dk_nrf7002ek'),
          ('raven nRF54L15 DK (25 mm)', 'nrf54l15dk'),
          ('raven F3 Discovery (32 mm)', 'f3discovery'), ('raven Nucleo F446RE (26 mm)', 'nucleo_f446re'),
          ('raven PPK II (26 mm)', 'ppk2')]
    parts = [(n, E.print_orient(E.Box(BOARDS[k]).raven())) for n, k in rv]
    gap = 8.0
    x = (BED - sum(_wh(m)[0] for _, m in parts) - gap * (len(parts) - 1)) / 2
    objs = []
    for n, m in parts:
        w, h = _wh(m)
        objs.append((n, [(n, m)], (x, BED / 2 - h / 2)))
        x += w + gap
    E.write_3mf(objs, os.path.join(out, 'ravens_A1.3mf'))


def gateway_caps():
    bx = E.Box(BOARDS['nrf5340dk_nrf7002ek'])
    return [(f'nRF5340 gateway cap {i + 1}', E.print_orient(c, flip=True)) for i, c in enumerate(bx.plungers())]


def nrf5340_caps(out):
    objs = [(n, [('cap', m)], (107 + i * 14, 123)) for i, (n, m) in enumerate(gateway_caps())]
    E.write_3mf(objs, os.path.join(out, 'nrf5340_caps_A1.3mf'))


def stm_petg_reprint(out):
    f3, nu = E.Box(BOARDS['f3discovery']), E.Box(BOARDS['nucleo_f446re'])
    fr, sn = nu.frame()
    row1 = [('NUCLEO-F446RE base', E.print_orient(nu.base())),
            ('NUCLEO-F446RE frame', E.print_orient(fr + sn, flip=True)),
            ('STM32F3DISCOVERY panel', E.print_orient(f3.panel(), flip=True))]
    pn = ('NUCLEO-F446RE panel', E.print_orient(nu.panel(), flip=True))
    G = 8.0
    w1 = sum(_wh(m)[0] for _, m in row1) + G * (len(row1) - 1)
    h1 = max(_wh(m)[1] for _, m in row1)
    H = h1 + G + _wh(pn[1])[1]
    assert w1 <= BED - 6 and H <= BED - 6, (w1, H)
    ox, oy = (BED - w1) / 2, (BED - H) / 2
    objs, x = [], ox
    for n, m in row1:
        w, h = _wh(m)
        objs.append((n, [(n.split()[-1], m)], (x, oy + h1 - h)))
        x += w + G
    y2, x = oy + h1 + G, ox
    objs.append((pn[0], [('panel', pn[1])], (x, y2)))
    x += _wh(pn[1])[0] + G
    for i, (n, m) in enumerate(gateway_caps()):
        objs.append((n, [('cap', m)], (x + (i % 2) * 14, y2 + 10 + (i // 2) * 14)))
    E.write_3mf(objs, os.path.join(out, 'stm_petg_reprint_A1.3mf'))


def _lid(key, fit_ring=False):
    body, ribs = E.Box(BOARDS[key]).lid(fit_ring=fit_ring)
    return E.print_orient(body + E.Manifold.batch_boolean(ribs, E.m3.OpType.Add), flip=True)   # top on the bed


def _columns(out, name, cols, G=8.0):
    """cols: list of columns, each a list of (object name, Manifold) or (object name, part name, Manifold),
    parts at the origin; columns side by side, the whole layout centred on the bed."""
    cols = [[it if len(it) == 3 else (it[0], 'lid', it[1]) for it in c] for c in cols]
    widths = [max(_wh(m)[0] for _, _, m in c) for c in cols]
    heights = [sum(_wh(m)[1] for _, _, m in c) + G * (len(c) - 1) for c in cols]
    W = sum(widths) + G * (len(cols) - 1)
    assert W <= BED - 6 and max(heights) <= BED - 6, (name, W, heights)
    objs, x = [], (BED - W) / 2
    for c, w, h in zip(cols, widths, heights):
        y = (BED - h) / 2
        for n, pn, m in c:
            objs.append((n, [(pn, m)], (x, y)))
            y += _wh(m)[1] + G
        x += w + G
    E.write_3mf(objs, os.path.join(out, name))


def lids(out):
    _columns(out, 'lids_A1.3mf', [[('lid nRF52840 DK', _lid('nrf52840dk')), ('lid nRF5340 DK gateway', _lid('nrf5340dk_nrf7002ek'))],
                                   [('lid STM32F3DISCOVERY', _lid('f3discovery')), ('lid NUCLEO-F446RE', _lid('nucleo_f446re'))]])
    _columns(out, 'lids_nrf54_ppk2_A1.3mf', [[('lid nRF54L15 DK', _lid('nrf54l15dk')), ('lid PPK II', _lid('ppk2'))]])


def lids_all(out, G=5.0):
    """All six lids on one plate (84 % of the bed). Left: the three Nordic DK lids stacked;
    right: PPK II and Nucleo stacked, F3 Discovery turned 90° below them, beside the nRF54L15 lid."""
    L = {k: _lid(k) for k in ('nrf52840dk', 'nrf5340dk_nrf7002ek', 'nrf54l15dk', 'ppk2', 'nucleo_f446re')}
    L['f3discovery'] = _rot90(_lid('f3discovery'))
    wh = {k: _wh(m) for k, m in L.items()}
    h_dk = wh['nrf52840dk'][1]
    xr = wh['nrf52840dk'][0] + G
    pos = {'nrf52840dk': (0, 0), 'nrf5340dk_nrf7002ek': (0, h_dk + G), 'nrf54l15dk': (0, 2 * (h_dk + G)),
           'ppk2': (xr, 0), 'nucleo_f446re': (xr, wh['ppk2'][1] + G)}
    pos['f3discovery'] = (wh['nrf54l15dk'][0] + G, pos['nucleo_f446re'][1] + wh['nucleo_f446re'][1] + G)
    box = {k: (x, y, x + wh[k][0], y + wh[k][1]) for k, (x, y) in pos.items()}
    for a in box:                                     # keep G between every pair
        for b in box:
            if a < b:
                A, B = box[a], box[b]
                assert A[2] + G <= B[0] + 1e-6 or B[2] + G <= A[0] + 1e-6 or A[3] + G <= B[1] + 1e-6 or B[3] + G <= A[1] + 1e-6, (a, b)
    W = max(v[2] for v in box.values()); H = max(v[3] for v in box.values())
    assert W <= BED - 6 and H <= BED - 6, (W, H)
    ox, oy = (BED - W) / 2, (BED - H) / 2
    names = {'nrf52840dk': 'nRF52840 DK', 'nrf5340dk_nrf7002ek': 'nRF5340 DK gateway', 'nrf54l15dk': 'nRF54L15 DK',
             'ppk2': 'PPK II', 'nucleo_f446re': 'NUCLEO-F446RE', 'f3discovery': 'STM32F3DISCOVERY'}
    E.write_3mf([(f'lid {names[k]}', [('lid', L[k])], (x + ox, y + oy)) for k, (x, y) in pos.items()],
                os.path.join(out, 'lids_all_A1.3mf'))


def lid_fit_test(out):
    _columns(out, 'lid_fit_test_A1.3mf', [[('lid fit test nRF52840 DK', _lid('nrf52840dk', fit_ring=True))]])


def _rot90(m):
    m = m.rotate([0, 0, 90])
    x0, y0, z0 = m.bounding_box()[:3]
    return m.translate([-x0, -y0, -z0])


def _enclosure_column(key, rotate=False):
    """One complete enclosure as a column: caps (if any), panel, frame, base - same orientations as build_all."""
    bx = E.Box(BOARDS[key])
    stem = BOARDS[key]['file']
    fr, sn = bx.frame()
    parts = [('base', E.print_orient(bx.base())), ('frame', E.print_orient(fr + sn, flip=True)),
             ('panel', E.print_orient(bx.panel(), flip=True))]
    if rotate:
        parts = [(n, _rot90(m)) for n, m in parts]
    col = [(f'{stem} {n}', n, m) for n, m in parts]
    caps = bx.plungers()
    if caps:
        laid = [E.print_orient(c, flip=True).translate([i * 12.0, 0, 0]) for i, c in enumerate(caps)]
        col.append((f'{stem} caps', 'caps', E.Manifold.batch_boolean(laid, E.m3.OpType.Add)))
    return col


def nrf54_ppk2(out):
    """The two newer enclosures complete (base, frame, panel, caps) on one plate; ravens on their own plate."""
    _columns(out, 'nrf54_ppk2_A1.3mf', [_enclosure_column('nrf54l15dk'), _enclosure_column('ppk2')], G=5.0)


def ravens_nrf54_ppk2(out):
    _columns(out, 'ravens_nrf54_ppk2_A1.3mf', [[('raven nRF54L15 DK (25 mm)', 'raven', E.print_orient(E.Box(BOARDS['nrf54l15dk']).raven()))],
                                               [('raven PPK II (26 mm)', 'raven', E.print_orient(E.Box(BOARDS['ppk2']).raven()))]])


def ravens_new(out):
    """The three ravens the newest enclosures need, side by side (one print in a contrasting colour)."""
    cols = [[(f'raven {name} ({w} mm)', 'raven', E.print_orient(E.Box(BOARDS[k]).raven()))]
            for k, name, w in (('nrf54l15dk', 'nRF54L15 DK', 25), ('ppk2', 'PPK II', 26), ('imx8mp_frdm', 'FRDM-IMX8MPLUS', 28))]
    _columns(out, 'ravens_new_A1.3mf', cols)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description='Build the mixed print plates.')
    ap.add_argument('--out', default=DEFAULT_OUT)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    for fn in (ravens, nrf5340_caps, stm_petg_reprint, lids, lids_all, lid_fit_test, nrf54_ppk2, ravens_nrf54_ppk2, ravens_new):
        fn(a.out)
        print('ok', fn.__name__)
