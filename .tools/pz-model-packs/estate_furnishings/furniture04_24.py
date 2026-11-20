"""Source-projected closed model for the Estate 39 Ro-MG AC-04 chest."""

from PIL import Image
import hashlib
from model_geometry import Mesh

NAMES = {f"robin_furniture04_{i}" for i in range(24, 28)}
EXPECTED = {
    "robin_furniture04_24": (
        "E",
        "51839d114a6edd17b2afa919f0dfdcd981e3aff673fd33320afc964380e2a15b",
    ),
    "robin_furniture04_25": (
        "S",
        "b34f4bdffae57d5c906548864b96be5d4d99e9f3f4ece6a74a7c5f8e71ce9200",
    ),
    "robin_furniture04_26": (
        "W",
        "c0edc9bb649e6eeb144dc5af7a04b8d34b17899acbdba5698638c1cc3b2910e7",
    ),
    "robin_furniture04_27": (
        "N",
        "76528f7d1f5da82535e31064944332a6ac347cd4374ca0799da146f9e4f9e390",
    ),
}


def _uv(p, turn=0):
    x, y, z = p
    a = {0: 0, 90: 1, 180: 2, 270: 3}[turn]
    if a == 1:
        x, y = -y, x
    elif a == 2:
        x, y = -x, -y
    elif a == 3:
        x, y = y, -x
    return (
        (64.0 + 64.0 * (x - y)) / 127.0,
        (224.0 + 32.0 * (x + y) - 78.383666 * z) / 255.0,
    )


def _ring(x0, x1, y0, y1, chamfer, z):
    return [
        (x0 + chamfer, y0, z),
        (x1 - chamfer, y0, z),
        (x1, y0 + chamfer, z),
        (x1, y1 - chamfer, z),
        (x1 - chamfer, y1, z),
        (x0 + chamfer, y1, z),
        (x0, y1 - chamfer, z),
        (x0, y0 + chamfer, z),
    ]


def _shell(facing):
    mesh = Mesh()
    # Dimensions and anchor preserve the source-proven native projection bounds.
    x0, x1 = -0.4245, 0.1631
    y0, y1 = -0.4322, 0.4354
    c = 0.022
    rings = [
        _ring(x0 + 0.006, x1 - 0.006, y0 + 0.006, y1 - 0.006, c, 0.000),
        _ring(x0 + 0.006, x1 - 0.006, y0 + 0.006, y1 - 0.006, c, 0.045),
        _ring(x0 + 0.024, x1 - 0.024, y0 + 0.024, y1 - 0.024, c, 0.045),
        _ring(x0 + 0.024, x1 - 0.024, y0 + 0.024, y1 - 0.024, c, 0.082),
        _ring(x0, x1, y0, y1, c, 0.102),
        _ring(x0, x1, y0, y1, c, 0.420),
        _ring(x0 - 0.004, x1 + 0.004, y0 - 0.004, y1 + 0.004, c, 0.420),
        _ring(x0 - 0.004, x1 + 0.004, y0 - 0.004, y1 + 0.004, c, 0.493),
        _ring(x0, x1, y0, y1, c, 0.5141),
    ]
    angle = {"E": 0, "S": 90, "W": 180, "N": 270}[facing]

    def rotate(p):
        x, y, z = p
        if angle == 90:
            return (-y, x, z)
        if angle == 180:
            return (-x, -y, z)
        if angle == 270:
            return (y, -x, z)
        return p

    rings = [[rotate(p) for p in ring] for ring in rings]
    # Bottom outward face (the rings are counter-clockwise from above).
    mesh.face(list(reversed(rings[0])), "finish", [_uv(p) for p in reversed(rings[0])])
    for lower, upper in zip(rings, rings[1:]):
        same_z = abs(lower[0][2] - upper[0][2]) < 1e-8
        if same_z:
            for i in range(8):
                j = (i + 1) % 8
                points = [lower[i], lower[j], upper[j], upper[i]]
                mesh.face(points, "finish", [_uv(p) for p in points])
        else:
            for i in range(8):
                j = (i + 1) % 8
                points = [lower[i], lower[j], upper[j], upper[i]]
                mesh.face(points, "finish", [_uv(p) for p in points])
    mesh.face(rings[-1], "finish", [_uv(p) for p in rings[-1]])
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in NAMES:
        return None
    facing, expected_hash = EXPECTED[name]
    if props.get("Facing") != facing or tuple(values[-2:]) != (128, 256):
        raise ValueError(f"Unexpected source metadata for {name}")
    restored = Image.new("RGBA", (int(values[6]), int(values[7])))
    restored.alpha_composite(image.convert("RGBA"), (int(values[4]), int(values[5])))
    if hashlib.sha256(restored.tobytes()).hexdigest() != expected_hash:
        raise ValueError(f"Source canvas changed for {name}")
    if (props.get("GroupName"), props.get("CustomName"), props.get("Surface")) != (
        "Ro-MG AC-04",
        "Chest",
        "17",
    ):
        raise ValueError(f"Unexpected source properties for {name}")
    degree = {"E": 0, "S": 90, "W": 180, "N": 270}
    facing_angle = degree[facing]
    variants = {
        v: f"robin_furniture04_{i}" for i, v in zip((24, 25, 26, 27), (0, 90, 180, 270))
    }
    if source_art is None:
        raise ValueError(
            "All four original views are required for physical face finishes"
        )
    texture_keys = {}
    for turn, source_name in variants.items():
        key = f"estate_ac04_{source_name}_opaque_source"
        texture_keys[turn] = key
        if key in images:
            continue
        source_values, source_image = source_art[source_name]
        if tuple(source_values[-2:]) != (128, 256):
            raise ValueError(f"Unexpected source canvas for {source_name}")
        restored = Image.new("RGBA", (int(source_values[6]), int(source_values[7])))
        restored.alpha_composite(
            source_image.convert("RGBA"), (int(source_values[4]), int(source_values[5]))
        )
        if hashlib.sha256(restored.tobytes()).hexdigest() != EXPECTED[source_name][1]:
            raise ValueError(f"Source canvas changed for {source_name}")
        tex = Image.new(
            "RGBA", (int(source_values[6]), int(source_values[7])), (75, 84, 84, 255)
        )
        crop = source_image.convert("RGBA")
        tex.alpha_composite(crop, (int(source_values[4]), int(source_values[5])))
        # Sprite alpha composites the source; every mapped steel surface stays opaque.
        tex.putalpha(255)
        images[key] = tex
    mesh = _shell(facing)
    camera = (0.6123724357, 0.6123724357, 0.5)
    for i, (points, _material, _uvs) in enumerate(mesh.faces):
        a, b, c = points[:3]
        normal = (
            (b[1] - a[1]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[1] - a[1]),
            (b[2] - a[2]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[2] - a[2]),
            (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]),
        )
        turns = (0, 90, 270, 180)

        def rotated_normal(turn):
            x, y, z = normal
            if turn == 90:
                return -y, x, z
            if turn == 180:
                return -x, -y, z
            if turn == 270:
                return y, -x, z
            return x, y, z

        turn = next(
            (
                t
                for t in turns
                if sum(rotated_normal(t)[k] * camera[k] for k in range(3)) > 1e-8
            ),
            0,
        )
        source_turn = (facing_angle + turn) % 360
        mesh.faces[i] = (
            points,
            texture_keys[source_turn],
            [_uv(p, turn) for p in points],
        )
    return (
        mesh,
        f"Estate 39 AC-04 closed stepped octagonal shell, facing {facing}; four-facing opaque source-projected physical finishes",
    )
