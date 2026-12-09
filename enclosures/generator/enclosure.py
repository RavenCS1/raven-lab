"""
raven-lab — parametric enclosure generator for dev boards (3D printing, Bambu Lab A1).

Every enclosure has 4 parts (+ optional button caps):
  base   – tray with PCB posts and port cut-outs (printed bottom down)
  frame  – lid frame with bezel and PCB clamp tabs (printed upside down)
  panel  – panel snapped into the frame from below, with windows and the raven pocket (printed face down)
  raven  – low-poly raven inlay (separate part -> any colour, glued into the pocket)

Board coordinates: x along the PCB length, y along its width, (0,0) = bottom-left
corner of the PCB seen from the top. Sides: W (x=0), E (x=L), S (y=0), N (y=W).
"""
import json, math, sys
import numpy as np
import manifold3d as m3
from manifold3d import Manifold, CrossSection, JoinType

import raven as rv

# ---------------------------------------------------------------- global params
P = dict(
    wall=2.6,        # wall thickness
    floor=2.0,       # floor thickness
    clr=0.5,         # PCB <-> wall clearance (per side)
    c_in=1.0,        # pocket corner chamfer (must be <= 2*clr)
    rabbet=3.0,      # base/frame rabbet height
    jclr=0.15,       # rabbet clearance
    split=6.0,       # split height above the PCB top
    bezel=1.2,       # bezel thickness above the panel
    bez_lip=1.8,     # ile ramka zachodzi na panel
    panel_t=2.0,     # panel plate (printed face down)
    inlay_d=0.8,     # raven pocket depth
    inlay_clr=0.15,  # pocket clearance around the raven outline (panel side)
    inlay_fit=0.2,   # raven's alignment base is this much narrower per side -> 0.35 mm total
    pclr=0.25,       # panel <-> frame clearance
    top_ch=1.6,      # lid top edge chamfer
    bot_ch=0.6,      # base bottom edge chamfer
    pcb_t=1.6,
    foot_d=10.5, foot_depth=0.8,   # recesses for stick-on rubber feet
    btn_hole=5.6, btn_shaft=5.0, btn_cap=9.0, btn_cap_h=2.2,   # button caps
    btn_barb=0.2, snap_gap=0.5, btn_slot=1.5, slot_len=10.6,  # snap barb: split only 10.6 mm (same as nRF52840)
    btn_gap=0.7, groove_d=3.8,                                # C-clip variant: groove under the panel
    clip_t=1.2, clip_od=7.6, clip_open=3.2,                   # C-clip
    # transport lid: pushed over the frame top, fits frames already printed (no new features on them)
    lid_clr=0.3,     # skirt <-> frame wall gap per side (the wall itself never binds)
    lid_interf=0.2,  # crush ribs reach this far into the frame wall -> the grip
    lid_wall=1.6, lid_top=1.6,
    lid_skirt=8.0,   # max skirt depth; stops 0.6 mm above the highest port cut-out
    lid_head=1.0,    # headroom over the raven and the button caps
    lid_engrave=0.5,
    lid_line=1.3,    # width of the engraved raven outline (was 0.9: too thin to read on textured PEI)
    lid_raven='plain_line',  # lid engraving: 'plain_line' (smooth raven, 1.3 mm line) | 'plain' (sunk) | 'outline' | 'fill' | 'fill_simple'
)


# ---------------------------------------------------------------- 2D helpers
def oct_rect(x0, y0, x1, y1, c):
    c = max(0.0, min(c, (x1 - x0) / 2 - 0.01, (y1 - y0) / 2 - 0.01))
    pts = [(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c),
           (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)]
    return CrossSection([np.array(pts)])


def rect(x0, y0, x1, y1):
    return CrossSection([np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])])


def hexagon(cx, cy, r, rot=0.0):
    pts = [(cx + r * math.cos(rot + k * math.pi / 3), cy + r * math.sin(rot + k * math.pi / 3)) for k in range(6)]
    return CrossSection([np.array(pts)])


def catmull(pts, n=12, alpha=0.5):
    """Centripetal Catmull-Rom curve through pts (open; first and last point are kept)."""
    Q = np.asarray(pts, float)
    Q = np.vstack([2 * Q[0] - Q[1], Q, 2 * Q[-1] - Q[-2]])
    out = []
    for i in range(1, len(Q) - 2):
        p0, p1, p2, p3 = Q[i - 1:i + 3]
        t1 = np.linalg.norm(p1 - p0) ** alpha
        t2 = t1 + np.linalg.norm(p2 - p1) ** alpha
        t3 = t2 + np.linalg.norm(p3 - p2) ** alpha
        for t in np.linspace(t1, t2, n, endpoint=False):
            a1 = (t1 - t) / t1 * p0 + t / t1 * p1
            a2 = (t2 - t) / (t2 - t1) * p1 + (t - t1) / (t2 - t1) * p2
            a3 = (t3 - t) / (t3 - t2) * p2 + (t - t2) / (t3 - t2) * p3
            b1 = (t2 - t) / t2 * a1 + t / t2 * a2
            b2 = (t3 - t) / (t3 - t1) * a2 + (t - t1) / (t3 - t1) * a3
            out.append((t2 - t) / (t2 - t1) * b1 + (t - t1) / (t2 - t1) * b2)
    out.append(Q[-2])
    return np.array(out)


# Smooth raven for the lid engraving: no branch, no legs, pointed beak and tail.
# mm for a 26 mm wide 'perched' footprint, origin at its bounding-box corner (scaled per board).
# Back: beak tip -> head -> tail tip; belly: tail tip -> under the beak -> beak tip.
RAVEN_PLAIN_BACK = [(0, 15.78), (2.6, 17.35), (5.4, 18.9), (7.3, 19.95), (9.0, 20.3), (10.9, 19.85),
                    (12.6, 18.6), (14.6, 17.3), (17.2, 16.0), (19.5, 14.2), (21.3, 12.1), (22.9, 9.7),
                    (24.3, 7.0), (25.3, 4.6), (26.0, 2.2)]
RAVEN_PLAIN_BELLY = [(26.0, 2.2), (23.6, 3.0), (21.0, 3.0), (18.0, 2.6), (15.2, 3.1), (12.8, 4.6),
                     (10.6, 6.9), (8.9, 9.3), (7.5, 11.6), (6.3, 13.5), (4.4, 14.7), (2.2, 15.2), (0, 15.78)]


def fill_holes(cs):
    """Outer contours only (drops holes)."""
    polys = [np.asarray(pl) for pl in cs.to_polygons()]

    def area(pl):
        return 0.5 * float(np.dot(pl[:, 0], np.roll(pl[:, 1], -1)) - np.dot(pl[:, 1], np.roll(pl[:, 0], -1)))
    outer = [pl for pl in polys if area(pl) > 0]
    return CrossSection(outer, m3.FillRule.Positive) if outer else cs


def prism(cs, z0, z1):
    return cs.extrude(z1 - z0).translate([0, 0, z0])


def chamfered(cs, z0, z1, top=0.0, bot=0.0):
    """Convex outline extruded with 45° chamfers top/bottom (hull of slabs)."""
    eps = 0.01
    slabs = []
    if bot > 0:
        slabs.append(prism(cs.offset(-bot, JoinType.Miter), z0, z0 + eps))
    slabs.append(prism(cs, z0 + bot, z1 - top))
    if top > 0:
        slabs.append(prism(cs.offset(-top, JoinType.Miter), z1 - eps, z1))
    return Manifold.batch_hull(slabs)


def text_cs(txt, size, x, y, anchor='left'):
    from matplotlib.textpath import TextPath
    from matplotlib.font_manager import FontProperties
    tp = TextPath((0, 0), txt, size=size, prop=FontProperties(family='DejaVu Sans', weight='bold'))
    polys = [np.array(p) for p in tp.to_polygons() if len(p) > 2]
    cs = CrossSection(polys, m3.FillRule.EvenOdd)
    (bx0, by0), (bx1, by1) = cs.bounds()[:2], cs.bounds()[2:]
    dx = {'left': -bx0, 'center': -(bx0 + bx1) / 2, 'right': -bx1}[anchor]
    return cs.translate([x + dx, y - (by0 + by1) / 2])


# ---------------------------------------------------------------- model
class Box:
    def __init__(self, b):
        self.b = b
        p = P
        L, W = b['pcb'][0], b['pcb'][1]
        self.off = p['wall'] + p['clr']                      # PCB origin in global XY
        o = self.off
        self.cav = oct_rect(o - p['clr'], o - p['clr'], o + L + p['clr'], o + W + p['clr'], p['c_in'])
        self.mid = self.cav.offset(p['wall'] / 2, JoinType.Miter)
        self.outer = self.cav.offset(p['wall'], JoinType.Miter)
        self.skirt_in = self.cav.offset(p['wall'] / 2 + p['jclr'], JoinType.Miter)
        self.Lo, self.Wo = L + 2 * o, W + 2 * o
        so = b.get('standoffs')
        # board on its own brass pillars: they stand on printed bosses, so 'below' follows from them
        self.below = so['boss_h'] - so['pocket'] + so['length'] if so else b['below']
        self.btn = dict(P, **b.get('btn', {}))              # button dims, per-board overrides
        self.z_pcb = p['floor'] + self.below
        self.z_top = self.z_pcb + p['pcb_t']
        self.z_s = self.z_top + p['split']
        self.z_lid = self.z_top + b['above'] + p['panel_t'] + p['bezel']        # top of lid (bezel top)
        self.z_face = self.z_lid - p['bezel']                                    # visible panel face
        self.z_pan = self.z_face - p['panel_t']                                  # panel underside

    def long_wall_points(self, outline, frac=(0.3, 0.7)):
        """Points on the two LONG walls of an outline: [(x, y, along_axis, outward_sign)]."""
        x0, y0, x1, y1 = outline.bounds()
        pts = []
        if (x1 - x0) >= (y1 - y0):
            for f in frac:
                pts += [(x0 + (x1 - x0) * f, y0, 'x', -1), (x0 + (x1 - x0) * f, y1, 'x', 1)]
        else:
            for f in frac:
                pts += [(x0, y0 + (y1 - y0) * f, 'y', -1), (x1, y0 + (y1 - y0) * f, 'y', 1)]
        return pts

    @staticmethod
    def rod(x, y, z, axis, r, length):
        c = Manifold.cylinder(length, r, r, 8)
        c = c.rotate([0, 90, 0]) if axis == 'x' else c.rotate([-90, 0, 0])
        return c.translate([x - length / 2, y, z] if axis == 'x' else [x, y - length / 2, z])

    # PCB coords -> global
    def g(self, x, y):
        return x + self.off, y + self.off

    def port_cut(self, port, z_hi):
        """Box through the wall for a connector. port: side, pos, w, z0, z1 (z rel. PCB top)."""
        p, b = P, self.b
        L, W = b['pcb']
        side, pos, w = port['side'], port['pos'], port['w']
        z0 = self.z_top + port['z0']
        z1 = z_hi if z_hi is not None else self.z_top + port['z1']
        t = p['wall'] + p['clr'] + 2.0
        if side in 'WE':
            x = -1.0 if side == 'W' else self.Lo - t + 1.0
            y0 = self.off + pos - w / 2
            cs = rect(x, y0, x + t, y0 + w)
        else:
            y = -1.0 if side == 'S' else self.Wo - t + 1.0
            x0 = self.off + pos - w / 2
            cs = rect(x0, y, x0 + w, y + t)
        cut = prism(cs, z0, z1)
        if port.get('recess'):
            # wider, shallow pocket on the outside of the wall: (w, z0, z1, depth)
            rw, rz0, rz1, d = port['recess']
            if side in 'WE':
                x = -1.0 if side == 'W' else self.Lo - d
                cs2 = rect(x, self.off + pos - rw / 2, x + d + 1.0, self.off + pos + rw / 2)
            else:
                y = -1.0 if side == 'S' else self.Wo - d
                cs2 = rect(self.off + pos - rw / 2, y, self.off + pos + rw / 2, y + d + 1.0)
            r0 = self.z_top + rz0
            r1 = z_hi if z_hi is not None else self.z_top + rz1
            if r1 > r0:
                cut = cut + prism(cs2, r0, r1)
        return cut

    # ------------------------------------------------ base
    def base(self):
        p, b = P, self.b
        z_r = self.z_s - p['rabbet']
        body = chamfered(self.outer, 0, z_r, bot=p['bot_ch']) + prism(self.mid, z_r - 0.01, self.z_s)
        body = body - prism(self.cav, p['floor'], self.z_s + 1)
        # PCB supports (hex posts) + extra ledges
        posts = []
        for (x, y) in b.get('supports', []):
            gx, gy = self.g(x, y)
            posts.append(prism(hexagon(gx, gy, b.get('post_r', 3.0), math.pi / 6), p['floor'] - 0.01, self.z_pcb))
        if posts:
            body = body + Manifold.batch_boolean(posts, m3.OpType.Add)
        # bosses for the board's own pillars: shallow locating pocket on top, M3 clearance hole and a
        # counterbore from below for the screw head (screw goes up into the pillar)
        so = b.get('standoffs')
        sbores = []
        if so:
            for (x, y) in so['at']:
                gx, gy = self.g(x, y)
                body = body + prism(hexagon(gx, gy, so.get('boss_r', 4.6), math.pi / 6), p['floor'] - 0.01, p['floor'] + so['boss_h'])
                top = p['floor'] + so['boss_h']
                sbores += [prism(CrossSection.circle(so.get('pocket_d', 6.8) / 2, 36).translate([gx, gy]), top - so['pocket'], top + 1),
                           prism(CrossSection.circle(so.get('hole_d', 3.4) / 2, 24).translate([gx, gy]), -1, top),
                           prism(CrossSection.circle(so.get('head_d', 6.4) / 2, 36).translate([gx, gy]), -1, so.get('head_h', 2.6))]
        # screw posts under the PCB mounting holes (pilot hole for M3 self-tapping / M2.5)
        pilots = []
        for (x, y) in b.get('screws', []):
            gx, gy = self.g(x, y)
            body = body + prism(CrossSection.circle(b.get('screw_post_r', 3.0), 6).rotate(30).translate([gx, gy]), p['floor'] - 0.01, self.z_pcb)
            pilots.append(prism(CrossSection.circle(b.get('pilot_d', 2.5) / 2, 20).translate([gx, gy]), p['floor'] - 0.6 + 1.2, self.z_pcb + 1))
        # locating pins (optional, through PCB mounting holes)
        for (x, y, d) in b.get('pins', []):
            gx, gy = self.g(x, y)
            body = body + prism(CrossSection.circle(d / 2 - 0.15, 24).translate([gx, gy]), self.z_pcb - 0.01, self.z_top + 1.2)
            body = body + prism(CrossSection.circle(d / 2 + 1.6, 6).translate([gx, gy]), p['floor'] - 0.01, self.z_pcb)
        # ports (open to the top so the board drops in)
        cuts = [self.port_cut(pt, self.z_s + 1) for pt in b['ports']] + pilots + sbores
        # wall vents that reach below the base/frame split
        for vt in b.get('vents', []):
            if self.z_top + vt['z0'] < self.z_s:
                cuts.append(self.port_cut(dict(vt, z1=min(vt['z1'], self.z_s - self.z_top + 1)), None))
        # pin-header / bottom-part relief pockets in the floor
        for (x0, y0, x1, y1, d) in b.get('floor_pockets', []):
            gx0, gy0 = self.g(x0, y0); gx1, gy1 = self.g(x1, y1)
            cuts.append(prism(rect(gx0, gy0, gx1, gy1), p['floor'] - d, p['floor'] + 1))
        # ventilation slots through the floor (board coords); air comes in here and leaves through
        # the vent slots in the panel
        for (x0, y0, x1, y1) in b.get('floor_vents', []):
            gx0, gy0 = self.g(x0, y0); gx1, gy1 = self.g(x1, y1)
            cuts.append(prism(oct_rect(gx0, gy0, gx1, gy1, 1.2), -1, p['floor'] + 1))
        # rubber feet recesses
        fi = 9.0
        feet = [(fi, fi), (self.Lo - fi, fi), (fi, self.Wo - fi), (self.Lo - fi, self.Wo - fi)]
        if b.get('feet'):
            feet = [self.g(x, y) for (x, y) in b['feet']]   # board coords (clear of counterbores)
        for fx, fy in feet:
            cuts.append(prism(CrossSection.circle(p['foot_d'] / 2, 6).translate([fx, fy]), -1, p['foot_depth']))
        # engraved label under the floor (readable when flipped)
        if b.get('label'):
            lx, ly = self.g(*b['label_at']) if b.get('label_at') else (self.Lo / 2, self.Wo / 2)
            t = text_cs(b['label'], 5.0, self.Lo - lx, ly, 'center').mirror([1, 0])
            t = t.translate([self.Lo, 0])
            cuts.append(prism(t, -1, 0.5))
        # detent bumps on the tongue, all four walls (clear of ports and the pry notch)
        z_d = self.z_s - p['rabbet'] / 2
        bumps = [self.rod(x, y, z_d, ax, r, L) for (x, y, ax, r, L) in self.detent_layout(groove=False)]
        # pry notch for a fingernail on the E/N short side, just under the lid skirt
        x0, y0, x1, y1 = self.outer.bounds()
        if (x1 - x0) >= (y1 - y0):
            cuts.append(prism(rect(x1 - 1.2, (y0 + y1) / 2 - 7, x1 + 1, (y0 + y1) / 2 + 7), z_r - 2.5, z_r + 0.01))
        else:
            cuts.append(prism(rect((x0 + x1) / 2 - 7, y0 - 1, (x0 + x1) / 2 + 7, y0 + 1.2), z_r - 2.5, z_r + 0.01))
        body = body + Manifold.batch_boolean(bumps, m3.OpType.Add)
        return body - Manifold.batch_boolean(cuts, m3.OpType.Add)

    # ------------------------------------------------ lid frame (print upside-down)
    def frame(self):
        p, b = P, self.b
        z_r = self.z_s - p['rabbet']
        body = chamfered(self.outer, z_r, self.z_lid, top=p['top_ch'])
        body = body - prism(self.skirt_in, z_r - 1, self.z_s + p['jclr'])
        body = body - prism(self.cav, self.z_s, self.z_lid - p['bezel'])
        open_cs = self.cav.offset(-p['bez_lip'], JoinType.Miter)
        body = body - prism(open_cs, self.z_lid - p['bezel'] - 1, self.z_lid + 1)
        # corner pressers: triangular gussets pressing PCB corners
        L, W = b['pcb']
        o, a = self.off, b.get('presser_leg', 7.0)
        corners = {'SW': (o, o, 1, 1), 'SE': (o + L, o, -1, 1), 'NW': (o, o + W, 1, -1), 'NE': (o + L, o + W, -1, -1)}
        gus = []
        for k in b.get('pressers', []):
            cx, cy, sx, sy = corners[k]
            cx, cy = cx - sx * (p['clr'] + 1.0), cy - sy * (p['clr'] + 1.0)   # reach into the wall
            pts = [(cx, cy), (cx + sx * (a + 1.0), cy), (cx, cy + sy * (a + 1.0))]
            if sx * sy < 0:
                pts = pts[::-1]
            # presses the PCB corner, hangs from the bezel (prints without support upside-down)
            gus.append(self.clip_inside(prism(CrossSection([np.array(pts)]), self.z_top + 0.3, self.z_lid - p['bezel'] + 0.01)))
        for t in b.get('tabs', []):
            gus.append(self.tab_solid(t))
        if gus:
            body = body + Manifold.batch_boolean(gus, m3.OpType.Add)
        # detent grooves
        z_d = self.z_s - p['rabbet'] / 2
        grooves = [self.rod(x, y, z_d, ax, r, L) for (x, y, ax, r, L) in self.detent_layout(groove=True)]
        # also accept bases printed from v1-v3 (small bumps at 30% / 70% of the long walls)
        grooves += [self.rod(x, y, z_d, ax, 0.6, 16) for (x, y, ax, sg) in self.long_wall_points(self.mid)]
        cuts = grooves + [self.port_cut(pt, None) for pt in b['ports'] if self.z_top + pt['z1'] > z_r]
        cuts += [self.port_cut(vt, None) for vt in b.get('vents', []) if self.z_top + vt['z1'] > z_r]
        # snap ridges holding the panel (small overhang, prints fine upside-down)
        return (body - Manifold.batch_boolean(cuts, m3.OpType.Add)), self.panel_snaps()

    def tab_footprint(self, t, grow=0.0):
        """Edge tab: (side, pos, w). Reaches from the wall to bez_lip inside the cavity."""
        p = P
        side, pos, w = t[:3]
        x0, y0, x1, y1 = self.cav.bounds()
        d = (t[3] if len(t) > 3 else p['bez_lip']) + grow
        if side in 'NS':
            gx = self.off + pos
            ys = (y0 - 1.0, y0 + d) if side == 'S' else (y1 - d, y1 + 1.0)
            return rect(gx - w / 2 - grow, ys[0], gx + w / 2 + grow, ys[1])
        gy = self.off + pos
        xs = (x0 - 1.0, x0 + d) if side == 'W' else (x1 - d, x1 + 1.0)
        return rect(xs[0], gy - w / 2 - grow, xs[1], gy + w / 2 + grow)

    def tab_solid(self, t):
        tab = self.clip_inside(prism(self.tab_footprint(t), self.z_top + 0.3, self.z_face + 0.01))
        # the part of a deep tab that reaches past the bezel stays below the panel
        opening = self.cav.offset(-P['bez_lip'], JoinType.Miter)
        return tab - prism(opening, self.z_pan - 0.2, self.z_lid + 1)

    def clip_inside(self, man):
        """Below the split, keep pressers 0.25 mm away from the base tongue."""
        zc = self.z_s + 0.5
        inner = prism(self.cav.offset(-0.25, JoinType.Miter), -1, zc)
        upper = prism(self.outer.offset(1, JoinType.Miter), zc, 999)
        return man ^ (inner + upper)

    def detent_layout(self, groove=False):
        """Lid/base click detents on the rabbet: (x, y, axis, radius, length) in global coords.
        Bump sits on the tongue's outer face and sticks out (r - 0.1) past the mid line;
        the frame skirt has a matching groove with 0.15 mm slack."""
        p, b = P, self.b
        x0, y0, x1, y1 = self.mid.bounds()
        longx = (x1 - x0) >= (y1 - y0)
        out = []
        for side in 'SNWE':
            along_x = side in 'SN'
            lo, hi = (x0, x1) if along_x else (y0, y1)
            longw = along_x == longx
            L = 16.0 if longw else 12.0
            r = 0.70 if longw else 0.55
            avoid = []
            for pt in b['ports']:
                if pt['side'] == side:
                    g = self.off + pt['pos']; avoid.append((g - pt['w'] / 2 - 3, g + pt['w'] / 2 + 3))
            # pry notch: E side for x-long boxes, S side otherwise
            if (longx and side == 'E') or (not longx and side == 'S'):
                c = (lo + hi) / 2; avoid.append((c - 10, c + 10))
            fr = (0.2, 0.5, 0.8, 0.35, 0.65) if longw else (0.5, 0.25, 0.75)
            chosen = []
            for f in fr:
                c = lo + (hi - lo) * f
                a0, a1 = c - L / 2, c + L / 2
                if a0 < lo + 8 or a1 > hi - 8: continue
                if any(not (a1 < n0 or a0 > n1) for n0, n1 in avoid): continue
                if any(abs(c - cc) < L + 6 for cc in chosen): continue
                chosen.append(c)
                if len(chosen) >= (3 if longw else 1): break
            for c in chosen:
                if groove:
                    rr, LL, off = r + 0.15, L + 2, 0.0
                else:
                    rr, LL, off = r, L, 0.1          # centre 0.1 mm inside the tongue
                if side == 'S':   out.append((c, y0 + off, 'x', rr, LL))
                elif side == 'N': out.append((c, y1 - off, 'x', rr, LL))
                elif side == 'W': out.append((x0 + off, c, 'y', rr, LL))
                else:             out.append((x1 - off, c, 'y', rr, LL))
        return out

    def wedge(self, side, pos, length, depth):
        """Snap wedge on the inner wall just below the panel: flat top holds the panel,
        sloped underside lets it click in from below (prints upside-down without support)."""
        x0, y0, x1, y1 = self.cav.bounds()
        zt = self.z_pan - 0.05
        tri = CrossSection([np.array([(-0.4, 0.0), (-0.4, -(depth + 0.4) * 1.6), (depth, 0.0)])])   # CCW
        w = tri.extrude(length)                      # X: inward, Y: up, Z: along wall
        if side == 'S':   # inward +y
            M = [[0, 0, 1, pos - length / 2], [1, 0, 0, y0], [0, 1, 0, zt]]
        elif side == 'N': # inward -y (proper rotations only: det = +1)
            M = [[0, 0, -1, pos + length / 2], [-1, 0, 0, y1], [0, 1, 0, zt]]
        elif side == 'W': # inward +x
            M = [[1, 0, 0, x0], [0, 0, -1, pos + length / 2], [0, 1, 0, zt]]
        else:             # E, inward -x
            M = [[-1, 0, 0, x1], [0, 0, 1, pos - length / 2], [0, 1, 0, zt]]
        return w.transform(np.array(M, float))

    def snap_layout(self):
        """Wedges on every wall, kept clear of tab notches and corners."""
        p, b = P, self.b
        x0, y0, x1, y1 = self.cav.bounds()
        out = []
        for side in 'SNWE':
            lo, hi = (x0, x1) if side in 'SN' else (y0, y1)
            span = hi - lo
            longw = span >= max(x1 - x0, y1 - y0) - 1
            length = min(18.0, span * 0.22) if longw else min(12.0, span * 0.2)
            depth = 0.75 if longw else 0.5
            fracs = (0.12, 0.3, 0.5, 0.7, 0.88) if longw else (0.5, 0.3, 0.7)
            notches = []
            for t in b.get('tabs', []):
                if t[0] == side:
                    g = self.off + t[1]
                    notches.append((g - t[2] / 2 - 1.5, g + t[2] / 2 + 1.5))
            chosen = []
            for f in fracs:
                c = lo + span * f
                a0, a1 = c - length / 2, c + length / 2
                if a0 < lo + 6 or a1 > hi - 6: continue
                if any(not (a1 < n0 or a0 > n1) for n0, n1 in notches): continue
                if any(abs(c - cc) < length + 4 for cc in chosen): continue
                chosen.append(c)
                if len(chosen) >= (3 if longw else 1): break
            out += [(side, c, length, depth) for c in chosen]
        return out

    def panel_snaps(self):
        return Manifold.batch_boolean([self.wedge(*w) for w in self.snap_layout()], m3.OpType.Add)

    # ------------------------------------------------ panel (print face-up)
    def panel_outline(self):
        p, b = P, self.b
        a = (b.get('presser_leg', 7.0) + 1.6) if b.get('pressers') else p['c_in']
        x0, y0, x1, y1 = self.cav.offset(-p['pclr'], JoinType.Miter).bounds()
        return oct_rect(x0, y0, x1, y1, a)

    def raven_footprint(self, grow=0.0):
        rel = self.raven_relief()
        cs = rel.slice(self.z_face + 0.05)
        # closing: fills hair-line gaps (between legs and branch) that would pinch the mesh
        cs = cs.offset(0.3, JoinType.Round, circular_segments=16).offset(-0.3, JoinType.Round, circular_segments=16)
        cs = cs.simplify(0.01)
        return cs.offset(grow, JoinType.Round, circular_segments=16).simplify(0.01) if grow else cs

    def panel(self, with_raven=False):
        """Flat plate under the bezel. Printed face-down on the bed, so its visible face gets
        the same plate texture as the frame. Raven sits in a shallow pocket."""
        p, b = P, self.b
        fl = self.panel_outline()
        for t in b.get('tabs', []):
            fl = fl - self.tab_footprint(t, grow=0.35)
        body = prism(fl, self.z_pan, self.z_face)
        cuts = []
        for wdw in b.get('windows', []):
            x0, y0, x1, y1 = wdw[:4]
            gx0, gy0 = self.g(x0, y0); gx1, gy1 = self.g(x1, y1)
            ch = b.get('win_ch', 0.8)
            lo = prism(oct_rect(gx0, gy0, gx1, gy1, 1.2), self.z_pan - 1, self.z_face - ch + 0.01)
            cuts.append(Manifold.batch_hull([prism(oct_rect(gx0, gy0, gx1, gy1, 1.2), self.z_face - ch, self.z_face - ch + 0.01),
                                             prism(oct_rect(gx0 - ch, gy0 - ch, gx1 + ch, gy1 + ch, 1.2 + ch * 0.4), self.z_face + 0.01, self.z_face + 0.02)]) + lo)
        for bt in b.get('buttons', []):
            gx, gy = self.g(bt[0] + bt[2], bt[1] + bt[3])
            cuts.append(prism(CrossSection.circle(self.btn['btn_hole'] / 2, 32).translate([gx, gy]), self.z_pan - 1, self.z_face + 1))
        for (x, y, d) in b.get('holes', []):
            gx, gy = self.g(x, y)
            cuts.append(prism(CrossSection.circle(d / 2, 6).translate([gx, gy]), self.z_pan - 1, self.z_face + 1))
        # raven pocket
        cuts.append(prism(self.raven_footprint(p['inlay_clr']), self.z_face - p['inlay_d'], self.z_face + 1))
        if b.get('engrave') and b['engrave'][3]:
            tx, ty, size, txt = b['engrave']
            gx, gy = self.g(tx, ty)
            cuts.append(prism(text_cs(txt, size, gx, gy, 'left'), self.z_face - 0.5, self.z_face + 1))
        out = body - Manifold.batch_boolean(cuts, m3.OpType.Add)
        # stiffening ribs under narrow strips (board coords + depth); they follow the solid part of the
        # panel only, so they keep clear of tab notches and of the window
        ribs = b.get('ribs', [])
        if ribs:
            back = out.slice(self.z_pan + 0.05)
            for (x0, y0, x1, y1, d) in ribs:
                gx0, gy0 = self.g(x0, y0); gx1, gy1 = self.g(x1, y1)
                cs = back ^ rect(gx0, gy0, gx1, gy1)
                out = out + prism(cs, self.z_pan - d, self.z_pan + 0.05)
        return out

    def plungers(self, retain='snap'):
        """Button caps: hex cap floating 0.8 mm above the panel, shaft resting on the tactile switch."""
        p, b = P, self.b
        out = []
        if self.btn.get('style') == 'pin':
            return self.pins()
        for bt in b.get('buttons', []):
            x, y, dx, dy = bt[:4]
            bh = bt[4] if len(bt) > 4 else 2.5
            gx, gy = self.g(x + dx, y + dy)
            z_btn = self.z_top + bh
            z_cap0 = self.z_face + 0.8
            shaft = prism(CrossSection.circle(P['btn_shaft'] / 2, 32).translate([gx, gy]), z_btn, z_cap0 + 0.01)
            cap_cs = hexagon(gx, gy, P['btn_cap'] / 2, 0)
            cap = chamfered(cap_cs, z_cap0, z_cap0 + P['btn_cap_h'], top=0.7)
            # foot centred on the switch actuator even when the shaft is offset
            foot = prism(CrossSection.circle(1.9, 24).translate([gx - dx, gy - dy]), z_btn, z_btn + 1.0)
            foot = Manifold.batch_hull([foot, prism(CrossSection.circle(P['btn_shaft'] / 2, 32).translate([gx, gy]), z_btn + 1.0, z_btn + 1.6)])
            part = shaft + cap + foot
            if retain == 'clip':
                # solid shaft with a groove just under the panel; a printed C-clip snaps into it
                zl = self.z_pan - P['btn_gap']                       # clip top (retention face)
                g0, g1 = zl - P['clip_t'] - 0.15, zl + 0.15
                ring = prism(CrossSection.circle(P['btn_shaft'] / 2 + 1, 32).translate([gx, gy]), g0, g1) - \
                    prism(CrossSection.circle(P['groove_d'] / 2, 32).translate([gx, gy]), g0 - 1, g1 + 1)
                out.append(part - ring)
                continue
            # snap barb just under the panel; only the top ~10 mm of the shaft is split (two springy
            # halves), the rest stays solid so long caps (gateway) don't snap off
            zl = self.z_pan - P['snap_gap']                      # retention face of the barb
            r0, rb = P['btn_shaft'] / 2, P['btn_hole'] / 2 + P['btn_barb']
            barb = Manifold.cylinder(1.4, r0 - 0.15, rb, 32).translate([gx, gy, zl - 1.7]) + \
                Manifold.cylinder(0.3, rb, rb, 32).translate([gx, gy, zl - 0.3])
            s_top = zl + 1.6
            s_bot = s_top - P['slot_len']
            if s_bot <= z_btn - 1:
                s_bot = z_btn - 1        # short cap (nRF52840): slot open at the foot, as before
            else:
                # long cap (gateway): closed window from just under the head down past the barb, so each
                # half is a beam held at both ends -> springy at the barb, but nothing long hangs free
                s_top = z_cap0 - 0.2
                s_bot = zl - 9.0
            slot = Manifold.cube([P['btn_slot'], 2 * rb + 2, s_top - s_bot]).translate([gx - P['btn_slot'] / 2, gy - rb - 1, s_bot])
            out.append(part + barb - slot)
        return out

    def pins(self):
        """Pin buttons for tightly spaced switches (no room for caps): a rod resting on the switch,
        standing 'proud' mm above the panel face. A cone collar under the panel keeps it from
        coming out of the top; it goes in from below before the panel is fitted. Printed top down,
        the collar's cone is a 45° overhang."""
        out, B = [], self.btn
        for bt in self.b.get('buttons', []):
            x, y = bt[0] + bt[2], bt[1] + bt[3]
            bh = bt[4] if len(bt) > 4 else 2.5
            gx, gy = self.g(x, y)
            z_btn, z_top = self.z_top + bh, self.z_face + B['proud']
            r, rf = B['btn_shaft'] / 2, B['flange'] / 2
            zc = self.z_pan - B['pin_gap']                      # top of the collar cone
            rod = chamfered(CrossSection.circle(r, 32).translate([gx, gy]), z_btn, z_top, top=0.4)
            cone = Manifold.cylinder(rf - r, rf, r, 32).translate([gx, gy, zc - (rf - r)])
            collar = Manifold.cylinder(0.6, rf, rf, 32).translate([gx, gy, zc - (rf - r) - 0.6])
            out.append(rod + cone + collar)
        return out

    def clips(self):
        """C-clips that snap into the cap groove under the panel (one per button), in assembled position."""
        out = []
        for bt in self.b.get('buttons', []):
            gx, gy = self.g(bt[0] + bt[2], bt[1] + bt[3])
            zl = self.z_pan - P['btn_gap']
            ring = CrossSection.circle(P['clip_od'] / 2, 48) - CrossSection.circle(P['groove_d'] / 2 + 0.05, 48)
            gap = rect(-P['clip_open'] / 2, -P['clip_od'], P['clip_open'] / 2, 0)    # opening (towards -y)
            c = (ring - gap).translate([gx, gy])
            out.append(prism(c, zl - P['clip_t'], zl))
        return out

    def raven_relief(self, base_depth=0.0):
        b = self.b
        ex, ey, ew = b['emblem']
        gx, gy = self.g(ex, ey)
        man, *_ = rv.relief_mesh_design(b.get('logo', 'perched'), ew, h_scale=b.get('emblem_h', 1.0), base_depth=base_depth)
        man = man.translate([gx, gy, self.z_face])
        ring = b.get('ring', 'hex')
        if ring:
            R = b.get('ring_r', ew * 0.70)
            outer = hexagon(gx + ew * 0.01, gy - ew * 0.01, R, 0.0)
            band = outer - outer.offset(-1.3, JoinType.Miter)
            man = man + prism(band, self.z_face - 0.01, self.z_face + 0.6)
        return man

    def raven(self):
        """Separate inlay, printed face-up and glued into the panel pocket.
        Relief keeps the full outline (it sits on the panel face); only the alignment base that
        goes into the pocket is slimmer, so first-layer squish on both parts can't jam it."""
        rel = self.raven_relief()
        fp = self.raven_footprint(-P['inlay_fit'])          # same cleaned outline as the pocket
        base = prism(fp, self.z_face - P['inlay_d'] + 0.1, self.z_face + 0.2)
        return rel + base

    # ------------------------------------------------ transport lid (print top down)
    def lid_geometry(self):
        """Heights of the lid in assembled coordinates. The skirt ends above every port cut-out,
        the ceiling clears the raven and the button caps by lid_head."""
        p, b = P, self.b
        z_r = self.z_s - p['rabbet']
        # lid_notch: tall cut-outs (RJ45) get a notch in the skirt instead of making the whole skirt short
        tall = [pt for pt in b['ports'] if b.get('lid_notch') and self.z_lid - (self.z_top + pt['z1']) - 0.6 < p['lid_skirt']]
        port_top = max([self.z_top + pt['z1'] for pt in b['ports'] + b.get('vents', []) if pt not in tall] + [z_r])
        depth = min(p['lid_skirt'], self.z_lid - port_top - 0.6, self.z_lid - z_r - 0.6)
        tops = [self.raven().bounding_box()[5]] + [c.bounding_box()[5] for c in self.plungers()]
        z_ceil = max(tops) + p['lid_head']
        lin = self.outer.offset(p['lid_clr'], JoinType.Miter)
        return dict(z_bot=self.z_lid - depth, z_ceil=z_ceil, z_top=z_ceil + p['lid_top'], lin=lin, notch=tall,
                    lout=lin.offset(p['lid_wall'], JoinType.Miter),
                    recess=self.cav.offset(-p['bez_lip'] + 0.6, JoinType.Miter))   # rests on 2.2 mm of bezel

    def lid_ribs(self, G):
        """Vertical crush ribs inside the skirt (triangular, tapered at both ends)."""
        p = P
        x0, y0, x1, y1 = G['lin'].bounds()
        prot, h = p['lid_clr'] + p['lid_interf'], 1.0
        z0, z1 = G['z_bot'] + 0.2, self.z_lid - p['top_ch'] - 0.2       # below the frame's top chamfer
        out = []
        for side in 'SNWE':
            lo, hi = (x0, x1) if side in 'SN' else (y0, y1)
            span = hi - lo
            for f in ((0.2, 0.5, 0.8) if span > 100 else (0.25, 0.75) if span > 50 else (0.5,)):
                c = lo + span * f
                if any(pt['side'] == side and abs(c - self.off - pt['pos']) < pt['w'] / 2 + 3.0 for pt in G.get('notch', [])):
                    continue           # no rib in a notch

                def tri(pr):           # CCW, base 0.05 mm inside the skirt wall
                    pts = {'S': [(c - h, y0 - 0.05), (c + h, y0 - 0.05), (c, y0 + pr)],
                           'N': [(c + h, y1 + 0.05), (c - h, y1 + 0.05), (c, y1 - pr)],
                           'W': [(x0 - 0.05, c + h), (x0 - 0.05, c - h), (x0 + pr, c)],
                           'E': [(x1 + 0.05, c - h), (x1 + 0.05, c + h), (x1 - pr, c)]}[side]
                    return CrossSection([np.array(pts)])
                out.append(Manifold.batch_hull([prism(tri(0.05), z0, z0 + 0.01), prism(tri(prot), z0 + 0.8, z1 - 0.4),
                                                prism(tri(0.05), z1 - 0.01, z1)]))
        return out

    def lid_label(self, G):
        """Board name on the lid top: largest size that fits beside the raven, centred in the free strip."""
        b = self.b
        txt = b.get('label') or b['file']
        region = G['lout'].offset(-3.0, JoinType.Miter)
        keep = self.raven_footprint().offset(3.0, JoinType.Round, circular_segments=12)
        rx0, ry0, rx1, ry1 = region.bounds()
        longx = (rx1 - rx0) >= (ry1 - ry0)
        for size in (8.0, 7.0, 6.0, 5.5, 5.0, 4.5, 4.0, 3.5):
            # scan lines parallel to the long axis, nearest to the middle first
            mid = (ry0 + ry1) / 2 if longx else (rx0 + rx1) / 2
            half = (ry1 - ry0) / 2 if longx else (rx1 - rx0) / 2
            for k in range(int(half)):
                for line in (mid - k, mid + k) if k else (mid,):
                    ok = []
                    a0, a1 = (rx0, rx1) if longx else (ry0, ry1)
                    for s in np.arange(a0, a1, 1.0):
                        cx, cy = (s, line) if longx else (line, s)
                        t = text_cs(txt, size, cx, cy, 'center')
                        if (t - region).area() < 1e-3 and (t ^ keep).area() < 1e-3:
                            ok.append(s)
                    if ok:
                        s = (min(ok) + max(ok)) / 2          # centre of the free strip
                        cx, cy = (s, line) if longx else (line, s)
                        return text_cs(txt, size, cx, cy, 'center')
        return None

    def lid_raven(self, mode=None):
        """What gets engraved on the lid over the raven (2D, assembled coordinates).
        mode (default P['lid_raven']):
        outline     – lid_line wide line around the smoothed panel raven, eye as a dot
        fill        – the whole silhouette sunk like the letters of the label, eye left standing
        fill_simple – same, legs and branch merged into one shape (fewer tiny details to print)
        plain       – smooth raven (RAVEN_PLAIN_*: no branch, no legs) sunk like the letters, eye standing
        plain_line  – outline (lid_line wide) of that smooth raven, eye as a dot"""
        mode = mode or P['lid_raven']
        raw = self.raven_footprint()
        rnd = dict(join_type=JoinType.Round, circular_segments=16)

        def close(cs, r):
            return cs.offset(r, **rnd).offset(-r, **rnd)
        holes = []
        for pl in raw.to_polygons():
            pl = np.asarray(pl)
            a2 = float(np.dot(pl[:, 0], np.roll(pl[:, 1], -1)) - np.dot(pl[:, 1], np.roll(pl[:, 0], -1)))
            if a2 < 0 and abs(a2) / 2 < 6.0:
                holes.append(CrossSection([pl[::-1]]))
        eye = max(holes, key=lambda h: h.bounds()[3]) if holes else None      # the highest small hole
        if mode in ('plain', 'plain_line'):
            x0, y0, x1, y1 = fill_holes(raw).bounds()
            k = (x1 - x0) / 26.0
            ring = np.vstack([catmull(RAVEN_PLAIN_BACK)[:-1], catmull(RAVEN_PLAIN_BELLY)[:-1]])
            body = CrossSection([ring[::-1] * k + [x0, y0]])        # clockwise as listed -> reverse
            eye = CrossSection.circle(0.3 * k, 16).translate([x0 + 7.7 * k, y0 + 17.99 * k])
            dy = (y0 + y1) / 2 - (body.bounds()[1] + body.bounds()[3]) / 2   # centred where the raven was
            body, eye = body.translate([0, dy]), eye.translate([0, dy])
            if mode == 'plain':
                out = body - eye.offset(0.25, join_type=JoinType.Round, circular_segments=12)
            else:
                h = P['lid_line'] / 2
                out = body.offset(h, **rnd) - body.offset(-h, **rnd) + eye.offset(0.2, join_type=JoinType.Round, circular_segments=12)
            return out.simplify(0.02)
        if mode == 'outline':
            fp = close(raw, 0.6)
            h = P['lid_line'] / 2
            out = fp.offset(h, **rnd) - fp.offset(-h, **rnd)
            for hl in holes:
                out = out + hl.offset(0.2, join_type=JoinType.Round, circular_segments=12)
        else:
            fp = close(raw, 0.6) if mode == 'fill' else close(raw, 1.2).offset(-0.5, **rnd).offset(0.5, **rnd)
            out = fill_holes(fp)
            if eye is not None:
                out = out - eye.offset(0.25, join_type=JoinType.Round, circular_segments=12)
        return out.simplify(0.02)

    def lid(self, fit_ring=False):
        """Friction lid for transport: skirt over the top of the frame, crush ribs for grip, flat
        ring resting on the bezel, recess over the raven and caps. Top engraved with a raven
        (style P['lid_raven'], same spot as the raven below) and the board name.
        fit_ring: same skirt and rim with the top cut away -> a quick print to check the grip.
        Returns (body, ribs) in assembled coordinates."""
        p = P
        G = self.lid_geometry()
        body = chamfered(G['lout'], G['z_bot'], G['z_top'], top=1.0)
        cuts = [prism(G['lin'], G['z_bot'] - 1, self.z_lid),
                prism(G['recess'], self.z_lid - 0.01, G['z_ceil']),
                Manifold.batch_hull([prism(G['lin'].offset(0.5, JoinType.Miter), G['z_bot'] - 0.01, G['z_bot']),
                                     prism(G['lin'], G['z_bot'] + 0.5, G['z_bot'] + 0.51)])]   # lead-in
        for pt in G['notch']:          # skirt notch over a tall cut-out (1 mm wider, 0.6 mm above it)
            cuts.append(self.port_cut(dict(pt, w=pt['w'] + 2.0, z0=G['z_bot'] - 1 - self.z_top, z1=pt['z1'] + 0.6), None)
                        + self.port_cut(dict(pt, w=pt['w'] + 2.0, z0=G['z_bot'] - 1 - self.z_top, z1=pt['z1'] + 0.6), None).translate(
                            {'S': [0, -3, 0], 'N': [0, 3, 0], 'W': [-3, 0, 0], 'E': [3, 0, 0]}[pt['side']]))
        if fit_ring:
            cuts.append(prism(G['recess'], self.z_lid - 1, G['z_top'] + 1))
        else:
            zt, d = G['z_top'], p['lid_engrave']
            cuts.append(prism(self.lid_raven(), zt - d, zt + 1))
            t = self.lid_label(G)
            if t is not None:
                cuts.append(prism(t, zt - d, zt + 1))
        body = body - Manifold.batch_boolean(cuts, m3.OpType.Add)
        return body, self.lid_ribs(G)

    def pcb_dummy(self, parts=True):
        """PCB slab, plus (for boards that list them) component envelopes and the board's pillars,
        so verify.py checks the enclosure against the real connectors and tall parts."""
        L, W = self.b['pcb']
        gx, gy = self.g(0, 0)
        out = Manifold.cube([L, W, P['pcb_t']]).translate([gx, gy, self.z_pcb])
        if not parts:
            return out
        boxes = []
        for (x0, y0, z0, x1, y1, z1, *_) in self.b.get('parts', []):
            gx0, gy0 = self.g(x0, y0)
            boxes.append(Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([gx0, gy0, self.z_top + z0]))
        so = self.b.get('standoffs')
        if so:
            for (x, y) in so['at']:
                cx, cy = self.g(x, y)
                boxes.append(prism(hexagon(cx, cy, so['hex'] / math.sqrt(3), 0), self.z_pcb - so['length'], self.z_pcb))
                boxes.append(prism(CrossSection.circle(so.get('top_head_d', 5.6) / 2, 24).translate([cx, cy]), self.z_top, self.z_top + so.get('top_head_h', 2.4)))
        return Manifold.batch_boolean([out] + boxes, m3.OpType.Add) if boxes else out


# ---------------------------------------------------------------- export
def to_stl(man, path):
    mesh = man.to_mesh()
    V = np.asarray(mesh.vert_properties)[:, :3]
    T = np.asarray(mesh.tri_verts)
    import trimesh
    trimesh.Trimesh(V, T, process=False).export(path)


def write_3mf(objects, path):
    """objects: list of (name, [(part_name, Manifold), ...], (tx, ty)) -> one 3MF, each object = parts."""
    import zipfile
    res, items, oid = [], [], 1
    for name, parts, (tx, ty) in objects:
        comp_ids = []
        for pname, man in parts:
            mesh = man.to_mesh()
            V = np.asarray(mesh.vert_properties)[:, :3]
            T = np.asarray(mesh.tri_verts)
            vs = ''.join(f'<vertex x="{x:.4f}" y="{y:.4f}" z="{z:.4f}"/>' for x, y, z in V)
            ts = ''.join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in T)
            res.append(f'<object id="{oid}" name="{pname}" type="model"><mesh><vertices>{vs}</vertices>'
                       f'<triangles>{ts}</triangles></mesh></object>')
            comp_ids.append(oid); oid += 1
        if len(comp_ids) == 1:
            items.append(f'<item objectid="{comp_ids[0]}" transform="1 0 0 0 1 0 0 0 1 {tx:.3f} {ty:.3f} 0"/>')
        else:
            comps = ''.join(f'<component objectid="{c}"/>' for c in comp_ids)
            res.append(f'<object id="{oid}" name="{name}" type="model"><components>{comps}</components></object>')
            items.append(f'<item objectid="{oid}" transform="1 0 0 0 1 0 0 0 1 {tx:.3f} {ty:.3f} 0"/>'); oid += 1
    model = ('<?xml version="1.0" encoding="UTF-8"?>'
             '<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
             '<metadata name="Application">raven-lab enclosure generator</metadata>'
             '<resources>' + ''.join(res) + '</resources><build>' + ''.join(items) + '</build></model>')
    ct = ('<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
          '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
          '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
    rels = ('<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
    def entry(name):                     # fixed timestamp -> identical bytes for identical models (clean git diffs)
        return zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr(entry('[Content_Types].xml'), ct, zipfile.ZIP_DEFLATED)
        z.writestr(entry('_rels/.rels'), rels, zipfile.ZIP_DEFLATED)
        z.writestr(entry('3D/3dmodel.model'), model, zipfile.ZIP_DEFLATED)


def print_orient(man, flip=False):
    """Move part to print orientation: optionally upside-down, min corner at origin."""
    if flip:
        man = man.rotate([180, 0, 0])
    (x0, y0, z0, x1, y1, z1) = man.bounding_box()
    return man.translate([-x0, -y0, -z0])
