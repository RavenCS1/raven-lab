"""Extra print plates (3MF, Bambu Lab A1 256x256) that mix parts of several enclosures.

    python plates.py              # -> ../plates/*.3mf

ravens_A1.3mf               all raven inlays, labelled with the enclosure they fit
nrf5340_caps_A1.3mf         the four long snap caps for the nRF5340 DK gateway
stm_petg_reprint_A1.3mf     NUCLEO base + frame + panel, F3 panel, gateway caps (one-night PETG plate)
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


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description='Build the mixed print plates.')
    ap.add_argument('--out', default=DEFAULT_OUT)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    for fn in (ravens, nrf5340_caps, stm_petg_reprint):
        fn(a.out)
        print('ok', fn.__name__)
