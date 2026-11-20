"""Two source-matched, separately closed and stacked wooden military chests."""

from pathlib import Path
import sys
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / ".tools/pz-model-packs"))
from model_geometry import Mesh

NAMES = {"pineville_tiles_02_50", "pineville_tiles_02_51"}
BASES = {
    "pineville_tiles_02_50": (-0.328125, 0.28125, -0.578125, 0.5, 0.9568320),
    "pineville_tiles_02_51": (-0.5234375, 0.5078125, -0.3203125, 0.3046875, 0.9823475),
}


def _uv(p):
    x, y, z = p
    return ((64 + 64 * (x - y)) / 128, (224 + 32 * (x + y) - 78.383666 * z) / 256)


def _normal(points):
    a, b, c = points[:3]
    u = [b[i] - a[i] for i in range(3)]
    v = [c[i] - a[i] for i in range(3)]
    return (
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Constown42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError(
            "stacked chests need both full facing sources for own-surface sampling"
        )
    prefix = "constown_stacked_chests_"
    photo = prefix + name + "_observed"
    body = prefix + "olive"
    metal = prefix + "band"
    pale = prefix + "latch"
    dark = prefix + "dark"
    if body not in images:
        images[body] = Image.new("RGBA", (8, 8), (104, 111, 82, 255))
        images[metal] = Image.new("RGBA", (8, 8), (89, 97, 70, 255))
        images[pale] = Image.new("RGBA", (8, 8), (179, 181, 163, 255))
        images[dark] = Image.new("RGBA", (8, 8), (42, 45, 36, 255))
    if photo not in images:
        v, src = source_art[name]
        canvas = Image.new("RGBA", (v[6], v[7]), (104, 111, 82, 255))
        canvas.alpha_composite(src.convert("RGBA"), (v[4], v[5]))
        canvas.putalpha(255)
        images[photo] = canvas
    x0, x1, y0, y1, H = BASES[name]
    m = Mesh()
    m._shell_ranges = []

    def add_face(points, key, uv=None):
        m.face(points, key, uv or [_uv(p) for p in points])

    def surface_key(points, default):
        nx, ny, nz = _normal(points)
        uvs = [_uv(p) for p in points]
        if nx * 0.6 + ny * 0.6 + nz * 0.5 > 1e-8 and all(
            0 <= u <= 1 and 0 <= v <= 1 for u, v in uvs
        ):
            return photo
        return default

    def box(a, b, c, d, e, f, default=body, frontpaint=True):
        start = len(m.faces)
        temp = Mesh()
        temp.box(a, b, c, d, e, f, default)
        for ps, _, _ in temp.faces:
            nx, ny, nz = _normal(ps)
            key = (
                photo
                if frontpaint and nx * 0.6 + ny * 0.6 + nz * 0.5 > 1e-8
                else default
            )
            add_face(ps, key)
        m._shell_ranges.append((start, len(m.faces)))

    def bevel_prism(cx, cy, hx, hy, z0, z1, bevel, default=body):
        corners = [
            (-hx + bevel, -hy),
            (hx - bevel, -hy),
            (hx, -hy + bevel),
            (hx, hy - bevel),
            (hx - bevel, hy),
            (-hx + bevel, hy),
            (-hx, hy - bevel),
            (-hx, -hy + bevel),
        ]
        low = [(cx + x, cy + y, z0) for x, y in corners]
        high = [(cx + x, cy + y, z1) for x, y in corners]
        start = len(m.faces)
        add_face(low[::-1], surface_key(low[::-1], default))
        add_face(high, surface_key(high, default))
        for i in range(8):
            j = (i + 1) % 8
            ps = [low[i], low[j], high[j], high[i]]
            add_face(ps, surface_key(ps, default))
        m._shell_ranges.append((start, len(m.faces)))

    # Keep the measured source-specific footprints; each sprite is a facing of one stack, not a grid cell.
    cx = (x0 + x1) * 0.5
    cy = (y0 + y1) * 0.5
    hx = (x1 - x0) * 0.5
    hy = (y1 - y0) * 0.5
    ch = H * 0.5
    lid_h = H * 0.095
    body_h = ch - lid_h * 0.55
    for tier in range(2):
        base = tier * (ch - 0.002)
        lid_bottom = base + body_h
        lid_top = base + ch + (0.018 if tier == 1 else 0)
        # Closed beveled wood carcase and a separate overlapping, supported lid.
        bevel_prism(cx, cy, hx * 0.985, hy * 0.985, base, lid_bottom, 0.035)
        bevel_prism(
            cx, cy, hx * 1.025, hy * 1.025, lid_bottom - 0.012, lid_top, 0.035, body
        )
        # Source-projected wood grain and plank seams stay on their corresponding chest planes.
        # Vertical corner straps on both axes physically join the chest and lid band.
        strap = 0.035
        for sx in (-1, 1):
            x = cx + sx * (hx - 0.021)
            box(
                x - strap * 0.5,
                x + strap * 0.5,
                y0 - 0.004,
                y1 + 0.004,
                base + 0.025,
                lid_top - 0.012,
                metal,
            )
        for sy in (-1, 1):
            y = cy + sy * (hy - 0.021)
            box(
                x0 - 0.004,
                x1 + 0.004,
                y - strap * 0.5,
                y + strap * 0.5,
                base + 0.025,
                lid_top - 0.012,
                metal,
            )
        # Broad lid straps bridge both planks at each end and meet the vertical corner straps.
        for sx in (-1, 1):
            x = cx + sx * (hx - 0.055)
            box(
                x - 0.025,
                x + 0.025,
                y0 - 0.006,
                y1 + 0.006,
                lid_bottom - 0.004,
                lid_top + 0.003,
                metal,
            )
        # Four visible nail heads per tier, set into the corner straps and mechanically contacting them.
        for x in (x0 + 0.025, x1 - 0.025):
            for y in (y0 + 0.025, y1 - 0.025):
                box(
                    x - 0.009,
                    x + 0.009,
                    y - 0.009,
                    y + 0.009,
                    base + 0.12,
                    base + 0.138,
                    pale,
                )
        # White center latches hang across each lid seam on both visible side orientations.
        for side in ("xplus", "yplus"):
            if side == "xplus":
                box(
                    x1 - 0.004,
                    x1 + 0.025,
                    cy - 0.052,
                    cy + 0.052,
                    lid_bottom - 0.045,
                    lid_bottom + 0.035,
                    pale,
                )
                box(
                    x1 + 0.020,
                    x1 + 0.033,
                    cy - 0.018,
                    cy + 0.018,
                    lid_bottom - 0.075,
                    lid_bottom - 0.010,
                    metal,
                )
                box(
                    x1 + 0.031,
                    x1 + 0.034,
                    cy - 0.012,
                    cy + 0.012,
                    lid_bottom - 0.071,
                    lid_bottom - 0.018,
                    pale,
                )
            else:
                box(
                    cx - 0.052,
                    cx + 0.052,
                    y1 - 0.004,
                    y1 + 0.025,
                    lid_bottom - 0.045,
                    lid_bottom + 0.035,
                    pale,
                )
                box(
                    cx - 0.018,
                    cx + 0.018,
                    y1 + 0.020,
                    y1 + 0.033,
                    lid_bottom - 0.075,
                    lid_bottom - 0.010,
                    metal,
                )
                box(
                    cx - 0.012,
                    cx + 0.012,
                    y1 + 0.031,
                    y1 + 0.034,
                    lid_bottom - 0.071,
                    lid_bottom - 0.018,
                    pale,
                )
    desc = "Two individually closed beveled wooden military chests, vertically stacked with contacting lids, plank seams, metal corner/end straps, rivets and paired lid latches"
    return m, desc
