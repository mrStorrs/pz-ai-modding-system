"""Source-fitted garden supply and planted arrangements for Estate 39."""

import math
import random
from PIL import Image

from model_geometry import Mesh

OWNER = "Estate 39"
NAMES = {f"robin_garden02_{i}" for i in (23, 29, 30, 31, 38, 39, 40)}
PREFIX = "estate_garden_floriculture2_"
K = 78.383666
CAMERA = (1.0, 1.0, K / 64)
LENGTH = math.sqrt(sum(v * v for v in CAMERA))
CAMERA = tuple(v / LENGTH for v in CAMERA)
TAU = math.tau


def median(samples, default):
    if not samples:
        return default
    return tuple(sorted(p[c] for p in samples)[len(samples) // 2] for c in range(3))


def sampled_palette(image):
    pixels = [p[:3] for p in image.getdata() if p[3] >= 200]
    groups = {
        k: []
        for k in (
            "wood",
            "tan",
            "terracotta",
            "paper",
            "soil",
            "leaf",
            "pink",
            "orange",
            "white",
            "gray",
            "dark",
        )
    }
    for r, g, b in pixels:
        if max(r, g, b) < 90:
            groups["dark"].append((r, g, b))
        if r > g * 1.12 and g > b * 1.04 and 55 < r < 205:
            groups["wood"].append((r, g, b))
        if r > g * 1.12 and g > b * 1.12 and 70 < r < 205:
            groups["tan"].append((r, g, b))
            groups["terracotta"].append((r, g, b))
        if max(r, g, b) < 130 and r >= g >= b:
            groups["soil"].append((r, g, b))
        if g > r * 1.08 and g > b * 0.84 and g > 55:
            groups["leaf"].append((r, g, b))
        if r > 120 and b > 80 and r > g * 1.13 and b > g * 1.10:
            groups["pink"].append((r, g, b))
        if r > 148 and r > g * 1.30 and g > b * 1.15:
            groups["orange"].append((r, g, b))
        if min(r, g, b) > 170 and max(r, g, b) - min(r, g, b) < 60:
            groups["white"].append((r, g, b))
            groups["paper"].append((r, g, b))
        if max(r, g, b) > 110 and max(r, g, b) - min(r, g, b) < 40:
            groups["gray"].append((r, g, b))
    return {
        "wood": median(groups["wood"], (125, 87, 49)),
        "tan": median(groups["tan"], (173, 132, 79)),
        "terracotta": median(groups["terracotta"], (142, 82, 51)),
        "paper": median(groups["paper"], (194, 178, 142)),
        "soil": median(groups["soil"], (62, 48, 31)),
        "leaf": median(groups["leaf"], (76, 111, 48)),
        "pink": median(groups["pink"], (157, 91, 139)),
        "orange": median(groups["orange"], (202, 115, 64)),
        "white": median(groups["white"], (201, 198, 183)),
        "gray": median(groups["gray"], (131, 131, 125)),
        "dark": median(groups["dark"], (48, 45, 40)),
    }


def palette_image(rgb, kind):
    image = Image.new("RGBA", (32, 32))
    for y in range(32):
        for x in range(32):
            if kind == "pine":
                grain = 4*math.sin(y*1.4 + 0.6*math.sin(x*0.2)) - (14 if y%11==0 else 0)
            elif kind == "charcoal":
                grain = 1.7*math.sin(x*0.4+y*0.6) + ((x*7+y*13)%5)-2
            elif kind == "wood":
                grain = 5 * math.sin(x * 2.2 + math.sin(y * 0.08)) + (
                    8 if x % 8 == 0 else 0
                )
            elif kind == "leaf":
                grain = 4 * math.sin(x * 0.9 + y * 0.7)
            else:
                grain = ((x * 11 + y * 17) % 5) - 2
            image.putpixel(
                (x, y),
                tuple(max(0, min(255, round(c + grain))) for c in rgb) + (255,),
            )
    return image


def world(px, py, z, values):
    u = values[4] + px
    v = values[5] + py
    difference = (u - 64) / 64
    total = (v - 224 + K * z) / 32
    return ((total + difference) / 2, (total - difference) / 2, z)


def source_uv(point, values, image):
    x, y, z = point
    u = 64 * (x - y) + 64 - values[4]
    v = 224 + 32 * (x + y) - K * z - values[5]
    return (
        min(1.0, max(0.0, u / max(1, image.width - 1))),
        min(1.0, max(0.0, v / max(1, image.height - 1))),
    )


def normal(points):
    a = [points[1][i] - points[0][i] for i in range(3)]
    b = [points[2][i] - points[0][i] for i in range(3)]
    n = (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )
    length = math.sqrt(sum(v * v for v in n))
    if length < 1e-12:
        raise ValueError("degenerate component face")
    return tuple(v / length for v in n)


class Builder:
    def __init__(self, name, values, image, images, palette):
        self.name = name
        du, dv = {
            "robin_garden02_29": (-4, 2),
            "robin_garden02_30": (-5, 2),
            "robin_garden02_31": (0, 2),
            "robin_garden02_38": (0, 5),
            "robin_garden02_39": (-1, 5),
            "robin_garden02_40": (2, 4),
        }.get(name, (0, 0))
        self.values = list(values)
        self.values[4] += du
        self.values[5] += dv
        self.image = image
        self.images = images
        self.palette = palette
        for key, rgb in palette.items():
            material = PREFIX + name + "_" + key
            self.images.setdefault(material, palette_image(rgb, key))
        self.mesh = Mesh()

    def key(self, kind):
        return PREFIX + self.name + "_" + kind

    def fitted_finish(self, kind):
        key = self.key(kind + "_fitted")
        if key in self.images:
            return key
        base = self.palette[kind]
        finish = Image.new("RGBA", self.image.size)
        pixels = []
        for r, g, b, a in self.image.getdata():
            rgb = (r, g, b)
            distance = sum((x - y) ** 2 for x, y in zip(rgb, base))
            if kind in ("white", "gray"):
                valid = max(rgb) - min(rgb) < 69 and min(rgb) > (
                    115 if kind == "white" else 32
                )
            elif kind in ("wood", "terracotta", "tan"):
                valid = r > g * 1.015 and g > b * 1.07
            else:
                valid = distance < 93**2
            if a >= 150 and valid:
                color = tuple(
                    min(255, round(c * 0.91 + p * 0.23)) for c, p in zip(rgb, base)
                )
            else:
                color = base
            pixels.append((*color, 255))
        finish.putdata(pixels)
        self.images[key] = finish
        return key

    def emit(self, mesh, points, back):
        n = normal(points)
        source_facing = sum(n[i] * CAMERA[i] for i in range(3)) > 0.10
        if self.name.endswith("_30") and back in ("coal","case_body","case_lid","porcelain","tan"):
            mesh.face(points,self.key(back))
            return
        if self.name.endswith(("_31","_38","_39","_40")) or (self.name.endswith("_23") and back in ("tray_kraft","black_parcel","soil")) or (self.name.endswith("_29") and back in ("sack","crease","fold","shipping","tan","pink","orange")):
            axis = max(range(3),key=lambda k:abs(n[k]))
            u,v = [k for k in range(3) if k!=axis]
            def normalize(value,dim):
                lo=min(q[dim] for q in points)
                return (value-lo)/max(1e-10,max(q[dim] for q in points)-lo)
            mesh.face(points,self.key(back),[(normalize(q[u],u),normalize(q[v],v)) for q in points])
            return
        material = self.fitted_finish(back) if source_facing else self.key(back)
        uv = (
            [source_uv(p, self.values, self.image) for p in points]
            if source_facing
            else [(0.5, 0.5)] * len(points)
        )
        mesh.face(points, material, uv)

    def box(self, x0, x1, y0, y1, z0, z1, back):
        a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
        e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
        part = Mesh()
        for points in (
            (a, d, c, b),
            (e, f, g, h),
            (a, b, f, e),
            (d, h, g, c),
            (a, e, h, d),
            (b, c, g, f),
        ):
            self.emit(part, list(points), back)
        self.mesh.add(part)

    def screen_box(self, center_u, bottom_v, zbase, span_x, span_y, height, back):
        center_v = bottom_v - 16 * (span_x + span_y)
        cx, cy, _ = world(center_u, center_v, zbase, self.values)
        self.box(
            cx - span_x / 2,
            cx + span_x / 2,
            cy - span_y / 2,
            cy + span_y / 2,
            zbase,
            zbase + height,
            back,
        )
        return cx, cy, zbase + height

    def square_open_box(
        self,
        center_u,
        bottom_v,
        zbase,
        projected_width,
        height,
        wall,
        outside="wood",
        soil=True,
    ):
        span = projected_width / 128
        center_v = bottom_v - 16 * (2 * span)
        cx, cy, _ = world(center_u, center_v, zbase, self.values)
        x0, x1, y0, y1 = cx - span / 2, cx + span / 2, cy - span / 2, cy + span / 2
        ix0, ix1, iy0, iy1 = x0 + wall, x1 - wall, y0 + wall, y1 - wall
        zb, zt = zbase, zbase + height
        zi = zt - wall
        a, b, c, d = (x0, y0, zb), (x1, y0, zb), (x1, y1, zb), (x0, y1, zb)
        e, f, g, h = (x0, y0, zt), (x1, y0, zt), (x1, y1, zt), (x0, y1, zt)
        ai, bi, ci, di = (
            (ix0, iy0, zb + wall),
            (ix1, iy0, zb + wall),
            (ix1, iy1, zb + wall),
            (ix0, iy1, zb + wall),
        )
        ei, fi, gi, hi = (ix0, iy0, zt), (ix1, iy0, zt), (ix1, iy1, zt), (ix0, iy1, zt)
        part = Mesh()
        for pts in (
            (a, d, c, b),
            (a, b, f, e),
            (d, h, g, c),
            (a, e, h, d),
            (b, c, g, f),
            (e, f, fi, ei),
            (f, g, gi, fi),
            (g, h, hi, gi),
            (h, e, ei, hi),
            (ai, ei, fi, bi),
            (di, ci, gi, hi),
            (ai, di, hi, ei),
            (bi, fi, gi, ci),
            (ai, bi, ci, di),
        ):
            self.emit(part, list(pts), outside)
        self.mesh.add(part)
        if soil:
            self.box(
                ix0 + wall * 0.08,
                ix1 - wall * 0.08,
                iy0 + wall * 0.08,
                iy1 - wall * 0.08,
                zb + wall * 0.87,
                zi,
                "soil",
            )
        return zt - wall * 1.04, (cx, cy, zt - wall * 1.04)

    def pot(
        self,
        center_u,
        bottom_v,
        zbase,
        diameter_px,
        height_px,
        kind="white",
        fill=0.76,
        shape="pot",
    ):
        radius = diameter_px / (128 * math.sqrt(2))
        foot = 32 * math.sqrt(2) * radius
        center_v = bottom_v - foot
        cx, cy, _ = world(center_u, center_v, zbase, self.values)
        height = max(0.105, (height_px - 0.68 * foot) / K)
        r = radius
        fill_z = zbase + height * fill
        profile = [
            (0, zbase),
            (r * 0.69, zbase),
            (r * 0.83, zbase + height * 0.07),
            (r * 0.94, zbase + height * 0.48),
            (r * 0.98, zbase + height * 0.87),
            (r * 1.04, zbase + height * 0.96),
            (r * 1.05, zbase + height),
            (r * 0.78, zbase + height),
            (r * 0.75, zbase + height * 0.88),
            (r * 0.70, fill_z),
            (0, fill_z),
        ]
        if shape == "stack":
            profile[4:5] = [
                (r * scale, zbase + height * rise)
                for rise, scale in (
                    (0.50, 0.94),
                    (0.61, 1.02),
                    (0.66, 0.94),
                    (0.73, 0.96),
                    (0.79, 1.03),
                    (0.84, 0.96),
                )
            ]
        elif shape == "bowl":
            profile[2:7] = [
                (r * scale, zbase + height * rise)
                for rise, scale in (
                    (0.08, 0.83),
                    (0.30, 1.10),
                    (0.55, 1.13),
                    (0.82, 0.91),
                    (1.0, 0.82),
                )
            ]
        sides = 8 if radius < 0.11 else 12
        rings = [
            [
                (
                    cx + rr * math.cos(i * TAU / sides),
                    cy + rr * math.sin(i * TAU / sides),
                    z,
                )
                for i in range(sides)
            ]
            for rr, z in profile
        ]
        part = Mesh()
        for row, ((r0, z0), (r1, z1)) in enumerate(zip(profile, profile[1:])):
            material = self.key("soil" if row >= len(profile) - 3 else kind)
            if r0 == 0 and r1 == 0:
                continue
            if r0 == 0 or r1 == 0:
                center = (cx, cy, z0 if r0 == 0 else z1)
                ring = rings[row + 1] if r0 == 0 else rings[row]
                for i in range(sides):
                    j = (i + 1) % sides
                    pts = (
                        [center, ring[j], ring[i]]
                        if r0 == 0
                        else [ring[i], ring[j], center]
                    )
                    part.face(pts, material)
                continue
            for i in range(sides):
                j = (i + 1) % sides
                part.face(
                    [
                        rings[row][i],
                        rings[row][j],
                        rings[row + 1][j],
                        rings[row + 1][i],
                    ],
                    material,
                )
        part.smooth({self.key(kind)})
        self.mesh.add(part)
        return zbase + height, fill_z, (cx, cy, fill_z)

    def pot_on(
        self, x, y, z, diameter_px, height_px, kind="white", fill=0.76, shape="pot"
    ):
        u = 64 + 64 * (x - y) - self.values[4]
        v = 224 + 32 * (x + y) - K * z - self.values[5] + diameter_px / 4
        return self.pot(u, v, z, diameter_px, height_px, kind, fill, shape)

    def segment(self, a, b, radius, kind="wood", sides=5):
        if math.dist(a, b) < 1e-5:
            return
        temp = Mesh()
        temp.segment(a, b, radius, "part", sides)
        part = Mesh()
        for points, _, _ in temp.faces:
            self.emit(part, points, kind)
        self.mesh.add(part)

    def ellipsoid(
        self, center, axis, length, width, thickness, kind="leaf", sides=6, rings=3
    ):
        axis = tuple(v / math.sqrt(sum(q * q for q in axis)) for v in axis)
        ref = (1, 0, 0) if abs(axis[0]) < 0.82 else (0, 1, 0)
        side = (
            axis[1] * ref[2] - axis[2] * ref[1],
            axis[2] * ref[0] - axis[0] * ref[2],
            axis[0] * ref[1] - axis[1] * ref[0],
        )
        n = math.sqrt(sum(q * q for q in side))
        side = tuple(q / n for q in side)
        depth = (
            axis[1] * side[2] - axis[2] * side[1],
            axis[2] * side[0] - axis[0] * side[2],
            axis[0] * side[1] - axis[1] * side[0],
        )
        temp = Mesh()
        temp.ellipsoid(0, 0, 0, width, thickness, length, "part", sides, rings)
        part = Mesh()
        for points, _, _ in temp.faces:
            transformed = [
                tuple(
                    center[k] + side[k] * p[0] + depth[k] * p[1] + axis[k] * p[2]
                    for k in range(3)
                )
                for p in points
            ]
            self.emit(part, transformed, kind)
        self.mesh.add(part)

    def leaf_mass(
        self,
        root,
        center_u,
        top_v,
        bottom_v,
        kind,
        count,
        width_px,
        seed,
        length,
        width,
    ):
        rng = random.Random(seed)
        stem_start = (root[0], root[1], root[2] - 0.021)
        if self.name.endswith(("_38", "_39", "_40")):
            kind_sample = (88, 113, 65) if kind == "leaf" else (152, 110, 132)
            size = 6 if width_px > 40 else 5
            area = {}
            for v in range(max(0, top_v), min(self.image.height, bottom_v)):
                for u in range(
                    max(0, int(center_u - width_px / 2)),
                    min(self.image.width, int(center_u + width_px / 2) + 1),
                ):
                    r, g, b, a = self.image.getpixel((u, v))
                    distance = sum((x - y) ** 2 for x, y in zip((r, g, b), kind_sample))
                    if (
                        a >= 145
                        and distance < 89**2
                        and (g > b * 0.92 if kind == "leaf" else r > g * 1.10)
                    ):
                        area.setdefault((u // size, v // size), []).append((u, v))
            samples = [
                (len(p), sum(u for u, v in p) / len(p), sum(v for u, v in p) / len(p))
                for p in area.values()
                if len(p) >= 4
            ]
            samples.sort(reverse=True)
            seeds = [(u, v) for _, u, v in samples[:count]]
        else:
            seeds = []
        if not seeds:
            for i in range(count):
                angle = i * 2.399963
                radius = rng.uniform(0.35, 0.94)
                seeds.append(
                    (
                        center_u + math.cos(angle) * radius * width_px / 2,
                        (top_v + bottom_v) / 2
                        + math.sin(angle) * radius * (bottom_v - top_v) / 2,
                    )
                )
        for i, (u, v) in enumerate(seeds):
            angle = i * 2.399963
            depth = (
                0.29
                if self.name.endswith(("_38", "_39", "_40")) and width_px > 38
                else 0.13
            )
            diagonal = root[0] + root[1] + depth * math.sin(angle)
            z = (224 + 32 * diagonal - v - self.values[5]) / K
            z = max(root[2] + 0.052, z)
            center = world(u, v, z, self.values)
            direction = (
                math.cos(angle),
                math.sin(angle),
                0.22 + (0.28 if i % 2 else -0.32),
            )
            self.segment(stem_start, center, 0.0055, "wood", 4)
            bulk = 1.29 if i % 3 == 0 else 1.08
            self.ellipsoid(
                center,
                direction,
                length * bulk,
                width * bulk,
                0.065 if i % 3 == 0 else 0.036,
                kind,
                5 if i % 3 == 0 else 4,
                2,
            )
            if i % 3 == 0:
                side = (
                    center[0] + 0.024 * direction[0],
                    center[1] + 0.026 * direction[1],
                    center[2] + 0.018,
                )
                self.ellipsoid(
                    side,
                    (direction[1], -direction[0], 0.6),
                    length * 0.83,
                    width * 0.84,
                    0.031,
                    kind,
                    4,
                    2,
                )

    def flower_shrub(
        self, root, center_u, top_v, bottom_v, top_z, color, count, seed, spread_px
    ):
        rng = random.Random(seed)
        base_z = root[2]
        stem = (root[0], root[1], root[2] - 0.022)
        for i in range(count):
            angle = i * 2.399963
            radius = rng.uniform(0.32, 0.87)
            u = center_u + math.cos(angle) * radius * spread_px
            v = (top_v + bottom_v) * 0.5 + math.sin(angle) * radius * (
                bottom_v - top_v
            ) * 0.45
            percent = (bottom_v - v) / max(1, bottom_v - top_v)
            z = base_z + (top_z - base_z) * (0.21 + 0.84 * percent)
            center = world(u, v, z, self.values)
            self.segment(stem, center, 0.005, "wood", 4)
            size = rng.uniform(0.039, 0.064)
            self.ellipsoid(
                center, (0, 0, 1), size * 0.65, size, size * 0.92, color, 5, 2
            )
            if i % 2 == 0:
                self.ellipsoid(
                    (center[0], center[1], center[2] + size * 0.44),
                    (0, 0, 1),
                    size * 0.44,
                    size * 0.56,
                    size * 0.54,
                    color,
                    4,
                    2,
                )


def arrangement_23(b):
    _, (x, y, _) = b.square_open_box(59, 108, 0, 116, 0.36, 0.035, "wood", soil=False)
    span = 116 / 128
    b.box(
        x - span / 2 + 0.023,
        x + span / 2 - 0.023,
        y - span / 2 + 0.024,
        y + span / 2 - 0.024,
        0.291,
        0.363,
        "wood",
    )
    for sign in (-1, 1):
        corner = x + sign * (span / 2 - 0.008)
        edge = y + sign * (span / 2 - 0.009)
        for z in (0.054, 0.265):
            b.box(
                corner - 0.022,
                corner + 0.022,
                y - span * 0.49,
                y + span * 0.49,
                z,
                z + 0.038,
                "wood",
            )
            b.box(
                x - span * 0.49,
                x + span * 0.49,
                edge - 0.020,
                edge + 0.020,
                z + 0.002,
                z + 0.038,
                "wood",
            )
    for i,(points,material,uv) in enumerate(b.mesh.faces):
        n = normal(points)
        if material == b.key("wood") and abs(n[2]) < 0.01:
            uv = [source_uv((2*x-px,2*y-py,pz),b.values,b.image) for px,py,pz in points]
            b.mesh.faces[i] = (points,b.fitted_finish("wood"),uv)
        if abs(n[2]) < 0.01 and min(q[2] for q in points) >= 0.26:
            reverse = n[0]+n[1] < 0
            uv = [source_uv((2*x-px if reverse else px,2*y-py if reverse else py,pz-0.211),b.values,b.image) for px,py,pz in points]
            b.mesh.faces[i] = (points,b.fitted_finish("wood"),uv)
        elif n[2] > 0.99:
            b.mesh.faces[i] = (points,b.key("wood"),uv)
    z = 0.363
    def screen_center(dx,dy,span):
        return (64+64*(x+dx-y-dy)-b.values[4],
                224+32*(x+dx+y+dy)-K*z-b.values[5]+32*span)
    tray_u,tray_v = screen_center(-0.23,0.17,0.25)
    b.square_open_box(tray_u,tray_v,z,32,0.22,0.025,"tray_kraft",soil=True)
    b.pot_on(x-0.23,y-0.15,z,20,24,"terracotta",0.72,"stack")
    b.pot_on(x+0.025,y-0.24,z,24,33,"terracotta",0.71,"stack")
    b.pot_on(x+0.27,y-0.065,z,25,26,"white",0.82,"stack")
    b.box(x+0.012,x+0.355,y+0.098,y+0.38,z,z+0.15,"black_parcel")


def arrangement_29(b):
    _, (x, y, _) = b.square_open_box(61, 75, 0, 58, 0.34, 0.018, "tan", soil=False)
    for i,dx in enumerate((-0.132,0,0.132)):
        sx,sy=x-0.039,y-dx
        height=(0.62,0.69,0.65)[i]
        bottom = [(sx+a,sy+d,0.018) for a,d in ((-.114,-.053),(.114,-.053),(.114,.053),(-.114,.053))]
        shoulder = [(u,v,height-0.075) for u,v,_ in bottom]
        top = [(sx+(u-sx)*0.82,sy+(v-sy)*0.30,height) for u,v,_ in bottom]
        for low,high in ((bottom,shoulder),(shoulder,top)):
            for k in range(4):
                j=(k+1)%4
                b.emit(b.mesh,[low[k],low[j],high[j],high[k]],"sack")
        b.emit(b.mesh,bottom[::-1],"sack")
        b.emit(b.mesh,top,"crease")

        for side in (-1,1):
            stripe = sy+side*0.053
            b.box(sx-0.016,sx+0.016,stripe-0.001,stripe+0.001,0.32,height-0.074,"fold")
    for dx,dz,w in ((-0.063,0.17,0.065),(0.058,0.186,0.095)):
        b.box(x+dx-w/2,x+dx+w/2,y+0.226,y+0.230,dz,dz+0.056,"shipping")
    # The near flap folds outward from the rim.
    flap = Mesh()
    flap.box(-0.213,0.213,0,0.145,-0.006,0.006,b.key("sack"))
    for points,material,uv in flap.faces:
        b.mesh.face([(x+0.225+v*0.79,y+u,0.34-v*0.62+w) for u,v,w in reversed(points)],material,list(reversed(uv)))
    b.pot_on(x-0.375,y+0.29,0,26,39,"terracotta",0.77)
    b.pot_on(x+0.487,y+0.145,0,24,34,"white",0.81)
    b.pot_on(x+0.465,y-0.15,0,23,35,"white",0.79)
    for j,(dx,dy,z) in enumerate(((0.03,0.43,0),(0.03,0.43,0.164),(0.235,0.43,0))):
        cx,cy=x+dx,y+dy
        b.box(cx-0.096,cx+0.096,cy-0.094,cy+0.094,z,z+0.164,"sack")
        b.box(cx-0.089,cx+0.089,cy-0.004,cy+0.004,z+0.164,z+0.166,"crease")
        b.box(cx-0.032,cx+0.032,cy+0.093,cy+0.097,z+0.053,z+0.103,"pink" if j==1 else "orange")


def arrangement_30(b):
    x,y,z = b.screen_box(55,128,0,0.98,0.82,0.065,"wood")
    b.box(x-0.46,x+0.44,y-0.36,y+0.06,z,z+0.51,"coal")
    b.box(x+0.16,x+0.44,y+0.065,y+0.35,z,z+0.34,"coal")
    deck=z+0.51
    vx,vy=x-0.31,y-0.14
    profile=((0,0.056),(0.035,0.10),(0.093,0.133),(0.135,0.128),(0.16,0.121),
             (0.177,0.114),(0.19,0.104),(0.212,0.088),(0.229,0.060),(0.241,0.047))
    rings=[[(vx+radius*math.cos(i*TAU/16),vy+radius*math.sin(i*TAU/16),deck+h) for i in range(16)] for h,radius in profile]
    b.mesh.face(rings[0][::-1],b.key("cobalt"))
    for j,(lo,hi) in enumerate(zip(rings,rings[1:])):
        for i in range(16):
            k=(i+1)%16
            b.mesh.face([lo[i],lo[k],hi[k],hi[i]],b.key("cobalt" if j in (0,1,4,7) else "porcelain"))
    inner=[(vx+(px-vx)*0.68,vy+(py-vy)*0.68,pz) for px,py,pz in rings[-1]]
    recess=[(px,py,pz-0.014) for px,py,pz in inner]
    for i in range(16):
        k=(i+1)%16
        b.mesh.face([rings[-1][i],rings[-1][k],inner[k],inner[i]],b.key("porcelain"))
        b.mesh.face([inner[i],inner[k],recess[k],recess[i]],b.key("cobalt"))
    b.mesh.face(recess,b.key("soil"))
    root=(vx,vy,deck+0.227)
    for i in range(5):
        angle=i*2.399963
        tip=(vx+0.24*math.cos(angle),vy+0.24*math.sin(angle),root[2]+0.24+i*0.025)
        joint=tuple(a+0.59*(c-a) for a,c in zip(root,tip))
        b.segment(root,joint,0.009,"wood",5)
        b.segment(joint,tip,0.006,"wood",4)
        b.segment(joint,(tip[0]+0.092*math.cos(angle+1.4),tip[1]+0.092*math.sin(angle+1.4),tip[2]-0.08),0.004,"wood",4)
    b.segment((x-0.104,y-0.22,deck+0.012),(x-0.104,y-0.075,deck+0.012),0.012,"case_lid",8)
    b.segment((x-0.104,y-0.075,deck+0.012),(x-0.104,y-0.049,deck+0.010),0.008,"porcelain",8)
    cx,cy=x+0.15,y-0.14
    b.box(cx-0.216,cx+0.216,cy-0.127,cy+0.127,deck,deck+0.135,"case_body")
    b.box(cx-0.219,cx+0.219,cy-0.130,cy+0.130,deck+0.135,deck+0.167,"case_lid")
    for offset in (-0.055,0.055):
        b.box(cx+offset-0.009,cx+offset+0.009,cy-0.014,cy+0.014,deck+0.167,deck+0.195,"porcelain")
    b.box(cx-0.064,cx+0.064,cy-0.015,cy+0.015,deck+0.194,deck+0.208,"porcelain")
    _,soil=b.square_open_box(39,109,z,31,0.245,0.018,"tan",soil=True)
    for i in range(18):
        az=i*2.399963
        reach=0.20-0.008*i
        xx,yy,zz=soil;dx,dy=math.cos(az),math.sin(az)
        mid=(xx+reach*0.48*dx,yy+reach*0.48*dy,zz+0.12)
        tip=(xx+reach*dx,yy+reach*dy,zz+0.18+0.011*i)
        w=0.036
        ring=[soil,(mid[0]-w*dy,mid[1]+w*dx,mid[2]),tip,(mid[0]+w*dy,mid[1]-w*dx,mid[2])]
        for j in range(4):
            k=(j+1)%4
            b.mesh.face([ring[j],ring[k],(mid[0],mid[1],mid[2]+0.009)],b.key("aloe"))
            b.mesh.face([ring[k],ring[j],(mid[0],mid[1],mid[2]-0.009)],b.key("leaf"))
    for i,(dx,dy,h) in enumerate(((0.24,0.24,0.14),(0.36,0.13,0.20))):
        base=(x+dx,y+dy,z+0.34)
        top=(base[0],base[1],base[2]+h)
        b.segment(base,top,0.05,"jar" if i==0 else "porcelain",10)
        b.segment(top,(top[0],top[1],top[2]+0.017),0.052,"case_lid" if i==0 else "tan",10)


def arrangement_31(b):
    x, y, deck = b.screen_box(65, 88, 0, 0.40, 0.38, 0.483, "charcoal")
    _, _, root = b.pot_on(x, y, deck, 24, 27, "white", 0.88)
    for i in range(67):
        angle = i * 2.399963
        radius = 0.125 * math.sqrt(i / 67)
        dx, dy = math.cos(angle), math.sin(angle)
        h = 0.055 + 0.098 * math.sqrt(1 - i / 67)
        b.segment((x+dx*radius*0.55,y+dy*radius*0.55,root[2]-0.002),
                  (x+dx*radius,y+dy*radius,root[2]+h),0.005,"herb",4)
        b.ellipsoid((x+dx*radius, y+dy*radius, root[2]+h),
                    (0.35*dx,0.35*dy,1),0.051,0.022,0.018,
                    ("herb","sage","herb","lime")[i%4],5,2)
    _, root = b.square_open_box(20,88,0,35,0.18,0.018,"pine",soil=True)
    for j in range(3):
        a = j*2.1
        dx, dy = math.cos(a), math.sin(a)
        h = (0.65,0.81,0.72)[j]
        tip = (root[0]+dx*0.085,root[1]+dy*0.085,root[2]+h)
        b.segment(root,tip,0.012,"stem",6)
        for i in range(6):
            t = 0.22+0.145*i
            node = tuple(v+(w-v)*t for v,w in zip(root,tip))
            for side in (-1,1):
                angle = a + side*1.5 + 0.47*i
                ux, uy = math.cos(angle), math.sin(angle)
                b.ellipsoid((node[0]+ux*0.058,node[1]+uy*0.058,node[2]+0.016),
                            (ux,uy,0.24),0.082,0.037,0.016,
                            "green" if (i+j)%3 else "herb",6,2)
    _, _, fill = b.pot_on(x+0.12,y+0.366,0,30,43,"terracotta",0.82,"stack")
    for i in range(23):
        angle = i*2.399963
        radius = 0.099*math.sqrt(i/23)
        b.ellipsoid((fill[0]+radius*math.cos(angle),fill[1]+radius*math.sin(angle),fill[2]+0.004),
                    (0,0,1),0.012,0.017,0.013,"mulch" if i%3 else "straw",5,2)
    b.box(x-0.46,x-0.20,y-0.04,y+0.20,0,0.375,"kraft")


def arrangement_38(b):
    _, _, root = b.pot(42,104,0,40,39,"white",0.88)
    x,y,z = root
    # Opaque patches carry the original foliage mottling around each crown.
    for kind, box in (("olive",(22,17,28,23)),("sage",(32,9,38,15)),
                      ("green",(18,36,24,42)),("herb_tip",(52,76,58,82))):
        patch=b.image.crop(box).convert("RGBA")
        for py in range(patch.height):
            for px in range(patch.width):
                if patch.getpixel((px,py))[3]<255:
                    patch.putpixel((px,py),(*b.palette[kind],255))
        b.images[b.key(kind)]=patch
    trunk=(x+0.016,y-0.025,z+0.76)
    b.segment(root,trunk,0.025,"branch",7)
    for i in range(19):
        angle=i*2.399963
        t=(i+0.5)/19
        reach=0.115+0.24*math.sin(math.pi*t)**0.55
        dx,dy=math.cos(angle),math.sin(angle)
        start=(x+0.016*t,y-0.025*t,z+0.06+0.60*t)
        end=(x+reach*dx,y+reach*dy,z+0.11+0.65*t)
        b.segment(start,end,0.011,"branch",5)
        for j in range(7):
            along=0.27+0.119*j
            joint=tuple(v+along*(w-v) for v,w in zip(start,end))
            direction=angle+(1 if j%2 else -1)*0.91
            ux,uy=math.cos(direction),math.sin(direction)
            offset=0.070 if j%3 else 0.044
            cluster=(joint[0]+ux*offset,joint[1]+uy*offset,joint[2]+0.022)
            b.segment(joint,cluster,0.005,"branch",3)
            b.ellipsoid(cluster,
                        (ux,uy,0.31),0.057,0.049,0.040,("olive","green","sage")[((i*7+j)%5)%3],6,2)
    _,_,flower=b.pot_on(x+0.075,y+0.363,0,18,23,"gray",0.83)
    for i in range(7):
        angle=i*2.399963
        dx,dy=math.cos(angle),math.sin(angle)
        r=0.086*math.sqrt(i/7)
        tip=(flower[0]+r*dx,flower[1]+r*dy,flower[2]+0.14+0.032*math.cos(i))
        b.segment(flower,tip,0.006,"green",5)
        b.ellipsoid((flower[0]+r*dx,flower[1]+r*dy,flower[2]+0.071),
                    (dx,dy,0.65),0.051,0.025,0.012,"green",5,2)
        b.ellipsoid(tip,(dx*0.3,dy*0.3,1),0.028,0.028,0.027,"marigold",7,3)
    _,_,herb=b.pot_on(x+0.367,y+0.067,0,22,27,"terracotta",0.85)
    for i in range(42):
        angle=i*2.399963
        t=i/42
        r=0.113*math.sqrt(t)
        dx,dy=math.cos(angle),math.sin(angle)
        tip=(herb[0]+r*dx,herb[1]+r*dy,herb[2]+0.047+0.105*math.sqrt(1-t))
        b.segment((herb[0]+r*dx*0.55,herb[1]+r*dy*0.55,herb[2]),tip,0.005,"green",4)
        b.ellipsoid(tip,(dx*0.39,dy*0.39,1),0.028,0.029,0.025,("green","herb_tip","herb_tip")[i%3],5,2)


def arrangement_39(b):
    _,_,root=b.pot(34,102,0,32,36,"white",0.90)
    x,y,z=root
    for kind,box in (("plum",(23,45,28,50)),("blush",(29,7,34,12)),
                     ("hedge",(50,73,57,80)),("moss",(60,77,67,84))):
        patch=b.image.crop(box).convert("RGBA")
        for py in range(patch.height):
            for px in range(patch.width):
                if patch.getpixel((px,py))[3]<255:
                    patch.putpixel((px,py),(*b.palette[kind],255))
        b.images[b.key(kind)]=patch
    b.segment(root,(x+0.021,y-0.013,z+0.93),0.022,"bark",7)
    for i in range(24):
        h=(i+0.5)/24
        a=i*2.399963
        dx,dy=math.cos(a),math.sin(a)
        start=(x+0.021*h,y-0.013*h,z+0.035+0.82*h)
        reach=(0.19+0.24*math.sin(math.pi*h))*(1-0.70*h)
        end=(x+dx*reach,y+dy*reach,z+0.15+0.82*h)
        b.segment(start,end,0.012,"bark",5)
        for j in range(8):
            t=0.14+0.118*j
            node=tuple(v+(w-v)*t for v,w in zip(start,end))
            az=a+(1 if j%2 else -1)*0.88
            ux,uy=math.cos(az),math.sin(az)
            b.ellipsoid((node[0]+0.025*ux,node[1]+0.025*uy,node[2]+0.012),
                        (ux,uy,0.58),0.040,0.031,0.025,"plum" if (i+j)%3 else "blush",6,2)
    _,_,flower=b.pot_on(x+0.075,y+0.345,0,18,23,"white",0.84)
    for i in range(7):
        a=i*2.399963
        dx,dy=math.cos(a),math.sin(a)
        r=0.090*math.sqrt(i/7)
        tip=(flower[0]+r*dx,flower[1]+r*dy,flower[2]+0.15+0.033*math.cos(i))
        b.segment(flower,tip,0.006,"succulent",5)
        b.ellipsoid((flower[0]+0.058*dx,flower[1]+0.058*dy,flower[2]+0.068),
                    (dx,dy,0.70),0.061,0.030,0.015,"succulent",6,2)
        b.ellipsoid(tip,(0,0,1),0.021,0.029,0.026,"coral",6,2)
        b.ellipsoid((tip[0],tip[1],tip[2]+0.017),(0,0,1),0.008,0.012,0.011,"pollen",5,2)
    _,_,herb=b.pot_on(x+0.389,y+0.014,0,27,31,"white",0.88)
    b.ellipsoid((herb[0],herb[1],herb[2]+0.113),(0,0,1),0.122,0.133,0.133,"hedge",10,4)
    for i in range(58):
        a=i*2.399963
        t=(i+0.5)/58
        r=0.140*math.sqrt(1-t*t)
        dx,dy=math.cos(a),math.sin(a)
        center=(herb[0]+r*dx,herb[1]+r*dy,herb[2]+0.025+0.215*t)
        b.ellipsoid(center,(dx,dy,0.9),0.048,0.042,0.035,"moss" if i%3 else "hedge",6,2)


def arrangement_40(b):
    _,_,root=b.pot(33,106,0,39,39,"terracotta",0.92)
    x,y,z=root
    for kind,box in (("blossom",(22,14,29,21)),("dusty",(20,49,27,56)),
                     ("enamel",(58,69,65,76))):
        patch=b.image.crop(box).convert("RGBA")
        for py in range(patch.height):
            for px in range(patch.width):
                if patch.getpixel((px,py))[3]<255:
                    patch.putpixel((px,py),(*b.palette[kind],255))
        b.images[b.key(kind)]=patch
    for stem in range(5):
        a=stem*2.399963
        dx,dy=math.cos(a),math.sin(a)
        h=(0.84,0.68,0.66,0.74,0.79)[stem]
        reach=(0.06,0.31,0.33,0.27,0.25)[stem]
        end=(x+dx*reach,y+dy*reach,z+h)
        b.segment(root,end,0.016,"umber",6)
        for j in range(7):
            side=a+(1 if j%2 else -1)*(1+0.17*j)
            ux,uy=math.cos(side),math.sin(side)
            t=0.13+j*0.116
            node=tuple(v+(w-v)*t for v,w in zip(root,end))
            length=0.23*(1-0.40*t)
            bud=(node[0]+length*ux,node[1]+length*uy,node[2]+0.12)
            b.segment(node,bud,0.007,"umber",4)
            for k in range(5):
                t2=0.18+0.20*k
                center=tuple(v+(w-v)*t2 for v,w in zip(node,bud))
                b.ellipsoid(center,(ux+0.2*math.cos(k),uy+0.2*math.sin(k),0.72),
                            0.041,0.030,0.024,"blossom" if (stem+j+k)%3 else "dusty",6,2)
    _,_,small=b.pot_on(x+0.384,y+0.005,0,23,29,"white",0.88)
    for i in range(33):
        a=i*2.399963
        t=(i+0.5)/33
        r=0.151*math.sqrt(1-t*t)
        dx,dy=math.cos(a),math.sin(a)
        end=(small[0]+r*dx,small[1]+r*dy,small[2]+0.074+0.215*t)
        b.segment(small,end,0.007,"sprig",4)
        b.ellipsoid(end,(dx,dy,0.62),0.070,0.045,0.032,"enamel",6,2)
        if i%2==0:
            bloom=(end[0]+dx*0.032,end[1]+dy*0.032,end[2]+0.034)
            for j in range(4):
                angle=j*math.pi/2+a
                b.ellipsoid((bloom[0]+0.014*math.cos(angle),bloom[1]+0.014*math.sin(angle),bloom[2]),
                            (math.cos(angle),math.sin(angle),0.30),0.020,0.013,0.009,"ivory",5,2)


BUILDERS = {
    "robin_garden02_23": arrangement_23,
    "robin_garden02_29": arrangement_29,
    "robin_garden02_30": arrangement_30,
    "robin_garden02_31": arrangement_31,
    "robin_garden02_38": arrangement_38,
    "robin_garden02_39": arrangement_39,
    "robin_garden02_40": arrangement_40,
}


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("all seven floriculture sources are required")
    colors = sampled_palette(image)
    colors.update(teal_case=(76, 133, 125), shrub=(109, 142, 74))
    if name.endswith(("_23", "_29", "_30", "_31")):
        colors["white"] = (211, 211, 203)
    if name.endswith("_23"):
        colors.update(tray_kraft=(193,159,108),black_parcel=(50,47,45))
    if name.endswith("_29"):
        colors.update(sack=(155,124,85),crease=(124,96,67),fold=(182,151,106),shipping=(186,176,154))
    if name.endswith("_40"):
        colors.update(blossom=(174,137,147),dusty=(138,108,115),enamel=(71,94,48),
                      umber=(93,69,65),sprig=(59,85,40),ivory=(222,218,211))
    if name.endswith("_39"):
        colors.update(plum=(106,73,83),blush=(161,116,129),bark=(65,45,44),
                      moss=(69,96,37),hedge=(49,75,33),coral=(185,81,71),
                      succulent=(81,139,100),pollen=(218,162,68))
    if name.endswith("_38"):
        colors.update(branch=(95,78,61), olive=(110,138,77), green=(64,106,53),
                      sage=(152,169,110), herb_tip=(132,151,95), marigold=(216,122,59))
    if name.endswith("_31"):
        colors.update(charcoal=(60,55,53), pine=(198,157,102), kraft=(149,119,82),
                      herb=(101,137,69), sage=(158,171,115), lime=(182,191,133),
                      green=(48,104,53), stem=(88,91,52), mulch=(139,118,74), straw=(165,145,88))
    if name.endswith("_30"):
        colors.update(coal=(59,55,54),cobalt=(62,90,139),porcelain=(211,208,192),case_body=(69,120,113),case_lid=(83,143,132),aloe=(173,189,126),jar=(176,160,124))
    builder = Builder(name, values, image, images, colors)
    BUILDERS[name](builder)
    if builder.mesh.triangles() > 5000:
        raise ValueError(f"triangle budget exceeded: {name}={builder.mesh.triangles()}")
    description = {
        "robin_garden02_23": "Floor-supported open plank crate carrying a tan square soil tray, open terracotta pot, white-gray soil pot, and dark rectangular supply bag.",
        "robin_garden02_29": "Open low carton, three finite upright garden-supply sacks, two ceramic pots and loose dark pot with small labeled parcels.",
        "robin_garden02_30": "Low timber plinth, dark florist workbench and green worktop with twig vase, aloe planter and small bottles.",
        "robin_garden02_31": "Dark raised pot stand supporting a white leafy planter, beside a grounded square wood planter and terracotta shrub pot.",
        "robin_garden02_38": "Three-grounded-planter grouping: broad green shrub in white cylinder, orange-flower gray pot, and small green shrub in terracotta pot.",
        "robin_garden02_39": "Pink flowering woody shrub in a white pot, with a small orange-flower pot and a separate green shrub in a white pot.",
        "robin_garden02_40": "Pink flowering woody shrub in a large terracotta planter beside a small white-flower shrub in a white pot.",
    }[name]
    return builder.mesh, description
