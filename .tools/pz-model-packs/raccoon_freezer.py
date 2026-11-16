"""Stocked three-cell seafood case with separate trays, products and printed cards."""

import math
import random
from PIL import Image, ImageDraw
from model_geometry import Mesh
from begonia_furniture import material, orient, chamfer
from raccoon_seafood import plane, glass_box
from raccoon_kitchen_tables import top_texture
from rocco_bathroom import connect


BACK_CARDS = [
    (65, 149, 83, 158, 25),
    (84, 160, 105, 170, 22),
    (108, 173, 128, 182, 23),
    (130, 185, 149, 194, 22),
    (151, 196, 171, 206, 22),
    (173, 207, 191, 216, 21),
]
FRONT_CARDS = [
    (50, 161, 69, 170, 20),
    (72, 175, 94, 186, 21),
    (97, 188, 116, 198, 22),
    (119, 199, 138, 208, 22),
    (141, 211, 160, 220, 21),
    (163, 222, 182, 231, 20),
]


def source_canvas(source_art):
    source = Image.new("RGBA", (384, 384))
    for grid, index in enumerate((40, 41, 42)):
        values, pixels = source_art[f"shisan_kitchen_{index}"]
        source.alpha_composite(pixels, (values[4] + 64 * grid, values[5] + 32 * grid))
    return source


def card_pixels(card):
    x0, y0, x1, y1, height = card
    return [(x0, y0), (x1, y1), (x1, y1 + height), (x0, y0 + height)]


def cards(mesh, source, images, steel):
    paper = material(images, "raccoon_freezer_menu_paper", (213, 214, 204))
    for row, (entries, y) in enumerate(((BACK_CARDS, -0.18), (FRONT_CARDS, 0.055))):
        for index, entry in enumerate(entries):
            points = []
            for px, py in card_pixels(entry):
                x = (px - 64) / 64 + y
                points.append((x, y, (224 + 32 * (x + y) - py) / 78.383666))
            plane(
                mesh,
                points,
                source,
                images,
                f"raccoon_freezer_menu_{row}_{index}",
                base=(213, 214, 204),
            )
            back = [(x, y - 0.006, z) for x, y, z in points]
            mesh.face(back[::-1], paper)
            for a, b, c, d in zip(
                points, points[1:] + points[:1], back, back[1:] + back[:1]
            ):
                mesh.face([a, c, d, b], paper)
            bottom = (points[2][2] + points[3][2]) / 2
            if bottom > 0.435:
                x = sum(p[0] for p in points) / 4
                mesh.segment((x, y, 0.425), (x, y, bottom + 0.003), 0.004, steel, 6)


def oyster(mesh, x, y, bone, flesh):
    rings = []
    for rx, ry, z, wave in (
        (0.061, 0.044, 0.435, 0),
        (0.077, 0.056, 0.502, 0.004),
        (0.059, 0.040, 0.500, 0.003),
        (0.043, 0.028, 0.460, 0),
    ):
        rings.append(
            [
                (
                    x + rx * math.cos(i * math.tau / 12),
                    y + ry * math.sin(i * math.tau / 12),
                    z + wave * math.sin(i * math.tau * 5 / 12),
                )
                for i in range(12)
            ]
        )
    mesh.face(rings[0][::-1], bone)
    connect(mesh, rings[0], rings[1], bone)
    connect(mesh, rings[1], rings[2], bone)
    connect(mesh, rings[3], rings[2], flesh, False)
    mesh.face(rings[3], flesh)


def food(mesh, source, images):
    colors = {
        "red": material(images, "raccoon_freezer_red_fish", (184, 62, 51)),
        "pink": material(images, "raccoon_freezer_pink_fish", (184, 109, 94)),
        "pale": material(images, "raccoon_freezer_pale_seafood", (202, 179, 165)),
        "shell": material(images, "raccoon_freezer_shell", (181, 155, 118)),
        "flesh": material(images, "raccoon_freezer_oyster_flesh", (121, 105, 70)),
        "green": material(images, "raccoon_freezer_garnish", (61, 93, 40)),
    }
    photo = "raccoon_freezer_food_surface"
    if photo not in images:
        clean = source.copy()
        draw = ImageDraw.Draw(clean)
        for entry in BACK_CARDS + FRONT_CARDS:
            draw.polygon(card_pixels(entry), fill=(0, 0, 0, 0))
        top_texture(images, photo, clean, -0.4, 2.4, -0.40, 0.40, 0.48, (119, 119, 116))
    # Cards obscure the back trays; reuse visible products of the same kind.
    for kind, rectangle in (
        ("pink", (116, 6, 127, 34)),
        ("red", (30, 43, 44, 60)),
        ("pale", (104, 43, 119, 60)),
    ):
        key = "raccoon_freezer_food_" + kind
        if key not in images:
            images[key] = (
                images[photo].crop(rectangle).resize((24, 32), Image.Resampling.BICUBIC)
            )
    rng = random.Random(459)
    for row, y in enumerate((-0.21, 0.21)):
        for col in range(3):
            x0 = -0.40 + col * 0.95
            if row == 1 and col == 1:
                mesh.box(
                    x0 + 0.02,
                    x0 + 0.88,
                    y - 0.165,
                    y + 0.165,
                    0.425,
                    0.435,
                    colors["green"],
                )
            for a in range(3):
                for b in range(2):
                    x = x0 + 0.15 + a * 0.30 + rng.uniform(-0.012, 0.012)
                    yy = y + (-0.082 if b == 0 else 0.082) + rng.uniform(-0.008, 0.008)
                    if row == 1 and col == 1:
                        oyster(mesh, x, yy, colors["shell"], colors["flesh"])
                    else:
                        color = (
                            colors["red"]
                            if row == 1 and col == 0 or row == 0 and col == 1
                            else colors["pink"] if col == 0 else colors["pale"]
                        )
                        part = Mesh()
                        part.ellipsoid(
                            0,
                            0,
                            0,
                            0.141 * rng.uniform(0.96, 1.04),
                            0.077 * rng.uniform(0.95, 1.05),
                            0.041,
                            color,
                            10,
                            4,
                        )
                        kind = (
                            "red"
                            if color == colors["red"]
                            else "pink" if col == 0 else "pale"
                        )
                        for i, (points, mat, uv) in enumerate(part.faces):
                            part.faces[i] = (
                                points,
                                "raccoon_freezer_food_" + kind,
                                [
                                    (
                                        max(0, min(1, (x + 0.15) / 0.30)),
                                        max(0, min(1, (y + 0.085) / 0.17)),
                                    )
                                    for x, y, z in points
                                ],
                            )
                        mesh.add(
                            part.transformed(
                                rng.uniform(-12, 12),
                                dx=x,
                                dy=yy,
                                dz=0.473 + rng.uniform(-0.004, 0.004),
                            )
                        )


def freezer(props, images, source_art):
    mesh = Mesh()
    source = source_canvas(source_art)
    white = material(images, "raccoon_freezer_white", (230, 230, 219))
    steel = material(images, "raccoon_freezer_steel", (170, 175, 162))
    pan = material(images, "raccoon_freezer_tray", (115, 120, 111))
    footer = material(images, "raccoon_freezer_footer", (92, 96, 87))
    dark = material(images, "raccoon_freezer_vent", (61, 66, 61))
    chamfer(mesh, -0.30, 2.40, -0.36, 0.44, 0, 0.10, 0.015, footer)
    chamfer(mesh, -0.30, 2.40, -0.36, 0.44, 0.10, 0.40, 0.015, white)
    mesh.box(-0.48, 2.48, -0.46, 0.46, 0.40, 0.425, steel)
    mesh.box(-0.20, 2.27, 0.441, 0.447, 0.13, 0.22, pan)
    for i in range(48):
        x = -0.18 + i * 0.050
        mesh.face(
            [
                (x, 0.448, 0.14),
                (x, 0.448, 0.21),
                (x + 0.018, 0.448, 0.21),
                (x + 0.018, 0.448, 0.14),
            ],
            dark,
        )
    for y in (-0.21, 0.21):
        for col in range(3):
            x = -0.4 + col * 0.95
            mesh.box(x, x + 0.90, y - 0.18, y + 0.18, 0.416, 0.425, pan)
            for xx in (x, x + 0.886):
                mesh.box(xx, xx + 0.014, y - 0.18, y + 0.18, 0.425, 0.46, steel)
            for yy in (y - 0.18, y + 0.166):
                mesh.box(x, x + 0.90, yy, yy + 0.014, 0.425, 0.46, steel)
    food(mesh, source, images)
    for x in (-0.48, 2.48):
        for y in (-0.46, 0.46):
            mesh.box(x - 0.015, x + 0.015, y - 0.015, y + 0.015, 0.40, 0.615, steel)
    for y in (-0.46, 0.46):
        mesh.box(-0.48, 2.48, y - 0.006, y + 0.006, 0.594, 0.606, steel)
    for x in (-0.48, 2.48):
        mesh.box(x - 0.006, x + 0.006, -0.46, 0.46, 0.594, 0.606, steel)
    glass_box(mesh, images, -0.475, 2.475, -0.455, 0.455, 0.425, 0.60)
    cards(mesh, source, images, steel)
    return orient(mesh, props)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or not name.startswith("shisan_kitchen_"):
        return None
    if not 40 <= int(name.rsplit("_", 1)[1]) <= 45:
        return None
    if source_art is None:
        raise ValueError(
            "The stocked freezer requires all three source assembly sections"
        )
    return (
        freezer(props, images, source_art),
        "Raccoon reference whole stocked seafood freezer with trays, products and printed menu cards",
    )
