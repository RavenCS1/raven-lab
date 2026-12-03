"""Offscreen renders of Manifold parts (pyrender). Headless: PYOPENGL_PLATFORM=osmesa."""
import os
import numpy as _np
if not hasattr(_np, "infty"): _np.infty = _np.inf
os.environ.setdefault('PYOPENGL_PLATFORM', 'osmesa')
import numpy as np, trimesh, pyrender

def _tm(man):
    m = man.to_mesh()
    return trimesh.Trimesh(np.asarray(m.vert_properties)[:, :3], np.asarray(m.tri_verts), process=False)

def look_at(eye, target, up=(0, 0, 1)):
    eye, target, up = map(np.asarray, (eye, target, up))
    f = target - eye; f = f / np.linalg.norm(f)
    s = np.cross(f, up); s /= np.linalg.norm(s)
    u = np.cross(s, f)
    M = np.eye(4); M[:3, 0] = s; M[:3, 1] = u; M[:3, 2] = -f; M[:3, 3] = eye
    return M

def fit_distance(P, c, view, yfov, aspect, margin=0.9):
    """Smallest camera distance along `view` that keeps all points within `margin` of the frame."""
    if len(P) > 30000:
        P = P[np.random.default_rng(0).choice(len(P), 30000, replace=False)]
    ty, tx = np.tan(yfov / 2) * margin, np.tan(yfov / 2) * aspect * margin

    def fits(d):
        M = np.linalg.inv(look_at(c + d * view, c))
        q = (M[:3, :3] @ P.T).T + M[:3, 3]
        z = -q[:, 2]
        return np.all(z > 1e-6) and np.all(np.abs(q[:, 0]) <= tx * z) and np.all(np.abs(q[:, 1]) <= ty * z)

    R = np.linalg.norm(P.max(0) - P.min(0)) / 2
    lo, hi = R * 0.5, R * 2.0
    while not fits(hi):
        hi *= 1.5
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if fits(mid) else (mid, hi)
    return hi


def render(items, path, elev=30, azim=-60, size=(1400, 1000), dist=1.0, bg=(0.91, 0.90, 0.87), metallic=None, center=None, radius=None):
    """items: list of (Manifold, rgb[, roughness, metallic])."""
    scene = pyrender.Scene(bg_color=list(bg) + [1.0], ambient_light=[0.10, 0.10, 0.11])
    pts = []
    for it in items:
        man, col = it[0], it[1]
        rough = it[2] if len(it) > 2 else 0.6
        metal = it[3] if len(it) > 3 else 0.0
        tm = _tm(man)
        mat = pyrender.MetallicRoughnessMaterial(baseColorFactor=list(col) + [1.0], roughnessFactor=rough, metallicFactor=metal)
        scene.add(pyrender.Mesh.from_trimesh(tm, material=mat, smooth=False))
        pts.append(tm.vertices)
    P = np.vstack(pts); c = (P.min(0) + P.max(0)) / 2; R = np.linalg.norm(P.max(0) - P.min(0)) / 2
    if center is not None: c = np.asarray(center, float)
    e, a = np.radians(elev), np.radians(azim)
    view = np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])
    yfov, aspect = np.radians(28), size[0] / size[1]
    if radius is not None:                      # explicit framing: close-ups are allowed to crop
        R = radius
        d = R * 3.1 * dist
    else:                                       # fit: every vertex inside the frame with a margin
        d = fit_distance(P, c, view, yfov, aspect) * dist
    eye = c + d * view
    cam = pyrender.PerspectiveCamera(yfov=yfov, aspectRatio=aspect)
    scene.add(cam, pose=look_at(eye, c))
    key = look_at(c + np.array([-0.6, -1.0, 1.6]) * R, c)
    fill = look_at(c + np.array([1.2, 0.6, 0.7]) * R, c)
    rim = look_at(c + np.array([0.3, 1.5, 0.5]) * R, c)
    scene.add(pyrender.DirectionalLight(color=[1, 0.97, 0.92], intensity=3.0), pose=key)
    scene.add(pyrender.DirectionalLight(color=[0.8, 0.85, 1.0], intensity=0.9), pose=fill)
    scene.add(pyrender.DirectionalLight(color=[1, 1, 1], intensity=0.8), pose=rim)
    r = pyrender.OffscreenRenderer(*size)
    color, _ = r.render(scene, flags=pyrender.RenderFlags.SHADOWS_DIRECTIONAL)
    r.delete()
    import PIL.Image
    PIL.Image.fromarray(color).save(path)
