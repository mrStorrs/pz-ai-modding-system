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


def _turn(p, c, tilt, axis):
    """Rotate p about centre c by `tilt` radians around the X (axis 0) or Y axis."""
    if not tilt:
        return p
    d = [p[i] - c[i] for i in range(3)]
    cs, sn = math.cos(tilt), math.sin(tilt)
    if axis == 0:
        d = [d[0], d[1] * cs - d[2] * sn, d[1] * sn + d[2] * cs]
    else:
        d = [d[0] * cs + d[2] * sn, d[1], -d[0] * sn + d[2] * cs]
    return tuple(c[i] + d[i] for i in range(3))


def tyre(m, c, outer, inner, width, part, role, sides=14, tilt=0.0, axis=0):
    """Tyre lying flat (axis up), optionally tilted: tread, sidewalls, bore."""
    x, y, z = c
    ang = [math.tau * (i + 0.5) / sides for i in range(sides)]
    def ring(r, h):
        return [_turn((x + r * math.cos(a), y + r * math.sin(a), h), c, tilt, axis)
                for a in ang]
    lo_o, hi_o = ring(outer, z - width / 2), ring(outer, z + width / 2)
    lo_i, hi_i = ring(inner, z - width / 2), ring(inner, z + width / 2)
    up = _turn((x, y, z + 1), c, tilt, axis)
    up = _sub(up, c)
    for i in range(sides):
        j = (i + 1) % sides
        out = _sub(_turn((x + math.cos(ang[i]), y + math.sin(ang[i]), z), c, tilt, axis), c)
        m.quad([lo_o[i], lo_o[j], hi_o[j], hi_o[i]], part, role, None, out)
        m.quad([lo_i[j], lo_i[i], hi_i[i], hi_i[j]], part, role, None, tuple(-v for v in out))
        m.quad([hi_o[i], hi_o[j], hi_i[j], hi_i[i]], part, role, None, up)
        m.quad([lo_o[j], lo_o[i], lo_i[i], lo_i[j]], part, role, None, tuple(-v for v in up))


def bottle(m, x, y, z, r, h, part, role, cap_role=None, sides=8):
    """Bottle: body, shoulder taper, neck and cap."""
    body = h * 0.62
    m.cylinder((x, y, z), (x, y, z + body), r, part, role, sides=sides)
    shoulder = h * 0.14
    ang = [math.tau * (i + 0.5) / sides for i in range(sides)]
    lo = [(x + r * math.cos(a), y + r * math.sin(a), z + body) for a in ang]
    hi = [(x + r * 0.38 * math.cos(a), y + r * 0.38 * math.sin(a), z + body + shoulder)
          for a in ang]
    for i in range(sides):
        j = (i + 1) % sides
        m.quad([lo[i], lo[j], hi[j], hi[i]], part, role, None,
               (math.cos(ang[i]), math.sin(ang[i]), 0.5))
    m.cylinder((x, y, z + body + shoulder), (x, y, z + h * 0.94), r * 0.38, part, role,
               sides=sides)
    m.cylinder((x, y, z + h * 0.94), (x, y, z + h), r * 0.42, part, cap_role or role,
               sides=sides)


def source_colour(image, values, pts, fallback=(128, 128, 128)):
    """Median sprite colour inside a face's projected outline."""
    from PIL import ImageDraw

    from source_fit import project

    canvas = source_canvas(values, image)
    mask = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(mask).polygon([project(p, values) for p in pts], fill=255)
    sel = (np.asarray(mask) > 0) & (canvas[..., 3] >= 200)
    if sel.sum() < 2:
        return tuple(fallback)
    return tuple(int(v) for v in np.median(canvas[sel][:, :3], axis=0))


def assemble(model, roles, planes, prefix, boxes=None):
    """Mesh from a Model: planar UVs for rectified roles, box projection for
    hidden panels and bounds UVs for the rest.

    `boxes` maps a hidden role to (bounds, {axis: key}) where bounds are the
    part's ((x0, x1), (y0, y1), (z0, z1)) and axis 0/1/2 picks the texture for
    X-, Y- and Z-facing panels (u runs across, v down the height or along Y).
    """
    from model_geometry import Mesh

    boxes = boxes or {}
    planar = {roles[k]: planes[k] for k in planes if k in roles}
    mesh = Mesh()
    for pts, part, role, _ in model.faces:
        if role in boxes:
            (bx, by, bz), keys = boxes[role]
            n = _cross(_sub(pts[1], pts[0]), _sub(pts[2], pts[0]))
            axis = max(range(3), key=lambda i: abs(n[i]))
            spans = (bx, by, bz)
            if axis == 2:
                ua, va = 0, 1
            else:
                ua, va = (1 if axis == 0 else 0), 2
            def frac(q, i, flip=False):
                lo, hi = spans[i]
                f = (q[i] - lo) / (hi - lo) if hi > lo else 0.5
                f = min(1.0, max(0.0, f))
                return 1 - f if flip else f
            uv = [(frac(q, ua), frac(q, va, flip=True)) for q in pts]
            mesh.face(pts, prefix + keys[axis], uv)
            continue
        material = roles[role]
        if material in planar:
            uv = [plane_uv(planar[material], q) for q in pts]
        else:
            uv = bounds_uv(pts)
        mesh.face(pts, material, uv)
    return mesh


def make_plane(images, prefix, planes, image, values):
    """plane(key, corners, region, size, coverage, fill) rectifier bound to a pile."""
    from source_fit import rectify

    def plane(key, corners, region, size, coverage=0.5, fill=None):
        if key not in planes:
            images[prefix + key] = rectify(
                image, values, corners, region, *size, min_coverage=coverage,
                nearest=True, fill=fill,
            )
            planes[key] = corners
        return prefix + key

    return plane


def flat_fill(colour, size=(32, 32)):
    return Image.new("RGBA", size, tuple(colour) + (255,))


def holed_face(m, at, s_range, z_range, hole, part, role, reveal_role, back_role,
               normal, depth, plane=None):
    """A flat face with a rectangular opening set back by `depth`.

    `at(s, z, d)` maps face coordinates to world points, `d` measured inward.
    `hole` is (s0, s1, z0, z1) in the same coordinates.
    """
    s0, s1 = s_range
    z0, z1 = z_range
    a, b, za, zb = hole
    for p0, p1, q0, q1 in ((s0, s1, z0, za), (s0, s1, zb, z1), (s0, a, za, zb),
                           (b, s1, za, zb)):
        m.quad([at(p0, q0, 0), at(p1, q0, 0), at(p1, q1, 0), at(p0, q1, 0)], part,
               role, plane, normal)
    d = depth
    m.quad([at(a, za, 0), at(b, za, 0), at(b, za, d), at(a, za, d)], part,
           reveal_role, None, (0, 0, 1))
    m.quad([at(a, zb, 0), at(b, zb, 0), at(b, zb, d), at(a, zb, d)], part,
           reveal_role, None, (0, 0, -1))
    m.quad([at(a, za, 0), at(a, zb, 0), at(a, zb, d), at(a, za, d)], part,
           reveal_role, None, _sub(at(b, za, 0), at(a, za, 0)))
    m.quad([at(b, za, 0), at(b, zb, 0), at(b, zb, d), at(b, za, d)], part,
           reveal_role, None, _sub(at(a, za, 0), at(b, za, 0)))
    m.quad([at(a, za, d), at(b, za, d), at(b, zb, d), at(a, zb, d)], part, back_role,
           plane, normal)


def swatch(canvas, mask, width, height, seed, box=None, tolerance=28):
    """A worn texture for a curved or small part, from its own source pixels.

    Crops the part's pixels (inside `box` = (x0, x1, y0, y1) if given), fills
    pixels outside the mask with the part's median, and reshuffles strips so
    no painted feature lands on a face it does not belong to.
    """
    from PIL import Image

    m = mask & (canvas[..., 3] >= 200)
    if box is not None:
        x0, x1, y0, y1 = box
        sel = np.zeros_like(m)
        sel[y0:y1, x0:x1] = True
        m &= sel
    # Keep the part's body tones: outlines and highlights belong to edges.
    lum = canvas[..., :3].astype(int).mean(axis=2)
    if m.any():
        mid = np.median(lum[m])
        m &= np.abs(lum - mid) <= tolerance
    ys, xs = np.nonzero(m)
    if len(xs) == 0:
        raise ValueError("swatch: empty mask")
    crop = canvas[ys.min():ys.max() + 1, xs.min():xs.max() + 1, :3].copy()
    inside = m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    med = np.median(canvas[m][:, :3], axis=0).astype(crop.dtype)
    crop[~inside] = med
    panel = Image.fromarray(crop.astype(np.uint8)).convert("RGBA")
    return weathered(panel, width, height, seed)


VIEW = (1.0, 1.0, 64 / 78.383666)   # toward the viewer: projects to one screen point


def view_plane(centre, half_w, half_h):
    """Corners of a plane square to the sprite's view, centred on `centre`.

    plane_uv projects a point orthogonally onto it, which for this
    orientation is the sprite's own projection: rectify it once and give it
    to every face that faces the viewer, and each reads the pixels it covers.
    half_w and half_h are world units (about 90 sprite pixels each).
    """
    d = _norm(VIEW)
    ex = _norm((1, -1, 0))
    ey = _norm(_cross(ex, d))
    if ey[2] < 0:
        ey = tuple(-v for v in ey)
    pt = lambda u, v: tuple(centre[i] + ex[i] * u + ey[i] * v for i in range(3))
    return [pt(-half_w, -half_h), pt(half_w, -half_h), pt(half_w, half_h),
            pt(-half_w, half_h)]


def faces_viewer(pts):
    n = _cross(_sub(pts[1], pts[0]), _sub(pts[2], pts[0]))
    return sum(n[i] * VIEW[i] for i in range(3)) > 1e-9


def view_roles(m, start, role, hidden_role):
    """Give faces added since `start` `role` where they face the viewer and
    `hidden_role` where they face away."""
    for k in range(start, len(m.faces)):
        pts, part, _, plane = m.faces[k]
        m.faces[k] = (pts, part, role if faces_viewer(pts) else hidden_role, plane)
