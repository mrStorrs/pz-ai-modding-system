"""Shared parts and finishes for fitted, part-built junk-pile models.

See community_filing_cabinet_pile.py for the reference use: build a world-space
Model of named parts, fit it with source_fit, rectify visible faces with
`rectify(..., nearest=True)` and give hidden faces `weathered` finishes.
"""

import math

import numpy as np
from PIL import Image

from source_fit import source_canvas


class Model:
    """Faces with roles: (points, part, role, plane) for later material assignment."""

    def __init__(self):
        self.faces = []

    def quad(self, pts, part, role, plane=None, outward=None):
        pts = list(pts)
        if outward is not None:
            n = _cross(_sub(pts[1], pts[0]), _sub(pts[2], pts[0]))
            if sum(n[i] * outward[i] for i in range(3)) < 0:
                pts = pts[::-1]
        self.faces.append((pts, part, role, plane))

    def box(self, x0, x1, y0, y1, z0, z1, part, roles):
        """Axis box. roles: dict normal->role for '+x','-x','+y','-y','+z','-z'."""
        c = [
            (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
            (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1),
        ]
        # Each loop is ordered bottom-left, bottom-right, top-right, top-left as
        # seen from outside, so UV (0,1),(1,1),(1,0),(0,0) reads upright.
        loops = {
            "+y": (3, 2, 6, 7),
            "+x": (2, 1, 5, 6),
            "-y": (1, 0, 4, 5),
            "-x": (0, 3, 7, 4),
            "+z": (7, 6, 5, 4),
            "-z": (0, 1, 2, 3),
        }
        normals = {
            "+y": (0, 1, 0), "+x": (1, 0, 0), "-y": (0, -1, 0),
            "-x": (-1, 0, 0), "+z": (0, 0, 1), "-z": (0, 0, -1),
        }
        for key, loop in loops.items():
            self.quad(
                [c[i] for i in loop], part, roles.get(key, roles["*"]), key,
                normals[key],
            )

    def cylinder(self, a, b, r, part, role, sides=10, cap_role=None):
        ax = [b[i] - a[i] for i in range(3)]
        length = math.sqrt(sum(v * v for v in ax))
        ax = [v / length for v in ax]
        ref = (1, 0, 0) if abs(ax[0]) < 0.8 else (0, 1, 0)
        u = _norm(_cross(ax, ref))
        v = _cross(ax, u)
        ring = lambda p: [
            tuple(
                p[j] + r * (u[j] * math.cos(t) + v[j] * math.sin(t)) for j in range(3)
            )
            for t in (i * math.tau / sides for i in range(sides))
        ]
        lo, hi = ring(a), ring(b)
        for i in range(sides):
            j = (i + 1) % sides
            mid = [(lo[i][k] + hi[j][k]) / 2 for k in range(3)]
            centre = [(a[k] + b[k]) / 2 for k in range(3)]
            self.quad([lo[i], lo[j], hi[j], hi[i]], part, role, None,
                      _sub(mid, centre))
        self.quad(lo, part, cap_role or role, None, tuple(-v for v in ax))
        self.quad(hi, part, cap_role or role, None, tuple(ax))


def _sub(a, b):
    return tuple(a[i] - b[i] for i in range(3))


def _cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _norm(a):
    n = math.sqrt(sum(v * v for v in a))
    return tuple(v / n for v in a)


def median(image, values, mask):
    c = source_canvas(values, image)
    px = c[mask][:, :3]
    if len(px) < 4:
        raise ValueError("Too few source pixels for a finish sample")
    return tuple(int(v) for v in np.median(px, axis=0))


def flat(images, key, color):
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), tuple(color) + (255,))
    return key


def weathered(panel, width, height, seed, rows=None, cols=None):
    """Grime for unseen panels, rebuilt from the same part's visible panel.

    The visible side carries no painted features, only wear: drips, stains and
    the dirty lower band. Full-height vertical strips of it are reshuffled and
    randomly mirrored, so each hidden panel keeps the sprite's dinginess and
    vertical streaking without duplicating the visible face. `rows` takes a
    band of the panel (top fraction, bottom fraction) for panels that are not
    full height; `cols` (left fraction, right fraction) keeps the strips out of
    painted features such as vents.
    """
    rng = np.random.default_rng(seed)
    src = np.asarray(panel.convert("RGB"), float)
    if rows is not None:
        h0 = src.shape[0]
        src = src[int(rows[0] * h0): max(int(rows[0] * h0) + 2, int(rows[1] * h0))]
    if cols is not None:
        w0 = src.shape[1]
        src = src[:, int(cols[0] * w0): max(int(cols[0] * w0) + 16, int(cols[1] * w0))]
    src = np.asarray(
        Image.fromarray(src.astype(np.uint8)).resize(
            (src.shape[1], height), Image.Resampling.NEAREST
        ),
        float,
    )
    out = np.zeros((height, width, 3))
    weight = np.zeros((height, width, 1))
    x = 0
    while x < width:
        w = int(rng.integers(7, 15))
        s0 = int(rng.integers(0, max(1, src.shape[1] - w)))
        strip = src[:, s0: s0 + w]
        if rng.random() < 0.5:
            strip = strip[:, ::-1]
        # Two-texel feathered seams hide the strip edges.
        ramp = np.ones(strip.shape[1])
        ramp[:2] = (0.5, 0.75)
        ramp[-2:] = (0.75, 0.5)
        span = min(strip.shape[1], width - x)
        out[:, x: x + span] += strip[:, :span] * ramp[:span, None]
        weight[:, x: x + span, 0] += ramp[:span]
        x += span - 2 if span > 4 else span
    return Image.fromarray(
        np.clip(out / np.maximum(weight, 1e-6), 0, 255).astype(np.uint8)
    ).convert("RGBA")


def plane_uv(corners, q):
    """UV of point q in the rectified plane spanned by corners (bl, br, tr, tl)."""
    bl, br, _, tl = corners
    ex = [br[i] - bl[i] for i in range(3)]
    ey = [tl[i] - bl[i] for i in range(3)]
    d = [q[i] - bl[i] for i in range(3)]
    u = sum(d[i] * ex[i] for i in range(3)) / sum(v * v for v in ex)
    v = sum(d[i] * ey[i] for i in range(3)) / sum(v * v for v in ey)
    return (min(1.0, max(0.0, u)), min(1.0, max(0.0, 1 - v)))


def bounds_uv(pts):
    """Spread a plain finish across the face along its two widest axes."""
    spans = [max(q[i] for q in pts) - min(q[i] for q in pts) for i in range(3)]
    a, b = sorted(range(3), key=lambda i: -spans[i])[:2]
    lo = [min(q[i] for q in pts) for i in range(3)]
    return [
        (
            (q[a] - lo[a]) / spans[a] if spans[a] > 1e-9 else 0.5,
            (q[b] - lo[b]) / spans[b] if spans[b] > 1e-9 else 0.5,
        )
        for q in pts
    ]


def traffic_cone(m, x, y, z, height, base, r0, r1, part, role, inner_role, sides=12):
    """Traffic cone: square base plate, hollow tapered body open at the top."""
    plate = 0.022
    m.box(x - base, x + base, y - base, y + base, z, z + plate, part, {"*": role})
    z0, z1 = z + plate, z + height
    ang = [math.tau * (i + 0.5) / sides for i in range(sides)]
    ring = lambda r, h: [(x + r * math.cos(a), y + r * math.sin(a), h) for a in ang]
    lo, hi, inner = ring(r0, z0), ring(r1, z1), ring(r1 * 0.62, z1)
    deep = ring(r1 * 0.62, z1 - 0.09)
    for i in range(sides):
        j = (i + 1) % sides
        out = (math.cos(ang[i]), math.sin(ang[i]), 0.3)
        m.quad([lo[i], lo[j], hi[j], hi[i]], part, role, None, out)
        m.quad([hi[i], hi[j], inner[j], inner[i]], part, role, None, (0, 0, 1))
        m.quad([inner[i], inner[j], deep[j], deep[i]], part, inner_role, None,
               (-math.cos(ang[i]), -math.sin(ang[i]), 0))
    m.quad(deep, part, inner_role, None, (0, 0, 1))
