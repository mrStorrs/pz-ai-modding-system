"""Source-shaped Ro-Miku VAX-R desktop control console."""

from PIL import Image

from model_geometry import Mesh


OWNER = "Estate 39"
NAMES = ("robin_furniture_light01_60", "robin_furniture_light01_61")
PREFIX = "estate_light01_60_"
LIFT = 34 / 96 * 2.4494896
ROOT_E = (-0.0957, 0.0406)
COLORS = {
    "case": (184, 182, 182),
    "edge": (145, 143, 143),
    "highlight": (205, 203, 203),
    "shadow": (73, 73, 73),
    "dark": (39, 39, 39),
    "key": (93, 93, 93),
    "cyan": (56, 183, 174),
    "cyan_dark": (35, 131, 127),
    "paper": (215, 209, 194),
    "ink": (147, 111, 94),
    "glass": (177, 207, 208),
    "cap": (70, 75, 75),
}


def _material(images, name, color):
    key = PREFIX + name
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), tuple(color) + (255,))
    return key


def _median_color(pixels, fallback):
    if not pixels:
        return fallback
    return tuple(sorted(channel)[len(channel) // 2] for channel in zip(*pixels))


def _source_palette(image):
    pixels = [p[:3] for p in image.convert("RGBA").getdata() if p[3] >= 128]
    neutral = [p for p in pixels if max(p) - min(p) <= 12]
    cyan = [p for p in pixels if p[1] > p[0] + 28 and p[2] > p[0] + 20]
    warm = [p for p in pixels if p[0] > p[1] + 3 and p[1] > p[2] + 3]

    def between(rows, low, high):
        return [p for p in rows if low <= sum(p) / 3 < high]

    return {
        "case": _median_color(between(neutral, 155, 215), COLORS["case"]),
        "edge": _median_color(between(neutral, 105, 165), COLORS["edge"]),
        "highlight": _median_color(
            [p for p in neutral if sum(p) / 3 >= 185], COLORS["highlight"]
        ),
        "shadow": _median_color(between(neutral, 55, 100), COLORS["shadow"]),
        "dark": _median_color(between(neutral, 15, 55), COLORS["dark"]),
        "key": _median_color(between(neutral, 70, 125), COLORS["key"]),
        "cyan": _median_color(cyan, COLORS["cyan"]),
        "cyan_dark": _median_color(
            [p for p in cyan if sum(p) < 390], COLORS["cyan_dark"]
        ),
        "paper": _median_color([p for p in warm if sum(p) / 3 > 150], COLORS["paper"]),
        "ink": _median_color([p for p in warm if sum(p) / 3 <= 150], COLORS["ink"]),
        "glass": _median_color(
            [p for p in neutral if sum(p) / 3 >= 165], COLORS["glass"]
        ),
        "cap": _median_color(between(neutral, 45, 95), COLORS["cap"]),
    }


def _box(mesh, x0, x1, y0, y1, z0, z1, material):
    mesh.box(x0, x1, y0, y1, z0, z1, material)


def _octagon(x0, x1, y0, y1, cut, z):
    return [
        (x0 + cut, y0, z),
        (x1 - cut, y0, z),
        (x1, y0 + cut, z),
        (x1, y1 - cut, z),
        (x1 - cut, y1, z),
        (x0 + cut, y1, z),
        (x0, y1 - cut, z),
        (x0, y0 + cut, z),
    ]


def _chamfered_case(mesh, x0, x1, y0, y1, bottom, top, dark, body, cap):
    low = _octagon(x0, x1, y0, y1, 0.055, bottom)
    seam = _octagon(
        x0 + 0.006, x1 - 0.006, y0 + 0.006, y1 - 0.006, 0.05, bottom + 0.014
    )
    high = _octagon(x0 + 0.012, x1 - 0.012, y0 + 0.012, y1 - 0.012, 0.045, top)
    mesh.face(list(reversed(low)), dark)
    mesh.face(high, cap)
    for i in range(8):
        j = (i + 1) % 8
        mesh.face([low[i], low[j], seam[j], seam[i]], dark)
        mesh.face([seam[i], seam[j], high[j], high[i]], body)


def _rounded_crt(mesh, x0, x1, y0, y1, z0, z1, cut, material):
    profile = [
        (y0 + cut, z0),
        (y1 - cut, z0),
        (y1, z0 + cut),
        (y1, z1 - cut),
        (y1 - cut, z1),
        (y0 + cut, z1),
        (y0, z1 - cut),
        (y0, z0 + cut),
    ]
    front = [(x0, y, z) for y, z in profile]
    back = [(x1, y, z) for y, z in profile]
    mesh.face(list(reversed(front)), material)
    mesh.face(back, material)
    for i in range(len(profile)):
        j = (i + 1) % len(profile)
        mesh.face([front[i], front[j], back[j], back[i]], material)


def _build_e(images, palette, sprite):
    m = Mesh()
    k = {
        name: _material(images, f"{sprite}_{name}", color)
        for name, color in palette.items()
    }
    x0, x1 = ROOT_E[0] - 0.23, ROOT_E[0] + 0.23
    y0, y1 = ROOT_E[1] - 0.405, ROOT_E[1] + 0.405
    base, deck = LIFT, LIFT + 0.11

    _chamfered_case(
        m, x0, x1, y0, y1, base, deck, k["shadow"], k["case"], k["highlight"]
    )

    # A molded rear console rises behind the sloped operator panel.
    _box(
        m,
        ROOT_E[0] - 0.205,
        ROOT_E[0] + 0.19,
        ROOT_E[1] - 0.365,
        ROOT_E[1] - 0.12,
        deck - 0.003,
        deck + 0.075,
        k["case"],
    )
    _box(
        m,
        ROOT_E[0] - 0.20,
        ROOT_E[0] + 0.19,
        ROOT_E[1] - 0.37,
        ROOT_E[1] - 0.355,
        deck + 0.02,
        deck + 0.065,
        k["highlight"],
    )

    # CRT housing, short upright support, dark glass, and inset bezel.
    sx0, sx1 = ROOT_E[0] - 0.044, ROOT_E[0] + 0.045
    sy0, sy1 = ROOT_E[1] - 0.352, ROOT_E[1] - 0.072
    monitor_bottom, monitor_top = deck - 0.014, LIFT + 0.390
    _box(
        m,
        sx0 + 0.025,
        sx1 - 0.015,
        sy0 + 0.025,
        sy1 - 0.025,
        deck + 0.004,
        deck + 0.055,
        k["edge"],
    )
    _rounded_crt(m, sx0, sx1, sy0, sy1, monitor_bottom, monitor_top, 0.022, k["case"])
    _rounded_crt(
        m,
        sx1 - 0.001,
        sx1 + 0.002,
        sy0 + 0.028,
        sy1 - 0.028,
        monitor_bottom + 0.025,
        monitor_top - 0.027,
        0.009,
        k["shadow"],
    )
    _rounded_crt(
        m,
        sx1 + 0.001,
        sx1 + 0.004,
        sy0 + 0.043,
        sy1 - 0.043,
        monitor_bottom + 0.04,
        monitor_top - 0.044,
        0.005,
        k["dark"],
    )
    _box(
        m,
        sx0 + 0.014,
        sx0 + 0.03,
        sy0 + 0.02,
        sy1 - 0.02,
        monitor_bottom + 0.015,
        monitor_bottom + 0.035,
        k["highlight"],
    )

    for row in range(3):
        z = monitor_bottom + 0.105 + 0.022 * row
        _box(m, sx0 - 0.008, sx0 + 0.002, sy0 + 0.062, sy1 - 0.062,
             z, z + 0.007, k["edge"])

    # The operator display uses a sloped face, with the status cell inset into its bezel.
    cx, cy = ROOT_E[0] - 0.144, ROOT_E[1] - 0.024
    display_bottom = [
        (cx + x, cy + y, deck - 0.002)
        for x, y in ((-0.07, -0.10), (0.07, -0.10), (0.07, 0.10), (-0.07, 0.10))
    ]

    def screen_plane(x, y, lift=0):
        return cx + x, cy + y, deck + 0.146 - (x + 0.07) * 0.52 + lift

    display_top = [screen_plane(x - cx, y - cy) for x, y, _ in display_bottom]
    m.face(display_bottom[::-1], k["edge"])
    m.face(display_top, k["case"])
    for i in range(4):
        j = (i + 1) % 4
        m.face([display_bottom[i], display_bottom[j], display_top[j], display_top[i]], k["edge"])
    for left, right, back, front, lift, color in (
        (-0.048, 0.051, -0.080, 0.081, 0.002, "shadow"),
        (-0.032, 0.033, -0.059, 0.060, 0.004, "cyan"),
    ):
        m.face([screen_plane(x, y, lift) for x, y in
                ((left, back), (right, back), (right, front), (left, front))], k[color])

    # Six telemetry marks follow the diagonal source row below the display.
    for index in range(6):
        x = ROOT_E[0] - 0.068 - index * 0.003
        y = ROOT_E[1] + 0.06 - index * 0.034
        _box(
            m,
            x - 0.007,
            x + 0.007,
            y - 0.009,
            y + 0.009,
            deck,
            deck + 0.03,
            k["cyan_dark"],
        )

    # A separate keyboard/control deck with individual key rows and a rim.
    kx0, kx1 = ROOT_E[0] + 0.012, ROOT_E[0] + 0.205
    ky0, ky1 = ROOT_E[1] - 0.115, ROOT_E[1] + 0.12
    _box(m, kx0, kx1, ky0, ky1, deck, deck + 0.019, k["edge"])
    _box(
        m,
        kx0 + 0.012,
        kx1 - 0.012,
        ky0 + 0.012,
        ky1 - 0.012,
        deck + 0.017,
        deck + 0.021,
        k["dark"],
    )
    for row in range(4):
        for col in range(5):
            ax = kx0 + 0.022 + col * 0.032
            ay = ky0 + 0.025 + row * 0.047
            _box(
                m,
                ax,
                ax + 0.019,
                ay,
                ay + 0.027,
                deck + 0.020,
                deck + 0.026,
                k["key"] if (row + col) % 3 else k["shadow"],
            )
    _box(
        m,
        ROOT_E[0] + 0.188,
        ROOT_E[0] + 0.229,
        ROOT_E[1] + 0.042,
        ROOT_E[1] + 0.132,
        deck + 0.013,
        deck + 0.027,
        k["shadow"],
    )
    _box(
        m,
        ROOT_E[0] + 0.194,
        ROOT_E[0] + 0.223,
        ROOT_E[1] + 0.051,
        ROOT_E[1] + 0.123,
        deck + 0.026,
        deck + 0.029,
        k["cyan"],
    )

    # Front keypad and status strip on the cabinet's visible face.
    py = y1 + 0.001
    _box(
        m,
        ROOT_E[0] + 0.055,
        ROOT_E[0] + 0.12,
        py - 0.018,
        py + 0.001,
        base + 0.018,
        base + 0.045,
        k["cyan_dark"],
    )
    for row in range(2):
        for col in range(3):
            ax = ROOT_E[0] - 0.12 + col * 0.047
            ay = ROOT_E[1] + 0.10 + row * 0.045
            _box(m, ax, ax + 0.024, ay, ay + 0.024, deck, deck + 0.009, k["shadow"])
            _box(
                m,
                ax + 0.004,
                ax + 0.02,
                ay + 0.004,
                ay + 0.02,
                deck + 0.008,
                deck + 0.015,
                k["key"],
            )

    # The rack shares the console's tabletop support plane.
    rx0, rx1 = ROOT_E[0] - 0.182, ROOT_E[0] + 0.016
    ry0, ry1 = ROOT_E[1] + 0.397, ROOT_E[1] + 0.545
    rack_top = base + 0.025
    _box(m, rx0, rx1, ry0, ry1, base, rack_top, k["edge"])
    for row in range(3):
        for col in range(4):
            vx = rx0 + 0.027 + col * 0.047
            vy = ry0 + 0.025 + row * 0.044
            m.frustum(vx, vy, rack_top - 0.002, 0.014, 0.012, 0.093, k["glass"], 6)
            m.frustum(vx, vy, rack_top + 0.085, 0.011, 0.011, 0.022, k["cap"], 6)

    # A loose printout rests on the tabletop beside the console.
    paper_x0, paper_x1 = ROOT_E[0] + 0.0875, ROOT_E[0] + 0.2625
    paper_y0, paper_y1 = ROOT_E[1] + 0.3475, ROOT_E[1] + 0.5275
    _box(m, paper_x0, paper_x1, paper_y0, paper_y1, base, base + 0.004, k["paper"])
    for line in range(5):
        ly = paper_y0 + 0.025 + line * 0.029
        lx = paper_x0 + (0.018 if line % 2 else 0.028)
        _box(
            m,
            lx,
            paper_x1 - 0.018,
            ly,
            ly + 0.004,
            base + 0.003,
            base + 0.007,
            k["ink"],
        )
    _box(
        m,
        paper_x1 - 0.012,
        paper_x1 - 0.005,
        paper_y0 + 0.008,
        paper_y1 - 0.006,
        base + 0.002,
        base + 0.007,
        k["cap"],
    )

    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    mesh = _build_e(images, _source_palette(image), name)
    facing = props.get("Facing")
    if facing == "S":
        mesh.faces = [
            (
                [(p[1], p[0], p[2]) for p in reversed(points)],
                material,
                list(reversed(uv)),
            )
            for points, material, uv in mesh.faces
        ]
        mesh.face_normals = {}
    elif facing != "E":
        raise ValueError(f"Unexpected source facing for {name}: {props.get('Facing')}")
    return (
        mesh,
        "Estate 39 source-shaped workstation console with compact vented CRT, control panels, and tabletop-supported vial rack and printed sheet",
    )
