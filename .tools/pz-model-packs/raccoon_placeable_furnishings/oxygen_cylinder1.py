"""Pair of source-matched green oxygen bottles with brass/black regulators."""

import math
from PIL import Image
from model_geometry import Mesh

OWNER = "RaccoonCityB42"
NAME = "shisan_rpd7_108"
PREFIX = "oxygen_cylinder1_"
CENTERS = ((-0.12, -0.22), (0.23, -0.14))


def _median(image, test, default):
    p = [
        (r, g, b)
        for r, g, b, a in image.convert("RGBA").getdata()
        if a > 100 and test(r, g, b)
    ]
    if not p:
        return default
    return tuple(sorted(q[i] for q in p)[len(p) // 2] for i in range(3))


def _materials(image, images):
    colors = {
        "green": _median(
            image,
            lambda r, g, b: g > r * 1.12 and g > b * 1.05 and g > 25,
            (47, 78, 35),
        ),
        "darkgreen": (
            max(
                8,
                int(
                    _median(
                        image,
                        lambda r, g, b: g > r * 1.12 and g > b * 1.05 and g > 25,
                        (47, 78, 35),
                    )[0]
                    * 0.65
                ),
            ),
            max(
                12,
                int(
                    _median(
                        image,
                        lambda r, g, b: g > r * 1.12 and g > b * 1.05 and g > 25,
                        (47, 78, 35),
                    )[1]
                    * 0.68
                ),
            ),
            max(
                6,
                int(
                    _median(
                        image,
                        lambda r, g, b: g > r * 1.12 and g > b * 1.05 and g > 25,
                        (47, 78, 35),
                    )[2]
                    * 0.72
                ),
            ),
        ),
        "brass": _median(
            image,
            lambda r, g, b: r > g * 1.08 and g > b * 1.2 and r > 90,
            (158, 111, 39),
        ),
        "black": _median(
            image, lambda r, g, b: r < 70 and g < 75 and b < 80, (34, 33, 27)
        ),
        "white": _median(
            image, lambda r, g, b: r > 175 and g > 175 and b > 170, (212, 211, 196)
        ),
        "steel": (105, 110, 104),
    }
    keys = {n: PREFIX + n for n in colors}
    for n, c in colors.items():
        if keys[n] not in images:
            images[keys[n]] = Image.new("RGBA", (8, 8), c + (255,))
    if PREFIX + "wrap0" not in images:
        src = image.convert("RGBA")
        px = src.load()
        w, h = src.size
        for idx, (xlo, xhi, ylo, yhi) in enumerate(
            ((2, min(28, w), 20, min(150, h)), (max(25, w // 2), w, 38, h - 4))
        ):
            tex = Image.new("RGBA", (32, 64))
            out = tex.load()
            rows = []
            for ty in range(64):
                sy = min(h - 1, max(0, round(ylo + (yhi - ylo - 1) * ty / 63)))
                row = [
                    px[x, sy][:3]
                    for x in range(xlo, xhi)
                    if px[x, sy][3] > 80
                    and px[x, sy][1] > px[x, sy][0] * 1.08
                    and px[x, sy][1] > px[x, sy][2] * 1.02
                ]
                if not row:
                    row = [colors["green"]]
                median = tuple(sorted(row)[len(row) // 2][i] for i in range(3))
                rows.append((sy, median))
            for ty, (sy, median) in enumerate(rows):
                for tx in range(32):
                    sx = min(w - 1, max(0, round(xlo + (xhi - xlo - 1) * tx / 31)))
                    r, g, b, a = px[sx, sy]
                    if a <= 80 or g <= r * 1.08 or g <= b * 1.02:
                        sampled = median
                    else:
                        sampled = (r, g, b)
                    color = tuple(
                        round(median[i] * 0.7 + sampled[i] * 0.3) for i in range(3)
                    )
                    out[tx, ty] = (*color, 255)
            images[PREFIX + f"wrap{idx}"] = tex
    return keys


def _lathe(cx, cy, profile, mat, sides=24, wrap=None):
    m = Mesh()
    rows = []
    zmin, zmax = profile[0][0], profile[-1][0]
    for z, r in profile:
        rows.append(
            [
                (
                    cx + r * math.cos(i * math.tau / sides),
                    cy + r * math.sin(i * math.tau / sides),
                    z,
                )
                for i in range(sides)
            ]
        )
    lowuv = [
        (
            0.5 + 0.48 * math.cos(i * math.tau / sides),
            0.5 + 0.48 * math.sin(i * math.tau / sides),
        )
        for i in range(sides)
    ]
    m.face(list(reversed(rows[0])), mat, lowuv[::-1])
    m.face(rows[-1], mat, lowuv)
    for ri, (lo, hi) in enumerate(zip(rows, rows[1:])):
        v0 = (profile[ri][0] - zmin) / max(1e-6, zmax - zmin)
        v1 = (profile[ri + 1][0] - zmin) / max(1e-6, zmax - zmin)
        for i in range(sides):
            j = (i + 1) % sides
            uv = [(i / sides, v0), (j / sides, v0), (j / sides, v1), (i / sides, v1)]
            m.face([lo[i], lo[j], hi[j], hi[i]], wrap or mat, uv)
    return m


def _segment(a, b, r, mat):
    m = Mesh()
    m.segment(a, b, r, mat, sides=8)
    return m


def _bottle(cx, cy, wrap, M, index):
    mesh = Mesh()
    # Closed shouldered steel shell with rounded heel and upper dome.
    profile = [
        (0, 0.125),
        (0.025, 0.15),
        (0.075, 0.17),
        (1.39, 0.17),
        (1.45, 0.164),
        (1.50, 0.14),
        (1.55, 0.105),
        (1.58, 0.065),
        (1.59, 0.045),
    ]
    body = _lathe(cx, cy, profile, M["green"], 32, PREFIX + f"wrap{index}")
    body.smooth({PREFIX + f"wrap{index}"})
    mesh.add(body)
    # Welded collar seats the valve assembly directly onto the bottle neck.
    mesh.add(
        _lathe(
            cx,
            cy,
            [(1.52, 0.075), (1.545, 0.085), (1.61, 0.085), (1.64, 0.068)],
            M["brass"],
            16,
        )
    )
    # Black regulator casing, finite and joined to the brass neck.
    mesh.add(
        _lathe(
            cx,
            cy,
            [(1.62, 0.065), (1.65, 0.072), (1.80, 0.072), (1.83, 0.055)],
            M["black"],
            16,
        )
    )
    # White pressure gauge/knob and brass outlet stem sit on the visible upper face.
    mesh.add(_segment((cx, cy, 1.81), (cx, cy, 1.91), 0.018, M["brass"]))
    gauge = Mesh()
    gauge.ellipsoid(
        cx, cy - 0.035, 1.84, 0.052, 0.022, 0.052, M["white"], sides=12, rings=4
    )
    mesh.add(gauge)
    # Side outlet and handwheel boss project from the regulator body.
    mesh.add(_segment((cx, cy + 0.055, 1.70), (cx, cy + 0.15, 1.70), 0.018, M["brass"]))
    mesh.add(
        _lathe(
            cx, cy + 0.15, [(1.67, 0.025), (1.70, 0.032), (1.73, 0.025)], M["black"], 12
        )
    )
    # small white shutoff knob above each regulator, attached to the stem
    knob = Mesh()
    knob.ellipsoid(cx, cy, 1.935, 0.038, 0.038, 0.028, M["white"], sides=12, rings=4)
    mesh.add(knob)
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name != NAME:
        return None
    M = _materials(image, images)
    mesh = Mesh()
    for i, (cx, cy) in enumerate(CENTERS):
        mesh.add(_bottle(cx, cy, PREFIX + f"wrap{i}", M, i))
    # A rigid manifold strap joins the regulators without obscuring their knobs.
    mesh.add(
        _segment(
            (CENTERS[0][0], CENTERS[0][1], 1.68),
            (CENTERS[1][0], CENTERS[1][1], 1.68),
            0.018,
            M["steel"],
        )
    )
    # Low cross-bracket contacts both bottle heels and provides a stable two-tank rack.
    mesh.add(
        _segment(
            (CENTERS[0][0], CENTERS[0][1], 0.08),
            (CENTERS[1][0], CENTERS[1][1], 0.08),
            0.022,
            M["steel"],
        )
    )
    return (
        mesh,
        "two green oxygen cylinders with rounded shoulders, brass necks, black regulators, white gauges/knobs and a low tie bracket",
    )
