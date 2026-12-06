"""CI gate: assembled parts must not collide and every exported STL must be watertight.
Transport lids: no collision except the crush ribs, every rib grips the frame, the lid sits on the
bezel and its skirt stays above the port cut-outs.

    python verify.py [--models DIR]      # exit code 1 on any problem
"""
import os, sys, glob, argparse
import trimesh
import enclosure as E
from boards import BOARDS

HERE = os.path.dirname(os.path.abspath(__file__))


def collisions():
    bad = []
    for k, b in BOARDS.items():
        bx = E.Box(b)
        base = bx.base(); frame, snaps = bx.frame(); frame = frame + snaps
        panel, raven, pcb = bx.panel(), bx.raven(), bx.pcb_dummy()
        caps = bx.plungers()
        caps = E.Manifold.batch_boolean(caps, E.m3.OpType.Add) if caps else E.Manifold()
        pairs = dict(pcb_base=(pcb, base), pcb_frame=(pcb, frame), pcb_panel=(pcb, panel), base_frame=(base, frame),
                     panel_frame=(panel, frame), raven_panel=(raven, panel), caps_panel=(caps, panel),
                     caps_frame=(caps, frame), caps_pcb=(caps, pcb))
        lid, ribs = bx.lid()
        pairs.update(lid_frame=(lid, frame), lid_base=(lid, base), lid_panel=(lid, panel), lid_raven=(lid, raven),
                     lid_caps=(lid, caps))
        for name, (a, c) in pairs.items():
            v = (a ^ c).volume()
            if v > 0.01:
                bad.append(f'{k}: {name} overlap {v:.3f} mm3')
        bad += lid_checks(k, bx, lid, ribs, frame)
    return bad


def lid_checks(k, bx, lid, ribs, frame):
    bad = []
    for i, r in enumerate(ribs):
        if (r ^ frame).volume() < 0.05:
            bad.append(f'{k}: lid rib {i} does not touch the frame')
    if (lid.translate([0, 0, -0.05]) ^ frame).volume() < 1.0:
        bad.append(f'{k}: lid does not rest on the bezel')
    G = bx.lid_geometry()
    top = max([bx.z_top + pt['z1'] for pt in bx.b['ports'] + bx.b.get('vents', []) if pt not in G['notch']] + [0])
    if G['z_bot'] < top + 0.5:
        bad.append(f'{k}: lid skirt reaches a port cut-out ({G["z_bot"]:.2f} < {top:.2f} + 0.5)')
    return bad


def watertight(models):
    files = sorted(glob.glob(os.path.join(models, '*', '*.stl')))
    return files, [f for f in files if not trimesh.load(f).is_watertight]


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--models', default=os.path.join(HERE, '..', 'models'))
    a = ap.parse_args()
    problems = collisions()
    files, leaky = watertight(a.models)
    problems += [f'not watertight: {f}' for f in leaky]
    if not files:
        problems.append(f'no STL files under {a.models}')
    for p in problems:
        print('FAIL', p)
    print(f'{len(BOARDS)} boards, {len(files)} STL checked, {len(problems)} problem(s)')
    sys.exit(1 if problems else 0)
