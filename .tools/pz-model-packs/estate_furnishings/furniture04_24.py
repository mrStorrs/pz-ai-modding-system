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


HEIGHT = 34 / 78.383666
FACINGS = ("E", "S", "W", "N")
X_STOPS = (0, 0.07, 0.13, 0.29, 0.36, 0.64, 0.71, 0.77, 0.84, 1)
Y_STOPS = (0, 0.15, 0.18, 0.29, 0.32, 0.35, 0.46, 0.54, 0.68, 0.71, 0.82, 0.85, 1)


def _donor_xy(x, y, facing):
    if facing in ("W", "N"):
        x = 1 - x
    if facing in ("S", "W"):
        y = 1 - y
    return x, y


def _uv(x, y, z, facing):
    x, y = _donor_xy(x, y, facing)
    # Corresponding lid and foot corners, measured in the trimmed source art.
    corners = ((52, 1, 39), (93, 19, 57), (36.5, 44, 81), (1.5, 26, 64))
    w = ((1 - x) * (1 - y), x * (1 - y), x * y, (1 - x) * y)
    u = sum(t * pt[0] for t, pt in zip(w, corners))
    v = sum(t * (pt[1] * z + pt[2] * (1 - z)) for t, pt in zip(w, corners))
    if facing in ("S", "N"):
        u = 97 - u
    return u / 97, v / 82


def _shell(facing, textures, bottom):
    mesh = Mesh()

    def point(x, y, z):
        x, y = -0.4245 + 0.5876 * x, -0.4322 + 0.8676 * y
        for _ in range(FACINGS.index(facing)):
            x, y = -y, x
        return x, y, z * HEIGHT

    def face(vertices, donor, lid=False):
        mesh.face(
            [point(*p) for p in vertices],
            textures[donor],
            [_uv(x, y, 1 if lid else z, donor) for x, y, z in vertices],
        )

    def foot(x):
        return 0.096 if 0.36 <= x <= 0.64 else 0

    def top(x, y):
        if x <= 0.07 or x >= 0.84 or y <= 0.15 or y >= 0.85:
            return 1
        if 0.07 <= x <= 0.84 and 0.32 <= y <= 0.54:
            if 0.13 <= x <= 0.77 and 0.35 <= y <= 0.46:
                return 0.995
            return 0.969
        return 0.992

    turns = FACINGS[FACINGS.index(facing) :] + FACINGS[: FACINGS.index(facing)]
    for xs, ys, nx, ny in (
        (X_STOPS, (0,), 0, -1),
        ((1,), Y_STOPS, 1, 0),
        (X_STOPS[::-1], (1,), 0, 1),
        ((0,), Y_STOPS[::-1], -1, 0),
    ):
        outline = [(x, y) for x in xs for y in ys]
        donor = next(
            f
            for f in turns
            if (nx and _donor_xy(0.5 + 0.5 * nx, 0.5, f)[0] == 1)
            or (ny and _donor_xy(0.5, 0.5 + 0.5 * ny, f)[1] == 1)
        )
        for (x, y), (xx, yy) in zip(outline, outline[1:]):

            def levels(px, py):
                def at(z, offset):
                    # At a corner both adjoining walls share the same stepped edge.
                    clasp = (
                        0.017
                        if px == 1
                        and (0.18 <= py <= 0.29 or 0.71 <= py <= 0.82)
                        and 0.37 <= z <= 0.94
                        else 0
                    )
                    return (
                        px + (1 if px == 0 else -1 if px == 1 else 0) * offset + clasp,
                        py + (1 if py == 0 else -1 if py == 1 else 0) * offset,
                        z,
                    )

                return [
                    at(foot(px), 0.010),
                    at(0.13, 0.010),
                    at(0.16, 0.023),
                    at(0.22, 0.010),
                    at(0.37, 0.010),
                    at(0.70, 0.010),
                    at(0.72, 0),
                    at(0.94, 0),
                    at(1, 0),
                ]

            a, b = levels(x, y), levels(xx, yy)
            for i in range(len(a) - 1):
                face([a[i], b[i], b[i + 1], a[i + 1]], donor)

    for x, xx in zip(X_STOPS, X_STOPS[1:]):
        for y, yy in zip(Y_STOPS, Y_STOPS[1:]):
            xy = ((x, y), (xx, y), (xx, yy), (x, yy))
            face([(a, b, top(a, b)) for a, b in xy], facing, lid=True)
        # Only the two end strips share intermediate vertices with the sidewalls.
        left = Y_STOPS if x == 0 else (0, 1)
        right = Y_STOPS[::-1] if xx == 1 else (1, 0)
        outline = [(x, y) for y in left] + [(xx, y) for y in right]

        def underside(a, b):
            u = 0.010 if a == 0 else 0.990 if a == 1 else a
            v = 0.010 if b == 0 else 0.990 if b == 1 else b
            return point(u, v, foot(a))

        if len(outline) == 4:
            mesh.face([underside(a, b) for a, b in outline], bottom, outline)
        else:
            center = ((x + xx) / 2, 0.5)
            for a, b in zip(outline, outline[1:] + outline[:1]):
                mesh.face(
                    [underside(*p) for p in (center, a, b)], bottom, [center, a, b]
                )
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in NAMES:
        return None
    facing = EXPECTED[name][0]
    if (
        props.get("GroupName"),
        props.get("CustomName"),
        props.get("Facing"),
        props.get("Surface"),
    ) != ("Ro-MG AC-04", "Chest", facing, "17"):
        raise ValueError(f"Unexpected chest metadata for {name}")
    if not source_art or NAMES - set(source_art):
        raise ValueError("All four chest views are required")
    textures = {}
    for n, (view, digest) in EXPECTED.items():
        packing, art = source_art[n]
        canvas = Image.new("RGBA", (128, 256))
        canvas.alpha_composite(art, (packing[4], packing[5]))
        if hashlib.sha256(canvas.tobytes()).hexdigest() != digest:
            raise ValueError(f"Chest source changed for {n}")
        key = f"estate_ac04_{n}_steel"
        images[key] = art.convert("RGB").convert("RGBA")
        textures[view] = key
    bottom = "estate_ac04_dark_steel_base"
    images[bottom] = images[textures["E"]].transform(
        (32, 20),
        Image.Transform.QUAD,
        (6, 40, 6, 57, 29, 68, 29, 51),
        Image.Resampling.NEAREST,
    )
    return (
        _shell(facing, textures, bottom),
        "Closed steel chest with source-mapped lid hardware, notched feet and a stack-bearing rim.",
    )
