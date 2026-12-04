"""Books, award cups and a wrapped gift on Estate 39's inside-corner shelves."""

import math
from PIL import Image
from model_geometry import Mesh

K = 78.383666


def make(index, values, image, images):
    if index != 53:
        raise ValueError(index)
    src = Image.new("RGBA", (128, 256))
    src.alpha_composite(image, tuple(values[4:6]))
    mesh = Mesh()

    def center(s, t, z):
        x = (s - 64) / 128 + (t - 224 + K * z) / 64
        return x, x - (s - 64) / 64

    def project(pt):
        x, y, z = pt
        return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z

    def patch(label, rgb):
        key = "estate_rf_corner_stock_" + label
        images[key] = Image.new("RGBA", (2, 2), (*rgb, 255))
        return key

    def solid(label, region):
        px = [p[:3] for p in src.crop(region).getdata() if p[3] >= 128]
        if not px:
            raise ValueError(label)
        return patch(
            label, tuple(sorted(p[k] for p in px)[len(px) // 2] for k in range(3))
        )

    def add(pts, key, projected, label):
        if not projected:
            mesh.face(pts, key)
            return
        tl, tr, br, bl = map(project, pts)
        sw = max(2, round(math.dist(tl, tr)))
        sh = max(2, round(math.dist(tl, bl)))
        im = src.transform(
            (sw, sh),
            Image.Transform.QUAD,
            (*tl, *bl, *br, *tr),
            Image.Resampling.NEAREST,
        )
        fallback = images[key].getpixel((0, 0))
        im.putdata([(*p[:3], 255) if p[3] >= 110 else fallback for p in im.getdata()])
        material = "estate_rf_corner_stock_" + label
        images[material] = im
        mesh.face(pts, material, [(0, 0), (1, 0), (1, 1), (0, 1)])

    def block(label, s, t, z, dx, dy, height, key, lean=(0, 0)):
        x, y = center(s, t, z)
        a, b, c, d = (x - dx, y - dy, z), (x, y - dy, z), (x, y, z), (x - dx, y, z)
        e, f, g, h = [
            (xx + lean[0], yy + lean[1], zz + height) for xx, yy, zz in (a, b, c, d)
        ]
        for j, quad in enumerate(
            (
                (a, d, c, b),
                (e, f, g, h),
                (a, b, f, e),
                (d, h, g, c),
                (a, e, h, d),
                (b, c, g, f),
            )
        ):
            add(quad, key, j in (1, 3, 5), label + str(j))

    def row(label, s, t, z, books, right=False):
        for j, (w, d, h, lean) in enumerate(books):
            direction = -1 if right else 1
            sample = (int(s) + direction * 2, int(t - h * 0.5))
            key = solid(
                f"{label}_leather_{j}",
                (sample[0] - 2, sample[1] - 2, sample[0] + 3, sample[1] + 3),
            )
            # Reserve the horizontal displacement of each leaning cover within its slot.
            tilt = min(abs(lean), w * 0.45)
            start = max(0, -lean) * tilt / abs(lean) if lean else 0
            w_use = (w - 0.05 - tilt) / 64
            tilt = math.copysign(tilt / 64, lean)
            dx, dy = (w_use, d / 64) if right else (d / 64, w_use)
            block(
                f"{label}_{j}_",
                s + direction * start,
                t - start / 2,
                z,
                dx,
                dy,
                h / K,
                key,
                (-tilt, 0) if right else (0, -tilt),
            )
            s += direction * w
            t -= w / 2

    row(
        "lower_left",
        25,
        225,
        0.1379,
        [
            (7, 18, 31, 0),
            (7, 18, 30, 0),
            (3, 14, 27, 0),
            (3, 14, 27, 0),
            (4, 14, 26, 0),
            (4, 14, 28, 0),
            (4, 14, 27, -2),
            (4, 14, 27, -2),
            (6, 16, 32, 0),
        ],
    )
    row(
        "lower_right",
        100,
        224,
        0.1379,
        [(6, 15, 20, 3), (6, 16, 28, 0), (5, 16, 28, 0), (5, 16, 29, 0)],
        True,
    )
    row(
        "middle_left",
        26,
        165,
        0.8877,
        [
            (5, 13, 28, 0),
            (4, 13, 28, 0),
            (4, 13, 28, 0),
            (4, 13, 28, 0),
            (4, 13, 28, 0),
            (4, 13, 28, 0),
        ],
    )
    row(
        "upper_left",
        25,
        108,
        1.6005,
        [
            (4, 13, 21, 0),
            (5, 14, 28, 0),
            (5, 14, 28, 0),
            (6, 14, 31, 0),
            (7, 14, 31, 0),
        ],
    )
    red = solid("red", (100, 143, 106, 152))
    block("red_volume", 99, 165, 0.8877, 0.201, 0.24, 0.34, red)
    for label, s, t, z, w, d, h, count, area in (
        ("paperbacks", 75.5, 213.7, 0.1379, 0.25, 0.21, 0.052, 5, (71, 198, 75, 207)),
        ("manuals", 84, 159, 0.8877, 0.33, 0.26, 0.070, 4, (70, 147, 78, 153)),
        ("present", 59, 150, 0.8877, 0.225, 0.262, 0.29, 1, (50, 124, 56, 138)),
    ):
        key = solid(label, area)
        for j in range(count):
            block(label + str(j) + "_", s, t - j * h * K, z + j * h, w, d, h, key)
    for j, (s, t, r, h, color) in enumerate(
        (
            (64, 90, 0.076, 0.384, (59, 59, 67, 65)),
            (81, 99, 0.079, 0.460, (77, 77, 83, 83)),
            (100, 108, 0.084, 0.351, (95, 78, 102, 86)),
        )
    ):
        z = 1.6005
        metal = solid("metal_" + str(j), color)
        basekey = solid(
            "pedestal_" + str(j), (int(s) - 2, int(t) - 5, int(s) + 1, int(t) - 2)
        )
        bx, by = center(s, t, z)
        block("plinth" + str(j), s, t, z, 0.198, 0.185, 0.061, basekey)
        cx, cy = bx - 0.099, by - 0.0925
        profile = [
            (0.061, 0.047),
            (0.082, 0.055),
            (0.103, 0.026),
            (0.139, 0.022),
            (h - 0.163, 0.031),
            (h - 0.119, r * 0.84),
            (h - 0.044, r),
            (h, r * 0.94),
        ]
        if j == 1:
            profile.extend(
                [(h + 0.013, r * 0.75), (h + 0.056, 0.021), (h + 0.083, 0.009)]
            )
        else:
            profile.extend([(h, r * 0.77), (h - 0.048, r * 0.72), (h - 0.113, 0.016)])
        rings = []
        for zz, rr in profile:
            rings.append(
                [
                    (
                        cx + rr * math.cos(i * math.tau / 12),
                        cy + rr * math.sin(i * math.tau / 12),
                        z + zz,
                    )
                    for i in range(12)
                ]
            )
        for band, (low, high) in enumerate(zip(rings, rings[1:])):
            for k in range(12):
                n = (k + 1) % 12
                angle = (k + 0.5) * math.tau / 12
                add(
                    [low[k], low[n], high[n], high[k]],
                    metal,
                    math.cos(angle) + math.sin(angle) > 0.1,
                    f"award{j}_{band}_{k}",
                )
        for k in range(1, 11):
            mesh.face([rings[0][0], rings[0][k + 1], rings[0][k]], metal)
            mesh.face([rings[-1][0], rings[-1][k], rings[-1][k + 1]], metal)
    return (
        mesh,
        "Individually bound books, wrapped parcel, stacked manuals and three award cups on the corner shelves.",
    )
