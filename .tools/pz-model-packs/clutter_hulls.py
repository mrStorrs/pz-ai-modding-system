"""Coarse solid visual hulls for irregular clutter with no authored depth mesh.

Single-view art cannot recover hidden surfaces. These are explicitly marked
approximations, limited to irregular debris rather than ordinary furniture.
"""

import math
from PIL import Image
from model_geometry import Mesh
from authored_models import project_front
from furniture_templates import sampled_material


def make(owner, name, props, values, image, solid):
    label = (
        (props.get("GroupName", "") + " " + props.get("CustomName", "")).lower().strip()
    )
    allowed = (
        owner == "UnofficialMappersCommunityTilePack"
        and label in ("junkpile", "toppled furniture", "overgrown object")
        or owner == "HavenFall"
        and label in ("eshf_b_trash stones01", "eshf_trash stones01")
        or owner == "Willowbrook Bastion!"
        and label in ("junk", "junkpile", "toppled furniture", "overgrown object")
        or owner == "RaccoonCityB42"
        and props.get("GroupName") == "Discard"
        and props.get("CustomName", "").startswith("Obstacle")
    )
    if not allowed:
        return None
    _, _, w, h, ox, oy, ow, oh = values
    scale = 1 if (ow, oh) == (64, 128) else 2
    height = max(
        0.25, min(3.0, (oh - 16 * scale + 16 * scale - oy) / (39.191833 * scale))
    )
    nx = ny = 8
    nz = max(3, min(24, math.ceil(height / 0.12)))
    x0 = y0 = -0.5
    dx = dy = 1 / 8
    dz = height / nz
    voxels = {}
    fallback = sampled_material(image, solid)
    for x in range(nx):
        for y in range(ny):
            for z in range(nz):
                wx = x0 + (x + 0.5) * dx
                wy = y0 + (y + 0.5) * dy
                wz = (z + 0.5) * dz
                px = round(32 * scale * (wx - wy) + ow / 2 - ox)
                py = round(
                    oh
                    - 16 * scale
                    + 16 * scale * (wx + wy)
                    - 39.191833 * scale * wz
                    - oy
                )
                if 0 <= px < w and 0 <= py < h:
                    r, g, b, a = image.getpixel((px, py))
                    if a >= 150:
                        rgb = tuple(min(255, round(v / 32) * 32) for v in (r, g, b))
                        key = "clutter_" + "_".join(map(str, rgb))
                        solid.setdefault(key, Image.new("RGBA", (4, 4), rgb + (255,)))
                        voxels[x, y, z] = key
    if not voxels:
        return None
    mesh = Mesh()
    origins = (x0, y0, 0)
    steps = (dx, dy, dz)
    counts = (nx, ny, nz)
    for axis in range(3):
        u = (axis + 1) % 3
        v = (axis + 2) % 3
        for sign in (-1, 1):
            for plane in range(counts[axis]):
                mask = {}
                for a in range(counts[u]):
                    for b in range(counts[v]):
                        p = [0, 0, 0]
                        p[axis] = plane
                        p[u] = a
                        p[v] = b
                        neighbor = p.copy()
                        neighbor[axis] += sign
                        key = voxels.get(tuple(p))
                        if key and tuple(neighbor) not in voxels:
                            mask[a, b] = key
                while mask:
                    a, b = min(mask)
                    key = mask[a, b]
                    end_a = a + 1
                    while mask.get((end_a, b)) == key:
                        end_a += 1
                    end_b = b + 1
                    while all(mask.get((j, end_b)) == key for j in range(a, end_a)):
                        end_b += 1
                    for j in range(a, end_a):
                        for k in range(b, end_b):
                            del mask[j, k]
                    points = []
                    for j, k in ((a, b), (end_a, b), (end_a, end_b), (a, end_b)):
                        point = [0, 0, 0]
                        point[axis] = origins[axis] + (plane + (sign > 0)) * steps[axis]
                        point[u] = origins[u] + j * steps[u]
                        point[v] = origins[v] + k * steps[v]
                        points.append(tuple(point))
                    if sign < 0:
                        points.reverse()
                    mesh.face(points, key)
    return (
        project_front(mesh, name, values, image, solid),
        "coarse solid clutter visual-hull approximation; hidden surfaces inferred",
    )
