"""Small offline mesh primitives and a shared texture atlas for static props."""

import math
import random

from PIL import Image


COLORS = {
    "wood": (128, 91, 51),
    "lightwood": (169, 139, 90),
    "darkwood": (73, 49, 31),
    "soil": (49, 39, 25),
    "green": (55, 91, 35),
    "leaf": (83, 122, 48),
    "lightleaf": (112, 145, 66),
    "darkleaf": (39, 65, 29),
    "white": (199, 199, 183),
    "terracotta": (119, 73, 43),
    "potgreen": (65, 79, 51),
    "black": (30, 31, 30),
    "metal": (113, 118, 119),
    "darkmetal": (63, 69, 68),
    "blue": (57, 88, 111),
    "lightblue": (93, 143, 155),
    "yellow": (189, 155, 44),
    "orange": (185, 73, 38),
    "red": (153, 39, 26),
    "pink": (191, 91, 143),
    "purple": (117, 74, 117),
    "flowerblue": (110, 134, 195),
    "skin": (197, 153, 112),
    "beard": (174, 179, 169),
    "gnomeblue": (43, 76, 122),
    "gnomegreen": (96, 111, 44),
    "stone": (124, 120, 105),
    "lightstone": (169, 164, 144),
    "maroon": (114, 64, 50),
    "rust": (124, 84, 52),
    "screen": (108, 174, 164),
    "paper": (166, 166, 151),
    "tan": (156, 127, 83),
    "bin": (62, 96, 47),
    "binlight": (102, 116, 68),
    "gold": (161, 121, 43),
}


class Atlas:
    def __init__(self, images, width=1024, gutter=16):
        self.rects = {}
        self.image = Image.new("RGBA", (width, 2048))
        rng = random.Random(2463499011)
        for i, (key, rgb) in enumerate(COLORS.items()):
            x, y = i % 16 * 16, i // 16 * 16
            self.rects[key] = x + 2, y + 2, 12, 12
            for py in range(16):
                for px in range(16):
                    n = rng.randrange(-4, 5)
                    self.image.putpixel(
                        (x + px, y + py),
                        tuple(max(0, min(255, c + n)) for c in rgb) + (255,),
                    )
        margin = gutter // 2
        x, y, row = margin, 72, 0
        for key, image in sorted(
            images.items(), key=lambda item: (-item[1].height, -item[1].width, item[0])
        ):
            w, h = image.size
            if w + gutter > width:
                raise ValueError("art exceeds the shared atlas width")
            if x + w + margin > self.image.width:
                x, y, row = margin, y + row + gutter, 0
            if y + h + margin > self.image.height:
                raise ValueError("art exceeds the shared atlas budget")
            self.image.paste(image, (x, y))
            self.rects[key] = x, y, w, h
            x += w + gutter
            row = max(row, h)
        used = y + row + margin
        height = 1 << (used - 1).bit_length()
        self.image = self.image.crop((0, 0, width, height))

    def uv(self, key, u, v):
        x, y, w, h = self.rects[key]
        return (
            (x + 0.5 + u * (w - 1)) / self.image.width,
            1 - (y + 0.5 + v * (h - 1)) / self.image.height,
        )


class Mesh:
    def __init__(self):
        self.faces = []
        self.face_normals = {}

    def face(self, points, material, uv=None, normals=None):
        if uv is None:
            uv = [
                (
                    0.5 + 0.46 * math.cos(i * math.tau / len(points)),
                    0.5 + 0.46 * math.sin(i * math.tau / len(points)),
                )
                for i in range(len(points))
            ]
        if normals is not None:
            self.face_normals[len(self.faces)] = [tuple(n) for n in normals]
        self.faces.append(([tuple(p) for p in points], material, list(uv)))

    def box(self, x0, x1, y0, y1, z0, z1, color):
        a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
        e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
        for points in [
            (a, d, c, b),
            (e, f, g, h),
            (a, b, f, e),
            (d, h, g, c),
            (a, e, h, d),
            (b, c, g, f),
        ]:
            self.face(points, color)

    def segment(self, a, b, radius, color, sides=8):
        axis = [b[i] - a[i] for i in range(3)]
        length = math.sqrt(sum(x * x for x in axis))
        if length <= 1e-8:
            raise ValueError("zero-length segment")
        axis = [x / length for x in axis]
        ref = (1, 0, 0) if abs(axis[0]) < 0.8 else (0, 1, 0)
        u = (
            axis[1] * ref[2] - axis[2] * ref[1],
            axis[2] * ref[0] - axis[0] * ref[2],
            axis[0] * ref[1] - axis[1] * ref[0],
        )
        length = math.sqrt(sum(x * x for x in u))
        u = [x / length for x in u]
        v = (
            axis[1] * u[2] - axis[2] * u[1],
            axis[2] * u[0] - axis[0] * u[2],
            axis[0] * u[1] - axis[1] * u[0],
        )
        rings = [
            [
                (
                    p[j]
                    + radius
                    * (
                        u[j] * math.cos(i * math.tau / sides)
                        + v[j] * math.sin(i * math.tau / sides)
                    )
                )
                for j in range(3)
            ]
            for p in (a, b)
            for i in range(sides)
        ]
        bottom, top = rings[:sides], rings[sides:]
        self.face(bottom[::-1], color)
        self.face(top, color)
        for i in range(sides):
            j = (i + 1) % sides
            self.face([bottom[i], bottom[j], top[j], top[i]], color)

    def frustum(self, x, y, z, r0, r1, height, color, sides=8):
        a = [
            (
                x + r0 * math.cos(i * math.tau / sides),
                y + r0 * math.sin(i * math.tau / sides),
                z,
            )
            for i in range(sides)
        ]
        self.face(list(reversed(a)), color)
        if r1 == 0:
            for i in range(sides):
                self.face([a[i], a[(i + 1) % sides], (x, y, z + height)], color)
        else:
            b = [
                (
                    x + r1 * math.cos(i * math.tau / sides),
                    y + r1 * math.sin(i * math.tau / sides),
                    z + height,
                )
                for i in range(sides)
            ]
            self.face(b, color)
            for i in range(sides):
                j = (i + 1) % sides
                self.face([a[i], a[j], b[j], b[i]], color)

    def ellipsoid(self, x, y, z, rx, ry, rz, color, sides=8, rings=4):
        rows = [
            [
                (
                    x + rx * math.cos(phi) * math.cos(i * math.tau / sides),
                    y + ry * math.cos(phi) * math.sin(i * math.tau / sides),
                    z + rz * math.sin(phi),
                )
                for i in range(sides)
            ]
            for phi in [-math.pi / 2 + j * math.pi / rings for j in range(1, rings)]
        ]
        for i in range(sides):
            j = (i + 1) % sides
            self.face([(x, y, z - rz), rows[0][j], rows[0][i]], color)
            self.face([rows[-1][i], rows[-1][j], (x, y, z + rz)], color)
        for a, b in zip(rows, rows[1:]):
            for i in range(sides):
                j = (i + 1) % sides
                self.face([a[i], a[j], b[j], b[i]], color)

    def torus(self, x, y, z, radius, tube, color, sides=12, rings=4):
        rows = [
            [
                (
                    x
                    + (radius + tube * math.cos(j * math.tau / rings))
                    * math.cos(i * math.tau / sides),
                    y
                    + (radius + tube * math.cos(j * math.tau / rings))
                    * math.sin(i * math.tau / sides),
                    z + tube * math.sin(j * math.tau / rings),
                )
                for j in range(rings)
            ]
            for i in range(sides)
        ]
        for i in range(sides):
            k = (i + 1) % sides
            for j in range(rings):
                l = (j + 1) % rings
                self.face([rows[i][j], rows[k][j], rows[k][l], rows[i][l]], color)

    def smooth(self, materials):
        """Compute vertex normals after geometry edits; materials separate hard edges."""
        materials = set(materials)
        totals = {}
        for points, material, uv in self.faces:
            if material not in materials:
                continue
            a = [points[1][j] - points[0][j] for j in range(3)]
            b = [points[2][j] - points[0][j] for j in range(3)]
            normal = [
                a[(j + 1) % 3] * b[(j + 2) % 3] - a[(j + 2) % 3] * b[(j + 1) % 3]
                for j in range(3)
            ]
            length = math.sqrt(sum(q * q for q in normal))
            if length < 1e-12:
                raise ValueError("Cannot smooth a degenerate face")
            for point in points:
                total = totals.setdefault((material, point), [0.0, 0.0, 0.0])
                for j in range(3):
                    total[j] += normal[j] / length
        for i, (points, material, uv) in enumerate(self.faces):
            if material not in materials:
                continue
            normals = []
            for point in points:
                normal = totals[material, point]
                length = math.sqrt(sum(q * q for q in normal))
                if length < 1e-12:
                    raise ValueError("Opposing faces have no shared smooth normal")
                normals.append(tuple(q / length for q in normal))
            self.face_normals[i] = normals
        return self

    def transformed(self, degrees=0, dx=0, dy=0, dz=0, scale=1):
        out = Mesh()
        c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
        for index, (points, material, uv) in enumerate(self.faces):
            out.face(
                [
                    (
                        dx + scale * (x * c - y * s),
                        dy + scale * (x * s + y * c),
                        dz + scale * z,
                    )
                    for x, y, z in points
                ],
                material,
                uv,
                (
                    [
                        (x * c - y * s, x * s + y * c, z)
                        for x, y, z in self.face_normals[index]
                    ]
                    if index in self.face_normals
                    else None
                ),
            )
        return out

    def add(self, other):
        offset = len(self.faces)
        self.face_normals.update(
            {offset + i: normals for i, normals in other.face_normals.items()}
        )
        self.faces.extend(other.faces)

    def write(self, path, atlas):
        lines = ["mtllib placeables.mtl", "usemtl atlas"]
        offset = normal_offset = 0
        for index, (points, material, uv) in enumerate(self.faces):
            if len(points) != len(uv):
                raise ValueError("UV count does not match face vertices")
            normals = self.face_normals.get(index)
            if normals is not None and len(normals) != len(points):
                raise ValueError("Normal count does not match face vertices")
            lines.extend("v %.7f %.7f %.7f" % p for p in points)
            lines.extend("vt %.8f %.8f" % atlas.uv(material, u, v) for u, v in uv)
            if normals is not None:
                lines.extend("vn %.7f %.7f %.7f" % n for n in normals)
                ids = [
                    f"{offset+i}/{offset+i}/{normal_offset+i}"
                    for i in range(1, len(points) + 1)
                ]
                normal_offset += len(points)
            else:
                ids = [f"{offset+i}/{offset+i}" for i in range(1, len(points) + 1)]
            lines.append("f " + " ".join(ids))
            offset += len(points)
        path.write_text("\n".join(lines) + "\n")

    def triangles(self):
        return sum(len(points) - 2 for points, _, _ in self.faces)
