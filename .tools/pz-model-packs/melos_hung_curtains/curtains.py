"""Source-measured curtain rods and solid folds for Melos's closed and open variants."""

from itertools import groupby
from math import cos, sin, pi, tau
from statistics import median

from PIL import Image

from havenfall_paintings.geometry import finish
from havenfall_windows.geometry import store, tilespace
from model_geometry import Mesh


OWNER = "melos_tiles_for_miles_pack"


def folded_panel(
    mesh, span, rows, values, projection, center_depth, rail_z, paint, lining, edge
):
    first, last = span[0], span[-1]
    intervals = max(8, (last - first) // 2)
    folds = max(3, round((last - first) / 7))
    front_top, front_bottom, back_top, back_bottom, top_uv, bottom_uv = (
        [],
        [],
        [],
        [],
        [],
        [],
    )
    width, height = values[2:4]
    for index in range(intervals + 1):
        fraction = index / intervals
        u = first + 0.12 + fraction * (last - first + 0.76)
        samples = rows[min(last, round(u))]
        top, hem = samples[0] + 2.2, samples[-1] + 0.78
        wave = 0.012 * sin(pi * fraction) * cos(tau * folds * fraction)
        front = center_depth + wave + 0.0047
        rear = center_depth + wave - 0.0053
        fx, fy, fz = tilespace((u, hem), projection, front, values)
        bx, by, bz = tilespace((u, hem), projection, rear, values)
        front_top.append((fx, fy, rail_z - 0.012))
        front_bottom.append((fx, fy, fz))
        back_top.append((bx, by, rail_z - 0.014))
        back_bottom.append((bx, by, bz))
        tex_u = max(0, min(1, (u - 0.5) / max(1, width - 1)))
        top_uv.append((tex_u, max(0, min(1, (top - 0.5) / max(1, height - 1)))))
        bottom_uv.append((tex_u, max(0, min(1, (hem - 0.5) / max(1, height - 1)))))

    for i in range(intervals):
        j = i + 1
        uv = [top_uv[i], top_uv[j], bottom_uv[j], bottom_uv[i]]
        mesh.face(
            [front_top[i], front_top[j], front_bottom[j], front_bottom[i]], paint, uv
        )
        mesh.face(
            [back_bottom[i], back_bottom[j], back_top[j], back_top[i]], lining, uv[::-1]
        )
        mesh.face([front_top[j], front_top[i], back_top[i], back_top[j]], edge)
        mesh.face(
            [front_bottom[i], front_bottom[j], back_bottom[j], back_bottom[i]], edge
        )
    mesh.face([front_top[0], front_bottom[0], back_bottom[0], back_top[0]], edge)
    mesh.face([front_bottom[-1], front_top[-1], back_top[-1], back_bottom[-1]], edge)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or not name.startswith("melos_tiles_curtains_04_"):
        return None
    facing = props["Facing"]
    along_x = facing in {"S", "N"}
    wall = -0.5 if facing in {"S", "E"} else 0.5
    direction = 1 if wall < 0 else -1
    depth = wall + direction * 0.064
    projection = "N" if along_x else "W"
    alpha = image.getchannel("A")
    rows = {
        x: [y for y in range(image.height) if alpha.getpixel((x, y)) >= 96]
        for x in range(image.width)
    }
    columns = [x for x, column in rows.items() if column]
    cloth = [x for x in columns if rows[x][-1] - rows[x][0] >= 23]
    spans = [
        [column for _, column in group]
        for _, group in groupby(enumerate(cloth), key=lambda entry: entry[1] - entry[0])
    ]
    spans = [span for span in spans if len(span) >= 4]
    if not spans:
        raise ValueError(f"Melos curtain has no fabric panels: {name}")

    samples = [
        tilespace((x + 0.5, rows[x][0] + 0.65), projection, depth, values)[2]
        for x in columns[2:-2]
    ]
    rail_z = median(samples)
    rod_points = [
        tilespace((u, 0), projection, depth, values)
        for u in (columns[0] + 0.35, columns[-1] + 0.72)
    ]
    rod_rgb = []
    for x in columns:
        if len(rows[x]) > 3:
            rod_rgb.append(image.getpixel((x, rows[x][0]))[:3])
    rod_color = tuple(
        max(33, min(208, round(median(p[c] for p in rod_rgb) * 1.05))) for c in range(3)
    )
    rod = store(images, "melos_rod", Image.new("RGBA", (1, 1), (*rod_color, 255)))

    paint_image = finish(image, "S" if along_x else "E")
    paint = store(images, "melos_curtain_face", paint_image)
    back_image = paint_image.copy()
    back_image.putdata(
        [
            (round(r * 0.85), round(g * 0.85), round(b * 0.85), a)
            for r, g, b, a in paint_image.getdata()
        ]
    )
    lining = store(images, "melos_curtain_back", back_image)
    pixels = [p[:3] for p in image.getdata() if p[3] >= 128]
    base_color = tuple(round(median(p[c] for p in pixels) * 0.7) for c in range(3))
    edge = store(
        images, "melos_curtain_hem", Image.new("RGBA", (1, 1), (*base_color, 255))
    )

    mesh = Mesh()
    a, b = [(x, y, rail_z) for x, y, _ in rod_points]
    mesh.segment(a, b, 0.021, rod, 8)
    side0, side1 = sorted((a[0 if along_x else 1], b[0 if along_x else 1]))
    for location in (side0 + 0.044, side1 - 0.049):
        depth_low, depth_high = sorted((wall, depth + direction * 0.010))
        if along_x:
            mesh.box(
                location - 0.018,
                location + 0.016,
                depth_low,
                depth_high,
                rail_z - 0.018,
                rail_z + 0.022,
                rod,
            )
        else:
            mesh.box(
                depth_low,
                depth_high,
                location - 0.018,
                location + 0.016,
                rail_z - 0.018,
                rail_z + 0.022,
                rod,
            )
    for span in spans:
        folded_panel(
            mesh, span, rows, values, projection, depth, rail_z, paint, lining, edge
        )
    return (
        mesh,
        "Wall-seated curtain rod and fitted hem with finite folds, original fabric color and separate panels where the source curtain is open.",
    )
