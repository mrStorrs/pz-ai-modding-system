"""The bedroom reference is a four-string sunburst bass with sculpted cutaways."""

import math
import random
from PIL import Image
from model_geometry import Mesh
from begonia_furniture import material, orient


def polygon(mesh, outline, front, back, face, edge, texture=False):
    area = sum(
        a[0] * b[1] - b[0] * a[1] for a, b in zip(outline, outline[1:] + outline[:1])
    )
    if area < 0:
        outline = outline[::-1]
    remaining = list(range(len(outline)))

    def cross(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    while len(remaining) > 2:
        for j, b in enumerate(remaining):
            a, c = remaining[j - 1], remaining[(j + 1) % len(remaining)]
            points = [outline[k] for k in (a, b, c)]
            if cross(*points) <= 1e-10:
                continue
            if any(
                all(
                    cross(points[k], points[(k + 1) % 3], outline[q]) >= -1e-10
                    for k in range(3)
                )
                for q in remaining
                if q not in (a, b, c)
            ):
                continue
            uv = [((x + 0.26) / 0.52, 1 - z / 0.82) for x, z in points]
            mesh.face(
                [(x, front, z) for x, z in points[::-1]],
                face,
                uv[::-1] if texture else None,
            )
            mesh.face([(x, back, z) for x, z in points], edge)
            remaining.pop(j)
            break
        else:
            raise ValueError("Invalid instrument outline")
    for a, b in zip(outline, outline[1:] + outline[:1]):
        mesh.face(
            [
                (a[0], back, a[1]),
                (a[0], front, a[1]),
                (b[0], front, b[1]),
                (b[0], back, b[1]),
            ],
            edge,
        )


def make(owner, name, props, values, image, images):
    if owner != "RaccoonCityB42" or name not in (
        "shisan_bedroom_32",
        "shisan_bedroom_33",
    ):
        return None
    mesh = Mesh()
    dark = material(images, "raccoon_bass_black_edge", (25, 22, 18))
    wood = material(images, "raccoon_bass_maple", (218, 198, 144))
    frets = material(images, "raccoon_bass_frets", (164, 159, 131))
    chrome = material(images, "raccoon_bass_hardware", (176, 177, 159))
    fingerboard = material(images, "raccoon_bass_fingerboard", (205, 186, 132))
    burst = "raccoon_bass_sunburst"
    if burst not in images:
        tex = Image.new("RGBA", (128, 192))
        rng = random.Random(3901)
        for y in range(192):
            for x in range(128):
                xx = (x / 127 - 0.5) * 2
                zz = 1 - y / 191
                radius = math.sqrt((xx * 0.94) ** 2 + ((zz - 0.29) * 1.9) ** 2)
                t = max(0, min(1, (radius - 0.25) / 0.65))
                center = (218, 139, 39) if t < 0.58 else (182, 68, 21)
                rim = (182, 68, 21) if t < 0.58 else (20, 17, 14)
                t = t / 0.58 if t < 0.58 else (t - 0.58) / 0.42
                grain = 4 * math.sin(x * 0.7 + math.sin(y * 0.05)) + rng.uniform(-3, 3)
                tex.putpixel(
                    (x, y),
                    tuple(
                        max(0, min(255, round(a * (1 - t) + b * t + grain)))
                        for a, b in zip(center, rim)
                    )
                    + (255,),
                )
        images[burst] = tex
    outline = [
        (-0.08, 0),
        (-0.17, 0.025),
        (-0.225, 0.09),
        (-0.244, 0.18),
        (-0.232, 0.265),
        (-0.184, 0.33),
        (-0.15, 0.39),
        (-0.16, 0.46),
        (-0.18, 0.52),
        (-0.17, 0.59),
        (-0.12, 0.69),
        (-0.085, 0.78),
        (-0.055, 0.76),
        (-0.060, 0.60),
        (-0.035, 0.55),
        (0.045, 0.55),
        (0.075, 0.60),
        (0.09, 0.68),
        (0.12, 0.67),
        (0.13, 0.59),
        (0.12, 0.51),
        (0.105, 0.45),
        (0.13, 0.39),
        (0.18, 0.33),
        (0.23, 0.25),
        (0.245, 0.16),
        (0.22, 0.08),
        (0.15, 0.025),
        (0.07, 0),
    ]
    polygon(mesh, outline, 0.055, -0.055, burst, dark, True)
    guard = "raccoon_bass_mottled_pickguard"
    if guard not in images:
        rng = random.Random(3902)
        pattern = Image.new("RGBA", (32, 48))
        for y in range(48):
            for x in range(32):
                pattern.putpixel(
                    (x, y),
                    rng.choice(
                        (
                            (203, 155, 44, 255),
                            (173, 101, 25, 255),
                            (228, 185, 60, 255),
                            (108, 62, 22, 255),
                        )
                    ),
                )
        images[guard] = pattern.resize((128, 192), Image.Resampling.BICUBIC)
    polygon(
        mesh,
        [
            (-0.17, 0.27),
            (-0.11, 0.25),
            (0.02, 0.27),
            (0.06, 0.22),
            (0.14, 0.26),
            (0.13, 0.39),
            (0.105, 0.45),
            (0.12, 0.51),
            (0.10, 0.60),
            (0.075, 0.56),
            (0.045, 0.52),
            (-0.04, 0.52),
            (-0.06, 0.59),
            (-0.08, 0.66),
            (-0.10, 0.58),
            (-0.13, 0.48),
            (-0.14, 0.36),
        ],
        0.058,
        0.0555,
        guard,
        dark,
        True,
    )
    mesh.box(-0.040, 0.040, -0.027, 0.047, 0.49, 1.72, wood)
    mesh.box(-0.035, 0.035, 0.0475, 0.053, 0.50, 1.725, fingerboard)
    for j in range(21):
        z = 1.72 - 1.24 * (1 - 2 ** (-j / 12))
        mesh.box(-0.036, 0.036, 0.054, 0.057, z - 0.002, z + 0.002, frets)
    for j in (3, 5, 7, 9, 12, 15, 17, 19):
        z = 1.72 - 1.24 * (1 - 2 ** (-(j - 0.5) / 12))
        mesh.ellipsoid(0, 0.058, z, 0.006, 0.001, 0.006, dark, 8, 4)
    head = [
        (-0.04, 1.69),
        (-0.045, 1.80),
        (-0.09, 1.92),
        (-0.085, 1.98),
        (-0.04, 2.015),
        (0.035, 2.015),
        (0.06, 1.98),
        (0.025, 1.89),
        (0.025, 1.71),
    ]
    polygon(mesh, head, 0.048, -0.025, wood, wood)
    for j, z in enumerate((1.79, 1.85, 1.91, 1.97)):
        x = -0.048 - (0.02 if j in (1, 2) else 0)
        mesh.segment((x, 0, z), (x - 0.027, 0, z), 0.006, chrome, 8)
        mesh.ellipsoid(x - 0.033, 0, z, 0.018, 0.009, 0.011, chrome, 12, 4)
        mesh.ellipsoid(x + 0.014, 0.053, z, 0.008, 0.004, 0.008, chrome, 8, 4)
    mesh.box(-0.070, 0.070, 0.056, 0.077, 0.11, 0.17, chrome)
    for z in (0.295, 0.375):
        mesh.box(-0.065, 0.065, 0.056, 0.072, z, z + 0.025, dark)
    mesh.ellipsoid(0.13, 0.058, 0.215, 0.043, 0.008, 0.105, chrome, 16, 6)
    for x, z in ((0.11, 0.21), (0.13, 0.15), (0.15, 0.27)):
        mesh.segment((x, 0.056, z), (x, 0.073, z), 0.012, chrome, 12)
    for x in (-0.024, -0.008, 0.008, 0.024):
        mesh.segment((x, 0.080, 0.14), (x, 0.061, 1.96), 0.0016, chrome, 4)
    angle = math.radians(-8 if props.get("Facing") == "E" else 8)
    mesh.faces = [
        (
            [
                (
                    x * math.cos(angle) + z * math.sin(angle),
                    y,
                    z * math.cos(angle) - x * math.sin(angle),
                )
                for x, y, z in ps
            ],
            mat,
            uv,
        )
        for ps, mat, uv in mesh.faces
    ]
    bottom = min(p[2] for ps, mat, uv in mesh.faces for p in ps)
    mesh = mesh.transformed(dz=-bottom)
    return (
        orient(mesh, props),
        "Raccoon reference four-string sunburst bass with cutaways and hardware",
    )
