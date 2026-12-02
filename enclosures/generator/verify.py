"""CI gate: assembled parts must not collide and every exported STL must be watertight.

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
        for name, (a, c) in pairs.items():
            v = (a ^ c).volume()
            if v > 0.01:
                bad.append(f'{k}: {name} overlap {v:.3f} mm3')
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
