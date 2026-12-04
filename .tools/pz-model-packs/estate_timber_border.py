"""Low timber borders from Estate 39's floor-overlay sheet."""

from model_geometry import Mesh
from PIL import Image

INDICES = range(24, 30)
PREFIX = "estate_landscape_border_"


def wood_materials(art, images):
    if PREFIX + "plank" in images:
        return
    _, plank = art["robin_wallspecial01_25"]
    _, post = art["robin_wallspecial01_27"]
    # The decoded crops include the rendered ground shadow below the timber.
    for name in ("plank", "top", "post_w", "post_n", "post_top", "end"):
        samples = Image.new("RGBA", (48, 20))
        for v in range(20):
            for u in range(48):
                if name in ("plank", "top"):
                    x = 46 + round(u * 34 / 47)
                    row = round((x - 32) * 0.5) + (
                        0.25 + 6 * v / 19 if name == "top" else 5 + 4 * v / 19
                    )
                    pixel = plank.getpixel((x, round(row)))
                elif name == "post_top":
                    x = round(33 + 6 * (u / 47 - v / 19))
                    y = round(2 + 3 * (u / 47 + v / 19))
                    pixel = post.getpixel((x, y))
                else:
                    x = (
                        round(25 + 8 * u / 47)
                        if name == "post_w"
                        else round(40 - 7 * u / 47)
                    )
                    y = round(6 + 24 * v / 19)
                    pixel = post.getpixel((x, y))
                if pixel[3] < 200:
                    raise ValueError(
                        f"Expected opaque source timber for {name} at {x},{v}"
                    )
                samples.putpixel((u, v), (*(round(c * 1.065) for c in pixel[:3]), 255))
        images[PREFIX + name] = samples


def timber(mesh, bounds, rail_axis=None):
    start = len(mesh.faces)
    mesh.box(*bounds, PREFIX + "plank")
    for i in range(start, len(mesh.faces)):
        points, _, _ = mesh.faces[i]
        flat = next(j for j in range(3) if all(p[j] == points[0][j] for p in points))
        if flat == 2:
            label = "post_top" if rail_axis is None else "top"
            axes = (0, 1) if rail_axis != 1 else (1, 0)
        elif rail_axis is None:
            label = "post_w" if flat == 0 else "post_n"
            axes = (1 - flat, 2)
        elif flat == rail_axis:
            label = "end"
            axes = (1 - flat, 2)
        else:
            label = "plank"
            axes = (rail_axis, 2)
        uv = []
        for p in points:
            s, t = (
                (p[k] - bounds[2 * k]) / (bounds[2 * k + 1] - bounds[2 * k])
                for k in axes
            )
            uv.append((s, 1 - t))
        mesh.faces[i] = (points, PREFIX + label, uv)


def make(index, art, images):
    wood_materials(art, images)
    mesh = Mesh()
    x, y = -0.042, -0.018
    half = 0.059
    x0, x1, y0, y1 = x - half, x + half, y - half, y + half
    if index == 28:
        y0 += half * 1.70
        y1 += half * 1.70
    if index == 29:
        x0 += half * 1.70
        x1 += half * 1.70
    timber(mesh, (x0, x1, y0, y1, 0, 0.358))
    if index in (24, 26, 28):
        timber(mesh, (x - 0.051, x + 0.051, y1, y + 1 - half, 0.294, 0.364), 1)
    if index in (25, 26, 29):
        timber(mesh, (x1, x + 1 - half, y - 0.051, y + 0.051, 0.294, 0.364), 0)
    return mesh
