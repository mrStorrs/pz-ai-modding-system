"""Wall-mounted green glass tubing following the Live Music source lettering."""

from PIL import Image

from .robin_light_22 import area, connected_masks, inside, mask_loops, triangulate
from model_geometry import Mesh

WALL = -0.5
SCALE = 78.383666
NAMES = {"robin_light_14", "robin_light_15"}


def place(u, v, x):
    y = x + (64 - u) / 64
    return (x, y, (224 + 32 * (x + y) - v) / SCALE)


def soften_steps(ring):
    # Remove alternating half-pixel staircase corners; letter holes stay exact.
    if len(ring) < 12:
        return ring
    retained = []
    for i, (u, v) in enumerate(ring):
        a, b = ring[i - 1], ring[(i + 1) % len(ring)]
        if i % 3 == 1 and abs(a[0] - b[0]) == 1 and abs(a[1] - b[1]) == 1:
            continue
        retained.append((u, v))
    return retained


def bridge_diagonals(mask, canvas):
    min_u, min_v, max_u, max_v = canvas.getchannel("A").getbbox()
    for v in range(min_v, max_v - 1):
        for u in range(min_u, max_u - 1):
            corners = ((u, v), (u + 1, v), (u, v + 1), (u + 1, v + 1))
            state = tuple(point in mask for point in corners)
            if state in ((True, False, False, True), (False, True, True, False)):
                missing = (
                    point for point, present in zip(corners, state) if not present
                )
                bridge = max(
                    missing,
                    key=lambda point: (
                        canvas.getpixel(point)[3],
                        canvas.getpixel(point)[1],
                    ),
                )
                mask.add(bridge)


def extrude(mesh, mask, front_key, rear_key, depth, back_x):
    for component in connected_masks(mask):
        loops = mask_loops(component)
        holes = [ring for ring in loops if area(ring) < -2.1]
        for outer in (ring for ring in loops if area(ring) > 3.1):
            apertures = [hole for hole in holes if inside(hole[0], outer)]
            outer = soften_steps(outer)
            poly, triangles = triangulate(outer, apertures)
            x = depth
            front = [place(u, v, x) for u, v in poly]
            back = [(back_x, y, z) for _, y, z in front]
            uv = [
                (max(0, min(1, (u - 0.5) / 127)), max(0, min(1, (v - 0.5) / 255)))
                for u, v in poly
            ]
            for a, b, c in triangles:
                mesh.face(
                    [front[a], front[b], front[c]], front_key, [uv[a], uv[b], uv[c]]
                )
                mesh.face([back[c], back[b], back[a]], rear_key)
            for ring in (outer, *apertures):
                for (u, v), (uu, vv) in zip(ring, ring[1:] + ring[:1]):
                    a = place(u, v, x)
                    b = place(uu, vv, x)
                    mesh.face([a, (back_x, a[1], a[2]), (back_x, b[1], b[2]), b], rear_key)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in NAMES:
        return None
    canvas = Image.new("RGBA", (128, 256))
    canvas.alpha_composite(image, tuple(values[4:6]))
    mask = {
        (x, y)
        for y in range(canvas.height)
        for x in range(canvas.width)
        if (p := canvas.getpixel((x, y)))[3] >= 125 and p[1] > 70 and p[1] > p[0] * 1.36
    }
    bridge_diagonals(mask, canvas)
    front_key = f"estate_live_music_{name}"
    rear_key = "estate_live_music_tube_back"
    field = Image.new("RGBA", canvas.size, (11, 70, 53, 255))
    field.putdata(
        [
            tuple(min(255, round(c * 1.34)) for c in p[:3]) + (255,)
            if p[3] > 45
            else (11, 70, 53, 255)
            for p in canvas.getdata()
        ]
    )
    images[front_key] = field
    images[rear_key] = Image.new("RGBA", (1, 1), (14, 62, 48, 255))
    mesh = Mesh()
    # The dark bent frame is visible between the neon strokes on both originals.
    frame_mask = {(u, v) for v in range(canvas.height) for u in range(canvas.width)
                  if canvas.getpixel((u, v))[3] >= 125}
    bridge_diagonals(frame_mask, canvas)
    frame_key = "estate_live_music_mount"
    images[frame_key] = Image.new("RGBA", (2, 2), (29, 34, 32, 255))
    extrude(mesh, frame_mask, frame_key, frame_key, WALL + 0.010, WALL)
    extrude(mesh, mask, front_key, rear_key, WALL + 0.035, WALL + 0.009)
    return (
        mesh,
        "Finite wall-backed green glass sign with the original traced lettering and open apertures",
    )
