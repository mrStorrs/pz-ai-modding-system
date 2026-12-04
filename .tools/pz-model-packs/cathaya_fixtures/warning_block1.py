"""A-frame warning barricade: two plank trestles, printed front sign, rear board and lamps.

The canonical model faces south (+Y). Its dimensions are fitted to the
cathaya_furniture_01_48 sprite under the fixed 2x tile projection
`screenX=64*(X-Y)+64`, `screenY=224+32*(X+Y)-K*Z`. The east sprite (49) uses the
same assembly turned a quarter turn, with its own sign print rectified from
its own art.
"""

import math
from PIL import Image
from model_geometry import Mesh

OWNER = "Cathaya Valley 2.0 B42 version"
NAMES = {"cathaya_furniture_01_48", "cathaya_furniture_01_49"}
PREFIX = "cathaya_warning_block1_"
K = 78.383666
PACKING = {
    "cathaya_furniture_01_48": [101, 111, 18, 136, 128, 256],
    "cathaya_furniture_01_49": [101, 120, 10, 136, 128, 256],
}

# Canonical south-facing dimensions in tile units (origin at tile centre, Z up).
P = {
    "tx": 0.438,  # trestle plank centre |X|
    "pw": 0.13,  # plank width along X
    "pt": 0.035,  # plank thickness
    "yf": 0.23,  # front leg front face Y at the floor
    "ya": -0.01,  # front leg front face Y at the apex
    "za": 0.77,  # apex height (top of legs)
    "yr": -0.323,  # rear leg rear face Y at the floor
    "sx0": -0.525,  # sign X extent
    "sx1": 0.54,
    "sz0": 0.23,  # sign Z extent
    "sz1": 0.77,
    "st": 0.03,  # sign / rear board thickness
    "bz0": 0.3,  # rear board Z extent
    "bz1": 0.64,
    "lr": 0.048,  # lamp radius
}


def project(p):
    """World point to continuous 128x256 source-canvas coordinates."""
    x, y, z = p
    return 64 * (x - y) + 64, 224 + 32 * (x + y) - K * z


def turn(p, facing):
    """Canonical south model point to the sprite's world facing."""
    x, y, z = p
    if facing == "S":
        return (x, y, z)
    if facing == "E":
        return (y, -x, z)
    raise ValueError("Unexpected warning-block facing")


def _sub(a, b):
    return tuple(a[i] - b[i] for i in range(3))


def _cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _dot(a, b):
    return sum(a[i] * b[i] for i in range(3))


class Parts:
    """Convex solids, each closed and wound outward from its own centroid."""

    def __init__(self):
        self.faces = []  # (points, material, uv, part)

    def solid(self, vertices, loops, material, part, uvs=None):
        centre = tuple(sum(v[i] for v in vertices) / len(vertices) for i in range(3))
        for index, loop in enumerate(loops):
            points = [vertices[i] for i in loop]
            uv = None if uvs is None else uvs.get(index)
            mid = tuple(sum(p[i] for p in points) / len(points) for i in range(3))
            n = _cross(_sub(points[1], points[0]), _sub(points[2], points[0]))
            if _dot(n, _sub(mid, centre)) < 0:
                points = points[::-1]
                uv = None if uv is None else uv[::-1]
            mat = material[index] if isinstance(material, dict) else material
            self.faces.append((points, mat, uv, part))

    def prism(self, bottom, top, material, part, uvs=None):
        """Quadrilateral bottom and top loops in matching order."""
        v = list(bottom) + list(top)
        loops = [(0, 1, 2, 3), (4, 5, 6, 7)] + [
            (i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)
        ]
        self.solid(v, loops, material, part, uvs)

    def cylinder_y(self, x, y0, y1, z, r, material, part, sides=12):
        ring0 = [
            (x + r * math.cos(a), y0, z + r * math.sin(a))
            for a in (i * math.tau / sides for i in range(sides))
        ]
        ring1 = [(p[0], y1, p[2]) for p in ring0]
        v = ring0 + ring1
        loops = [tuple(range(sides)), tuple(range(sides, 2 * sides))] + [
            (i, (i + 1) % sides, sides + (i + 1) % sides, sides + i)
            for i in range(sides)
        ]
        self.solid(v, loops, material, part)


def _front_y(z):
    """Front leg front face Y at height z."""
    return P["yf"] + (P["ya"] - P["yf"]) * z / P["za"]


def _rear_y(z):
    """Rear leg rear face Y at height z; its top meets the front leg's back face."""
    top = P["ya"] - 2 * P["pt"]
    return P["yr"] + (top - P["yr"]) * z / P["za"]


def assembly(sign_material="sign", materials=None):
    """Return Parts for the canonical south-facing barricade.

    The sign front carries `sign_material` with UVs that later receive the
    rectified print; every other surface uses a flat sampled finish.
    """
    m = {
        "leg": "leg",
        "cap": "cap",
        "board": "board",
        "edge": "edge",
        "housing": "housing",
        "lens": "lens",
    }
    if materials:
        m.update(materials)
    parts = Parts()
    pt, pw, za = P["pt"], P["pw"], P["za"]
    for side in (-1, 1):
        x0, x1 = side * P["tx"] - pw / 2, side * P["tx"] + pw / 2
        # Front leg: the sign rests on its sloped front face.
        bottom = [(x0, _front_y(0) - pt, 0), (x1, _front_y(0) - pt, 0)]
        bottom += [(x1, _front_y(0), 0), (x0, _front_y(0), 0)]
        top = [(x0, _front_y(za) - pt, za), (x1, _front_y(za) - pt, za)]
        top += [(x1, _front_y(za), za), (x0, _front_y(za), za)]
        parts.prism(bottom, top, m["leg"], f"front_leg_{side}")
        # Rear leg: leans back and closes against the front leg's back face.
        bottom = [(x0, _rear_y(0), 0), (x1, _rear_y(0), 0)]
        bottom += [(x1, _rear_y(0) + pt, 0), (x0, _rear_y(0) + pt, 0)]
        top = [(x0, _rear_y(za), za), (x1, _rear_y(za), za)]
        top += [(x1, _rear_y(za) + pt, za), (x0, _rear_y(za) + pt, za)]
        parts.prism(bottom, top, m["leg"], f"rear_leg_{side}")
        # Hinge cap over both leg tops (overlaps them slightly so it is supported).
        cy0, cy1 = _rear_y(za) - 0.008, _front_y(za) + 0.008
        cz0, cz1 = za - 0.05, za + 0.025
        cx0, cx1 = x0 - 0.006, x1 + 0.006
        parts.prism(
            [(cx0, cy0, cz0), (cx1, cy0, cz0), (cx1, cy1, cz0), (cx0, cy1, cz0)],
            [(cx0, cy0, cz1), (cx1, cy0, cz1), (cx1, cy1, cz1), (cx0, cy1, cz1)],
            m["cap"],
            f"cap_{side}",
        )
        # Lamp: short stem, black housing on a Y axis, orange lens facing out.
        lx, ly = side * P["tx"], (cy0 + cy1) / 2
        r = P["lr"]
        sz0, sz1 = cz1 - 0.005, cz1 + 0.03
        parts.prism(
            [(lx - 0.018, ly - 0.018, sz0), (lx + 0.018, ly - 0.018, sz0)]
            + [(lx + 0.018, ly + 0.018, sz0), (lx - 0.018, ly + 0.018, sz0)],
            [(lx - 0.018, ly - 0.018, sz1), (lx + 0.018, ly - 0.018, sz1)]
            + [(lx + 0.018, ly + 0.018, sz1), (lx - 0.018, ly + 0.018, sz1)],
            m["housing"],
            f"lamp_stem_{side}",
        )
        lz = sz1 + r - 0.01
        parts.cylinder_y(lx, ly - 0.03, ly + 0.03, lz, r, m["housing"], f"lamp_{side}")
        parts.cylinder_y(
            lx, ly + 0.028, ly + 0.042, lz, r * 0.9, m["lens"], f"lens_{side}"
        )
    # Printed sign on the front legs' sloped faces.
    sx0, sx1, sz0, sz1, st = P["sx0"], P["sx1"], P["sz0"], P["sz1"], P["st"]
    back = [
        (sx0, _front_y(sz0), sz0),
        (sx1, _front_y(sz0), sz0),
        (sx1, _front_y(sz1), sz1),
        (sx0, _front_y(sz1), sz1),
    ]
    normal = (0, 1, (P["yf"] - P["ya"]) / za)
    length = math.sqrt(_dot(normal, normal))
    normal = tuple(v / length for v in normal)
    front = [tuple(p[i] + normal[i] * st for i in range(3)) for p in back]
    # Prism loops: 0 back, 1 front, 2 bottom, 3 right, 4 top, 5 left.
    sign_uv = {1: [(0, 1), (1, 1), (1, 0), (0, 0)]}
    parts.prism(
        back,
        front,
        {0: m["board"], 1: sign_material, 2: m["edge"], 3: m["edge"]}
        | {4: m["edge"], 5: m["edge"]},
        "sign",
        sign_uv,
    )
    # Plain rear board on the rear legs' outer faces.
    bz0, bz1 = P["bz0"], P["bz1"]
    bx = P["tx"] + pw / 2
    inner = [
        (-bx, _rear_y(bz0), bz0),
        (bx, _rear_y(bz0), bz0),
        (bx, _rear_y(bz1), bz1),
        (-bx, _rear_y(bz1), bz1),
    ]
    rn = (0, -1, (P["yr"] - (P["ya"] - 2 * P["pt"])) / -za)
    length = math.sqrt(_dot(rn, rn))
    rn = tuple(v / length for v in rn)
    outer = [tuple(p[i] + rn[i] * st for i in range(3)) for p in inner]
    parts.prism(inner, outer, m["board"], "rear_board")
    return parts


def sign_front_corners():
    """Canonical sign front-face corners: bottom-left, bottom-right, top-right, top-left."""
    for points, material, uv, part in assembly().faces:
        if material == "sign":
            by_uv = {tuple(t): p for p, t in zip(points, uv)}
            return [by_uv[(0, 1)], by_uv[(1, 1)], by_uv[(1, 0)], by_uv[(0, 0)]], uv
    raise ValueError("Sign face missing")


def _sample(image, x, y):
    """Bilinear RGBA sample at continuous image coordinates (pixel i spans [i,i+1])."""
    px = image.load()
    x, y = x - 0.5, y - 0.5
    x0, y0 = math.floor(x), math.floor(y)
    fx, fy = x - x0, y - y0
    total = [0.0] * 4
    weight = 0.0
    for dx, dy, w in (
        (0, 0, (1 - fx) * (1 - fy)),
        (1, 0, fx * (1 - fy)),
        (0, 1, (1 - fx) * fy),
        (1, 1, fx * fy),
    ):
        xi, yi = x0 + dx, y0 + dy
        if 0 <= xi < image.width and 0 <= yi < image.height and w > 0:
            c = px[xi, yi]
            for i in range(4):
                total[i] += c[i] * w
            weight += w
    if weight == 0:
        return (0, 0, 0, 0)
    return tuple(t / weight for t in total)


def _rectified_print(image, values, facing, width=144, height=64):
    """Rectify the visible sign front from the sprite onto its modeled plane."""
    corners, _ = sign_front_corners()
    bl, br, tr, tl = (turn(p, facing) for p in corners)
    out = Image.new("RGBA", (width, height))
    px = out.load()
    # The source sign is the span between the outermost yellow pixels of each
    # row; samples outside it belong to the board, legs or background behind.
    src = image.load()
    spans = {}
    for y in range(image.height):
        row = [
            x
            for x in range(image.width)
            if src[x, y][3] >= 200
            and src[x, y][0] > 170
            and src[x, y][1] > 140
            and src[x, y][2] < 110
        ]
        # Lamp highlights share some rows: keep the largest run (print gaps < 26 px; lamps sit 37+ px away).
        runs = []
        for x in row:
            if runs and x - runs[-1][-1] < 26:
                runs[-1].append(x)
            else:
                runs.append([x])
        run = max(runs, key=len, default=[])
        if len(run) >= 4:
            spans[y] = (run[0], run[-1])
    valid = []
    for j in range(height):
        v = (j + 0.5) / height
        for i in range(width):
            u = (i + 0.5) / width
            top = tuple(tl[k] + (tr[k] - tl[k]) * u for k in range(3))
            bottom = tuple(bl[k] + (br[k] - bl[k]) * u for k in range(3))
            p = tuple(top[k] + (bottom[k] - top[k]) * v for k in range(3))
            sx, sy = project(p)
            ix, iy = sx - values[4], sy - values[5]
            span = spans.get(math.floor(iy))
            inside = span is not None and span[0] + 0.5 <= ix <= span[1] + 0.5
            c = _sample(image, ix, iy)
            if inside and c[3] >= 200:
                px[i, j] = tuple(round(q) for q in c[:3]) + (255,)
                valid.append((i, j))
            else:
                px[i, j] = (0, 0, 0, 0)
    if len(valid) < width * height * 0.75:
        raise ValueError("Sign print rectification lost too much source art")
    # Rounded corners and a slightly shallower source top edge leave a thin
    # margin without print: paint it with the median colour of the print ring
    # bordering it, so the rim reads as one clean sign edge instead of streaks.
    empty = {(i, j) for j in range(height) for i in range(width) if px[i, j][3] == 0}
    ring = [
        px[i, j]
        for i, j in valid
        if any((i + di, j + dj) in empty for di in (-3, 0, 3) for dj in (-3, 0, 3))
    ]
    if empty:
        if not ring:
            raise ValueError("Sign print margin has no bordering print")
        rim = tuple(sorted(c[k] for c in ring)[len(ring) // 2] for k in range(3))
        for i, j in empty:
            px[i, j] = rim + (255,)
    return out


def _flat(images, key, image, predicate, default):
    if key not in images:
        px = [
            p[:3]
            for p in image.convert("RGBA").getdata()
            if p[3] >= 200 and predicate(p[:3])
        ]
        color = (
            tuple(round(sum(p[i] for p in px) / len(px)) for i in range(3))
            if len(px) >= 4
            else default
        )
        images[key] = Image.new("RGBA", (8, 8), color + (255,))
    return key


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or name not in source_art:
        raise ValueError("Exact source art required")
    facing = props.get("Facing")
    if facing not in ("S", "E"):
        raise ValueError("Unexpected warning-block facing")
    if list(values[2:]) != PACKING[name]:
        raise ValueError("Unexpected source packing or canvas scale")
    image = image.convert("RGBA")
    sign_key = PREFIX + "print_" + name
    if sign_key not in images:
        images[sign_key] = _rectified_print(image, values, facing)
    keys = {
        # Galvanised plank faces: the light front faces of the source legs.
        "leg": _flat(
            images,
            PREFIX + "leg",
            image,
            lambda c: max(c) - min(c) < 22 and 165 < sum(c) / 3 < 235,
            (196, 196, 192),
        ),
        "cap": _flat(
            images,
            PREFIX + "cap",
            image,
            lambda c: max(c) - min(c) < 22 and 120 < sum(c) / 3 < 165,
            (142, 140, 136),
        ),
        "board": _flat(
            images,
            PREFIX + "board",
            image,
            lambda c: max(c) - min(c) < 22 and 95 < sum(c) / 3 < 150,
            (124, 122, 118),
        ),
        "edge": _flat(
            images,
            PREFIX + "edge",
            image,
            lambda c: c[0] > 170 and 120 < c[1] < 200 and c[2] < 70 and c[0] > c[1] + 15,
            (205, 160, 30),
        ),
        "housing": _flat(
            images,
            PREFIX + "housing",
            image,
            lambda c: max(c) < 55,
            (30, 28, 26),
        ),
        "lens": _flat(
            images,
            PREFIX + "lens",
            image,
            lambda c: c[0] > 150 and c[0] > c[1] * 1.35 and c[1] > c[2] * 1.2,
            (215, 120, 40),
        ),
    }
    mesh = Mesh()
    for points, material, uv, part in assembly(sign_key, keys).faces:
        mesh.face([turn(p, facing) for p in points], material, uv)
    return (
        mesh,
        "A-frame warning barricade: two plank trestles with hinge caps and amber "
        "lamps, rectified STOP/KEEP OUT sign on the front legs, plain rear board",
    )
