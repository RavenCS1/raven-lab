"""Collision check of the assembled parts (all numbers should be 0.0)."""
import enclosure as E
from boards import BOARDS
for k, b in BOARDS.items():
    bx = E.Box(b)
    base = bx.base(); frame, snaps = bx.frame(); frame = frame + snaps
    panel = bx.panel(); raven = bx.raven(); pcb = bx.pcb_dummy()
    pl = bx.plungers()
    pls = E.Manifold.batch_boolean(pl, E.m3.OpType.Add) if pl else E.Manifold()
    v = lambda a, c: round((a ^ c).volume(), 2)
    print(k, 'pcb∩base', v(pcb, base), 'pcb∩frame', v(pcb, frame), 'pcb∩panel', v(pcb, panel),
          'base∩frame', v(base, frame), 'panel∩frame', v(panel, frame), 'raven∩frame', v(raven, frame), 'raven∩panel', v(raven, panel),
          'btn∩panel', v(pls, panel), 'btn∩frame', v(pls, frame), 'btn∩pcb', v(pls, pcb),
          'gap pcb-top→panel', round(bx.z_pan - bx.z_top, 2), 'lid h', round(bx.z_lid, 1))
