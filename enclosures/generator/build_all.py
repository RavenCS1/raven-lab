"""Build every enclosure defined in boards.py.

Output: <out>/<board>/  STL per part, one 3MF plate for the Bambu Lab A1, PNG previews.

    python build_all.py                      # all boards -> ../models
    python build_all.py nucleo_f446re        # one board
    python build_all.py --out /tmp/x --no-render
"""
import os, sys, json, argparse
import enclosure as E
from boards import BOARDS

DARK, PAN, GOLD = (0.075, 0.078, 0.09), (0.13, 0.135, 0.15), (0.80, 0.60, 0.28)
PCB = (0.06, 0.28, 0.52)

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_OUT = os.path.normpath(os.path.join(HERE, '..', 'models'))


def build(key, b, previews=True, out_root=DEFAULT_OUT):
    out = os.path.join(out_root, key); os.makedirs(out, exist_ok=True)
    bx = E.Box(b)
    base = bx.base(); frame, snaps = bx.frame(); frame = frame + snaps
    panel = bx.panel(); raven = bx.raven()
    plung = bx.plungers()
    report = {}
    # emblem must sit on solid panel: inside plateau, away from windows
    ov = (raven - E.prism(bx.cav.offset(-E.P['bez_lip'] - E.P['pclr'] - 1.0, E.JoinType.Miter), 0, 999))
    wins = [E.prism(E.rect(*bx.g(x0, y0), *bx.g(x1, y1)).offset(1.0, E.JoinType.Miter), 0, 999) for (x0, y0, x1, y1) in b.get('windows', [])]
    hit = raven ^ E.Manifold.batch_boolean(wins, E.m3.OpType.Add) if wins else E.Manifold()
    report['emblem_ok'] = bool(ov.volume() < 0.01 and hit.volume() < 0.01)
    for n, m in [('base', base), ('frame', frame), ('panel', panel), ('raven', raven)]:
        assert m.status() == E.m3.Error.NoError, (key, n, m.status())
        x0, y0, z0, x1, y1, z1 = m.bounding_box()
        report[n] = dict(vol_cm3=round(m.volume() / 1000, 1), size=[round(x1 - x0, 1), round(y1 - y0, 1), round(z1 - z0, 1)])
    # print orientation
    base_p = E.print_orient(base)
    frame_p = E.print_orient(frame, flip=True)
    panel_p = E.print_orient(panel, flip=True)          # face on the bed (same texture as the frame)
    raven_p = E.print_orient(raven)                     # face-up, separate (any colour)
    stem = b['file']
    E.to_stl(base_p, f'{out}/{stem}_1_base.stl')
    E.to_stl(frame_p, f'{out}/{stem}_2_frame.stl')
    E.to_stl(panel_p, f'{out}/{stem}_3_panel.stl')
    E.to_stl(raven_p, f'{out}/{stem}_4_raven.stl')
    btn_p = None
    if plung:
        laid = []
        for i, pm in enumerate(plung):
            q = E.print_orient(pm, flip=True)          # cap on the bed
            laid.append(q.translate([i * 12.0, 0, 0]))
        btn_p = E.Manifold.batch_boolean(laid, E.m3.OpType.Add)
        E.to_stl(btn_p, f'{out}/{stem}_5_caps.stl')

        report['buttons'] = len(plung)
    # transport lid: separate part, not on the enclosure plate (see plates.py for lid plates)
    lid_body, lid_ribs = bx.lid()
    lid = lid_body + E.Manifold.batch_boolean(lid_ribs, E.m3.OpType.Add)
    assert lid.status() == E.m3.Error.NoError, (key, 'lid', lid.status())
    E.to_stl(E.print_orient(lid, flip=True), f'{out}/{stem}_6_lid.stl')
    x0, y0, z0, x1, y1, z1 = lid.bounding_box()
    report['lid'] = dict(vol_cm3=round(lid.volume() / 1000, 1), size=[round(x1 - x0, 1), round(y1 - y0, 1), round(z1 - z0, 1)])
    # one 3MF with all parts on the A1 plate (256x256): simple shelf packing, rotate 90° if needed
    parts = [(f'{stem} base', [('base', base_p)]), (f'{stem} frame', [('frame', frame_p)]),
             (f'{stem} panel', [('panel', panel_p)]), (f'{stem} raven', [('raven', raven_p)])]
    if btn_p is not None:
        parts.append((f'{stem} caps', [('caps', btn_p)]))
    objs, plate, gap = [], 250.0, 5.0
    x = y = row_h = 0.0
    for name, pl in parts:
        bb = E.Manifold.batch_boolean([m for _, m in pl], E.m3.OpType.Add).bounding_box()
        w, h = bb[3], bb[4]
        if w > h and w > plate / 2:          # long parts: lay along X
            pass
        if x + w > plate:
            x, y, row_h = 0.0, y + row_h + gap, 0.0
        objs.append((name, pl, (x, y))); x += w + gap; row_h = max(row_h, h)
    total_w = max(t[0] + E.Manifold.batch_boolean([m for _, m in pl], E.m3.OpType.Add).bounding_box()[3] for _, pl, t in objs)
    total_h = y + row_h
    if total_h > plate:   # try rotating every part 90° and pack again
        rot = [(n, [(pn, E.print_orient(m.rotate([0, 0, 90]))) for pn, m in pl]) for n, pl in parts]
        # keep relative placement of multi-part objects: rotate as group
        rot = []
        for n, pl in parts:
            grp = E.Manifold.batch_boolean([m for _, m in pl], E.m3.OpType.Add).rotate([0, 0, 90])
            bx0, by0, bz0 = grp.bounding_box()[:3]
            rot.append((n, [(pn, m.rotate([0, 0, 90]).translate([-bx0, -by0, -bz0])) for pn, m in pl]))
        objs, x, y, row_h = [], 0.0, 0.0, 0.0
        for name, pl in rot:
            bb = E.Manifold.batch_boolean([m for _, m in pl], E.m3.OpType.Add).bounding_box()
            w, h = bb[3], bb[4]
            if x + w > plate:
                x, y, row_h = 0.0, y + row_h + gap, 0.0
            objs.append((name, pl, (x, y))); x += w + gap; row_h = max(row_h, h)
        total_w = max(t[0] + E.Manifold.batch_boolean([m for _, m in pl], E.m3.OpType.Add).bounding_box()[3] for _, pl, t in objs)
        total_h = y + row_h
    report['plate_fits_A1'] = bool(total_h <= plate and total_w <= plate)
    if report['plate_fits_A1']:
        ox, oy = (256 - total_w) / 2, (256 - total_h) / 2
        objs = [(n, p, (tx + ox, ty + oy)) for n, p, (tx, ty) in objs]
        E.write_3mf(objs, f'{out}/{stem}_plate_A1.3mf')
    else:
        # big board: one plate per print (base / frame / panel + caps / raven in its own colour), each centred
        groups = [('1_base', parts[:1]), ('2_frame', parts[1:2]), ('3_panel', parts[2:3] + parts[4:]), ('4_raven', parts[3:4])]
        report['plates_A1'] = []
        for tag, grp in groups:
            objs, x, row_h = [], 0.0, 0.0
            for name, pl in grp:
                bb = E.Manifold.batch_boolean([m for _, m in pl], E.m3.OpType.Add).bounding_box()
                objs.append((name, pl, (x, 0.0))); x += bb[3] + gap; row_h = max(row_h, bb[4])
            tw = x - gap
            assert tw <= plate and row_h <= plate, (key, tag, tw, row_h)
            ox, oy = (256 - tw) / 2, (256 - row_h) / 2
            E.write_3mf([(n, p, (tx + ox, ty + oy)) for n, p, (tx, ty) in objs], f'{out}/{stem}_plate_A1_{tag}.3mf')
            report['plates_A1'].append(f'{stem}_plate_A1_{tag}.3mf')
    if previews:
        import render as R                               # needs OpenGL (OSMesa/EGL)
        R.render([(base, DARK, 0.75), (bx.pcb_dummy(), PCB), (frame, DARK, 0.75), (panel, PAN, 0.7), (raven, GOLD, 0.35, 0.7)] + [(pm, PAN, 0.6) for pm in plung],
                 f'{out}/{stem}_preview.png', elev=33, azim=-58)
        dz = max(14, b['above'] + 6)
        R.render([(base, DARK, 0.75), (bx.pcb_dummy(), PCB), (frame.translate([0, 0, dz]), DARK, 0.75),
                  (panel.translate([0, 0, dz * 1.9]), PAN, 0.7), (raven.translate([0, 0, dz * 1.9]), GOLD, 0.35, 0.7)]
                 + [(pm.translate([0, 0, dz * 2.6]), PAN, 0.6) for pm in plung],
                 f'{out}/{stem}_exploded.png', elev=24, azim=-58)
    report['outer_mm'] = [round(bx.Lo, 1), round(bx.Wo, 1), round(bx.z_lid + 1.9, 1)]
    return report

if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('boards', nargs='*', help=f'board keys (default: all of {", ".join(BOARDS)})')
    ap.add_argument('--out', default=DEFAULT_OUT, help='output root (default: enclosures/models)')
    ap.add_argument('--no-render', action='store_true', help='skip PNG previews (no OpenGL needed)')
    a = ap.parse_args()
    for k in a.boards or list(BOARDS):
        print(k, json.dumps(build(k, BOARDS[k], previews=not a.no_render, out_root=a.out)))
