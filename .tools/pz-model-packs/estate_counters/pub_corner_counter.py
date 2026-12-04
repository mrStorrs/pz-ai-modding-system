"""Joined, source-projected Ro-Miku pub corner counter shell."""

from PIL import Image
from model_geometry import Mesh

OWNER = "Estate 39"
NAMES = {
    "robin_cooking01_16",
    "robin_cooking01_18",
    "robin_cooking01_20",
    "robin_cooking01_22",
}
PREFIX = "estate_pub_corner_counter_"
K = 78.383666
TOP = 47 / 96 * 2.4494896


def opaque_source(source):
    from collections import deque

    out = source.copy().convert("RGBA")
    pix = out.load()
    owner = {}
    queue = deque()
    for y in range(out.height):
        for x in range(out.width):
            if pix[x, y][3] > 200:
                owner[x, y] = (x, y)
                queue.append((x, y))
    if not queue:
        raise ValueError("source sprite has no opaque pixels")
    # Transparent exterior pixels borrow the nearest opaque border sample;
    # these colors never become holes in a neutral or textured object shell.
    while queue:
        x, y = queue.popleft()
        for q in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= q[0] < out.width and 0 <= q[1] < out.height and q not in owner:
                owner[q] = owner[x, y]
                queue.append(q)
    for y in range(out.height):
        for x in range(out.width):
            if pix[x, y][3] < 250:
                nx, ny = owner[x, y]
                pix[x, y] = pix[nx, ny][:3] + (255,)
    return out


def _proj(p, values):
    x, y, z = p
    return 64 * (x - y) + 64 - values[4], 224 + 32 * (x + y) - K * z - values[5]


def _uv(p, values, image):
    x, y = _proj(p, values)
    return (
        min(1, max(0, x / max(1, image.width - 1))),
        min(1, max(0, y / max(1, image.height - 1))),
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if props["Surface"] != "47":
        raise ValueError("Pub counter support height changed")
    facings = {"N": 180, "E": 270, "S": 0, "W": 90}
    source = {}
    for key, index in (("room", 20), ("graphic", 16)):
        data, tile = source_art[f"robin_cooking01_{index}"]
        source[key] = data, tile
        if PREFIX + key not in images:
            images[PREFIX + key] = opaque_source(tile)
    south = source["room"][1]
    for key, box in {
        "top": (42, 26, 54, 33),
        "frame": (60, 58, 62, 63),
        "slat": (67, 69, 75, 76),
    }.items():
        images[PREFIX + key] = south.crop(box).convert("RGB").convert("RGBA")
    dark = [
        px[:3]
        for px in south.crop((47, 62, 57, 80)).getdata()
        if px[3] == 255 and max(px[:3]) - min(px[:3]) < 10 and 30 < max(px[:3]) < 70
    ]
    dark.sort(key=sum)
    images[PREFIX + "slat"] = Image.new("RGBA", (4, 4), dark[-1] + (255,))
    images[PREFIX + "recess"] = Image.new("RGBA", (4, 4), dark[0] + (255,))
    bright = [
        px[:3]
        for px in south.getdata()
        if px[3] == 255
        and px[1] > 105
        and px[0] < 0.68 * px[1]
        and abs(px[1] - px[2]) < 40
    ]
    bright.sort(key=sum)
    images[PREFIX + "frame"] = Image.new(
        "RGBA", (4, 4), bright[len(bright) // 2] + (255,)
    )
    mesh = Mesh()

    def surface(points, key):
        data, tile = source[key]
        donor = [(-x, -y, z) for x, y, z in points] if key == "graphic" else points
        mesh.face(points, PREFIX + key, [_uv(p, data, tile) for p in donor])

    lo, hi, notch = -0.4999, 0.4999, 0.12
    ring = [
        (lo, lo),
        (notch, lo),
        (hi, lo),
        (hi, notch),
        (notch, notch),
        (notch, hi),
        (lo, hi),
        (lo, notch),
    ]
    for i, (a, b) in enumerate(zip(ring, ring[1:] + ring[:1])):
        for low, high in ((0, 0.34), (0.34, 0.97), (0.97, TOP)):
            strip = [(*a, low), (*b, low), (*b, high), (*a, high)]
            if i in (3, 4) and low == 0.34:
                mesh.face(strip, PREFIX + "recess")
            else:
                surface(strip, "graphic" if i in (0, 1, 6, 7) else "room")
    for x0, x1, y0, y1 in (
        (lo, notch, lo, notch),
        (notch, hi, lo, notch),
        (lo, notch, notch, hi),
    ):
        panel = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        mesh.face([(*p, TOP) for p in panel], PREFIX + "top")
        mesh.face([(*p, 0) for p in reversed(panel)], PREFIX + "slat")
    for arm in (0, 1):

        def raised(a, b, depth0, depth1, z0, z1, mat):
            local = Mesh()
            local.box(a, b, depth0, depth1, z0, z1, PREFIX + mat)
            for pts, key, uv in local.faces:
                if arm:
                    pts = [(y, x, z) for x, y, z in reversed(pts)]
                    uv = uv[::-1]
                mesh.face(pts, key, uv)

        for u in (notch + 0.006, hi - 0.027):
            raised(u, u + 0.019, notch - 0.002, notch + 0.009, 0.34, 0.97, "frame")
        for z in (0.34, 0.95):
            raised(
                notch + 0.016,
                hi - 0.011,
                notch - 0.002,
                notch + 0.009,
                z,
                z + 0.02,
                "frame",
            )
        for i in range(13):
            z = 0.38 + i * 0.044
            raised(
                notch + 0.026,
                hi - 0.03,
                notch - 0.002,
                notch + 0.006,
                z,
                z + 0.009,
                "slat",
            )
        for z in (0.603, 0.678):
            raised(
                hi - 0.058,
                hi - 0.044,
                notch + 0.002,
                notch + 0.031,
                z,
                z + 0.013,
                "frame",
            )
        raised(
            hi - 0.058, hi - 0.044, notch + 0.027, notch + 0.037, 0.607, 0.687, "frame"
        )
    return (
        mesh.transformed(facings[props["Facing"]]),
        "Closed pub corner with source-printed equalizer panels, louvered service doors, raised pulls and a continuous worktop at the item support height.",
    )
