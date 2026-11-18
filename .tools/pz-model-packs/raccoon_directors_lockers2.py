"""Original director's low cabinet, globe and recessed dark desktop tray."""

import math
from collections import deque
from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_rpd4_42"}
PREFIX = "directors_lockers2_"
K = 78.383666
TOP = 0.80


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    m = Mesh()
    parts = []

    def project(p):
        x, y, z = p
        return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z

    def raw(p):
        x, y = project(p)
        x = int(x - values[4])
        y = int(y - values[5])
        return (
            image.getpixel((x, y))
            if 0 <= x < image.width and 0 <= y < image.height
            else (0, 0, 0, 0)
        )

    def color(label, rgb):
        key = PREFIX + label
        if key not in images:
            images[key] = Image.new("RGBA", (4, 4), (*rgb, 255))
        return key

    def recover(label, size, point, shade=1, accept=lambda c, p: True):
        key = PREFIX + label
        if key in images:
            return key
        w, h = size
        seeds = {}
        for j in range(h):
            for i in range(w):
                p = point(i / (w - 1), j / (h - 1))
                c = raw(p)
                if c[3] >= 220 and accept(c, p):
                    seeds[i, j] = tuple(min(255, round(v / shade)) for v in c[:3])
        if not seeds:
            raise ValueError(label)
        queue = deque(seeds)
        while queue:
            x, y = queue.popleft()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = x + dx, y + dy
                if 0 <= q[0] < w and 0 <= q[1] < h and q not in seeds:
                    seeds[q] = seeds[x, y]
                    queue.append(q)
        im = Image.new("RGBA", size)
        for p, c in seeds.items():
            im.putpixel(p, (*c, 255))
        images[key] = im
        return key

    def wood(c, p):
        return c[0] > c[1] * 1.27 and c[1] > c[2] * 1.15

    topkey = recover(
        "original_top",
        (40, 80),
        lambda u, v: (-0.08 + 0.52 * u, -0.58 + 1.08 * v, TOP),
        0.9531089,
        lambda c, p: wood(c, p)
        and not (40 < project(p)[0] < 89 and 145 < project(p)[1] < 182)
        and not (90 < project(p)[0] < 113 and project(p)[1] < 162),
    )
    front = recover(
        "original_broad_panel",
        (72, 64),
        lambda u, v: (0.425, -0.55 + 1.02 * u, 0.735 - 0.605 * v),
        0.755,
        wood,
    )
    end = recover(
        "original_end_panel",
        (32, 64),
        lambda u, v: (-0.045 + 0.47 * u, 0.475, 0.735 - 0.605 * v),
        0.79,
        wood,
    )
    dark = color("hidden_wood", (65, 28, 10))
    edge = color("edge_wood", (101, 48, 17))
    metal = color("oxidized_globe_stand", (79, 76, 62))
    black = color("tray_interior", (30, 29, 23))

    def box(label, x0, x1, y0, y1, z0, z1, keys):
        start = len(m.faces)
        m.box(x0, x1, y0, y1, z0, z1, dark)
        for i in range(start, len(m.faces)):
            ps, k, uv = m.faces[i]
            key = keys.get(i - start, dark) if isinstance(keys, dict) else keys
            m.faces[i] = (
                ps,
                key,
                (
                    [(0, 0), (1, 0), (1, 1), (0, 1)]
                    if i - start == 1
                    else (
                        [(0, 1), (0, 0), (1, 0), (1, 1)]
                        if i - start == 3
                        else [(0, 1), (1, 1), (1, 0), (0, 0)]
                    )
                ),
            )
        parts.append((label, start, len(m.faces)))

    box("top_slab", -0.08, 0.44, -0.58, 0.50, 0.757, TOP, {1: topkey, 3: edge, 5: edge})
    box("bottom", -0.045, 0.425, -0.55, 0.475, 0.105, 0.15, edge)
    # The two visible recessed panels sit inside finite rails and corner posts.
    box("rear", -0.045, -0.015, -0.55, 0.475, 0.14, 0.762, {4: front})
    box("far_end", -0.015, 0.425, -0.55, -0.52, 0.14, 0.762, {2: end})
    box("broad_panel", 0.395, 0.425, -0.52, 0.445, 0.15, 0.737, {5: front})
    box("near_end_panel", -0.015, 0.395, 0.445, 0.475, 0.15, 0.737, {3: end})
    for ix, x in enumerate((-0.045, 0.395)):
        for iy, y in enumerate((-0.55, 0.445)):
            box(
                "corner_leg_" + str(ix) + str(iy),
                x,
                x + 0.03,
                y,
                y + 0.03,
                0,
                0.766,
                {3: end, 5: front, 1: edge},
            )
    for z0, z1 in ((0.12, 0.165), (0.70, 0.76)):
        box(
            "broad_rail_" + str(z0),
            0.423,
            0.438,
            -0.52,
            0.445,
            z0,
            z1,
            {5: front, 1: edge},
        )
        box(
            "end_rail_" + str(z0),
            -0.015,
            0.395,
            0.473,
            0.488,
            z0,
            z1,
            {3: end, 1: edge},
        )
    # Small dark desktop object has a true raised wooden border and inset face.
    x0, x1 = -0.04, 0.285
    y0, y1 = -0.10, 0.33
    traytop = 0.89
    traywood = recover(
        "original_tray_wood",
        (28, 12),
        lambda u, v: (x1, y0 + (y1 - y0) * u, TOP + 0.008 + 0.065 * (1 - v)),
        0.755,
        wood,
    )
    box("tray_base", x0, x1, y0, y1, TOP, 0.835, traywood)
    for label, a, b, c, d in [
        ("left", x0, x0 + 0.027, y0, y1),
        ("right", x1 - 0.027, x1, y0, y1),
        ("back", x0 + 0.027, x1 - 0.027, y0, y0 + 0.028),
        ("front", x0 + 0.027, x1 - 0.027, y1 - 0.028, y1),
    ]:
        box("tray_" + label, a, b, c, d, 0.83, traytop, traywood)
    inset = recover(
        "original_inset",
        (28, 28),
        lambda u, v: (
            x0 + 0.03 + (x1 - x0 - 0.06) * u,
            y0 + 0.03 + (y1 - y0 - 0.06) * v,
            0.845,
        ),
        0.9531089,
        lambda c, p: max(c[:3]) < 115 and max(c[:3]) - min(c[:3]) < 40,
    )
    box(
        "tray_inset",
        x0 + 0.027,
        x1 - 0.027,
        y0 + 0.028,
        y1 - 0.028,
        0.833,
        0.847,
        {1: inset},
    )
    primitive_start = len(m.faces)
    disc = color("round_tray_disc", (63, 60, 46))
    m.frustum(0.115, 0.105, 0.847, 0.111, 0.111, 0.012, disc, 32)
    parts.append(("round_tray_disc", primitive_start, len(m.faces)))
    box(
        "tray_silver_strip",
        x0 - 0.003,
        x0 + 0.012,
        y0,
        y1,
        0.887,
        0.900,
        color("original_silver_strip", (149, 150, 142)),
    )
    # Globe pedestal and spherical globe are actual finite rounded solids.
    cx, cy = 0.20, -0.38

    def primitive(label, fun):
        start = len(m.faces)
        fun()
        parts.append((label, start, len(m.faces)))

    primitive(
        "globe_foot", lambda: m.frustum(cx, cy, TOP, 0.113, 0.052, 0.038, metal, 24)
    )
    foot_end = len(m.faces)
    primitive(
        "globe_stem",
        lambda: m.segment((cx, cy, TOP + 0.03), (cx, cy, 1.018), 0.017, metal, 12),
    )
    metal_end = len(m.faces)
    for fi in range(foot_end - 26, metal_end):
        ps, key, uv = m.faces[fi]
        if key != metal:
            continue
        loX = min(project(p)[0] for p in ps)
        hiX = max(project(p)[0] for p in ps)
        loY = min(project(p)[1] for p in ps)
        hiY = max(project(p)[1] for p in ps)
        # Each cap/side samples only the grey metal footprint, never its surrounding wood.
        valid = []
        for yy in range(int(loY), math.ceil(hiY) + 1):
            for xx in range(int(loX), math.ceil(hiX) + 1):
                ix, iy = xx - values[4], yy - values[5]
                if 0 <= ix < image.width and 0 <= iy < image.height:
                    c = image.getpixel((ix, iy))
                    if (
                        c[3] > 220
                        and max(c[:3]) - min(c[:3]) < 28
                        and 25 < max(c[:3]) < 130
                    ):
                        valid.append(c[:3])
        if valid:
            rgb = tuple(
                round(sum(c[j] for c in valid) / len(valid) / 0.85) for j in range(3)
            )
            m.faces[fi] = (ps, color("stand_face_" + str(fi), rgb), uv)
    # Source-facing globe finish; back hemisphere conservatively repeats only this globe's colors.
    globe = black
    start = len(m.faces)
    m.ellipsoid(cx, cy, 1.157, 0.122, 0.122, 0.143, globe, sides=24, rings=12)
    # Repeat the observed hemisphere around the unobserved rear with a continuous spherical map.
    key = PREFIX + "globe_spherical"
    if key not in images:
        texture = Image.new("RGBA", (96, 48))
        valid = []
        for yy in range(117, 141):
            for xx in range(91, 112):
                if ((xx - 101) / 10.5) ** 2 + ((yy - 128) / 12) ** 2 < 0.88:
                    c = image.getpixel((xx - values[4], yy - values[5]))
                    if c[3] > 220:
                        valid.append((xx, yy, c[:3]))
        for j in range(48):
            lat = math.pi * j / 47
            for i in range(96):
                angle = (i / 95 - 0.5) * math.tau + math.pi / 4
                off = (angle - math.pi / 4 + math.pi) % (math.tau) - math.pi
                if abs(off) > math.pi / 2:
                    off = math.copysign(math.pi - abs(off), off)
                angle = math.pi / 4 + off
                n = (
                    math.sin(lat) * math.cos(angle),
                    math.sin(lat) * math.sin(angle),
                    math.cos(lat),
                )
                p = (cx + 0.122 * n[0], cy + 0.122 * n[1], 1.157 + 0.143 * n[2])
                px, py = project(p)
                c = min(valid, key=lambda q: (q[0] - px) ** 2 + (q[1] - py) ** 2)[2]
                light = 0.65 + 0.35 * max(0, 0.3 * n[0] + 0.4 * n[1] + 0.8660254 * n[2])
                texture.putpixel(
                    (i, j), (*[min(255, round(v / light)) for v in c], 255)
                )
        images[key] = texture
    for fi in range(start, len(m.faces)):
        ps, k, uv = m.faces[fi]
        new = []
        for x, y, z in ps:
            u = ((math.atan2(y - cy, x - cx) - math.pi / 4) / math.tau + 0.5) % 1
            v = math.acos(max(-1, min(1, (z - 1.157) / 0.143))) / math.pi
            new.append((u, v))
        if max(u for u, v in new) - min(u for u, v in new) > 0.5:
            new = [(1 if u < 0.5 else u, v) for u, v in new]
        m.faces[fi] = (ps, key, new)
    parts.append(("globe", start, len(m.faces)))
    m.smooth({metal, PREFIX + "globe_spherical"})
    m.authored_parts = parts
    return (
        m,
        "Original low wooden paneled cabinet with four grounded posts, dark recessed desktop tray and globe on a finite metal pedestal; hidden rear is inferred",
    )
