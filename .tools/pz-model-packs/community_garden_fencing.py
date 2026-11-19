"""Build the six source-defined brown and white fence panels and corners."""

import math
import hashlib
import statistics

from PIL import Image
from model_geometry import Mesh

OWNER = "UnofficialMappersCommunityTilePack"
NAMES = {f"DylansGardenStuff02_{i}" for i in (8, 9, 10, 11, 12, 13)}
K = 78.383666
POST_SIDES = 10
WIRE_SIDES = 10
POST_RADIUS = 0.030
WIRE_RADIUS = 0.016
POST_HEIGHT = 2.30
POST_COUNT = 7
WIRE_COUNT = 12


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _unit(v):
    length = math.sqrt(_dot(v, v))
    if length < 1e-12:
        raise ValueError("Zero-length basis vector")
    return tuple(c / length for c in v)


def _finish_color(source, mode):
    pixels = [p[:3] for p in source.getdata() if p[3] >= 200]
    if not pixels:
        raise ValueError("Source has no opaque finish samples")
    luminance = sorted(sum(p) / 3 for p in pixels)
    cutoff = luminance[len(luminance) // (5 if mode == "wire" else 3)]
    selected = [
        p
        for p in pixels
        if (sum(p) / 3 <= cutoff if mode == "wire" else sum(p) / 3 >= cutoff)
    ]
    return tuple(round(statistics.median(p[c] for p in selected)) for c in range(3))


def _line_value(name):
    return "white" if int(name.rsplit("_", 1)[1]) >= 11 else "brown"


def _variant(name, props):
    index = int(name.rsplit("_", 1)[1])
    expected = (
        "WallWTrans"
        if index in (8, 11)
        else "WallNTrans" if index in (9, 12) else "WallNWTrans"
    )
    if (
        props.get("CustomName") != "Garden Fencing"
        or "wall" not in props
        or expected not in props
    ):
        raise ValueError(f"Unexpected garden-fence metadata: {name} / {props!r}")
    return expected


def _face(
    mesh,
    points,
    normal,
    values,
    front_key,
    back_key,
    back_uv=(0.5, 0.5),
    vertex_normals=None,
):
    mesh.face(points, front_key, [back_uv] * len(points), vertex_normals)


def _cylinder(a, b, radius, source, values, front_key, back_key, sides, post=False):
    axis = _unit(tuple(b[i] - a[i] for i in range(3)))
    ref = (0, 0, 1) if abs(axis[2]) < 0.9 else (1, 0, 0)
    u = _unit(_cross(axis, ref))
    v = _cross(axis, u)
    mesh = Mesh()
    if post:
        rings = [
            (a[2], radius),
            (b[2] - 0.025, radius),
            (b[2], radius * 0.72),
        ]
        centers = [(a[0], a[1], z) for z, _ in rings]
    else:
        rings = [(0.0, radius), (1.0, radius)]
        centers = [tuple(a[i] + (b[i] - a[i]) * t for i in range(3)) for t, _ in rings]

    rows = []
    radial_rows = []
    for center, (_, ring_radius) in zip(centers, rings):
        row, radial_row = [], []
        for i in range(sides):
            theta = i * math.tau / sides
            radial = tuple(
                u[j] * math.cos(theta) + v[j] * math.sin(theta) for j in range(3)
            )
            row.append(tuple(center[j] + radial[j] * ring_radius for j in range(3)))
            radial_row.append(radial)
        rows.append(row)
        radial_rows.append(radial_row)

    for layer in range(len(rows) - 1):
        lower, upper = rows[layer], rows[layer + 1]
        lower_normals, upper_normals = radial_rows[layer], radial_rows[layer + 1]
        for i in range(sides):
            j = (i + 1) % sides
            points = [lower[i], lower[j], upper[j], upper[i]]
            normal = _unit(
                tuple(lower_normals[i][k] + lower_normals[j][k] for k in range(3))
            )
            normals = [
                lower_normals[i],
                lower_normals[j],
                upper_normals[j],
                upper_normals[i],
            ]
            _face(
                mesh,
                points,
                normal,
                values,
                front_key,
                back_key,
                vertex_normals=normals,
            )

    low_cap = rows[0]
    high_cap = rows[-1]
    _face(
        mesh,
        list(reversed(low_cap)),
        tuple(-x for x in axis),
        values,
        front_key,
        back_key,
    )
    _face(
        mesh,
        high_cap,
        axis,
        values,
        front_key,
        back_key,
        vertex_normals=[axis] * len(high_cap),
    )
    return mesh


def _post_mesh(center, source, values, front_key, back_key):
    x, y = center
    return _cylinder(
        (x, y, 0.0),
        (x, y, POST_HEIGHT),
        POST_RADIUS,
        source,
        values,
        front_key,
        back_key,
        POST_SIDES,
        post=True,
    )


def _wire_mesh(a, b, source, values, front_key, back_key):
    return _cylinder(a, b, WIRE_RADIUS, source, values, front_key, back_key, WIRE_SIDES)


def _build(name, props, values, source, images):
    wall = _variant(name, props)
    finish = _line_value(name)
    post_rgb = _finish_color(source, "post")
    wire_rgb = _finish_color(source, "wire")
    mesh = Mesh()
    wire_heights = STRAND_HEIGHTS[name]
    posts = set()
    runs = []

    centers = POST_IMAGE_CENTERS[name]
    if wall == "WallWTrans":
        line = [(-0.47, -0.47 - (u - 64) / 64) for u in centers]
        posts = set(line)
        runs = [
            ((line[0][0], line[0][1], z), (line[-1][0], line[-1][1], z))
            for z in wire_heights
        ]
    elif wall == "WallNTrans":
        line = [(-0.47 + (u - 64) / 64, -0.47) for u in centers]
        posts = set(line)
        runs = [
            ((line[0][0], line[0][1], z), (line[-1][0], line[-1][1], z))
            for z in wire_heights
        ]
    else:
        # The shared post fixes the corner; source rows fix the two measured arms.
        delta = (centers[6] - 64) / 64
        cx, cy = (-1 + delta) / 2, (-1 - delta) / 2
        w = [(cx, cx - (u - 64) / 64) for u in centers[:6]]
        n = [(cy + (u - 64) / 64, cy) for u in centers[7:]]
        posts = {(cx, cy), *w, *n}
        for z in CORNER_HEIGHTS[name]["N"]:
            z += 64 * (cy + 0.5) / K
            runs.append(((cx, cy, z), (*n[-1], z)))
        for z in CORNER_HEIGHTS[name]["W"]:
            z += 64 * (cx + 0.5) / K
            runs.append(((cx, cy, z), (*w[0], z)))

    for index, center in enumerate(sorted(posts)):
        key = f"community_fence_{name}_post"
        images[key] = Image.new("RGBA", (8, 8), post_rgb + (255,))
        mesh.add(_post_mesh(center, source, values, key, key))
    for index, (a, b) in enumerate(runs):
        key = f"community_fence_{name}_strand"
        images[key] = Image.new("RGBA", (8, 8), wire_rgb + (255,))
        mesh.add(_wire_mesh(a, b, source, values, key, key))
    canvas = Image.new("RGBA", (128, 256))
    canvas.paste(source, (values[4], values[5]))
    _finish(mesh, canvas, images, set(), f"community_fence_{name}_finish_")

    if mesh.triangles() > 5000:
        raise ValueError(f"{name} exceeds 5,000 triangles: {mesh.triangles()}")
    low = min(p[2] for face, _, _ in mesh.faces for p in face)
    if low < -1e-8 or low > 0.001:
        raise ValueError(f"{name} posts do not meet the floor: {low}")
    return mesh, {
        "placement": wall,
        "finish": finish,
        "posts": len(posts),
        "horizontal_open-grid_strands": len(runs),
        "wire_rows": WIRE_COUNT,
        "post_height": POST_HEIGHT,
        "post_radius": POST_RADIUS,
        "wire_radius": WIRE_RADIUS,
        "floor_z": low,
        "triangles": mesh.triangles(),
    }


SOURCE = {
    "DylansGardenStuff02_8": {
        "values": [425, 780, 92, 219, 3, 8, 128, 256],
        "sha256": "c8ebeb12d07f1412f45b9e6e40e2c6c763647bda18760c9111d72dd719021fed",
        "properties": {
            "CustomName": "Garden Fencing",
            "IsMoveAble": "",
            "WallWTrans": "",
            "wall": "",
        },
    },
    "DylansGardenStuff02_9": {
        "values": [328, 740, 95, 219, 33, 7, 128, 256],
        "sha256": "fd8a10956a3b697d187cba647b3c508b01840d84aaa9e199b44cb9480d0098e4",
        "properties": {
            "CustomName": "Garden Fencing",
            "IsMoveAble": "",
            "WallNTrans": "",
            "wall": "",
        },
    },
    "DylansGardenStuff02_10": {
        "values": [0, 0, 128, 219, 0, 7, 128, 256],
        "sha256": "d62a3229528c4b77775ec2f35b479b97378dfa304514f4d61720f0419c1a6209",
        "properties": {
            "CustomName": "Garden Fencing",
            "IsMoveAble": "",
            "WallNWTrans": "",
            "wall": "",
        },
    },
    "DylansGardenStuff02_11": {
        "values": [908, 584, 66, 219, 0, 7, 128, 256],
        "sha256": "ff68f7daec181ff24a39d8ede8444477ca5a9acc40e283e9371465603623e8c3",
        "properties": {
            "CustomName": "Garden Fencing",
            "IsMoveAble": "",
            "WallWTrans": "",
            "wall": "",
        },
    },
    "DylansGardenStuff02_12": {
        "values": [779, 806, 66, 208, 61, 14, 128, 256],
        "sha256": "86a6ec9be618724a7eb9db01c0dbc3ccace64af0780fc630f52987c3b7d525e1",
        "properties": {
            "CustomName": "Garden Fencing",
            "IsMoveAble": "",
            "WallNTrans": "",
            "wall": "",
        },
    },
    "DylansGardenStuff02_13": {
        "values": [130, 0, 127, 208, 0, 14, 128, 256],
        "sha256": "19eef9038452b7cfd98b54a7792d46b915a549117b3da327831364b5304b8731",
        "properties": {
            "CustomName": "Garden Fencing",
            "IsMoveAble": "",
            "WallNWTrans": "",
            "wall": "",
        },
    },
}


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    record = SOURCE[name]
    original = {
        k: v
        for k, v in props.items()
        if k not in {"_GridCells", "_GridBounds", "_StandingPlaneFixed"}
    }
    if (
        original != record["properties"]
        or list(values) != record["values"]
        or hashlib.sha256(image.tobytes()).hexdigest() != record["sha256"]
    ):
        raise ValueError("Audited garden fence source pixels/metadata changed")
    if source_art is None or name not in source_art:
        raise ValueError("Exact source artwork is required")
    v, source = source_art[name]
    if tuple(v) != tuple(values) or source.tobytes() != image.tobytes():
        raise ValueError("Source alias differs")
    mesh, stats = _build(name, props, values, image, images)
    return (
        mesh,
        f"Solid open-grid garden fence with seven posts per run and twelve strands; {stats!r}",
    )


def _own_finish(key, pixel):
    return True


def _finish(mesh, canvas, images, temporary_keys, prefix, shift=(0, 0)):
    import numpy as np
    from community_large_plastic_bins import _pixels
    from nearest_pixels import nearest_pixels
    from cathaya_radioactive_barrel import padded, field_uv

    camera = np.array((0.6123724357, 0.6123724357, 0.5))
    light = np.array((0.3, 0.4, 0.8660254))
    depth = {}
    owner = {}
    colors = {}
    target = {}
    projected = []
    for fi, (points, material, uv) in enumerate(mesh.faces):
        ps = np.array(points)
        n = np.cross(ps[1] - ps[0], ps[2] - ps[0])
        n /= np.linalg.norm(n)
        visible = n @ camera > 0
        key = (
            prefix + "observed_" + material
            if visible
            else "community_garden_fence_inferred_" + material.split("_part_", 1)[0]
        )
        if not visible:
            field = images[material]
            out = Image.new("RGBA", field.size)
            out.putdata(
                [
                    tuple(min(255, round(c / 0.8)) for c in pixel[:3]) + (255,)
                    for pixel in field.getdata()
                ]
            )
            images[key] = out
            projected.append((points, key, uv))
            continue
        screen = np.array(
            [
                (
                    64 + 64 * (x - shift[0] - y + shift[1]),
                    224 + 32 * (x - shift[0] + y - shift[1]) - K * z,
                )
                for x, y, z in ps
            ]
        )
        normals = np.array(mesh.face_normals.get(fi, [n] * len(ps)))
        lighting = 0.65 + 0.35 * np.maximum(0, normals @ light)
        zz = ps @ camera
        projected.append((points, key, screen))
        target.setdefault(key, {})
        for j in range(1, len(ps) - 1):
            ids = [0, j, j + 1]
            for x, y, w in _pixels(screen[ids], 128, 256):
                shade = float(w @ lighting[ids])
                d = float(w @ zz[ids])
                old = target[key].get((x, y))
                if old is None or d > old[0]:
                    target[key][x, y] = (d, shade)
                if d > depth.get((x, y), -float("inf")):
                    depth[x, y] = d
                    owner[x, y] = key
    for xy, key in owner.items():
        pixel = canvas.getpixel(xy)
        if pixel[3] >= 96 and _own_finish(key, pixel):
            colors.setdefault(key, {})[xy] = pixel[:3]
    rects = {}
    for key, pixels in target.items():
        points = [q for ps, k, uv in projected if k == key for q in uv]
        left = int(math.floor(min(p[0] for p in points)))
        top = int(math.floor(min(p[1] for p in points)))
        right = int(math.ceil(max(p[0] for p in points)))
        bottom = int(math.ceil(max(p[1] for p in points)))
        w, h = right - left, bottom - top
        rects[key] = (left, top, w, h)
        seeds = colors.get(key, {})
        original = key.split("observed_", 1)[1]
        fallback = tuple(
            min(255, round(c / 0.8)) for c in images[original].getpixel((0, 0))[:3]
        )
        field = Image.new("RGBA", (w, h), fallback + (255,))
        if seeds:
            near = nearest_pixels([(x - left, y - top) for x, y in seeds], w, h)
            for fy in range(h):
                for fx in range(w):
                    x, y = fx + left, fy + top
                    sx, sy = near[fy * w + fx]
                    rgb = seeds[sx + left, sy + top]
                    shade = pixels.get(
                        (x, y), pixels.get((sx + left, sy + top), (0, 0.8))
                    )[1]
                    field.putpixel(
                        (fx, fy),
                        tuple(min(255, max(0, round(c / shade))) for c in rgb) + (255,),
                    )
        images[key] = padded(field)
    faces = []
    for ps, key, coords in projected:
        if key in rects:
            left, top, w, h = rects[key]
            uv = [field_uv((u - left) / w, (v - top) / h, w, h) for u, v in coords]
        else:
            uv = coords
        faces.append((ps, key, uv))
    mesh.faces = faces
    for key in temporary_keys:
        images.pop(key, None)


STRAND_HEIGHTS = {
    "DylansGardenStuff02_8": [
        0.15661399899026232,
        0.34758359252245713,
        0.5388583318290325,
        0.7298272991052435,
        0.9093218399325321,
        1.100291433464727,
        1.2915661727713021,
        1.4825351400475133,
        1.6620296808748019,
        1.8531115739655881,
        2.044274013713572,
        2.235242980989783,
    ],
    "DylansGardenStuff02_9": [
        0.16993146836163353,
        0.36086523526491443,
        0.5520120482075483,
        0.7427239098770764,
        0.9226110917310704,
        1.1135576688887232,
        1.3047198891498182,
        1.4954317508193462,
        1.6753189326733402,
        1.8662677604609317,
        2.057279512519026,
        2.248146752906234,
    ],
    "DylansGardenStuff02_10": [
        0.14166316654454364,
        0.3357689984908384,
        0.5271103025918963,
        0.7149096164356952,
        0.8975958869124403,
        1.0852625721072928,
        1.279818143534166,
        1.4674815377376902,
        1.6470788484290833,
        1.840367123698385,
        2.0322931938526336,
        2.220325298320235,
    ],
    "DylansGardenStuff02_11": [
        0.177263187532043,
        0.36455445865749914,
        0.5545934353053414,
        0.7445860049771824,
        0.9299710284743128,
        1.1172622995997687,
        1.3073012762476113,
        1.4972938459194522,
        1.669921109400612,
        1.857212380526068,
        2.04725135717391,
        2.2372439268457516,
    ],
    "DylansGardenStuff02_12": [
        0.16944565899753905,
        0.356700583377912,
        0.5477348182957054,
        0.7377575026954967,
        0.9221534999398088,
        1.1094084243201816,
        1.3004426592379752,
        1.4904653436377664,
        1.6621035808661078,
        1.8493585052464807,
        2.040392740164274,
        2.2304154245640655,
    ],
    "DylansGardenStuff02_13": [
        0.1482873852719399,
        0.3356143933105362,
        0.5276539020088045,
        0.7170245403031532,
        0.9009952262142096,
        1.0883222342528058,
        1.280361742951074,
        1.4697323812454228,
        1.6409453071405087,
        1.8282723151791052,
        2.0203118238773734,
        2.209682462171722,
    ],
}

CORNER_HEIGHTS = {
    "DylansGardenStuff02_10": {
        "W": [
            0.1448768597755691,
            0.3358464533077639,
            0.5271103025918963,
            0.7180901598905503,
            0.8975735388940317,
            1.0885542942500337,
            1.2798794399251565,
            1.4707980008328199,
            1.6502813798363016,
            1.8413744347508951,
            2.032536874498879,
            2.22350584177509,
        ],
        "N": [
            0.13854219030908013,
            0.3327944561376672,
            0.5269885903746427,
            0.7118158805399426,
            0.9014242691703583,
            1.0792541150653423,
            1.278812321181269,
            1.4619723984114203,
            1.6439578721936197,
            1.8350375255909077,
            2.026156850394793,
            2.217127385117008,
        ],
    },
    "DylansGardenStuff02_13": {
        "W": [
            0.15276828830137912,
            0.3400595594268352,
            0.5300985360746775,
            0.7200911057465187,
            0.9054761292436488,
            1.092767400369105,
            1.2828063770169473,
            1.4727989466887883,
            1.645426210169948,
            1.8327174812954041,
            2.022756457943246,
            2.2127490276150876,
        ],
        "N": [
            0.14495075976687516,
            0.33220568414724805,
            0.5232399190650414,
            0.7132626034648328,
            0.8976586007091449,
            1.0849135250895179,
            1.2759477600073112,
            1.4659704444071027,
            1.637608681635444,
            1.824863606015817,
            2.01589784093361,
            2.2059205253334015,
        ],
    },
}

POST_IMAGE_CENTERS = {
    "DylansGardenStuff02_8": [
        5.159759189687902,
        14.317288902767627,
        24.288988240195312,
        34.25737212985464,
        44.25327345525375,
        54.25057920981972,
        63.9673377342562,
    ],
    "DylansGardenStuff02_9": [
        63.934020366028626,
        73.729670515521,
        83.75677870601788,
        93.74976365859716,
        103.69355888593105,
        113.69640543111208,
        123.61162435186512,
    ],
    "DylansGardenStuff02_10": [
        4.388375648134879,
        14.303594568887922,
        24.306441114068942,
        34.25148687895949,
        44.24262696469473,
        54.2696856760045,
        63.5,
        72.7730562686302,
        82.78244693995224,
        92.7730853200321,
        102.73662207600012,
        112.7220632576457,
        122.69822686974315,
    ],
    "DylansGardenStuff02_11": [
        3.712045257560496,
        13.67872222773185,
        23.666175308040252,
        33.638206378755946,
        43.589245218837405,
        53.61582930037775,
        63.30681119891332,
    ],
    "DylansGardenStuff02_12": [
        63.57988317293308,
        73.38641608577818,
        83.41075478116261,
        93.36179362124406,
        103.3371515278603,
        113.32120382135068,
        123.26701740311037,
    ],
    "DylansGardenStuff02_13": [
        3.71130364577773,
        13.678796178649343,
        23.666175308040252,
        33.638206378755946,
        43.589245218837405,
        53.61582930037775,
        63.49999999999999,
        73.38641608577818,
        83.41075478116261,
        93.36179362124406,
        103.3371515278603,
        113.32120382135068,
        123.26701740311037,
    ],
}
