"""Filing-cabinet junk pile (DylansJunkstacks01_45) built from real parts.

A three-drawer steel filing cabinet with drawers on its east face, a dark green
equipment case on top carrying two cartons and a jar, and a yellow tripod work
light standing beside it. Dimensions are world-space tile units (origin at the
tile centre, Z up) fitted with source_fit against the sprite's part masks.
Visible faces receive rectified source finishes; hidden faces receive the
matching plain finish of the same material instead of stretched front art.
"""

import math

import numpy as np
from PIL import Image

from source_fit import project, rectify, source_canvas

NAME = "DylansJunkstacks01_45"

P = {
    # cabinet carcass
    "cx0": -0.4925,
    "cx1": 0.204,
    "cy0": -0.035,
    "cy1": 0.421,
    "ch": 1.225,
    "lip": 0.04,
    # equipment case on the cabinet top
    "kx0": -0.3775,
    "kx1": 0.1125,
    "ky0": -0.055,
    "ky1": 0.2575,
    "kh": 0.3,
    # cartons on the case
    "ax": -0.1475,
    "ay": 0.1,
    "aw": 0.1425,
    "ad": 0.1338,
    "ah": 0.15,
    "bx": -0.15,
    "by": 0.12,
    "bw": 0.125,
    "bd": 0.15,
    "bh": 0.115,
    # jar on the case
    "jx": -0.33,
    "jy": 0.12,
    "jr": 0.035,
    "jh": 0.085,
    # tripod work light (angles in radians)
    "tx": 0.2,
    "ty": -0.2137,
    "tr": 0.24,
    "ta": 1.7291,
    "tb": 0.0,
    "tc": -0.5336,
    "thub": 0.34,
    "ttop": 1.08,
}

DRAWERS = 3
CANVAS = [0, 0, 125, 246, 3, 0, 128, 256]


# ----------------------------------------------------------------- geometry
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


def build(p=P):
    m = Model()
    # Cabinet carcass: the drawer face is recessed 0.012 behind the drawer fronts.
    x0, x1, y0, y1, h, lip = p["cx0"], p["cx1"], p["cy0"], p["cy1"], p["ch"], p["lip"]
    recess = 0.012
    plain = {"*": "cab_plain", "+y": "cab_side", "+x": "cab_frame"}
    m.box(x0, x1 - recess, y0, y1, 0.035, h - lip, "cabinet", plain)
    # Plinth and top cap overhang slightly, as on the source's lit top edge.
    m.box(x0 + 0.01, x1 - 0.02, y0 + 0.01, y1 - 0.01, 0, 0.035, "cabinet",
          {"*": "cab_dark"})
    m.box(x0 - 0.008, x1 + 0.008, y0 - 0.008, y1 + 0.008, h - lip, h, "cabinet",
          {"*": "cab_plain", "+y": "cab_side", "+x": "cab_drawer", "+z": "cab_top"})
    # Three drawer fronts with pull cups and label frames.
    top_band = 0.07
    span = h - lip - top_band - 0.06
    gap = 0.012
    dh = (span - gap * (DRAWERS - 1)) / DRAWERS
    margin = 0.025
    for k in range(DRAWERS):
        z1 = h - lip - top_band - k * (dh + gap)
        z0 = z1 - dh
        m.box(x1 - recess, x1, y0 + margin, y1 - margin, z0, z1, "cabinet",
              {"*": "cab_edge", "+x": "cab_drawer"})
        # Pull: a horizontal bar on two stand-offs, in the upper third.
        cy = (y0 + y1) / 2
        hz = z1 - dh * 0.34
        m.box(x1, x1 + 0.022, cy - 0.085, cy + 0.085, hz - 0.018, hz, "cabinet",
              {"*": "cab_edge", "+x": "cab_drawer"})
        # Label frame above the pull.
        m.box(x1, x1 + 0.006, cy - 0.06, cy + 0.06, hz + 0.03, hz + 0.075,
              "cabinet", {"*": "cab_edge", "+x": "cab_drawer"})
    # Equipment case: body plus a slightly wider lid band.
    kz = h
    k0, k1, l0, l1, kh = p["kx0"], p["kx1"], p["ky0"], p["ky1"], p["kh"]
    m.box(k0, k1, l0, l1, kz, kz + kh * 0.72, "case",
          {"*": "case_plain", "+y": "case_side", "+x": "case_end"})
    m.box(k0 - 0.008, k1 + 0.008, l0 - 0.008, l1 + 0.008, kz + kh * 0.72,
          kz + kh, "case",
          {"*": "case_plain", "+y": "case_side", "+x": "case_end", "+z": "case_top"})
    # Two latches on the long face and an end handle.
    for t in (0.22, 0.72):
        lx = k0 + (k1 - k0) * t
        m.box(lx - 0.03, lx + 0.03, l1 + 0.008, l1 + 0.02, kz + kh * 0.55,
              kz + kh * 0.85, "case", {"*": "metal", "+y": "case_side"})
    mid = (l0 + l1) / 2
    m.box(k1, k1 + 0.02, mid - 0.07, mid + 0.07, kz + kh * 0.38, kz + kh * 0.5,
          "case", {"*": "case_dark", "+x": "case_end"})
    m.box(k1, k1 + 0.02, mid - 0.07, mid - 0.05, kz + kh * 0.38, kz + kh * 0.62,
          "case", {"*": "case_dark"})
    m.box(k1, k1 + 0.02, mid + 0.05, mid + 0.07, kz + kh * 0.38, kz + kh * 0.62,
          "case", {"*": "case_dark"})
    # Cartons: a larger one on the case, a smaller one stacked on it.
    top = kz + kh
    ax, ay, aw, ad, ah = p["ax"], p["ay"], p["aw"], p["ad"], p["ah"]
    m.box(ax - aw / 2, ax + aw / 2, ay - ad / 2, ay + ad / 2, top, top + ah,
          "carton", {"*": "carton_plain", "+y": "carton_a_y", "+x": "carton_a_x",
                     "+z": "carton_plain"})
    bx, by, bw, bd, bh = p["bx"], p["by"], p["bw"], p["bd"], p["bh"]
    m.box(bx - bw / 2, bx + bw / 2, by - bd / 2, by + bd / 2, top + ah,
          top + ah + bh, "carton",
          {"*": "carton_plain", "+y": "carton_b_y", "+x": "carton_b_x",
           "+z": "carton_b_z"})
    # Jar with a lid.
    jx, jy, jr, jh = p["jx"], p["jy"], p["jr"], p["jh"]
    m.cylinder((jx, jy, top), (jx, jy, top + jh * 0.85), jr, "jar", "jar_body",
               cap_role="jar_body")
    m.cylinder((jx, jy, top + jh * 0.85), (jx, jy, top + jh), jr * 1.02, "jar",
               "jar_lid")
    # Tripod light: three legs from a hub, a pole, a clamp and a lamp head.
    tx, ty, tr, hub, ttop = p["tx"], p["ty"], p["tr"], p["thub"], p["ttop"]
    # Legs are equal length; the source draws them unevenly spread.
    for i, spread in enumerate((0.0, p["tb"], p["tc"])):
        t = p["ta"] + i * math.tau / 3 + spread
        foot = (tx + tr * math.cos(t), ty + tr * math.sin(t), 0.018)
        m.cylinder((tx, ty, hub - 0.02), foot, 0.017, "tripod", "yellow", sides=6)
        m.box(foot[0] - 0.02, foot[0] + 0.02, foot[1] - 0.02, foot[1] + 0.02, 0,
              0.025, "tripod", {"*": "black"})
    m.cylinder((tx, ty, hub - 0.05), (tx, ty, hub + 0.05), 0.028, "tripod", "black")
    # The pole continues below the hub to a small black leg spreader.
    m.cylinder((tx, ty, hub * 0.45), (tx, ty, hub - 0.05), 0.012, "tripod", "yellow",
               sides=8)
    m.cylinder((tx, ty, hub * 0.38), (tx, ty, hub * 0.45), 0.03, "tripod", "black")
    m.cylinder((tx, ty, hub + 0.05), (tx, ty, ttop), 0.016, "tripod", "yellow",
               sides=8)
    m.cylinder((tx, ty, ttop - 0.33), (tx, ty, ttop - 0.29), 0.024, "tripod", "black")
    m.box(tx - 0.035, tx + 0.035, ty - 0.03, ty + 0.03, ttop, ttop + 0.09, "tripod",
          {"*": "black"})
    return m


# ------------------------------------------------------------------ finishes
def classify(canvas):
    """Source part masks: 1 cabinet, 2 case, 3 carton, 5 yellow, 6 black."""
    r, g, b, a = (canvas[..., i].astype(int) for i in range(4))
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    op = a >= 200
    lab = np.zeros(r.shape, int)
    lab[op & (b >= r - 2) & (b >= g - 6) & (mx > 95) & (mx - mn < 70)] = 1
    lab[op & (mx <= 100) & (g >= r - 4) & (g >= b - 4) & (mx > 35)] = 2
    lab[op & (r > g + 8) & (g > b + 10) & (r > 110)] = 3
    lab[op & (r > 150) & (g > 110) & (b < 90) & (r > b + 70)] = 5
    lab[op & (mx < 45) & (lab == 0)] = 6
    lab[op & (lab == 0)] = 7
    return lab


def _median(image, values, mask):
    c = source_canvas(values, image)
    px = c[mask][:, :3]
    if len(px) < 4:
        raise ValueError("Too few source pixels for a finish sample")
    return tuple(int(v) for v in np.median(px, axis=0))


def _flat(images, key, color):
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), tuple(color) + (255,))
    return key


def _plain_from(images, key, visible_key, scale=1.0):
    """Plain finish for faces the sprite never shows.

    The visible face of the same part, blurred until its painted features
    (drawers, latches, print) vanish: it keeps the real tone and wear without
    stretching artwork or inventing new detail.
    """
    if key not in images:
        from PIL import ImageEnhance, ImageFilter

        src = images[visible_key].convert("RGB")
        plain = src.resize((16, 16), Image.Resampling.BOX).resize(
            (32, 32), Image.Resampling.BICUBIC
        )
        plain = plain.filter(ImageFilter.GaussianBlur(3))
        if scale != 1.0:
            plain = ImageEnhance.Brightness(plain).enhance(scale)
        images[key] = plain.convert("RGBA")
    return key


def _weathered(panel, width, height, seed, rows=None):
    """Grime for unseen panels, rebuilt from the same part's visible panel.

    The visible side carries no painted features, only wear: drips, stains and
    the dirty lower band. Full-height vertical strips of it are reshuffled and
    randomly mirrored, so each hidden panel keeps the sprite's dinginess and
    vertical streaking without duplicating the visible face. `rows` takes a
    band of the panel (top fraction, bottom fraction) for panels that are not
    full height.
    """
    rng = np.random.default_rng(seed)
    src = np.asarray(panel.convert("RGB"), float)
    if rows is not None:
        h0 = src.shape[0]
        src = src[int(rows[0] * h0): max(int(rows[0] * h0) + 2, int(rows[1] * h0))]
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


def make(name, values, source, images):
    """Return (Mesh, description) for the salvage builder."""
    from model_geometry import Mesh

    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the filing-cabinet pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    lab = classify(canvas)
    model = build()
    prefix = "salvage_filing_cabinet_"

    # Rectified visible faces: each role maps to the plane that carries it.
    p = P
    planes = {}

    def plane(key, corners, region, size, coverage=0.5, fill=None):
        if key not in planes:
            images[prefix + key] = rectify(
                image, values, corners, region, *size, min_coverage=coverage,
                nearest=True, fill=fill,
            )
            planes[key] = corners
        return prefix + key

    x0, x1, y0, y1, h = p["cx0"], p["cx1"], p["cy0"], p["cy1"], p["ch"]
    cab = lab == 1
    side = plane(
        "cab_side",
        [(x0, y1, 0), (x1, y1, 0), (x1, y1, h), (x0, y1, h)],
        cab,
        (96, 160),
    )
    drawer = plane(
        "cab_drawer",
        [(x1, y1, 0), (x1, y0, 0), (x1, y0, h), (x1, y1, h)],
        cab,
        (64, 160),
    )
    # Hidden cabinet panels, at the visible side's texel density. Their UVs are
    # box-projected over the cabinet bounds, so plinth and cap strips pick up
    # the matching band (the dirty lower edge, the worn top edge).
    side_img = images[side]
    density = side_img.width / (x1 - x0)
    tall = side_img.height
    images[prefix + "cab_far"] = _weathered(side_img, side_img.width, tall, 11)
    images[prefix + "cab_back"] = _weathered(
        side_img, max(16, round((y1 - y0) * density)), tall, 12
    )
    # The top shows only as a lit rim around the case: rectify that rim and
    # fill the covered middle with grime from the panel's upper band.
    top_fill = _weathered(side_img, side_img.width, 64, 13, rows=(0.05, 0.45))
    lift = np.asarray(top_fill.convert("RGB"), float) * 1.12
    top_fill = Image.fromarray(np.clip(lift, 0, 255).astype(np.uint8))
    plane(
        "cab_top",
        [(x0, y0, h), (x1, y0, h), (x1, y1, h), (x0, y1, h)],
        cab,
        (side_img.width, 64),
        coverage=0.05,
        fill=top_fill,
    )
    k0, k1, l0, l1, kh = p["kx0"], p["kx1"], p["ky0"], p["ky1"], p["kh"]
    case = lab == 2
    case_side = plane(
        "case_side",
        [(k0, l1, h), (k1, l1, h), (k1, l1, h + kh), (k0, l1, h + kh)],
        case,
        (80, 40),
    )
    case_end = plane(
        "case_end",
        [(k1, l1, h), (k1, l0, h), (k1, l0, h + kh), (k1, l1, h + kh)],
        case,
        (40, 40),
    )
    top = h + kh
    carton = lab == 3
    faces = {}
    for tag, (cx, cy, w, d, z0, hh) in {
        "a": (p["ax"], p["ay"], p["aw"], p["ad"], top, p["ah"]),
        "b": (p["bx"], p["by"], p["bw"], p["bd"], top + p["ah"], p["bh"]),
    }.items():
        a0, a1, b0, b1 = cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2
        faces["carton_%s_y" % tag] = plane(
            "carton_%s_y" % tag,
            [(a0, b1, z0), (a1, b1, z0), (a1, b1, z0 + hh), (a0, b1, z0 + hh)],
            carton, (32, 24))
        faces["carton_%s_x" % tag] = plane(
            "carton_%s_x" % tag,
            [(a1, b1, z0), (a1, b0, z0), (a1, b0, z0 + hh), (a1, b1, z0 + hh)],
            carton, (24, 24))
        if tag == "b":
            faces["carton_b_z"] = plane(
                "carton_b_z",
                [(a0, b1, z0 + hh), (a1, b1, z0 + hh), (a1, b0, z0 + hh),
                 (a0, b0, z0 + hh)],
                carton, (32, 24))

    def visible(mask):
        return mask & (canvas[..., 3] >= 200)

    cab_color = _median(image, values, visible(cab))
    case_color = _median(image, values, visible(case))
    carton_color = _median(image, values, visible(carton))
    yellow = _median(image, values, visible(lab == 5))
    black = _median(image, values, visible(lab == 6))
    roles = {
        "cab_side": side,
        "cab_drawer": drawer,
        "cab_frame": drawer,
        "cab_plain": prefix + "cab_far",
        "cab_top": prefix + "cab_top",
        "cab_dark": _flat(images, prefix + "cab_dark",
                          tuple(int(c * 0.55) for c in cab_color)),
        "cab_edge": _flat(images, prefix + "cab_edge",
                          tuple(int(c * 0.85) for c in cab_color)),
        "case_side": case_side,
        "case_end": case_end,
        # Cartons and the jar hide almost all of the case top in the sprite.
        "case_top": _plain_from(images, prefix + "case_top", case_side, 1.25),
        "case_plain": _plain_from(images, prefix + "case_plain", case_side),
        "case_dark": _flat(images, prefix + "case_dark",
                           tuple(int(c * 0.6) for c in case_color)),
        "metal": _flat(images, prefix + "metal", (150, 152, 150)),
        "carton_plain": _plain_from(images, prefix + "carton_plain",
                                    faces["carton_a_y"]),
        **faces,
        "jar_body": _flat(images, prefix + "jar_body", (150, 142, 70)),
        "jar_lid": _flat(images, prefix + "jar_lid", (110, 112, 104)),
        "yellow": _flat(images, prefix + "yellow", yellow),
        "black": _flat(images, prefix + "black", black),
    }
    planar = {roles[k]: planes[k] for k in planes}

    mesh = Mesh()
    bounds = ((x0, x1), (y0, y1), (0.0, h))
    for pts, part, role, normal in model.faces:
        material = roles[role]
        if role == "cab_plain":
            # Box projection over the cabinet: X-facing panels take the back
            # texture across Y, Y-facing the far-side texture across X.
            n = _cross(_sub(pts[1], pts[0]), _sub(pts[2], pts[0]))
            axis = max(range(3), key=lambda i: abs(n[i]))
            material = prefix + ("cab_back" if axis == 0 else "cab_far")
            across = 1 if axis == 0 else 0
            if axis == 2:
                material, across = prefix + "cab_top", 0
            uv = []
            for q in pts:
                lo, hi = bounds[across]
                u = min(1.0, max(0.0, (q[across] - lo) / (hi - lo)))
                if axis == 2:
                    v = min(1.0, max(0.0, (y1 - q[1]) / (y1 - y0)))
                else:
                    v = min(1.0, max(0.0, 1 - q[2] / h))
                uv.append((u, v))
            mesh.face(pts, material, uv)
            continue
        if material in planar:
            uv = [_plane_uv(planar[material], q) for q in pts]
        else:
            uv = _bounds_uv(pts)
        mesh.face(pts, material, uv)
    return (
        mesh,
        "Steel three-drawer filing cabinet with recessed drawers and pulls, "
        "latched equipment case, stacked cartons and jar, tripod work light",
    )


def _plane_uv(corners, q):
    """UV of point q in the rectified plane spanned by corners (bl, br, tr, tl)."""
    bl, br, _, tl = corners
    ex = [br[i] - bl[i] for i in range(3)]
    ey = [tl[i] - bl[i] for i in range(3)]
    d = [q[i] - bl[i] for i in range(3)]
    u = sum(d[i] * ex[i] for i in range(3)) / sum(v * v for v in ex)
    v = sum(d[i] * ey[i] for i in range(3)) / sum(v * v for v in ey)
    return (min(1.0, max(0.0, u)), min(1.0, max(0.0, 1 - v)))


def _bounds_uv(pts):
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


def labelled(p=P):
    """(points, part) faces for fitting and scoring."""
    return [(pts, part) for pts, part, _, _ in build(p).faces]
