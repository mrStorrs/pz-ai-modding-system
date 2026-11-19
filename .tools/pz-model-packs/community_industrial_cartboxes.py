"""Closed paper cargo with source-owned paint and authored support planes."""

import math
import numpy as np
from PIL import Image
from model_geometry import Mesh
from raccoon_the_ring import fit_reference
from projected_surface_finishes import finish_projected_surfaces
from community_large_plastic_bins import _pixels
from cathaya_radioactive_barrel import sample, field_uv, padded
from nearest_pixels import nearest_pixels

OWNER = "UnofficialMappersCommunityTilePack"
NAMES = {f"industry_tk_02_{i}" for i in (31, 32, 33)}
SURFACE32 = 0.8164964951887944
K = 78.383666
N = 28
PROFILE = (
    (0.225, 0),
    (0.225, 0.735),
    (0.232, 0.744),
    (0.232, 0.763),
    (0.205, 0.763),
    (0.197, 0.754),
)


def _drums(prefix):
    mesh = Mesh()
    lengths = [0.0]
    for a, b in zip(PROFILE[1:], PROFILE[2:]):
        lengths.append(lengths[-1] + math.dist(a, b))
    for index, (cx, cy) in enumerate(
        ((-0.234, -0.234), (0.234, -0.234), (-0.234, 0.234), (0.234, 0.234))
    ):
        keys = {
            role: f"{prefix}{index}_{role}" for role in ("paper", "rim", "lid", "floor")
        }
        rings = [
            [
                (
                    cx + r * math.cos(-math.pi + i * math.tau / N),
                    cy + r * math.sin(-math.pi + i * math.tau / N),
                    z,
                )
                for i in range(N)
            ]
            for r, z in PROFILE
        ]
        mesh.face(rings[0][::-1], keys["floor"])
        for row, (a, b) in enumerate(zip(rings, rings[1:])):
            role = "paper" if row == 0 else "rim"
            v0, v1 = (
                (1.0, 0.0)
                if row == 0
                else (
                    1 - lengths[row - 1] / lengths[-1],
                    1 - lengths[row] / lengths[-1],
                )
            )
            for i in range(N):
                j = (i + 1) % N
                mesh.face(
                    [a[i], a[j], b[j], b[i]],
                    keys[role],
                    [(i / N, v0), ((i + 1) / N, v0), ((i + 1) / N, v1), (i / N, v1)],
                )
        mesh.face(
            rings[-1],
            keys["lid"],
            [
                (0.5 + (p[0] - cx) / (0.197 * 2), 0.5 - (p[1] - cy) / (0.197 * 2))
                for p in rings[-1]
            ],
        )
    return mesh


def _carton(mesh, x0, x1, y0, y1, z0, z1, key):
    b = 0.006

    def ring(a, c, d, e, z):
        return [
            (a + b, d, z),
            (c - b, d, z),
            (c, d + b, z),
            (c, e - b, z),
            (c - b, e, z),
            (a + b, e, z),
            (a, e - b, z),
            (a, d + b, z),
        ]

    rings = [
        ring(x0 + b, x1 - b, y0 + b, y1 - b, z0),
        ring(x0, x1, y0, y1, z0 + b),
        ring(x0, x1, y0, y1, z1),
    ]
    mesh.face(rings[0][::-1], key)
    for lo, hi in zip(rings, rings[1:]):
        for i in range(8):
            j = (i + 1) % 8
            mesh.face([lo[i], lo[j], hi[j], hi[i]], key)
    mesh.face(rings[-1], key)


def _boxes(name, prefix):
    mesh = Mesh()
    nz = 4 if name.endswith("_32") else 2
    h = 1.64 if nz == 4 else 0.82
    for iz in range(nz):
        for iy in range(2):
            for ix in range(2):
                x0 = -0.39 + ix * 0.39
                y0 = -0.39 + iy * 0.39
                _carton(
                    mesh,
                    x0 + 0.0015,
                    x0 + 0.3885,
                    y0 + 0.0015,
                    y0 + 0.3885,
                    iz * h / nz,
                    (iz + 1) * h / nz,
                    prefix + "paper",
                )
    return mesh


def _bounds(mesh):
    p = np.array([p for ps, _, _ in mesh.faces for p in ps])
    return p.min(axis=0), p.max(axis=0)


def _normalise(mesh, reference_top):
    factor = SURFACE32 / reference_top
    hi = _bounds(mesh)[1][2]
    shift = K * (hi * factor - hi) / 128
    mesh.faces = [
        ([(x + shift, y + shift, z * factor) for x, y, z in ps], key, uv)
        for ps, key, uv in mesh.faces
    ]
    return lambda p: (p[0] - shift, p[1] - shift, p[2] / factor)


def _straps(mesh, prefix):
    lo, hi = _bounds(mesh)
    a, c, z0 = lo
    b, d, z1 = hi
    w = 0.024
    t = 0.003
    for u in (26.0, 52.0):
        x = d + (u - 64) / 64
        mesh.box(
            x - w / 2, x + w / 2, c - t, c + t, 0.001, z1 - 0.001, prefix + "strap"
        )
        mesh.box(
            x - w / 2, x + w / 2, d - t, d + t, 0.001, z1 - 0.001, prefix + "strap"
        )
        mesh.box(x - w / 2, x + w / 2, c - t, d + t, z1 - t, z1 + t, prefix + "strap")
        mesh.box(x - w / 2, x + w / 2, c - t, d + t, 0, t, prefix + "strap")


def _drum_finish(mesh, values, image, images, prefix, source_point):
    camera = np.array((0.6123724357, 0.6123724357, 0.5))
    light = np.array((0.3, 0.4, 0.8660254))
    canvas = Image.new("RGBA", (128, 256))
    canvas.alpha_composite(image, (values[4], values[5]))
    owners = {}
    depth = {}
    triangles = []
    for fi, (ps, key, uv) in enumerate(mesh.faces):
        p = np.array(ps)
        q = np.array([source_point(v) for v in p])
        n = np.cross(p[1] - p[0], p[2] - p[0])
        n /= np.linalg.norm(n)
        ns = np.array(mesh.face_normals.get(fi, [n] * len(p)))
        for j in range(1, len(p) - 1):
            ids = [0, j, j + 1]
            t = q[ids]
            triangles.append((t, ns[ids], np.array(uv)[ids], key, n))
            if n @ camera <= 0:
                continue
            screen = np.array(
                [
                    (
                        64 + 64 * (x - y) - values[4],
                        224 + 32 * (x + y) - K * z - values[5],
                    )
                    for x, y, z in t
                ]
            )
            zz = t @ camera
            for x, y, w in _pixels(screen, image.width, image.height):
                d = w @ zz
                if d > depth.get((x, y), -math.inf):
                    depth[x, y] = d
                    owners[x, y] = key
    fields = {
        key: Image.new(
            "RGBA",
            (
                (96, 96)
                if key.endswith("paper")
                else (96, 24) if key.endswith("rim") else (64, 64)
            ),
            images[key].getpixel((0, 0)),
        )
        for _, key, _ in mesh.faces
        if not key.endswith("floor")
    }
    observed = {key: {} for key in fields}
    targets = {key: {} for key in fields}
    for p, n, uv, key, normal in triangles:
        if key not in fields or normal @ camera <= 0:
            continue
        f = fields[key]
        lighting = 0.65 + 0.35 * np.maximum(0, n @ light)
        for x, y, w in _pixels(uv * np.array(f.size), *f.size):
            a, b, c = w @ p
            u = 64 + 64 * (a - b)
            v = 224 + 32 * (a + b) - K * c
            shade = w @ lighting
            targets[key][x, y] = shade
            if (
                owners.get((math.floor(u - values[4]), math.floor(v - values[5])))
                != key
            ):
                continue
            rgb, alpha = sample(canvas, u, v)
            if alpha < 0.5:
                continue
            if key.endswith("paper") and not (
                rgb[0] > rgb[1] * 1.04 and rgb[1] > rgb[2] * 1.03
            ):
                continue
            observed[key][x, y] = rgb
            f.putpixel(
                (x, y), tuple(min(255, max(0, round(c / shade))) for c in rgb) + (255,)
            )
    for key, f in fields.items():
        if observed[key]:
            colors = np.array([f.getpixel(p)[:3] for p in observed[key]])
            inferred = tuple(int(round(c)) for c in np.median(colors, axis=0)) + (255,)
            for y in range(f.height):
                row = [
                    f.getpixel((x, y))[:3]
                    for x in range(f.width)
                    if (x, y) in observed[key]
                ]
                color = (
                    tuple(int(round(c)) for c in np.median(row, axis=0)) + (255,)
                    if row and key.endswith("paper")
                    else inferred
                )
                for x in range(f.width):
                    if (x, y) not in observed[key]:
                        f.putpixel((x, y), color)
            nearest = nearest_pixels(list(observed[key]), *f.size)
            for (x, y), shade in targets[key].items():
                if (x, y) not in observed[key]:
                    rgb = observed[key][nearest[y * f.width + x]]
                    f.putpixel(
                        (x, y),
                        tuple(min(255, max(0, round(c / shade))) for c in rgb) + (255,),
                    )
        if key.endswith("paper"):
            for y in range(f.height):
                columns = sorted(x for x in range(f.width) if (x, y) in observed[key])
                if not columns:
                    continue
                for x in range(f.width):
                    if (x, y) in targets[key]:
                        continue
                    left = min(columns, key=lambda a: (x - a) % f.width)
                    right = min(columns, key=lambda a: (a - x) % f.width)
                    dl = (x - left) % f.width
                    dr = (right - x) % f.width
                    a = f.getpixel((left, y))
                    b = f.getpixel((right, y))
                    f.putpixel(
                        (x, y),
                        tuple(
                            round((a[c] * dr + b[c] * dl) / max(1, dl + dr))
                            for c in range(3)
                        )
                        + (255,),
                    )
        images[key] = padded(f, key.endswith(("paper", "rim")))
    for fi, (ps, key, uv) in enumerate(mesh.faces):
        if key in fields:
            mesh.faces[fi] = (
                ps,
                key,
                [field_uv(u, v, *fields[key].size) for u, v in uv],
            )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if (
        not source_art
        or name not in source_art
        or tuple(source_art[name][0]) != tuple(values)
    ):
        raise ValueError("Exact original cargo source required")
    prefix = "community_cargo_" + name + "_"
    mesh = fit_reference(
        _drums(prefix) if name.endswith("_31") else _boxes(name, prefix), values, image
    )
    if name.endswith("_31"):
        hi = _bounds(mesh)[1][2]
        reference_top = hi * 0.754 / 0.763
        source_point = _normalise(mesh, reference_top)
        old = [key for _, key, _ in mesh.faces]
        mesh.faces = [
            (
                ps,
                (
                    key.rsplit("_", 1)[0] + "_metal"
                    if key.endswith(("rim", "lid"))
                    else key
                ),
                uv,
            )
            for ps, key, uv in mesh.faces
        ]
        mesh.smooth({key for _, key, _ in mesh.faces if not key.endswith("floor")})
        mesh.faces = [(ps, key, uv) for (ps, _, uv), key in zip(mesh.faces, old)]
        for key in set(old):
            color = (
                (118, 106, 85)
                if key.endswith("paper")
                else (116, 116, 115) if not key.endswith("floor") else (75, 67, 54)
            )
            images[key] = Image.new("RGBA", (1, 1), color + (255,))
        _drum_finish(mesh, values, image, images, prefix, source_point)
        desc = "Four sealed fiber drums with rolled metal rims and flat lids at authored Surface32; grounded independent shells"
    else:
        if name.endswith("_32"):
            _straps(mesh, prefix)
        source_point = (
            _normalise(mesh, _bounds(mesh)[1][2]) if name.endswith("_33") else None
        )
        for role, color in (("paper", (139, 122, 86)), ("strap", (58, 55, 43))):
            images[prefix + role] = Image.new("RGBA", (1, 1), color + (255,))
        source_key = prefix + "original"
        images[source_key] = image.copy()
        finish_projected_surfaces(
            mesh,
            source_key,
            {prefix + "paper", prefix + "strap"},
            values,
            images,
            texture_prefix=prefix,
            group_by_material=True,
            source_point=source_point,
            hidden_is_albedo=True,
        )
        desc = (
            "Sixteen closed cartons in four tiers with two real wrap straps"
            if name.endswith("_32")
            else "Eight closed cartons in two tiers with top at authored Surface32"
        )
    return mesh, desc
