"""Source-fitted geometry for HavenFall's eight vegetable-storage props."""

import math

from PIL import Image

from model_geometry import Mesh
from projected_solid_finish import finish_source_surfaces


PREFIX = "havenfall_storage01_48_"
NAMES = {f"HavenFall-Storage-01_{i}" for i in range(48, 56)}
MIRROR = {50, 51, 53, 55}


def _projection(point):
    x, y, z = point
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - 78.383666 * z


class Builder:
    def __init__(self, mesh, material, textured=True):
        self.mesh = mesh
        self.material = material

    def box(self, bounds, textured_faces=()):
        x0, x1, y0, y1, z0, z1 = bounds
        a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
        e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
        faces = {
            "bottom": (a, d, c, b),
            "top": (e, f, g, h),
            "-y": (a, b, f, e),
            "+y": (d, h, g, c),
            "-x": (a, e, h, d),
            "+x": (b, c, g, f),
        }
        for side, points in faces.items():
            uv = None
            material = self.material
            if side in textured_faces:
                material = self.material
                uv = []
                for point in points:
                    px, py = _projection(point)
                    uv.append((max(0, min(1, px / 127)), max(0, min(1, py / 255))))
            else:
                material = "wood"
            self.mesh.face(points, material, uv)

    def quad_solid(self, points, thickness, material, textured=False):
        a = tuple(points[1][i] - points[0][i] for i in range(3))
        b = tuple(points[2][i] - points[0][i] for i in range(3))
        normal = (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )
        length = math.sqrt(sum(value * value for value in normal))
        normal = tuple(value / length for value in normal)
        points = [
            tuple(
                p[i]
                - normal[i] * sum((p[k] - points[0][k]) * normal[k] for k in range(3))
                for i in range(3)
            )
            for p in points
        ]
        back = [tuple(p[k] - normal[k] * thickness for k in range(3)) for p in points]
        self._projected_face(points, material, textured)
        self.mesh.face(list(reversed(back)), material)
        for i in range(4):
            j = (i + 1) % 4
            self.mesh.face([points[i], back[i], back[j], points[j]], material)

    def triangle_solid(self, points, thickness, textured=False):
        a = tuple(points[1][i] - points[0][i] for i in range(3))
        b = tuple(points[2][i] - points[0][i] for i in range(3))
        normal = (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )
        length = math.sqrt(sum(value * value for value in normal))
        normal = tuple(value / length for value in normal)
        back = [tuple(p[k] - normal[k] * thickness for k in range(3)) for p in points]
        self._projected_face(points, self.material, textured)
        self.mesh.face(list(reversed(back)), "wood")
        for i in range(3):
            j = (i + 1) % 3
            self.mesh.face([points[i], back[i], back[j], points[j]], "wood")

    def platform(self, outline, z0, z1):
        top = [(x, y, z1) for x, y in outline]
        bottom = [(x, y, z0) for x, y in outline]
        self._projected_face(top, self.material, True)
        self.mesh.face(list(reversed(bottom)), "wood")
        for i in range(len(outline)):
            j = (i + 1) % len(outline)
            self.mesh.face([bottom[i], bottom[j], top[j], top[i]], "wood")

    def _projected_face(self, points, material, textured):
        uv = None
        if textured:
            uv = []
            for point in points:
                px, py = _projection(point)
                uv.append((max(0, min(1, px / 127)), max(0, min(1, py / 255))))
        self.mesh.face(points, material if textured else "wood", uv)

    def beam(self, start, end, width, material="wood"):
        """Rectangular timber between points, capped and positively wound."""
        ax, ay, az = start
        bx, by, bz = end
        dx, dy, dz = bx - ax, by - ay, bz - az
        length = math.sqrt(dx * dx + dy * dy + dz * dz)
        axis = (dx / length, dy / length, dz / length)
        ref = (1, 0, 0) if abs(axis[0]) < 0.8 else (0, 1, 0)
        u = (
            axis[1] * ref[2] - axis[2] * ref[1],
            axis[2] * ref[0] - axis[0] * ref[2],
            axis[0] * ref[1] - axis[1] * ref[0],
        )
        norm = math.sqrt(sum(value * value for value in u))
        u = tuple(value / norm for value in u)
        v = (
            axis[1] * u[2] - axis[2] * u[1],
            axis[2] * u[0] - axis[0] * u[2],
            axis[0] * u[1] - axis[1] * u[0],
        )
        rings = []
        for p in (start, end):
            rings.append(
                [
                    tuple(
                        p[k]
                        + width
                        / 2
                        * (
                            u[k] * math.cos(i * math.tau / 4)
                            + v[k] * math.sin(i * math.tau / 4)
                        )
                        for k in range(3)
                    )
                    for i in range(4)
                ]
            )
        self._beam_face(list(reversed(rings[0])))
        self._beam_face(rings[1])
        for i in range(4):
            j = (i + 1) % 4
            self._beam_face([rings[0][i], rings[0][j], rings[1][j], rings[1][i]])

    def _beam_face(self, points):
        a = tuple(points[1][i] - points[0][i] for i in range(3))
        b = tuple(points[2][i] - points[0][i] for i in range(3))
        normal = (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )
        if sum(normal[i] * (0.6123724357, 0.6123724357, 0.5)[i] for i in range(3)) > 0:
            uv = []
            for point in points:
                px, py = _projection(point)
                uv.append((max(0, min(1, px / 127)), max(0, min(1, py / 255))))
            self.mesh.face(points, self.material, uv)
        else:
            self.mesh.face(points, "wood")


def _crate(builder, damaged=False):
    # The whole silhouette is 0.92 square by 0.73 tall, matching the 2x art.
    lo, hi = -0.46, 0.46
    for x in (lo + 0.035, hi - 0.035):
        for y in (lo + 0.035, hi - 0.035):
            builder.box(
                (x - 0.035, x + 0.035, y - 0.035, y + 0.035, 0, 0.73), {"+x", "+y"}
            )
    # A real bottom and top rim connect the corner posts.
    for z in (0.055, 0.665):
        for y in (lo + 0.035, hi - 0.035):
            builder.box(
                (lo + 0.035, hi - 0.035, y - 0.035, y + 0.035, z - 0.035, z + 0.035),
                {"+y"},
            )
        for x in (lo + 0.035, hi - 0.035):
            builder.box(
                (x - 0.035, x + 0.035, lo + 0.035, hi - 0.035, z - 0.035, z + 0.035),
                {"+x"},
            )
    # Boards finish the wooden back, sides, and hidden opposite faces.
    zs = (0.15, 0.245, 0.34, 0.435, 0.53, 0.615)
    for z0, z1 in zip(zs, zs[1:]):
        board_z0, board_z1 = z0 + 0.003, z1 - 0.003
        for y in (lo + 0.035, hi - 0.035):
            builder.box(
                (lo + 0.07, hi - 0.07, y - 0.018, y + 0.018, board_z0, board_z1), {"+y"}
            )
        for x in (lo + 0.035,):
            builder.box(
                (x - 0.018, x + 0.018, lo + 0.07, hi - 0.07, board_z0, board_z1), {"+x"}
            )
    # Broad gray-green inset surface and pale perimeter trim on the source's right-hand face.
    panel_x = hi + 0.005
    if damaged:
        bands = (
            (0.14, 0.23, -0.11),
            (0.23, 0.32, -0.03),
            (0.32, 0.41, 0.06),
            (0.41, 0.50, 0.11),
            (0.50, 0.625, 0.08),
        )
        for z0, z1, center in bands:
            gap = 0.018
            for y0, y1 in ((-0.370, center - gap), (center + gap, 0.370)):
                if y1 > y0:
                    builder.box(
                        (
                            panel_x - 0.015,
                            panel_x + 0.015,
                            y0,
                            y1,
                            z0 + 0.0006,
                            z1 - 0.0006,
                        ),
                        {"+x"},
                    )
        # The backing inside the broken panel remains seated on the existing floor.
        builder.box((0.327, 0.342, -0.375, 0.375, 0.138, 0.628), ())
    else:
        builder.box(
            (panel_x - 0.015, panel_x + 0.015, -0.365, 0.365, 0.14, 0.625), {"+x"}
        )
    for y in (-0.38, 0.38):
        builder.box(
            (panel_x - 0.015, panel_x + 0.015, y - 0.025, y + 0.025, 0.125, 0.64),
            {"+x"},
        )
    for z in (0.12, 0.645):
        builder.box(
            (panel_x - 0.015, panel_x + 0.015, -0.405, 0.405, z - 0.025, z + 0.025),
            {"+x"},
        )
    # Individually planked top follows the source's four long boards.
    for i in range(4):
        x0 = lo + i * 0.23
        x1 = x0 + 0.218
        builder.box((x0, x1, lo, hi, 0.695, 0.73), {"top"})
    # Interior floor remains visible if the cracked panel or top seam is viewed obliquely.
    builder.box((-0.39, 0.39, -0.39, 0.39, 0.12, 0.145), {"top"})


def _open_frame(builder):
    # Project measured ends of the two fallen panels and their retained frame.
    def point(u, v, z):
        horizontal = (u - 64) / 64
        depth = (v - 224 + 78.383666 * z) / 32
        return (depth + horizontal) / 2, (depth - horizontal) / 2, z

    floor = [(16, 225), (49, 172), (118, 182), (94, 235)]
    outline = [point(u, v, 0)[:2] for u, v in floor]
    builder.platform(outline, 0, 0.037)

    left = [
        point(32, 184, 0.232),
        point(58, 141, 0.66),
        point(69, 174, 0.42),
        point(44, 224, 0.032),
    ]
    right = [
        point(78, 200, 0.217),
        point(108, 156, 0.64),
        point(124, 184, 0.37),
        point(95, 233, 0.031),
    ]

    def panel(points, thickness):
        builder.quad_solid(points, thickness, builder.material, True)

    for board in (left, right):
        panel(board, 0.027)
        for a, b in zip(board, board[1:] + board[:1]):
            builder.beam(a, b, 0.054)

    left_end = [point(4, 182, 0.202), left[0], left[-1], point(18, 225, 0.03)]
    right_end = [point(68, 200, 0.212), right[0], right[-1], point(81, 232, 0.03)]
    panel(left_end, 0.073)
    panel(right_end, 0.069)
    builder.beam(point(33, 134, 0.658), left[1], 0.075)
    builder.beam(left[1], right[1], 0.052)
    builder.beam(left[0], right[0], 0.045)
    builder.beam(left[2], right[2], 0.044)
    for x, y, z in (left[-1], right[-1], left_end[-1], right_end[-1]):
        builder.box((x - 0.030, x + 0.030, y - 0.028, y + 0.028, 0, z + 0.008))


def _low_stand(builder):
    lo, hi = -0.50, 0.50
    # Planked cap and an apron tied to four real legs.
    for i in range(4):
        x0 = lo + i * 0.23
        builder.box((x0, x0 + 0.218, lo, hi, 0.57, 0.64), {"top"})
    for x in (lo + 0.07, hi - 0.07):
        for y in (lo + 0.07, hi - 0.07):
            builder.box(
                (x - 0.055, x + 0.055, y - 0.055, y + 0.055, 0, 0.58), {"+x", "+y"}
            )
    for z in (0.15, 0.53):
        for y in (lo + 0.07, hi - 0.07):
            builder.box(
                (lo + 0.07, hi - 0.07, y - 0.045, y + 0.045, z - 0.045, z + 0.045),
                {"+y"},
            )
        for x in (lo + 0.07, hi - 0.07):
            builder.box(
                (x - 0.045, x + 0.045, lo + 0.07, hi - 0.07, z - 0.045, z + 0.045),
                {"+x"},
            )
    # One solid gray-green inset side with its narrow pale wood border.
    py = hi - 0.045
    builder.box((-0.34, 0.34, py - 0.012, py + 0.012, 0.17, 0.51), {"+y"})
    for x in (-0.36, 0.36):
        builder.box((x - 0.018, x + 0.018, py - 0.025, py + 0.025, 0.15, 0.53), {"+y"})
    for z in (0.145, 0.535):
        builder.box((-0.38, 0.38, py - 0.025, py + 0.025, z - 0.018, z + 0.018), {"+y"})
    # Open side frame has a finite central cross-rail and visible gaps.
    for x in (lo + 0.07, hi - 0.07):
        builder.box((x - 0.035, x + 0.035, -0.397, 0.397, 0.30, 0.37), {"+x"})


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or name not in NAMES:
        return None
    material = PREFIX + name
    mesh = Mesh()
    b = Builder(mesh, material)
    sprite_id = int(name.rsplit("_", 1)[1])
    if sprite_id in {48, 49, 50, 51}:
        _crate(b, damaged=sprite_id in {49, 51})
        shape = (
            "damaged closed framed storage crate"
            if sprite_id in {49, 51}
            else "intact closed framed storage crate"
        )
    elif sprite_id in {52, 53}:
        _open_frame(b)
        shape = "open cross-braced storage frame with red-brown bottom"
    else:
        _low_stand(b)
        shape = "low framed storage stand with gray inset side"
    if sprite_id in MIRROR:
        mirrored = Mesh()
        for points, mat, uv in mesh.faces:
            mirrored.face(
                [(y, x, z) for x, y, z in reversed(points)], mat, list(reversed(uv))
            )
        mesh = mirrored
    key = PREFIX + name + "_unseen_wood"
    palette = sorted(
        (p[:3] for p in image.getdata() if p[3] >= 220 and p[0] > p[2] * 1.1), key=sum
    )
    if key not in images and palette:
        base = palette[len(palette) * 2 // 5]
        panel = Image.new("RGBA", (24, 24))
        panel.putdata(
            [
                tuple(
                    round(c * (0.84 + 0.015 * ((x * 5 + y * 11 + x * y) % 15)))
                    for c in base
                )
                + (255,)
                for y in range(24)
                for x in range(24)
            ]
        )
        images[key] = panel
    if key not in images:
        images[key] = Image.new("RGBA", (1, 1), (113, 89, 64, 255))
    # Reproject the exact sprite in world space after each mirrored layout.
    # Unseen surfaces keep side-oriented wood grain and no borrowed image.
    for i, (points, _, _) in enumerate(mesh.faces):
        p0, p1, p2 = points[:3]
        u = tuple(p1[j] - p0[j] for j in range(3))
        v = tuple(p2[j] - p0[j] for j in range(3))
        normal = (
            u[1] * v[2] - u[2] * v[1],
            u[2] * v[0] - u[0] * v[2],
            u[0] * v[1] - u[1] * v[0],
        )
        axis = max(range(3), key=lambda j: abs(normal[j]))
        s, t = [j for j in range(3) if j != axis]
        uv = [
            (min(1, max(0, 0.5 + p[s] * 0.6)), min(1, max(0, 0.5 - p[t] * 0.6)))
            for p in points
        ]
        mesh.faces[i] = points, key, uv
    raw = Image.new("RGBA", tuple(values[-2:]))
    raw.alpha_composite(image, tuple(values[4:6]))
    finish_source_surfaces(mesh, raw, images, PREFIX + name + "_")
    return mesh, f"{shape} with opaque source paint and original placement."
