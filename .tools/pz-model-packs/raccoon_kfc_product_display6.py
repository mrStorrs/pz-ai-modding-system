"""Original KFC menu panel in a finite shallow west-wall-mounted black frame."""

from collections import deque
from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_kfc_45"}
PREFIX = "kfc_product_display6_"
PRINT_GAIN = 1 / 0.755
K = 78.383666
BACK = -0.5
FRONT = -0.466
PRINT = -0.470
Y0 = FRONT - (70.0 - 64) / 64
Y1 = FRONT - (5.5 - 64) / 64
Z0 = (256 + 64 * FRONT - 87.4) / K
Z1 = (256 + 64 * FRONT - 39.7) / K
PY0 = PRINT - (69 - 64) / 64
PY1 = PRINT - (8 - 64) / 64
PZ0 = (256 + 64 * PRINT - 86) / K
PZ1 = (256 + 64 * PRINT - 42) / K


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    printkey = PREFIX + "original_print"
    framekey = PREFIX + "original_frame"
    if printkey not in images:
        w, h = 62, 45
        valid = {}

        def pixel(x, y):
            ix, iy = x - values[4], y - values[5]
            if not (0 <= ix < image.width and 0 <= iy < image.height):
                return (0, 0, 0, 0)
            return image.getpixel((ix, iy))

        # Undo only the menu plane's isometric shear; no substituted labels or illustrations.
        for iy in range(h):
            for ix in range(w):
                sx = 8 + ix
                sy = 42 + iy - 0.5 * sx
                y0 = int(sy)
                f = sy - y0
                c0 = pixel(sx, y0)
                c1 = pixel(sx, y0 + 1)
                c = tuple(round(c0[j] * (1 - f) + c1[j] * f) for j in range(4))
                if c[3] >= 225:
                    valid[ix, iy] = c[:3]
        if not valid:
            raise ValueError("Missing original printed surface")
        # Margin repair is seeded exclusively inside the physical printed window.
        queue = deque(valid)
        while queue:
            x, y = queue.popleft()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                p = x + dx, y + dy
                if 0 <= p[0] < w and 0 <= p[1] < h and p not in valid:
                    valid[p] = valid[x, y]
                    queue.append(p)
        out = Image.new("RGBA", (w, h))
        for p, c in valid.items():
            out.putpixel(
                p, (*tuple(min(255, round(channel * PRINT_GAIN)) for channel in c), 255)
            )
        images[printkey] = out
    if framekey not in images:
        samples = []
        for iy in range(image.height):
            for ix in range(image.width):
                c = image.getpixel((ix, iy))
                x, y = ix + values[4], iy + values[5]
                t = y + x * 0.5
                if (
                    c[3] >= 225
                    and max(c[:3]) < 60
                    and (x < 8 or x > 69 or t < 42 or t > 86)
                ):
                    samples.append(c[:3])
        if not samples:
            raise ValueError("No original frame finish")
        rgb = tuple(round(sum(c[j] for c in samples) / len(samples)) for j in range(3))
        images[framekey] = Image.new("RGBA", (4, 4), (*rgb, 255))
    m = Mesh()
    parts = []
    outer = [(Y0, Z0), (Y1, Z0), (Y1, Z1), (Y0, Z1)]
    inner = [(PY0, PZ0), (PY1, PZ0), (PY1, PZ1), (PY0, PZ1)]
    start = len(m.faces)
    for i in range(4):
        j = (i + 1) % 4
        front = [
            (FRONT, *outer[i]),
            (FRONT, *outer[j]),
            (FRONT, *inner[j]),
            (FRONT, *inner[i]),
        ]
        m.face(front, framekey, [(0.5, 0.5)] * 4)
        m.face([(BACK, y, z) for x, y, z in front[::-1]], framekey, [(0.5, 0.5)] * 4)
        m.face(
            [
                (BACK, *outer[i]),
                (BACK, *outer[j]),
                (FRONT, *outer[j]),
                (FRONT, *outer[i]),
            ],
            framekey,
            [(0.5, 0.5)] * 4,
        )
        m.face(
            [
                (BACK, *inner[j]),
                (BACK, *inner[i]),
                (FRONT, *inner[i]),
                (FRONT, *inner[j]),
            ],
            framekey,
            [(0.5, 0.5)] * 4,
        )
    parts.append(("closed_annular_frame", start, len(m.faces)))

    def box(x0, x1, y0, y1, z0, z1, key, label):
        start = len(m.faces)
        m.box(x0, x1, y0, y1, z0, z1, key)
        for i in range(start, len(m.faces)):
            ps, k, u = m.faces[i]
            m.faces[i] = (ps, k, [(0, 1), (1, 1), (1, 0), (0, 0)])
        parts.append((label, start, len(m.faces)))
        return start

    # The rear carrier overlaps the frame sidewalls and the printed plate, with no floating face.
    box(
        -0.498,
        -0.485,
        PY0 - 0.003,
        PY1 + 0.003,
        PZ0 - 0.003,
        PZ1 + 0.003,
        framekey,
        "rear_carrier",
    )
    start = box(-0.488, PRINT, PY0, PY1, PZ0, PZ1, framekey, "printed_plate")
    for i in range(start, len(m.faces)):
        ps, k, u = m.faces[i]
        if all(abs(x - PRINT) < 1e-9 for x, y, z in ps):
            m.faces[i] = (
                ps,
                printkey,
                [((PY1 - y) / (PY1 - PY0), (PZ1 - z) / (PZ1 - PZ0)) for x, y, z in ps],
            )
    m.authored_parts = parts
    return (
        m,
        "Original printed food menu, shallow closed black annular frame, inset opaque original artwork and overlapping rear carrier; west-wall contact at X=-0.5",
    )
