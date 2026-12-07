"""Source-shaped steel arsenal shelves with an attached equipment cabinet."""

import hashlib
import json

from PIL import Image

from estate_tabletop.light_arsenal_counter_s import _reflect_diagonal
from model_geometry import Mesh

OWNER = "Estate 39"
NAMES = ("robin_furniture_light01_22", "robin_furniture_light01_23")
PREFIX = "estate_light_arsenal_shelves_"
EXPECTED = {
    "robin_furniture_light01_22": (
        "ed13713a917bd3ae8084e7bc4ef1eb41738531e48c9f0aba42ead05a13fb9ffe",
        (386, 355, 111, 142, 5, 100, 128, 256),
        "E",
    ),
    "robin_furniture_light01_23": (
        "855772c50963f3240195826b82ffef57960531fdcced71cbaf4c33cec18bd139",
        (753, 0, 111, 142, 10, 100, 128, 256),
        "S",
    ),
}
PROPERTIES = {
    name: {
        "BlocksPlacement": "",
        "CanBreak": "",
        "ContainerCapacity": "50",
        "CustomName": "Shelves",
        "Facing": facing,
        "GroupName": "Ro-MG ASS",
        "IsLow": "",
        "IsMoveAble": "",
        "ItemHeight": "42",
        "Material": "Steel",
        "PickUpWeight": "100",
        "container": "militarycrate",
        "solidtrans": "",
    }
    for name, (_, _, facing) in EXPECTED.items()
}


def finishes(name, frame, images):
    materials = {}

    def save(label, patch):
        key = PREFIX + name + "_" + label
        patch.putalpha(255)
        images[key] = patch
        materials[label] = key

    # The two unobstructed top-row boards show the fan shroud and reverse plate.
    for label, left, top in (("fans", 16.5, 126.1), ("plate", 30.1, 117.5)):
        corners = (left, top, left, top + 10.3,
                   left + 23.2, top + 21.9, left + 23.2, top + 11.6)
        save(label, frame.transform((32, 15), Image.Transform.QUAD, corners,
                                    Image.Resampling.NEAREST))
    for label, bounds in {
        "rail": (8, 156, 11, 168), "shelf": (87, 123, 90, 126),
        "metal": (67, 168, 72, 171), "side": (102, 170, 107, 176),
        "lid": (90, 150, 94, 153), "brass": (22, 125, 24, 126),
        "teal": (83, 177, 84, 183), "vent": (67, 185, 68, 186),
        "indicator": (67, 174, 70, 175), "foot": (66, 233, 68, 235),
    }.items():
        save(label, frame.crop(bounds))
    return materials


def build_rack(mesh, m):
    x0, x1, y0, y1 = -.446, -.020, -.506, .436
    for x in (x0, x1 - .037):
        for y in (y0, y1 - .034):
            mesh.box(x, x + .037, y, y + .034, 0, 1.091, m["rail"])
    for shelf in (.050, .400, .751, 1.101):
        mesh.box(x0, x1, y0, y1, shelf - .050, shelf, m["shelf"])
        for i, y in enumerate((.310, .100, -.108, -.318)):
            lo, hi = shelf + .014, shelf + .174
            mesh.box(x0 + .016, x1 - .011, y - .050, y + .006, shelf, lo + .008, m["brass"])
            mesh.box(x0 + .013, x1 - .014, y - .047, y, lo, hi, m["side"])
            # Both board surfaces are visible from the open back of the rack.
            for face, label, uv in (
                (-3, "fans" if i % 2 == 0 else "plate", [(0,1),(0,0),(1,0),(1,1)]),
                (-4, "plate" if i % 2 == 0 else "fans", [(1,1),(0,1),(0,0),(1,0)]),
            ):
                points, _, _ = mesh.faces[face]
                mesh.faces[face] = (points, m[label], uv)
            mesh.box(x1 - .021, x1 - .005, y - .045, y - .008, lo, hi + .006, m["brass"])
            mesh.box(x0 + .018, x1 - .017, y - .043, y - .005,
                     hi, hi + .014, m["lid" if i % 2 == 0 else "teal"])


def build_cabinet(mesh, m):
    x0, x1, y0, y1 = .052, .419, -.377, .084
    mesh.box(x0 + .012, x1 - .012, y0 + .012, y1 - .012, 0, .053, m["foot"])
    mesh.box(x0, x1, y0, y1, .042, .963, m["side"])
    mesh.box(x0, x1, y0, y1, .959, .977, m["lid"])
    mesh.box(x1 - .040, x1 - .012, y0, y1, .977, .980, m["teal"])
    for z in (.054, .517):
        mesh.box(x0 + .003, x1 - .010, y1 - .005, y1 + .014, z, z + .444, m["metal"])
        mesh.box(x1 - .092, x1 - .010, y1 + .014, y1 + .022, z, z + .442, m["lid"])
        for delta in (.083, .116, .150):
            mesh.box(x0 + .032, x0 + .137, y1 + .014, y1 + .018,
                     z + delta, z + delta + .013, m["vent"])
        mesh.box(x0 + .043, x0 + .113, y1 + .014, y1 + .019,
                 z + .279, z + .301, m["indicator"])
        for height in (z + .071, z + .368):
            mesh.box(x1 - .072, x1 - .041, y1 + .010, y1 + .047,
                     height, height + .023, m["side"])
        mesh.box(x1 - .070, x1 - .043, y1 + .032, y1 + .054,
                 z + .075, z + .387, m["teal"])
    for height in (.154, .669):
        mesh.box(x1, x1 + .006, y0 + .015, y1 - .012, height, height + .018, m["teal"])
    # The turquoise conduit returns around the front corner into the side panel.
    points = [(x1-.055,y1+.037,.154), (x1-.055,y1+.037,.089),
              (x1-.019,y1+.037,.058), (x1+.018,y1+.013,.062),
              (x1+.018,y1-.090,.128), (x1+.018,y0+.023,.128)]
    for start, end in zip(points, points[1:]):
        mesh.segment(start, end, .012, m["teal"], 8)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in EXPECTED:
        return None
    digest, coords, facing = EXPECTED[name]
    base_values, base_image = source_art[name]
    if tuple(values) != coords or tuple(base_values) != coords or props != PROPERTIES[name]:
        raise ValueError("Arsenal shelf metadata changed: " + name)
    actual = hashlib.sha256(json.dumps(list(coords[2:])).encode()
                            + base_image.convert("RGBa").tobytes()).hexdigest()
    if actual != digest:
        raise ValueError("Arsenal shelf source changed: " + name)
    frame = Image.new("RGBA", tuple(values[6:8]))
    frame.alpha_composite(image, tuple(values[4:6]))
    if facing == "S":
        frame = frame.transpose(Image.Transpose.FLIP_LEFT_RIGHT).transform(
            frame.size, Image.Transform.AFFINE, (1, 0, 2, 0, 1, 0),
            Image.Resampling.NEAREST)
    materials = finishes(name, frame, images)
    mesh = Mesh()
    build_rack(mesh, materials)
    build_cabinet(mesh, materials)
    if facing == "S":
        mesh = _reflect_diagonal(mesh, dx=-.015625, dy=.015625)
    return mesh, "Four open steel shelf tiers carrying sixteen upright twin-fan and teal-backed equipment modules beside a vented two-door cabinet with a turquoise return conduit."
