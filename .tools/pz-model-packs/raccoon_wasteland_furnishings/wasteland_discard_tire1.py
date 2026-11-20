"""Volumetric reconstruction of the discarded tire heap and its two views."""

from PIL import Image

from model_geometry import Mesh

NAMES = {"shisan_wasteland_22", "shisan_wasteland_23"}
PREFIX = "wasteland_discard_tire1_"


def _mat(images, name, rgb):
    key = PREFIX + name
    if key not in images:
        images[key] = Image.new("RGBA", (16, 16), tuple(rgb) + (255,))
    return key


def _rod(m, a, b, r, mat, sides=8):
    m.segment(a, b, r, mat, sides)


def _tire(m, x, y, z, r, tube, mat, tread=True):
    m.torus(x, y, z, r, tube, mat, sides=24, rings=6)
    if tread:
        for i in range(20):
            block = Mesh()
            block.box(
                r + tube - 0.018,
                r + tube + 0.006,
                -0.013,
                0.013,
                z - 0.012,
                z + 0.012,
                mat,
            )
            m.add(block.transformed(degrees=i * 18, dx=x, dy=y))


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    expected = {"shisan_wasteland_22": "S", "shisan_wasteland_23": "E"}[name]
    if (
        props.get("Facing") != expected
        or props.get("GroupName") != "Discard"
        or "solidtrans" not in props
    ):
        raise ValueError("Discard tire source metadata changed")
    rubber = _mat(images, "rubber", (42, 37, 34))
    side = _mat(images, "rubber_sidewall", (62, 57, 48))
    rust = _mat(images, "rusted_inner_rim", (60, 40, 30))
    dirt = _mat(images, "dusty_debris", (101, 79, 51))
    wood = _mat(images, "broken_stick", (60, 40, 30))
    mesh = Mesh()
    # Two flattened discarded tires make a grounded irregular heap; a cleaner
    # upper tire retains the open center visible in both source views.
    _tire(mesh, -0.025, 0, 0.064951905, 0.215, 0.075, rubber)
    _tire(mesh, 0.045, 0.012, 0.177, 0.205, 0.066, rubber)
    _tire(mesh, 0, 0, 0.292, 0.175, 0.068, side, tread=False)
    # Sidewall bead and rusted rim inside the upper tire opening.
    mesh.torus(0, 0, 0.303, 0.122, 0.014, rust, sides=24, rings=4)
    # A compact, lumpy pale scrap bundle rests on the front-right tire shoulder.
    mesh.ellipsoid(0.155, -0.055, 0.258, 0.118, 0.105, 0.072, dirt, sides=12, rings=6)
    # Short broken timber protrudes from the open center; both ends are bounded.
    _rod(mesh, (0.065, 0.005, 0.01), (0.105, 0.018, 0.49), 0.025, wood, 8)
    _rod(
        mesh,
        (0.105, 0.018, 0.49),
        (0.164, 0.025, 0.565 if name == "shisan_wasteland_22" else 0.49),
        0.018,
        wood,
        8,
    )
    # A separate upright spare tire is visible only in sprite 23.
    if name == "shisan_wasteland_23":
        upright = Mesh()
        upright.torus(0, 0, 0, 0.145, 0.047, rubber, sides=24, rings=6)
        for points, material, uv in upright.faces:
            mesh.face(
                [(x - 0.303, -z - 0.065, y + 0.192) for x, y, z in points], material, uv
            )
        mesh.box(-0.329, -0.277, -0.086, -0.046, 0, 0.021, rubber)
    anchor = {"S": (0.12, 0.22), "E": (0.08, -0.22)}[expected]
    mesh = mesh.transformed(
        {"S": 0, "E": 270}[expected], dx=anchor[0], dy=anchor[1], scale=1.25
    )
    return (
        mesh,
        "Grounded heap of three open discarded tires, worn rusted inner bead, pale debris bundle and a protruding broken stick"
        + (" with one upright spare tire" if name.endswith("_23") else ""),
    )
