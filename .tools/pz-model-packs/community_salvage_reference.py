"""Reconstruct measured Cathaya salvage components in the source tile coordinate system."""

import math
from PIL import Image, ImageEnhance
from model_geometry import Mesh
from junkpile_materials import worn_finish

RISE = 78.383666


class Assembly:
    def __init__(self, name, values, source, images):
        self.name, self.source, self.images = name, source, images
        self.ox, self.oy = values[4:6]
        self.mesh = Mesh()
        self.count = 0
        self.tiles = {}

    def point(self, u, v, z):
        delta = (u + self.ox - 64) / 64
        total = (v + self.oy - 224 + RISE * z) / 32
        return ((total + delta) / 2, (total - delta) / 2, z)

    def tile(self, corners):
        # Rectify only the four corners of this individual material surface.
        coordinates = tuple(corners)
        if coordinates in self.tiles:
            return self.tiles[coordinates]
        key = f"salvage_{self.name}_{self.count}"
        self.count += 1
        a, b, c, d = corners
        size = tuple(max(4, round(math.dist(a, p))) for p in (b, d))
        image = self.source.transform(
            size,
            Image.Transform.QUAD,
            tuple(v for p in (a, d, c, b) for v in p),
            Image.Resampling.BILINEAR,
        )
        visible = [p for p in image.getdata() if p[3] > 127]
        if not visible:
            raise ValueError(key)
        median = tuple(
            sorted(p[i] for p in visible)[len(visible) // 2] for i in range(3)
        )
        bg = Image.new("RGB", size, median)
        bg.paste(image, mask=image.getchannel("A"))
        self.images[key] = ImageEnhance.Brightness(bg).enhance(1.12).convert("RGBA")
        self.tiles[coordinates] = key
        return key

    def box(self, u, v, left, right, height, z, top=None, leftmat=None, rightmat=None):
        # u,v is the nearest corner of the top. Widths are measured along the iso axes.
        xy = [
            (u, v),
            (u - left, v - left / 2),
            (u - left + right, v - (left + right) / 2),
            (u + right, v - right / 2),
        ]
        lower = [(x, y + height) for x, y in xy]
        topverts = [self.point(x, y, z + height / RISE) for x, y in xy]
        bottom = [(x, y, z) for x, y, _ in topverts]
        uv = [(0, 0), (1, 0), (1, 1), (0, 1)]

        def face(ps, mat):
            self.mesh.face(ps, mat, uv)

        top = top or self.tile(xy)
        leftmat = leftmat or self.tile([xy[1], xy[0], lower[0], lower[1]])
        rightmat = rightmat or self.tile([xy[0], xy[3], lower[3], lower[0]])
        face(topverts, top)
        face(bottom[::-1], leftmat)

        def reverse_finish(material):
            if material not in self.images:
                return material
            color = (
                self.images[material]
                .convert("RGB")
                .resize((1, 1), Image.Resampling.BOX)
                .getpixel((0, 0))
            )
            return worn_finish(self.images, color)

        for i, mat in enumerate(
            [leftmat, reverse_finish(rightmat), reverse_finish(leftmat), rightmat]
        ):
            j = (i + 1) % 4
            face([topverts[j], topverts[i], bottom[i], bottom[j]], mat)
        return z + height / RISE

    def panel(self, quad, z, depth, back="darkwood"):
        # Ordered TL,TR,BR,BL. Put artwork on the front of a thick freestanding panel.
        a, b, c, d = quad
        lo = self.point(*d, z)
        ro = self.point(*c, z)
        lt = self.point(*a, z + (d[1] - a[1]) / RISE)
        rt = self.point(*b, z + (c[1] - b[1]) / RISE)
        face = [lt, rt, ro, lo]
        dx, dy = ro[0] - lo[0], ro[1] - lo[1]
        length = math.hypot(dx, dy)
        rear = [
            (x - dy / length * depth, y + dx / length * depth, h) for x, y, h in face
        ]
        self.mesh.face(face, self.tile(quad), [(0, 0), (1, 0), (1, 1), (0, 1)])
        self.mesh.face(rear[::-1], back)
        for i in range(4):
            j = (i + 1) % 4
            self.mesh.face([face[j], face[i], rear[i], rear[j]], back)


def cushion_chair(scene, x, y, base, fabric, frame, values):
    from community_junkstacks1 import _box, _ellipsoid, _cylinder

    m = scene.mesh
    for side in (-1, 1):
        for end in (-1, 1):
            _cylinder(
                m,
                (x + 0.31 * side, y + 0.25 * end, base),
                (x + 0.31 * side, y + 0.25 * end, base + 0.34),
                0.025,
                8,
                values,
                frame,
                frame,
            )
        _box(
            m,
            x + 0.31 * side,
            y,
            base + 0.015,
            0.045,
            0.57,
            0.035,
            values,
            frame,
            frame,
        )
        _ellipsoid(
            m,
            x + 0.33 * side,
            y,
            base + 0.53,
            0.078,
            0.33,
            0.087,
            values,
            fabric,
            fabric,
            12,
            6,
        )
    _ellipsoid(m, x, y, base + 0.345, 0.36, 0.33, 0.105, values, fabric, fabric, 16, 6)
    _ellipsoid(
        m, x, y - 0.28, base + 0.60, 0.37, 0.095, 0.29, values, fabric, fabric, 16, 8
    )


def collection_bin(s, values):
    from community_junkstacks1 import _box, _ellipsoid, _torus

    blue = "blue"
    x, y, _ = s.point(76, 108, 0)
    for dx in (-0.205, 0.205):
        for dy in (-0.25, 0.25):
            _box(s.mesh, x + dx, y + dy, 0, 0.043, 0.05, 0.16, values, blue, blue)
    _box(s.mesh, x, y, 0.105, 0.47, 0.57, 0.89, values, blue, blue)
    # Barrel-vaulted lid sits flush with both upright side panels.
    for i in range(12):
        angles = [math.pi * i / 12, math.pi * (i + 1) / 12]
        arch = [(x + 0.235 * math.cos(a), 0.995 + 0.23 * math.sin(a)) for a in angles]
        (x0, z0), (x1, z1) = arch
        s.mesh.face(
            [
                (x0, y - 0.285, z0),
                (x0, y + 0.285, z0),
                (x1, y + 0.285, z1),
                (x1, y - 0.285, z1),
            ],
            blue,
        )
        for dy in (-0.285, 0.285):
            face = [(x, y + dy, 0.995), (x1, y + dy, z1), (x0, y + dy, z0)]
            s.mesh.face(face if dy < 0 else face[::-1], blue)
    x, y, _ = s.point(45, 119, 0)
    _ellipsoid(s.mesh, x, y, 0.11, 0.22, 0.27, 0.11, values, "white", "white", 16, 6)
    _ellipsoid(s.mesh, x, y, 0.27, 0.17, 0.20, 0.20, values, "white", "white", 16, 8)
    _ellipsoid(
        s.mesh, x, y + 0.04, 0.41, 0.29, 0.34, 0.17, values, "white", "white", 20, 8
    )
    _torus(
        s.mesh,
        x,
        y + 0.04,
        0.555,
        0.218,
        0.043,
        values,
        "white",
        "white",
        sides=20,
        rings=8,
    )
    _box(s.mesh, x, y - 0.26, 0.39, 0.4, 0.18, 0.41, values, "white", "white")
    _box(s.mesh, x, y - 0.26, 0.79, 0.42, 0.20, 0.034, values, "white", "white")
    for i in range(3):
        _torus(
            s.mesh,
            x + i * 0.037,
            y + 0.04,
            0.635 + i * 0.144,
            0.183,
            0.075,
            values,
            "black",
            "black",
            sides=24,
            rings=8,
        )


def salvaged_door(s, idx, values):
    if idx == 32:
        h = s.box(68, 70, 58, 38, 136, 0, top="metal", leftmat="metal")
        s.panel([(7, 44), (56, 72), (49, 218), (1, 190)], 0, 0.045)
        h = s.box(39, 49, 33, 35, 5, h, top="wood", leftmat="wood", rightmat="wood")
        for u, v in ((20, 30), (39, 18), (54, 27), (43, 39)):
            s.box(u, v, 7, 8, 10, h, top="lightwood", leftmat="tan", rightmat="wood")
    else:
        h = s.box(70, 53, 60, 40, 145, 0, top="metal", leftmat="metal")
        s.panel([(8, 31), (64, 59), (55, 211), (2, 182)], 0, 0.045)
        s.box(87, 36, 14, 16, 8, h, top="wood", leftmat="paper", rightmat="wood")
        s.panel([(59, 15), (77, 21), (67, 45), (50, 41)], h, 0.02, "pink")


def pipe_carton(s, idx, values):
    from community_junkstacks1 import _cylinder

    h = s.box(59, 109, 44, 51, 66, 0, top="blue")
    h = s.box(59, 56, 40, 39, 48, h, top="tan")
    for u, v, layer in ((62, 47, 0), (69, 42, 0), (66, 36, 1)):
        x, y, _ = s.point(u, v, h + layer * 0.12 + 0.075)
        _cylinder(
            s.mesh,
            (x - 0.46, y, h + layer * 0.12 + 0.075),
            (x, y, h + layer * 0.12 + 0.075),
            0.078,
            12,
            values,
            "metal",
            "metal",
            inner_radius=0.055,
        )
    s.box(78, 20, 14, 10, 25, h, top="rust", leftmat="rust", rightmat="rust")


def flagged_fridge(s, idx, values):
    from community_junkstacks1 import _cylinder

    h = s.box(31, 53, 29, 55, 115, 0, top="white", leftmat="white", rightmat="white")
    # Four shallow folds carry contiguous quarters of this flag alone.
    for i in range(4):
        x0, x1 = 43 + i * 11.4, 43 + (i + 1) * 11.4
        quad = [
            (x0, 58 - i * 5.4),
            (x1, 58 - (i + 1) * 5.4),
            (x1, 136 - (i + 1) * 5.3),
            (x0, 136 - i * 5.3),
        ]
        z = (168 - 136) / RISE + (i % 2) * 0.008
        s.panel(quad, z, 0.012, "maroon")
    sign = s.tile([(1, 134), (28, 143), (28, 177), (1, 168)])
    rim = [
        (0.30, 0.04),
        (0.72, 0.04),
        (0.97, 0.28),
        (0.97, 0.73),
        (0.72, 0.96),
        (0.28, 0.96),
        (0.04, 0.72),
        (0.04, 0.28),
    ]
    vertices = [
        s.point(1 + 27 * u, 134 + 9 * u + 34 * v, (0.96 - v) * 34 / RISE)
        for u, v in rim
    ]
    rear = [(x - 0.012, y - 0.012, z) for x, y, z in vertices]
    s.mesh.face(vertices, sign, rim)
    s.mesh.face(rear[::-1], "metal")
    for j in range(8):
        k = (j + 1) % 8
        s.mesh.face([vertices[k], vertices[j], rear[j], rear[k]], "metal")
    for u, v, mat in ((15, 34, "green"), (24, 40, "wood")):
        x, y, _ = s.point(u, v, h)
        _cylinder(s.mesh, (x, y, h), (x, y, h + 0.21), 0.047, 10, values, mat, mat)


def chair_and_radio(s, idx, values):
    from community_junkstacks1 import _chair, _toilet

    h = s.box(61, 151, 57, 57, 11, 0, top="wood", leftmat="wood", rightmat="wood")
    h = s.box(59, 118, 34, 52, 32, h, top="darkwood")
    x, y, _ = s.point(76, 91, h)
    _chair(s.mesh, x, y, h, 0.58, 0.56, 1.05, values, "metal", "metal")
    s.box(50, 74, 12, 13, 25, h, top="metal")
    x, y, _ = s.point(24, 117, 0.18)
    _toilet(s.mesh, x, y, 0.14, 0.38, 0.53, 0.69, values, "white", "white")


def filing_cabinet(s, idx, values):
    from community_junkstacks1 import _cylinder

    h = s.box(46, 151, 43, 31, 90, 0, top="metal")
    h = s.box(51, 114, 31, 20, 21, h, top="darkmetal")
    for u, v, z in ((43, 98, h), (47, 88, h + 0.12)):
        s.box(u, v, 8, 8, 10, z, top="tan", leftmat="wood", rightmat="tan")
    x, y, _ = s.point(89, 211, 0)
    for dx, dy in ((-0.21, -0.14), (0.26, -0.11), (0, 0.26)):
        _cylinder(
            s.mesh,
            (x + dx, y + dy, 0.02),
            (x, y, 0.16),
            0.021,
            8,
            values,
            "yellow",
            "yellow",
        )
    _cylinder(s.mesh, (x, y, 0.13), (x, y, 1.09), 0.023, 10, values, "yellow", "yellow")


def salvage_shelf(s, idx, values):
    from community_junkstacks1 import _cylinder, _ellipsoid, _tapered_cone

    if idx == 47:
        u, v, left, right, height = 83, 50, 54, 29, 150
    else:
        u, v, left, right, height = 49, 93, 43, 40, 124
    for du, dv in (
        (0, 0),
        (-left, -left / 2),
        (right, -right / 2),
        (right - left, -(left + right) / 2),
    ):
        s.box(
            u + du,
            v + dv,
            2,
            2,
            height,
            0,
            top="metal",
            leftmat="darkmetal",
            rightmat="metal",
        )
    if idx == 47:
        for offset in (0, -left + 2):
            s.box(
                u + offset,
                v + offset / 2,
                2,
                right,
                height,
                0,
                top="metal",
                leftmat="metal",
                rightmat="metal",
            )
        for j in range(4):
            u1, v1 = 53 + j * 7, 127 + j * 3
            x, y, z = s.point(u1, v1, height * 0.36 / RISE + 0.03)
            _ellipsoid(
                s.mesh, x, y, z, 0.060, 0.055, 0.05, values, "paper", "paper", 8, 4
            )
    for fraction in (0, 0.36, 0.7, 1):
        z = height / RISE * fraction
        s.box(
            u,
            v + height * (1 - fraction),
            left,
            right,
            3,
            z,
            top="metal",
            leftmat="metal",
            rightmat="metal",
        )
    if idx == 47:
        for u, v, j in ((84, 36, 0), (89, 32, 0), (86, 28, 1)):
            x, y, z = s.point(u, v, height / RISE + 0.04 + j * 0.075)
            _cylinder(
                s.mesh,
                (x - 0.46, y, z),
                (x, y, z),
                0.048,
                10,
                values,
                "metal",
                "metal",
                inner_radius=0.033,
            )
        h = s.box(38, 145, 36, 26, 54, 0, top="green")
        s.box(38, 140, 37, 28, 5, h, top=None, leftmat="green", rightmat="green")
        for j, mat in enumerate(("red", "blue", "orange")):
            s.box(
                53 + 11 * j,
                66 + j * 4,
                7,
                5,
                8,
                height * 0.70 / RISE,
                top=mat,
                leftmat=mat,
                rightmat=mat,
            )
    else:
        s.panel([(54, 68), (103, 39), (108, 194), (61, 221)], 0, 0.045, "maroon")
        x, y, _ = s.point(68, 52, height / RISE)
        _tapered_cone(
            s.mesh, x, y, height / RISE + 0.04, 0.56, 0.31, values, "orange", "orange"
        )


def stacked_ovens(s, idx, values):
    from community_junkstacks1 import _cylinder

    h = s.box(54, 148, 52, 59, 32, 0, top="wood")
    for u, v, l, r, ht in (
        (77, 96, 40, 27, 35),
        (77, 65, 40, 27, 33),
        (75, 28, 34, 18, 23),
    ):
        h = s.box(u, v, l, r, ht, h)
    s.box(59, 134, 35, 15, 13, 32 / RISE, top="maroon")
    for u, v, ht, z, mat in (
        (20, 121, 21, 32 / RISE, "blue"),
        (38, 122, 14, 45 / RISE, "maroon"),
        (89, 51, 16, 100 / RISE, "maroon"),
    ):
        x, y, _ = s.point(u, v, z)
        _cylinder(s.mesh, (x, y, z), (x, y, z + ht / RISE), 0.081, 12, values, mat, mat)


def upholstered_chair(s, idx, values):
    from community_junkstacks1 import _cylinder

    if idx == 57:
        h = s.box(61, 120, 57, 60, 38, 0, top="wood")
        x, y, _ = s.point(64, 86, h)
        cushion_chair(s, x, y, h, "wood", "darkwood", values)
        for dx, mat in ((-0.11, "green"), (0.13, "tan")):
            _cylinder(
                s.mesh,
                (x + dx, y, h + 0.46),
                (x + dx, y, h + 0.67),
                0.042,
                10,
                values,
                mat,
                mat,
            )
        for u, v, mat in (
            (12, 112, "red"),
            (31, 122, "paper"),
            (52, 132, "blue"),
            (73, 131, "blue"),
            (94, 120, "paper"),
        ):
            pts = [
                s.point(u - 7, v - 5, 0.39),
                s.point(u + 7, v + 2, 0.39),
                s.point(u, v + 23, 0.13),
            ]
            s.mesh.face(pts, mat)
            s.mesh.face(pts[::-1], mat)
    else:
        x, y, _ = s.point(61, 117, 0)
        cushion_chair(s, x, y, 0, "blue", "darkmetal", values)
        h = s.box(43, 65, 24, 21, 17, 0.43, top="paper", leftmat="tan", rightmat="wood")
        s.box(34, 28, 17, 31, 30, h, top="paper")
        s.box(
            86,
            124,
            17,
            21,
            1,
            0,
            top=s.tile([(76, 101), (107, 111), (90, 124), (61, 114)]),
            leftmat="paper",
            rightmat="paper",
        )


def fenced_salvage(s, idx, values):
    from community_junkstacks1 import _cylinder, _torus

    if idx == 63:
        h = s.box(
            53, 131, 44, 56, 78, 0, top="darkwood", leftmat="darkwood", rightmat="wood"
        )
        h = s.box(50, 87, 34, 46, 44, h, top="wood", leftmat="wood", rightmat="wood")
        s.panel([(4, 56), (40, 70), (43, 217), (10, 199)], 0, 0.03)
        s.panel([(50, 116), (111, 90), (114, 200), (53, 235)], 0, 0.05)
        s.box(36, 35, 17, 16, 24, h)
        x, y, _ = s.point(81, 52, h)
        _torus(s.mesh, x, y, h + 0.2, 0.17, 0.065, values, "black", "black", axis="y")
    else:
        h = s.box(
            36, 42, 34, 51, 115, 0, top="white", leftmat="white", rightmat="white"
        )
        x, y, _ = s.point(35, 180, 0)
        cushion_chair(s, x, y, 0, "blue", "darkmetal", values)
        # The wire cart side is open between its horizontal and vertical rods.
        lo = s.point(47, 185, 0)
        hi = s.point(97, 159, 0)
        for j in range(11):
            t = j / 10
            x, y = (lo[k] + (hi[k] - lo[k]) * t for k in (0, 1))
            _cylinder(
                s.mesh, (x, y, 0.02), (x, y, 1.82), 0.008, 5, values, "metal", "metal"
            )
        for j in range(16):
            z = 0.02 + j * 0.12
            _cylinder(
                s.mesh, (*lo[:2], z), (*hi[:2], z), 0.008, 5, values, "metal", "metal"
            )


def crt_table(s, idx, values):

    # Two deep CRT housings face away from the observer on the timber table.
    h = 0.80
    for u, v in ((11, 97), (62, 123), (109, 101), (59, 76)):
        s.box(u, v, 3.4, 3.4, 62, 0, top="wood", leftmat="wood", rightmat="darkwood")
    h = s.box(63, 120, 59, 54, 6, h, top="wood", leftmat="wood", rightmat="wood")
    for u, v in ((64, 67), (87, 48)):
        s.box(u, v, 51, 22, 30, h, top="metal")
        # A sloping back cover bridges the high bezel and short rear casing.
        xy = [(u, v), (u - 51, v - 25.5), (u - 29, v - 36.5), (u + 22, v - 11)]
        ps = [
            (*s.point(x, y, h + 30 / RISE)[:2], h + (30 if j < 2 else 47) / RISE)
            for j, (x, y) in enumerate(xy)
        ]
        s.mesh.face(ps, "metal")
        lo = [(x, y, h + 30 / RISE - 0.001) for x, y, _ in ps]
        for j in (1, 2, 3):
            k = (j + 1) % 4
            wall = [ps[k], ps[j], lo[j], lo[k]]
            s.mesh.face(wall, "metal")


def oven_and_tv(s, idx, values):
    from community_junkstacks1 import _cylinder

    h = s.box(69, 114, 59, 36, 47, 0, top="green")
    h = s.box(70, 98, 62, 36, 16, h, top="green")
    s.box(52, 44, 34, 30, 37, h, top="darkmetal")
    s.panel([(39, 133), (63, 145), (58, 171), (33, 157)], 0, 0.03, "paper")
    for u, v, r, mat in ((80, 85, 5, "blue"), (69, 89, 4, "rust")):
        x, y, _ = s.point(u, v, h)
        _cylinder(s.mesh, (x, y, h), (x, y, h + 0.17), r / 64, 10, values, mat, mat)


def boxed_tires(s, idx, values):
    from community_junkstacks1 import _torus

    h = s.box(
        61, 214, 57, 55, 31, 0, top="black", leftmat="metal", rightmat="darkmetal"
    )
    h = s.box(62, 142, 47, 49, 59, h)
    h = s.box(63, 104, 37, 37, 35, h, top="tan")
    for u, v, axis in ((45, 85, "y"), (78, 85, "z")):
        r = 0.195
        x, y, _ = s.point(u, v, h)
        _torus(
            s.mesh,
            x,
            y,
            h + (0.24 if axis == "y" else 0.067),
            r,
            0.070,
            values,
            "black",
            "black",
            sides=20,
            rings=8,
            axis=axis,
        )


def generator_table(s, idx, values):
    from community_junkstacks1 import _cylinder

    h = s.box(64, 143, 26, 40, 31, 0, top="metal")
    for u in (19, 85):
        x, y, _ = s.point(u, 151, 0)
        _cylinder(s.mesh, (x, y, 0), (x, y, h), 0.040, 10, values, "yellow", "yellow")
    h = s.box(58, 139, 53, 51, 3, h, top="lightwood", leftmat="wood", rightmat="wood")
    h = s.box(56, 83, 40, 40, 45, h)
    h = s.box(60, 48, 33, 37, 30, h)
    for u, v in ((45, 27), (64, 23), (57, 32)):
        s.box(u, v, 8, 9, 8, h, top="tan", leftmat="wood", rightmat="tan")


def tire_dresser(s, idx, values):
    from community_junkstacks1 import _cylinder, _torus

    h = s.box(37, 53, 34, 35, 63, 0, top="lightwood", leftmat="lightwood")
    h = s.box(38, 43, 36, 37, 9, h, top="wood", leftmat="wood", rightmat="darkwood")
    x, y, _ = s.point(50, 28, h)
    _torus(
        s.mesh, x, y, h + 0.08, 0.22, 0.075, values, "black", "black", sides=20, rings=8
    )
    s.panel([(70, 15), (94, 3), (101, 106), (75, 120)], 0, 0.042)
    x, y, _ = s.point(57, 118, 0)
    _cylinder(s.mesh, (x, y, 0), (x, y, 0.26), 0.052, 10, values, "orange", "orange")


def tv_cabinet(s, idx, values):
    h = s.box(71, 98, 49, 37, 59, 0, top="lightwood")
    s.box(36, 25, 19, 42, 49, h, top="darkmetal")
    s.box(75, 58, 23, 26, 29, h, top="darkwood")
    for u in (8, 18):
        s.panel([(u, 50), (u + 6, 53), (u + 4, 149), (u - 2, 146)], 0, 0.042)


def medical_cart(s, idx, values):
    for u, v in ((4, 92), (49, 114), (81, 97), (105, 90)):
        s.box(u, v, 1.6, 2, 20, 0, top="metal", leftmat="darkmetal", rightmat="metal")
    h = s.box(
        48,
        111,
        46,
        32,
        3,
        20 / RISE,
        top="lightwood",
        leftmat="metal",
        rightmat="metal",
    )
    h = s.box(46, 74, 39, 27, 30, h, top="black", leftmat="metal")
    s.box(53, 37, 43, 23, 30, h)
    for u in (81, 101):
        s.box(u, 60, 2, 2, 55, 0, top="metal", leftmat="metal", rightmat="metal")
    s.box(82, 59, 16, 23, 3, 55 / RISE, top="metal", leftmat="metal", rightmat="metal")


def blue_door(s, idx, values):
    h = s.box(41, 125, 40, 41, 47, 0, top="black")
    s.box(49, 67, 21, 28, 44, h, top="white", leftmat="white", rightmat="white")
    s.panel([(48, 31), (97, 3), (104, 154), (55, 183)], 0, 0.038, "blue")


def shipping_crates(s, idx, values):
    h = s.box(54, 123, 49, 56, 50, 0, top="wood")
    h = s.box(54, 78, 48, 55, 45, h, top="wood")
    h = s.box(46, 49, 28, 25, 29, h, top="tan")
    for u, v, w, mat in (
        (46, 29, 9, "maroon"),
        (61, 23, 8, "tan"),
        (35, 17, 6, "lightblue"),
    ):
        s.box(u, v, w, w, 9, h, top=mat, leftmat=mat, rightmat=mat)
    for u in (29, 39):
        s.panel([(u, 63), (u + 5, 65), (u + 3, 174), (u - 2, 172)], 0, 0.04)


def vent_cabinet(s, idx, values):
    from community_junkstacks1 import _tapered_cone

    h = s.box(28, 81, 26, 60, 84, 0, top="metal")
    s.box(33, 51, 23, 26, 22, h, top="darkwood")
    x, y, _ = s.point(61, 36, h)
    _tapered_cone(s.mesh, x, y, h, 0.45, 0.23, values, "orange", "orange")
    s.panel([(42, 64), (64, 54), (71, 155), (43, 170)], 0, 0.04)


def stacked_cartons(s, idx, values):
    # Four courses, each with two columns by three rows of separate cartons.
    for layer in range(4):
        for col in range(2):
            for row in range(3):
                u = 61 - col * 30 + row * 19
                v = 59 + layer * 35 - col * 15 - row * 9.5
                s.box(
                    u,
                    v,
                    29.6,
                    18.7,
                    34.7,
                    (3 - layer) * 35 / RISE,
                    top="tan" if layer else None,
                    leftmat=s.tile([(34, 47), (57, 58), (57, 85), (34, 75)]),
                    rightmat=s.tile([(65, 61), (85, 51), (85, 76), (65, 86)]),
                )


def signed_dresser(s, idx, values):
    h = s.box(
        60,
        84,
        58,
        35,
        65,
        0,
        top="white",
        leftmat=s.tile([(6, 66), (35, 80), (35, 109), (6, 94)]),
    )
    for k in range(3):
        s.box(
            47,
            76 + k * 20,
            41,
            2.4,
            18,
            (2 - k) * 20 / RISE,
            top="white",
            rightmat="white",
        )
    s.box(56, 32, 46, 19, 41, h, top="darkmetal")
    s.panel([(2, 95), (37, 113), (37, 151), (2, 130)], 0, 0.025)
    s.panel([(47, 54), (63, 61), (49, 156), (36, 150)], 0, 0.032, "orange")


def green_cabinet(s, idx, values):
    h = s.box(57, 96, 55, 43, 116, 0, top="green")
    # Steel shelf with its striped clock below the upper tray.
    for u, v in ((9, 69), (57, 92), (88, 76), (42, 53)):
        s.box(u, v, 1.7, 1.7, 23, h, top="metal", leftmat="darkmetal", rightmat="metal")
    s.panel([(24, 55), (57, 69), (57, 83), (24, 69)], h + 0.015, 0.025)
    h = s.box(
        56, 64, 43, 34, 3, h + 23 / RISE, top="paper", leftmat="metal", rightmat="metal"
    )
    h = s.box(56, 39, 25, 22, 23, h, top="tan")
    s.box(54, 20, 21, 18, 16, h)


def tool_dresser(s, idx, values):
    from community_junkstacks1 import _cone

    h = s.box(74, 100, 70, 51, 61, 0, top="lightwood")
    for i in range(3):
        s.box(
            74,
            100 + i * 20,
            2.5,
            47,
            17,
            (2 - i) * 20 / RISE,
            top="lightwood",
            leftmat="wood",
        )
    s.box(
        61, 93, 60, 62, 4, h - 0.015, top="wood", leftmat="wood", rightmat="lightwood"
    )
    s.box(78, 48, 15, 24, 25, h + 0.035, top="black")
    s.box(43, 37, 30, 21, 32, h + 0.035, top="green")
    x, y, z = s.point(52, 71, h + 0.035)
    _cone(s.mesh, x, y, z, 0.09, 0.09, 0.22, values, "orange", "orange")


def brick_pedestal(s, idx, values):
    from community_junkstacks1 import _tapered_cone

    h = s.box(43, 69, 40, 40, 93, 0, top="paper")
    h = s.box(28, 53, 23, 17, 3, h, top="orange", leftmat="rust", rightmat="rust")
    x, y, z = s.point(28, 43, h)
    _tapered_cone(s.mesh, x, y, z, 0.54, 0.30, values, "orange", "orange")
    s.box(65, 47, 12, 10, 8, 93 / RISE)


def pallet_rubbish(s, idx, values):
    from community_junkstacks1 import _ellipsoid

    for i in range(6):
        v = 64 + i * 10.7
        s.box(61, v, 58, 59, 8, (5 - i) * 10.7 / RISE, top="wood")
        if i:
            for u, y in ((10, v - 24), (60, v - 1), (110, v - 24)):
                s.box(
                    u,
                    y,
                    4,
                    4,
                    3,
                    (5 - i) * 10.7 / RISE + 8 / RISE,
                    top="wood",
                    leftmat="darkwood",
                    rightmat="wood",
                )
    h = 61.5 / RISE
    for u, v, r, mat in [
        (63, 17, 13, "paper"),
        (95, 26, 12, "paper"),
        (42, 19, 10, "tan"),
        (29, 42, 12, "paper"),
        (51, 43, 12, "darkwood"),
        (75, 46, 12, "paper"),
        (19, 33, 8, "tan"),
        (94, 35, 9, "darkmetal"),
    ]:
        x, y, z = s.point(u, v, h + 0.10)
        patch = s.tile([(u - 5, v - 4), (u + 5, v - 4), (u + 5, v + 3), (u - 5, v + 3)])
        _ellipsoid(s.mesh, x, y, z, r / 65, r / 70, r / 106, values, patch, patch, 8, 4)
    s.box(
        64,
        40,
        16,
        14,
        5,
        h + 0.09,
        top=s.tile([(43, 18), (66, 21), (78, 36), (55, 35)]),
        leftmat="green",
        rightmat="green",
    )
    for u, v, quad in (
        (26, 38, [(9, 30), (25, 26), (35, 31), (19, 36)]),
        (81, 51, [(69, 46), (85, 40), (94, 45), (76, 52)]),
    ):
        s.box(
            u, v, 9, 8, 3, h + 0.04, top=s.tile(quad), leftmat="paper", rightmat="wood"
        )


def mailbox_and_toilet(s, idx, values):
    collection_bin(s, values)


SCENES = {
    "DylansJunkstacks01_53": stacked_ovens,
    "DylansJunkstacks01_24": pallet_rubbish,
    "DylansJunkstacks01_26": green_cabinet,
    "DylansJunkstacks01_27": tool_dresser,
    "DylansJunkstacks01_28": pipe_carton,
    "DylansJunkstacks01_32": salvaged_door,
    "DylansJunkstacks01_34": chair_and_radio,
    "DylansJunkstacks01_41": signed_dresser,
    "DylansJunkstacks01_42": flagged_fridge,
    "DylansJunkstacks01_43": salvaged_door,
    "DylansJunkstacks01_44": mailbox_and_toilet,
    "DylansJunkstacks01_45": filing_cabinet,
    "DylansJunkstacks01_46": boxed_tires,
    "DylansJunkstacks01_47": salvage_shelf,
    "DylansJunkstacks01_50": generator_table,
    "DylansJunkstacks01_52": tire_dresser,
    "DylansJunkstacks01_54": tv_cabinet,
    "DylansJunkstacks01_56": brick_pedestal,
    "DylansJunkstacks01_57": upholstered_chair,
    "DylansJunkstacks01_58": salvage_shelf,
    "DylansJunkstacks01_60": upholstered_chair,
    "DylansJunkstacks01_61": medical_cart,
    "DylansJunkstacks01_63": fenced_salvage,
    "DylansJunkstacks01_9": oven_and_tv,
    "DylansJunkstacks02_11": vent_cabinet,
    "DylansJunkstacks02_21": fenced_salvage,
    "DylansJunkstacks02_5": blue_door,
    "DylansJunkstacks02_50": crt_table,
    "DylansJunkstacks02_59": stacked_cartons,
    "DylansJunkstacks02_7": shipping_crates,
}
NAMES = frozenset(SCENES)


def make(name, values, source, images):
    s = Assembly(name, values, source, images)
    SCENES[name](s, int(name.rsplit("_", 1)[1]), values)
    # Viewpoint's right vector at the reference camera looks along +Y and -X.
    oriented = Mesh()
    for polygon, material, uv in s.mesh.faces:
        oriented.face([(y, x, z) for x, y, z in reversed(polygon)], material, uv[::-1])
    return (
        oriented,
        "Individually measured salvage components reconstructed from tile artwork.",
    )
