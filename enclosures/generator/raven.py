"""Low-poly raven emblem: 2D silhouette -> constrained triangulation -> faceted relief mesh."""
import numpy as np, triangle
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
import manifold3d as m3

# --- silhouette (perched raven facing left), units: arbitrary 0..100 box ---
BODY = [
    (4, 70), (10, 74.5), (18, 78.5), (25, 82), (31, 86), (39, 87.5), (46, 85.5),
    (51, 81), (57, 76.5), (66, 73), (76, 67), (85, 58), (92, 47), (97, 37.5),
    (102, 27), (100.5, 20.5), (95.5, 17.5), (89, 22.5), (83, 27.5), (77, 30.5),
    (69.5, 32), (68, 24), (71.5, 19.5), (67.5, 18.5), (64, 22.5), (63, 31.5),
    (61, 31.5), (59.5, 23), (62, 19), (57.5, 18.5), (55.5, 23), (56.5, 33),
    (50, 36.5), (43.5, 42), (38.5, 48.5), (35.5, 53), (31.5, 55.5), (33, 58),
    (28.5, 60.5), (30, 62.5), (25.5, 65), (21, 66.5), (13, 67.5),
]
BRANCH = [(22, 17.5), (104, 21.5), (104.5, 17.5), (84, 15.2), (90, 9.5), (86.5, 9),
          (79, 14.8), (22.5, 13.5)]
EYE_C, EYE_R = (33.5, 78.6), 1.9

# Steiner points that steer the facet layout (anatomy-guided)
STEINER = [
    (14, 71.5), (22, 74), (29, 77.5), (37, 82), (44, 79.5), (40, 73), (33, 70.5),
    (26, 69), (36, 62), (43, 66), (49, 72.5), (55, 68.5), (62, 66.5), (70, 62.5),
    (78, 56.5), (85, 48), (91, 38.5), (96, 28.5), (91, 26.5), (84, 33.5), (76, 38),
    (69, 44), (61, 50), (52, 56), (46, 52), (54, 44), (64, 38), (72, 35.5),
    (45, 46.5), (40, 55), (60, 58), (70, 50), (79, 45),
    (28, 15.6), (36, 16.4), (44, 15.9), (52, 17.0), (60, 16.5), (68, 18.0), (76, 17.4), (84, 18.9), (92, 18.6), (99, 19.9),
    (66.2, 27), (58.6, 27), (85.5, 11.6),
]
# constrained interior edges: beak base + folded-wing outline
CONSTRAINTS = [
    [(25, 82), (26, 69), (21, 66.5)],
    [(49, 72.5), (55, 68.5), (62, 66.5), (70, 62.5), (78, 56.5), (85, 48), (91, 38.5), (96, 28.5)],
    [(49, 72.5), (52, 56), (61, 50), (69, 44), (76, 38), (84, 33.5), (91, 26.5)],
]

def outline():
    body = Polygon(BODY).buffer(0)
    br = Polygon(BRANCH).buffer(0)
    shape = unary_union([body, br]).buffer(0.01, join_style=2).buffer(-0.01, join_style=2).simplify(0.05)
    ex, ey = EYE_C
    eye = Polygon([(ex - 2.6, ey - 0.2), (ex + 1.6, ey + 1.9), (ex + 1.4, ey - 1.7)])  # triangular eye
    return shape.difference(eye), body

def triangulate():
    shape, body = outline()
    verts, segs = [], []
    def add_ring(coords, maxlen=7.0):
        raw = list(coords)[:-1]
        coords = []
        for i, a in enumerate(raw):                  # densify long edges -> nicer facets
            b = raw[(i + 1) % len(raw)]
            k = max(1, int(np.ceil(np.hypot(b[0] - a[0], b[1] - a[1]) / maxlen)))
            coords += [(a[0] + (b[0] - a[0]) * j / k, a[1] + (b[1] - a[1]) * j / k) for j in range(k)]
        base = len(verts)
        verts.extend(coords)
        n = len(coords)
        segs.extend([(base + i, base + (i + 1) % n) for i in range(n)])
    add_ring(shape.exterior.coords)
    holes = []
    for r in shape.interiors:
        add_ring(r.coords); holes.append(Polygon(r).representative_point().coords[0])
    def vid(p):
        for i, v in enumerate(verts):
            if abs(v[0]-p[0]) < 1e-6 and abs(v[1]-p[1]) < 1e-6: return i
        verts.append(p); return len(verts) - 1
    for line in CONSTRAINTS:
        ids = [vid(p) for p in line]
        segs.extend(zip(ids[:-1], ids[1:]))
    for p in STEINER:
        if shape.contains(Point(p)): vid(p)
    pslg = dict(vertices=np.array(verts), segments=np.array(segs))
    if holes: pslg['holes'] = np.array(holes)
    t = triangle.triangulate(pslg, 'p')
    return t['vertices'], t['triangles'], shape, body

WING = Polygon(CONSTRAINTS[1] + CONSTRAINTS[2][::-1][1:-1])

def heights(V, shape, body, h_edge=0.35, h_max=1.9, seed=7):
    rng = np.random.default_rng(seed)
    wing_low = LineString(CONSTRAINTS[2])
    bnd = shape.boundary
    z = np.zeros(len(V))
    for i, (x, y) in enumerate(V):
        d = bnd.distance(Point(x, y))
        if y < 21 and not body.buffer(-0.5).contains(Point(x, y)):   # branch: lower, flatter
            z[i] = h_edge + min(d / 2.0, 1) * 0.55
        elif x < 25 and y > 64:                                       # beak: sharp ridge
            z[i] = h_edge + min(d / 2.2, 1) * (h_max * 0.75)
        else:
            z[i] = h_edge + (h_max - h_edge) * min(d / 9.0, 1) ** 0.7
        p = Point(x, y)
        if WING.buffer(0.05).contains(p):
            z[i] += 0.55 if wing_low.distance(p) < 0.05 else 0.35
        if d > 0.3:
            z[i] += rng.uniform(-0.2, 0.2)
    return z

def relief_mesh(width_mm, h_scale=1.0, base_depth=0.0):
    """Faceted relief, footprint width = width_mm, bottom at z=-base_depth, top surface z>=0."""
    V, T, shape, body = triangulate()
    Z = heights(V, shape, body)
    minx, miny, maxx, maxy = shape.bounds
    s = width_mm / (maxx - minx)
    cx, cy = (minx + maxx) / 2, (miny + maxy) / 2
    P = (V - [cx, cy]) * s
    n = len(P)
    top = np.c_[P, Z * h_scale]
    bot = np.c_[P, np.full(n, -base_depth)]
    verts = np.vstack([top, bot])
    tris = [tuple(t) for t in T]                         # top (CCW from triangle lib)
    tris += [(c + n, b + n, a + n) for a, b, c in T]     # bottom reversed
    # boundary edges -> walls
    from collections import Counter
    ec = Counter()
    for a, b, c in T:
        for e in ((a, b), (b, c), (c, a)):
            ec[tuple(sorted(e))] += 1
    directed = set()
    for a, b, c in T:
        for e in ((a, b), (b, c), (c, a)):
            if ec[tuple(sorted(e))] == 1: directed.add(e)
    for a, b in directed:                                # outward wall quad
        tris += [(b, a, a + n), (b, a + n, b + n)]
    # ensure CCW top
    tris = np.array(tris, dtype=np.uint32)
    mesh = m3.Mesh(vert_properties=np.asarray(verts, np.float32), tri_verts=tris)
    man = m3.Manifold(mesh)
    if man.volume() < 0: raise RuntimeError('inverted')
    return man, shape, s, (cx, cy)

def footprint(width_mm, offset=0.0):
    """2D CrossSection of the raven silhouette scaled to width_mm (for pockets)."""
    shape, _ = outline()
    minx, miny, maxx, maxy = shape.bounds
    s = width_mm / (maxx - minx); cx, cy = (minx + maxx) / 2, (miny + maxy) / 2
    polys = [np.array([((x - cx) * s, (y - cy) * s) for x, y in shape.exterior.coords[:-1]])]
    for r in shape.interiors:
        polys.append(np.array([((x - cx) * s, (y - cy) * s) for x, y in r.coords[:-1]]))
    cs = m3.CrossSection(polys, m3.FillRule.EvenOdd)
    return cs.offset(offset, m3.JoinType.Miter) if offset else cs


# =====================================================================================
# Alternative emblems (style previews). Each: outline, eye hole, facet points,
# constrained edges, relief parameters.
# =====================================================================================
DESIGNS = {}

DESIGNS['flight'] = dict(      # raven in flight, seen from below, head in profile, wedge tail
    body=[(37, 74), (41, 77.5), (45, 80), (49.5, 81.5), (53.5, 80.5), (56, 77), (56, 71), (57, 66),
          (63, 68), (72, 71), (82, 72.5), (91, 72), (97, 69),
          (100, 64.5), (95, 63), (98.5, 58), (93, 57.5), (95.5, 52), (90, 52.5), (91, 46.5), (85.5, 48.5), (85, 43),
          (79, 45.5), (73, 42.5), (67, 44), (62, 41), (58.5, 38),
          (61, 30), (57, 21), (50, 14), (43, 21), (39, 30),
          (41.5, 38), (38, 41), (33, 44), (27, 42.5), (21, 45.5), (15, 43),
          (14.5, 48.5), (9, 46.5), (10, 52.5), (4.5, 52), (7, 57.5), (1.5, 58), (5, 63), (0, 64.5),
          (3, 69), (9, 72), (18, 72.5), (28, 71), (37, 68), (43, 66),
          (44, 69), (42.5, 70.5), (40, 71.5), (38.5, 72.5)],
    extra=[], eye=(49.5, 77.3, 1.1),
    steiner=[(50, 60), (50, 50), (50, 40), (50, 24), (46, 26), (54, 26), (49, 77), (44, 75), (52, 74),
             (66, 56), (76, 58), (86, 60), (92, 64), (70, 50), (80, 52),
             (34, 56), (24, 58), (14, 60), (8, 64), (30, 50), (20, 52)],
    constraints=[[(43, 66), (45, 52), (41.5, 38)], [(57, 66), (55, 52), (58.5, 38)],
                 [(44, 69), (50, 67.5), (56, 71)], [(39, 30), (50, 31), (61, 30)],
                 [(57, 66), (70, 66), (84, 67), (97, 69)], [(43, 66), (30, 66), (16, 67), (3, 69)]],
    h=(0.35, 2.0), dref=7.0)

DESIGNS['head'] = dict(        # raven head in profile: heavy beak, ruffled throat
    body=[(8, 52), (16, 57.5), (26, 62), (34, 66.5), (40, 71.5), (48, 75), (58, 76), (68, 73), (76, 67), (81, 58),
          (86, 47), (92, 36), (97, 26), (100, 16), (93, 13), (88, 18.5), (83, 10.5), (77.5, 17), (71.5, 8.5),
          (66.5, 15.5), (60, 9.5), (58.5, 19), (51.5, 17), (53, 24.5), (45.5, 25), (48, 31.5), (39.5, 33),
          (42, 38.5), (33.5, 40), (30, 44.5), (24, 46), (16, 48.5)],
    extra=[], eye=(47, 62, 2.4),
    steiner=[(18, 55.5), (26, 58.5), (16, 50.2), (24, 49.5), (40, 61), (52, 68), (62, 68), (70, 62), (58, 57),
             (64, 50), (74, 46), (82, 36), (88, 26), (77, 27), (67, 31), (57, 40), (50, 45), (40, 50),
             (62, 22), (72, 20), (85, 20)],
    constraints=[[(8, 52), (18, 52.8), (26, 53.8), (33, 55)], [(34, 66.5), (33, 55), (30, 44.5)],
                 [(76, 67), (71, 60), (64, 48), (56, 34), (51.5, 17)]],
    h=(0.35, 2.2), dref=11.0)

DESIGNS['origami'] = dict(     # minimalist raven from large triangles
    body=[(0, 62), (22, 74), (31, 76), (39, 70), (62, 64), (100, 28), (90, 22), (66, 30), (52, 26),
          (40, 34), (26, 50), (14, 57)],
    extra=[], eye=(27, 68, 1.5),
    steiner=[(24, 62), (44, 52), (66, 44), (84, 32)],
    constraints=[[(22, 74), (24, 62), (26, 50)], [(39, 70), (44, 52), (40, 34)],
                 [(62, 64), (66, 44), (66, 30)], [(66, 44), (84, 32), (100, 28)]],
    h=(0.3, 2.4), dref=0, flat=True)


def _outline_generic(d):
    body = Polygon(d['body']).buffer(0)
    parts = [body] + [Polygon(e).buffer(0) for e in d['extra']]
    shape = unary_union(parts).buffer(0.01, join_style=2).buffer(-0.01, join_style=2).simplify(0.05)
    ex, ey, er = d['eye']
    eye = Polygon([(ex - 1.4 * er, ey - 0.1 * er), (ex + 0.85 * er, ey + er), (ex + 0.75 * er, ey - 0.9 * er)])
    return shape.difference(eye), body


def triangulate_design(name):
    if name == 'perched':
        return triangulate()
    d = DESIGNS[name]
    shape, body = _outline_generic(d)
    verts, segs = [], []
    def add_ring(coords, maxlen=(99 if d.get('flat') else 7.0)):
        raw = list(coords)[:-1]; pts = []
        for i, a in enumerate(raw):
            b = raw[(i + 1) % len(raw)]
            k = max(1, int(np.ceil(np.hypot(b[0] - a[0], b[1] - a[1]) / maxlen)))
            pts += [(a[0] + (b[0] - a[0]) * j / k, a[1] + (b[1] - a[1]) * j / k) for j in range(k)]
        base = len(verts); verts.extend(pts)
        segs.extend([(base + i, base + (i + 1) % len(pts)) for i in range(len(pts))])
    add_ring(shape.exterior.coords)
    holes = []
    for r in shape.interiors:
        add_ring(r.coords); holes.append(Polygon(r).representative_point().coords[0])
    def vid(p):
        for i, v in enumerate(verts):
            if abs(v[0] - p[0]) < 1e-6 and abs(v[1] - p[1]) < 1e-6: return i
        verts.append(p); return len(verts) - 1
    for line in d['constraints']:
        ids = [vid(p) for p in line]
        segs.extend(zip(ids[:-1], ids[1:]))
    for p in d['steiner']:
        if shape.buffer(-0.3).contains(Point(p)): vid(p)
    pslg = dict(vertices=np.array(verts), segments=np.array(segs))
    if holes: pslg['holes'] = np.array(holes)
    t = triangle.triangulate(pslg, 'p')
    return t['vertices'], t['triangles'], shape, body


def heights_design(name, V, shape, body, seed=11):
    if name == 'perched':
        return heights(V, shape, body)
    d = DESIGNS[name]
    h_edge, h_max = d['h']
    rng = np.random.default_rng(seed)
    bnd = shape.boundary
    z = np.zeros(len(V))
    steiner = {tuple(np.round(p, 4)) for p in d['steiner']}
    for i, (x, y) in enumerate(V):
        dist = bnd.distance(Point(x, y))
        if d.get('flat'):          # origami: crisp ridges only at the interior "fold" points
            z[i] = h_max if tuple(np.round((x, y), 4)) in steiner else h_edge
            if dist > 0.3 and z[i] == h_edge: z[i] += 0.9
        else:
            z[i] = h_edge + (h_max - h_edge) * min(dist / d['dref'], 1) ** 0.7
            if dist > 0.3: z[i] += rng.uniform(-0.2, 0.2)
    return z


def relief_mesh_design(name, width_mm, h_scale=1.0, base_depth=0.0):
    if name == 'perched':
        return relief_mesh(width_mm, h_scale, base_depth=base_depth)
    V, T, shape, body = triangulate_design(name)
    Z = heights_design(name, V, shape, body)
    minx, miny, maxx, maxy = shape.bounds
    s = width_mm / (maxx - minx); cx, cy = (minx + maxx) / 2, (miny + maxy) / 2
    P = (V - [cx, cy]) * s; n = len(P)
    verts = np.vstack([np.c_[P, Z * h_scale], np.c_[P, np.full(n, -base_depth)]])
    from collections import Counter
    ec = Counter()
    for a, b, c in T:
        for e in ((a, b), (b, c), (c, a)): ec[tuple(sorted(e))] += 1
    tris = [tuple(t) for t in T] + [(c + n, b + n, a + n) for a, b, c in T]
    for a, b, c in T:
        for e in ((a, b), (b, c), (c, a)):
            if ec[tuple(sorted(e))] == 1:
                tris += [(e[1], e[0], e[0] + n), (e[1], e[0] + n, e[1] + n)]
    man = m3.Manifold(m3.Mesh(vert_properties=np.asarray(verts, np.float32), tri_verts=np.array(tris, np.uint32)))
    if man.volume() <= 0 or man.status() != m3.Error.NoError:
        raise RuntimeError(f'{name}: bad mesh {man.status()}')
    return man, shape, s, (cx, cy)


def preview_2d(name, path):
    import matplotlib; matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.collections import PolyCollection
    V, T, shape, body = triangulate_design(name)
    Z = heights_design(name, V, shape, body)
    L = np.array([-0.45, 0.55, 0.70]); L /= np.linalg.norm(L)
    cols, polys = [], []
    for a, b, c in T:
        p = [np.r_[V[i], Z[i] * 6] for i in (a, b, c)]
        nrm = np.cross(p[1] - p[0], p[2] - p[0]); nrm /= np.linalg.norm(nrm)
        if nrm[2] < 0: nrm = -nrm
        sh = 0.15 + 0.6 * max(0, nrm @ L)
        cols.append((sh * 0.95, sh * 0.75, sh * 0.38)); polys.append(V[[a, b, c]])
    fig, ax = plt.subplots(figsize=(5, 4.2), dpi=120)
    ax.add_collection(PolyCollection(polys, facecolors=cols, edgecolors=cols, linewidths=0.4))
    mnx, mny, mxx, mxy = shape.bounds
    ax.set_xlim(mnx - 4, mxx + 4); ax.set_ylim(mny - 4, mxy + 4); ax.set_aspect('equal'); ax.axis('off')
    fig.patch.set_facecolor('#1c1d22')
    plt.savefig(path, bbox_inches='tight', facecolor=fig.get_facecolor()); plt.close(fig)
    return len(T)


if __name__ == '__main__':
    import matplotlib; matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.collections import PolyCollection
    V, T, shape, body = triangulate()
    Z = heights(V, shape, body)
    L = np.array([-0.45, 0.55, 0.70]); L /= np.linalg.norm(L)
    cols, polys = [], []
    for a, b, c in T:
        p = [np.r_[V[i], Z[i] * 6] for i in (a, b, c)]
        nrm = np.cross(p[1] - p[0], p[2] - p[0]); nrm /= np.linalg.norm(nrm)
        if nrm[2] < 0: nrm = -nrm
        shade = 0.12 + 0.55 * max(0, nrm @ L)
        cols.append((shade * 0.55, shade * 0.6, shade * 0.75)); polys.append(V[[a, b, c]])
    fig, ax = plt.subplots(figsize=(7, 5.5), dpi=130)
    ax.add_collection(PolyCollection(polys, facecolors=cols, edgecolors=cols, linewidths=0.4))
    ax.set_xlim(0, 108); ax.set_ylim(5, 92); ax.set_aspect('equal'); ax.axis('off')
    fig.patch.set_facecolor('#d9d6cf')
    plt.savefig('raven_preview.png', bbox_inches='tight', facecolor=fig.get_facecolor())
    man, *_ = relief_mesh(50)
    print('tris', len(T), 'volume', round(man.volume(), 1), 'genus', man.genus(), 'status', man.status())
