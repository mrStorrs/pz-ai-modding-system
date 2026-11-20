"""Source-fitted closed vegetable crate for the HavenFall storage sprite."""

from PIL import Image
from model_geometry import Mesh
from projected_solid_finish import finish_source_surfaces

NAME = "HavenFall-Storage-01_32"
PREFIX = "havenfall_vegetable_crate_"


def _box(mesh, *args):
    bounds, material = args[:-1], args[-1]
    start = len(mesh.faces)
    mesh.box(*bounds, material)
    for i in range(start, len(mesh.faces)):
        points, key, _ = mesh.faces[i]
        spans = [
            max(p[a] for p in points) - min(p[a] for p in points) for a in range(3)
        ]
        a = max(range(3), key=lambda axis: spans[axis])
        b = max((axis for axis in range(3) if axis != a), key=lambda axis: spans[axis])
        uv = [
            (
                (p[a] - min(q[a] for q in points)) / spans[a],
                (p[b] - min(q[b] for q in points)) / spans[b],
            )
            for p in points
        ]
        mesh.faces[i] = (points, key, uv)


def _tri_prism(mesh, points, z0, z1, material):
    ring = list(points)
    area = sum(
        ring[i][0] * ring[(i + 1) % 3][1] - ring[(i + 1) % 3][0] * ring[i][1]
        for i in range(3)
    )
    if area < 0:
        ring.reverse()
    bottom = [(x, y, z0) for x, y in ring]
    top = [(x, y, z1) for x, y in ring]
    mesh.face(bottom[::-1], material)
    mesh.face(top, material)
    for i in range(3):
        j = (i + 1) % 3
        mesh.face([bottom[i], bottom[j], top[j], top[i]], material)


def _prism(mesh, base, offset, material):
    top = [tuple(base[i][j] + offset[j] for j in range(3)) for i in range(3)]
    faces = [list(reversed(base)), top]
    faces.extend(
        [[base[i], base[(i + 1) % 3], top[(i + 1) % 3], top[i]] for i in range(3)]
    )
    volume = 0.0
    for face in faces:
        for j in range(1, len(face) - 1):
            a, b, c = face[0], face[j], face[j + 1]
            volume += (
                a[0] * (b[1] * c[2] - b[2] * c[1])
                + a[1] * (b[2] * c[0] - b[0] * c[2])
                + a[2] * (b[0] * c[1] - b[1] * c[0])
            ) / 6
    if volume < 0:
        faces = [list(reversed(face)) for face in faces]
    for face in faces:
        mesh.face(face, material)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or name != NAME:
        return None
    wood = {side: PREFIX + "wood_" + side for side in ("xp", "xn", "yp", "yn", "top")}
    dark, iron = PREFIX + "shadow", PREFIX + "iron"
    for key in wood.values():
        if key not in images:
            patch = (
                image.crop((22, 50, 40, 76))
                .resize((64, 64), Image.Resampling.BICUBIC)
                .convert("RGBA")
            )
            patch.putalpha(255)
            images[key] = patch
    images[dark] = Image.new("RGBA", (8, 8), (48, 35, 24, 255))
    images[iron] = Image.new("RGBA", (8, 8), (157, 158, 149, 255))

    m = Mesh()
    # The bottom board bears the crate on the floor and closes the core.
    _box(m, -0.414, 0.414, -0.414, 0.414, 0.0, 0.027, wood["top"])
    # A closed recessed core stays behind the framed, visibly separated panels.
    _box(m, -0.397, 0.397, -0.397, 0.397, 0.018, 0.526, dark)
    # Each wall has three vertical slats behind stout horizontal rails and corner stiles.
    for side in ("yp", "yn"):
        front = -0.431 if side == "yn" else 0.397
        back = -0.397 if side == "yn" else 0.431
        for i in range(3):
            x0 = -0.378 + i * 0.252
            _box(
                m,
                x0,
                x0 + 0.246,
                front - 0.004 if side == "yn" else front,
                back if side == "yn" else back + 0.004,
                0.075,
                0.478,
                wood[side],
            )
        for z0, z1 in ((0.024, 0.080), (0.473, 0.520)):
            _box(
                m,
                -0.417,
                0.417,
                front - 0.012 if side == "yn" else front,
                back if side == "yn" else back + 0.012,
                z0,
                z1,
                wood[side],
            )
        for x in (-0.407, 0.391):
            _box(
                m,
                x,
                x + 0.016,
                front - 0.012 if side == "yn" else front,
                back if side == "yn" else back + 0.012,
                0.047,
                0.501,
                wood[side],
            )
    for side in ("xp", "xn"):
        left, right = (-0.431, -0.397) if side == "xn" else (0.397, 0.431)
        for i in range(3):
            y0 = -0.378 + i * 0.252
            _box(
                m,
                left - 0.004 if side == "xn" else left,
                right if side == "xn" else right + 0.004,
                y0,
                y0 + 0.246,
                0.075,
                0.478,
                wood[side],
            )
        for z0, z1 in ((0.024, 0.080), (0.473, 0.520)):
            _box(
                m,
                left - 0.012 if side == "xn" else left,
                right if side == "xn" else right + 0.012,
                -0.417,
                0.417,
                z0,
                z1,
                wood[side],
            )
        for y in (-0.407, 0.391):
            _box(
                m,
                left - 0.012 if side == "xn" else left,
                right if side == "xn" else right + 0.012,
                y,
                y + 0.016,
                0.047,
                0.501,
                wood[side],
            )
    # Four lid planks read as the visible sealed timber top.
    _box(m, -0.414, 0.414, -0.397, 0.397, 0.507, 0.526, dark)
    for i in range(4):
        y0 = -0.391 + i * 0.1965
        _box(m, -0.414, 0.414, y0, y0 + 0.188, 0.526, 0.545, wood["top"])
    # Each galvanized protector is a top cap and two short, joined side tabs.
    for sx in (-1, 1):
        for sy in (-1, 1):
            xedge = -0.437 if sx < 0 else 0.437
            yedge = -0.437 if sy < 0 else 0.437
            xinner = xedge + (0.11 if sx < 0 else -0.11)
            yinner = yedge + (0.11 if sy < 0 else -0.11)
            _tri_prism(
                m,
                [(xedge, yedge), (xinner, yedge), (xedge, yinner)],
                0.536,
                0.551,
                iron,
            )
            # Triangular folded plates extend down both corner faces and touch
            # the top cap; a small set-back avoids duplicated edge ownership.
            xface = xedge - sx * 0.001
            yface = yedge - sy * 0.001
            xend = xedge + (0.105 if sx < 0 else -0.105)
            yend = yedge + (0.105 if sy < 0 else -0.105)
            _prism(
                m,
                [(xedge, yface, 0.414), (xedge, yface, 0.536), (xend, yface, 0.536)],
                (0, -sy * 0.018, 0),
                iron,
            )
            _prism(
                m,
                [(xface, yedge, 0.414), (xface, yedge, 0.536), (xface, yend, 0.536)],
                (-sx * 0.018, 0, 0),
                iron,
            )

    canvas = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (int(values[4]), int(values[5])))
    # Fit only wood to source-owned paint; metal stays an opaque galvanized material.
    finish_source_surfaces(m, canvas, images, PREFIX, uniform_materials={dark, iron})
    return (
        m,
        "Closed square timber vegetable crate with four-piece lid, three vertical wall slats within framed panels, recessed core and galvanized corner protectors",
    )
