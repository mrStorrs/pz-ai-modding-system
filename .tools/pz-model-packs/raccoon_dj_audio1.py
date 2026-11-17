"""Original tripod-mounted covered PA cabinet with real carry pockets and bracing."""

import math
from collections import deque
from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_bar_120", "shisan_bar_123"}
PREFIX = "dj_audio1_"
POLE = (0.21875, -0.140625)
LOW = 1.05
HIGH = 1.645
RADIUS = 0.31
ANCHORS = {"S": (0, 0), "E": (-0.0546875, 0.0546875)}
X0 = 0.03125
X1 = 0.375
Y0 = -0.21875
HANDLE_Y = (-0.145, -0.06)
HANDLE_Z = (1.32, 1.42)
CAB_SHIFT = {"S": (0, 0), "E": (-0.0078125, 0.0234375)}


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("DJ Audio1 needs both source facings")

    def color(k, rgb):
        k = PREFIX + k
        if k not in images:
            images[k] = Image.new("RGBA", (4, 4), (*rgb, 255))
        return k

    shell = color("shell", (23, 25, 24))
    deep = color("handle_dark", (7, 9, 8))
    grip = color("handle_grip", (24, 25, 22))
    steel = color("stand_steel", (154, 157, 146))
    pole = color("stand_pole", (68, 68, 56))
    brace = color("stand_braces", (100, 101, 88))
    rubber = color("feet", (35, 37, 33))
    collar = color("collars", (197, 200, 186))
    corner = color("corner_protectors", (113, 113, 99))

    def sample(n, x, y):
        v, im = source_art[n]
        ix, iy = int(x - v[4]), int(y - v[5])
        if not (0 <= ix < im.width and 0 <= iy < im.height):
            return (0, 0, 0, 0)
        return im.getpixel((ix, iy))

    def paint(key, width, height, point, n, exclude=None):
        k = PREFIX + key
        if k in images:
            return k
        valid = {}
        for y in range(height):
            for x in range(width):
                p = point(x / (width - 1), y / (height - 1))
                wx, wy, z = p
                if n.endswith("123"):
                    dx, dy = CAB_SHIFT["E"]
                    wx += dx
                    wy += dy
                    wx, wy = wy, -wx
                ax, ay = ANCHORS["E" if n.endswith("123") else "S"]
                wx += ax
                wy += ay
                c = sample(n, 64 + 64 * (wx - wy), 224 + 32 * (wx + wy) - 78.383666 * z)
                if c[3] >= 230 and not (exclude and exclude(p)):
                    valid[x, y] = c[:3]
        if not valid:
            raise ValueError("Missing physical surface paint " + key)
        # Only valid texels projected inside this physical surface seed the fill.
        queue = deque(valid)
        while queue:
            x, y = queue.popleft()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = x + dx, y + dy
                if 0 <= q[0] < width and 0 <= q[1] < height and q not in valid:
                    valid[q] = valid[x, y]
                    queue.append(q)
        out = Image.new("RGBA", (width, height))
        for p, c in valid.items():
            out.putpixel(p, (*c, 255))
        images[k] = out
        return k

    top = paint(
        "original_top",
        40,
        32,
        lambda u, v: (
            X0 + 0.014 + (X1 - X0 - 0.028) * u,
            Y0 + 0.014 + (-Y0 - 0.028) * v,
            HIGH,
        ),
        "shisan_bar_120",
    )
    front = paint(
        "original_grille",
        48,
        96,
        lambda u, v: (
            X0 + 0.014 + (X1 - X0 - 0.028) * u,
            0.008,
            HIGH - 0.025 - v * (HIGH - LOW - 0.05),
        ),
        "shisan_bar_120",
    )
    sidekeys = []
    for x, n, label in [
        (X0, "shisan_bar_123", "left"),
        (X1, "shisan_bar_120", "right"),
    ]:
        sidekeys.append(
            paint(
                "original_" + label,
                32,
                80,
                lambda u, v, x=x: (
                    x,
                    Y0 + 0.026 + (-Y0 - 0.041) * u,
                    HIGH - 0.025 - (HIGH - LOW - 0.05) * v,
                ),
                n,
                lambda p: HANDLE_Y[0] < p[1] < HANDLE_Y[1]
                and HANDLE_Z[0] < p[2] < HANDLE_Z[1],
            )
        )
    m = Mesh()
    parts = []

    def box(x0, x1, y0, y1, z0, z1, key):
        start = len(m.faces)
        m.box(x0, x1, y0, y1, z0, z1, key)
        for i in range(start, len(m.faces)):
            ps, k, uv = m.faces[i]
            m.faces[i] = (ps, k, [(0, 1), (1, 1), (1, 0), (0, 0)])
        parts.append((key, start, len(m.faces)))

    def segment(a, b, r, key, sides=12):
        start = len(m.faces)
        m.segment(a, b, r, key, sides)
        parts.append((key, start, len(m.faces)))

    def slab(z0, z1, key, upperkey):
        start = len(m.faces)
        r = 0.014
        loop = [
            (X0 + r, Y0),
            (X1 - r, Y0),
            (X1, Y0 + r),
            (X1, -r),
            (X1 - r, 0),
            (X0 + r, 0),
            (X0, -r),
            (X0, Y0 + r),
        ]
        m.face([(x, y, z0) for x, y in loop[::-1]], key, [(0.5, 0.5)] * 8)
        m.face(
            [(x, y, z1) for x, y in loop],
            upperkey,
            [((x - X0) / (X1 - X0), (y - Y0) / (-Y0)) for x, y in loop],
        )
        for (x, y), (a, b) in zip(loop, loop[1:] + loop[:1]):
            m.face(
                [(x, y, z0), (a, b, z0), (a, b, z1), (x, y, z1)],
                key,
                [(0, 1), (1, 1), (1, 0), (0, 0)],
            )
        parts.append((key, start, len(m.faces)))

    slab(LOW, LOW + 0.025, shell, shell)
    slab(HIGH - 0.025, HIGH, shell, top)
    # Both observed end walls have actual carry pockets, with inward backing and grips.
    for side in [-1, 1]:
        x0, x1 = (X0, X0 + 0.026) if side < 0 else (X1 - 0.026, X1)
        sidekey = sidekeys[0 if side < 0 else 1]
        for y0, y1, z0, z1 in [
            (-0.015, 0, LOW + 0.025, HIGH - 0.025),
            (Y0 + 0.026, -0.015, LOW + 0.025, HANDLE_Z[0]),
            (Y0 + 0.026, -0.015, HANDLE_Z[1], HIGH - 0.025),
            (Y0 + 0.026, HANDLE_Y[0], HANDLE_Z[0], HANDLE_Z[1]),
            (HANDLE_Y[1], -0.015, HANDLE_Z[0], HANDLE_Z[1]),
        ]:
            start = len(m.faces)
            box(x0, x1, y0, y1, z0, z1, shell)
            for i in range(start, len(m.faces)):
                ps, k, uv = m.faces[i]
                if all(abs(p[0] - (x0 if side < 0 else x1)) < 1e-8 for p in ps):
                    m.faces[i] = (
                        ps,
                        sidekey,
                        [
                            (
                                max(0, min(1, (y - Y0 - 0.026) / (-Y0 - 0.041))),
                                (HIGH - 0.025 - z) / (HIGH - LOW - 0.05),
                            )
                            for x, y, z in ps
                        ],
                    )
        outer = X0 if side < 0 else X1
        back = outer - side * 0.033
        box(
            min(back, back - side * 0.006),
            max(back, back - side * 0.006),
            HANDLE_Y[0],
            HANDLE_Y[1],
            HANDLE_Z[0],
            HANDLE_Z[1],
            deep,
        )
        gx = outer - side * 0.015
        segment((gx, -0.1025, 1.335), (gx, -0.1025, 1.405), 0.007, grip)
        for z in [1.335, 1.405]:
            segment((back, -0.1025, z), (gx, -0.1025, z), 0.006, grip, 8)
    box(X0, X1, Y0, Y0 + 0.026, LOW + 0.025, HIGH - 0.025, shell)
    # Finite curved grille keeps the source's covered front and original tiny marks.
    start = len(m.faces)
    left, right = X0 + 0.014, X1 - 0.014
    center = (left + right) / 2
    ring = [
        (left, -0.012),
        (right, -0.012),
        (right, 0),
        (right - 0.045, 0.006),
        (center, 0.013),
        (left + 0.045, 0.006),
        (left, 0),
    ]
    m.face(
        [(x, y, LOW + 0.025) for x, y in ring[::-1]], shell, [(0.5, 0.5)] * len(ring)
    )
    m.face([(x, y, HIGH - 0.025) for x, y in ring], shell, [(0.5, 0.5)] * len(ring))
    for (x, y), (a, b) in zip(ring, ring[1:] + ring[:1]):
        ps = [
            (x, y, LOW + 0.025),
            (a, b, LOW + 0.025),
            (a, b, HIGH - 0.025),
            (x, y, HIGH - 0.025),
        ]
        visible = y >= 0 and b >= 0
        m.face(
            ps,
            front if visible else shell,
            (
                [
                    (
                        (p[0] - left) / (right - left),
                        (HIGH - 0.025 - p[2]) / (HIGH - LOW - 0.05),
                    )
                    for p in ps
                ]
                if visible
                else [(0, 1), (1, 1), (1, 0), (0, 0)]
            ),
        )
    parts.append(("curved_grille", start, len(m.faces)))
    for x in [X0 + 0.008, X1 - 0.038]:
        box(x, x + 0.03, -0.008, 0.016, HIGH - 0.040, HIGH - 0.013, corner)
    body_dx, body_dy = CAB_SHIFT[props["Facing"]]
    for i, (ps, key, uv) in enumerate(m.faces):
        m.faces[i] = ([(x + body_dx, y + body_dy, z) for x, y, z in ps], key, uv)
    cx, cy = POLE
    # The inset socket and telescoping mast are physically joined to the speaker bottom.
    segment((cx, cy, LOW - 0.025), (cx, cy, LOW + 0.008), 0.020, shell)
    segment((cx, cy, 0.10), (cx, cy, 0.64), 0.009, pole)
    segment((cx, cy, 0.630), (cx, cy, LOW - 0.012), 0.0075, pole)
    for z, r, h in [(0.10, 0.022, 0.022), (0.33, 0.024, 0.027), (0.64, 0.023, 0.025)]:
        segment((cx, cy, z - h / 2), (cx, cy, z + h / 2), r, collar)
    # Short wing screws correspond to the light clamp silhouettes, without invented controls.
    for z in [0.33, 0.64]:
        segment((cx - 0.032, cy, z), (cx + 0.008, cy, z), 0.007, steel, 8)
        start = len(m.faces)
        x0, x1, y0, y1 = cx - 0.060, cx - 0.025, cy - 0.016, cy + 0.025
        r = 0.008
        outline = [
            (x0 + r, y0),
            (x1 - r, y0),
            (x1, y0 + r),
            (x1, y1 - r),
            (x1 - r, y1),
            (x0 + r, y1),
            (x0, y1 - r),
            (x0, y0 + r),
        ]
        m.face([(x, y, z - 0.024) for x, y in outline[::-1]], collar, [(0.5, 0.5)] * 8)
        m.face([(x, y, z + 0.024) for x, y in outline], collar, [(0.5, 0.5)] * 8)
        for (x, y), (a, b) in zip(outline, outline[1:] + outline[:1]):
            m.face(
                [
                    (x, y, z - 0.024),
                    (a, b, z - 0.024),
                    (a, b, z + 0.024),
                    (x, y, z + 0.024),
                ],
                collar,
                [(0.5, 0.5)] * 4,
            )
        parts.append(("beveled_clamp", start, len(m.faces)))
    for degrees in [105, 225, 345]:
        a = math.radians(degrees)
        dx, dy = math.cos(a) * RADIUS, math.sin(a) * RADIUS
        foot = (cx + dx, cy + dy, 0.018)
        segment((cx, cy, 0.33), foot, 0.009, steel)
        segment(
            (cx, cy, 0.10),
            (cx + dx * 0.74, cy + dy * 0.74, 0.33 + (0.018 - 0.33) * 0.74),
            0.005,
            brace,
            8,
        )
        box(
            foot[0] - 0.016,
            foot[0] + 0.016,
            foot[1] - 0.014,
            foot[1] + 0.014,
            0,
            0.023,
            rubber,
        )
    m.smooth({steel, pole, collar, brace, grip})
    ax, ay = ANCHORS[props["Facing"]]
    out = m.transformed(270 if props["Facing"] == "E" else 0, dx=ax, dy=ay)
    out.authored_parts = parts
    return (
        out,
        "Original covered PA loudspeaker on telescoping tripod; curved marked grille, finite recessed side handles, source black cabinet, three grounded legs and bracing",
    )
