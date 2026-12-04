"""Raised storefront lettering traced from each original painted face."""

from PIL import Image

from model_geometry import Mesh
from nearest_pixels import nearest_pixels
from raccoon_seafood_sign1 import area, contours, inside, triangulate
from source_fit import K

OWNER = "42Grapeseed"
DECO = "grapeseed_deco_01_"
ARCADE = "location_gas_paperco_01_"
FIXED = tuple(ARCADE + str(i) for i in (*range(5), *range(51, 56)))


def tiles(alpha, step):
    occupied = {
        (i // step, j // step)
        for j in range(alpha.height)
        for i in range(alpha.width)
        if alpha.getpixel((i, j)) >= 128
    }
    return bridge_corners(occupied)


def bridge_corners(occupied):
    # Fill isolated diagonal junctions so each extruded edge belongs to one shell.
    while True:
        bridges = {
            (i + 1, j)
            for i, j in occupied
            for dy in (-1, 1)
            if (i + 1, j + dy) in occupied
            and (i + 1, j) not in occupied
            and (i, j + dy) not in occupied
        }
        if not bridges:
            return occupied
        occupied.update(bridges)


def sequences(values):
    runs = []
    for value in sorted(values):
        if not runs or value != runs[-1][1]:
            runs.append([value, value + 1])
        else:
            runs[-1][1] += 1
    return tuple(tuple(run) for run in runs)


def covered(x, runs):
    return any(left <= x < right for left, right in runs)


def strip_faces(occupied):
    strips = []
    for j in range(max(i[1] for i in occupied) + 1):
        runs = sequences(i for i, row in occupied if row == j)
        if strips and strips[-1][2] == runs:
            strips[-1] = (strips[-1][0], j + 1, runs)
        else:
            strips.append((j, j + 1, runs))
    faces = []
    borders = []
    for i, (y0, y1, runs) in enumerate(strips):
        above = strips[i - 1][2] if i else ()
        below = strips[i + 1][2] if i + 1 < len(strips) else ()
        for left, right in runs:
            top = sorted(
                {left, right, *(p for r in above for p in r if left < p < right)}
            )
            bottom = sorted(
                {left, right, *(p for r in below for p in r if left < p < right)}
            )
            a = b = 0
            while a + 1 < len(top) or b + 1 < len(bottom):
                if a + 1 < len(top) and (
                    b + 1 == len(bottom) or top[a + 1] <= bottom[b + 1]
                ):
                    faces.append(((top[a], y0), (top[a + 1], y0), (bottom[b], y1)))
                    a += 1
                else:
                    faces.append(((top[a], y0), (bottom[b + 1], y1), (bottom[b], y1)))
                    b += 1
            borders.extend((((right, y0), (right, y1)), ((left, y1), (left, y0))))
            borders.extend(
                ((a, y0), (b, y0))
                for a, b in zip(top, top[1:])
                if not covered((a + b) / 2, above)
            )
            borders.extend(
                ((b, y1), (a, y1))
                for a, b in zip(bottom, bottom[1:])
                if not covered((a + b) / 2, below)
            )
    return faces, borders


def make(owner, name, props, values, image, images, source_art=None):
    n = int(name.rsplit("_", 1)[1])
    paper = name.startswith(ARCADE) and n < 5
    grimm = name.startswith(ARCADE) and n >= 51
    arcade = name.startswith(ARCADE) and not paper and not grimm
    cafe = name.startswith(DECO) and n < 16
    west = paper or props.get("Facing") == "E"
    thickness = 0.105 if arcade else 0.065 if cafe or grimm else 0.007

    def side(r, g, b):
        return (
            (arcade and r < 122)
            or (grimm and min(r, g, b) < 140)
            or (cafe and r < 147 and r - b > 20)
        )

    return traced(
        name,
        values,
        image,
        images,
        west,
        thickness,
        side,
        0.72 if cafe else 1.0,
        name.startswith(DECO) and not cafe,
    )


def traced(
    name, values, image, images, west, thickness, side, tolerance=1.0, pitted=False
):
    face_depth = -0.5 + thickness
    front_key = name + "_paint"
    metal_key = name + "_return"
    painted, casing = [], []
    for y in range(image.height):
        for x in range(image.width):
            r, g, b, a = image.getpixel((x, y))
            if a < 128:
                continue
            (casing if side(r, g, b) else painted).append((x, y))
    field = image.copy()
    field.putdata(
        [image.getpixel(p)[:3] + (255,) for p in nearest_pixels(painted, *image.size)]
    )
    if pitted:
        # The PLAMF paint is one RGB tone. Its coverage channel carries the pitting.
        for j in range(image.height):
            for i in range(image.width):
                alpha = image.getpixel((i, j))[3] / 255
                shade = 0.32 + 0.68 * alpha
                field.putpixel(
                    (i, j),
                    tuple(round(ch * shade) for ch in field.getpixel((i, j))[:3])
                    + (255,),
                )
    images[front_key] = field
    # Use the sign's own casing color and variation on the returns and rear.
    finish = casing or painted
    finish = sorted(finish, key=lambda p: sum(image.getpixel(p)[:3]))
    metal = Image.new("RGBA", (4, 4))
    metal.putdata(
        [
            image.getpixel(finish[int((0.22 + 0.56 * j / 15) * (len(finish) - 1))])[:3]
            + (255,)
            for j in range(16)
        ]
    )
    images[metal_key] = metal
    loops = contours(bridge_corners(set(painted)), tolerance=tolerance)
    mesh = Mesh()

    def vertex(p):
        u, v = p
        d = (u + values[4] - 64) / 64
        x, y = (face_depth, face_depth - d) if west else (face_depth + d, face_depth)
        return x, y, (224 + 32 * (x + y) - v - values[5]) / K

    def reverse(p):
        x, y, z = p
        return (x - thickness, y, z) if west else (x, y - thickness, z)

    def texture(p):
        return tuple(max(0, min(1, (v - 0.5) / (w - 1))) for v, w in zip(p, image.size))

    for outer in (loop for loop in loops if area(loop) > 0):
        holes = [loop for loop in loops if area(loop) < 0 and inside(loop[0], outer)]
        points, faces = triangulate(outer, holes)
        for face in faces:
            front = [vertex(points[i]) for i in face]
            uv = [texture(points[i]) for i in face]
            mesh.face(front, front_key, uv)
            mesh.face([reverse(p) for p in reversed(front)], metal_key, uv[::-1])
        for loop in [outer, *holes]:
            for a, b in zip(loop, loop[1:] + loop[:1]):
                p, q = vertex(a), vertex(b)
                mesh.face([q, p, reverse(p), reverse(q)], metal_key)
    return (
        mesh,
        "Individually traced raised storefront letters with source paint, open counters and solid metal returns",
    )
