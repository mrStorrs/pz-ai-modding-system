"""Build verified HavenFall garden furniture and plant arrangements."""

import json
from collections import defaultdict
from hashlib import sha256

from PIL import Image

from havenfall_storage01_furniture.paint import paint_observed_faces
from .placement import FITS, POSITIONS
from .source import SOURCE
from .trellis_and_mirror import make as trellis_and_mirror
from .supported_planters import make as supported_planters
from .bird_nest import make as bird_nest
from .blue_flower_pots import make as blue_flower_pots
from .bouquet import make as bouquet
from .dark_trough import make as dark_trough
from .dried_arrangements import make as dried_arrangements
from .flowering_groundcover import make as flowering_groundcover
from .folding_trestle import make as folding_trestle
from .garden_bench import make as garden_bench
from .green_timber_planter import make as green_timber_planter
from .orange_timber_trough import make as orange_timber_trough
from .planted_trellis import make as planted_trellis
from .potted_flowers import make as potted_flowers
from .small_rose_crate import make as small_rose_crate
from .splayed_stool import make as splayed_stool
from .stepped_flower_rack import make as stepped_flower_rack
from .wooden_tool_rack import make as wooden_tool_rack

OWNER = "HavenFall"
NAMES = tuple(SOURCE)

GENERATORS = {
    "HavenFall-f_wallvines-01_75": flowering_groundcover,
    "HavenFall-f_wallvines-01_76": flowering_groundcover,
    "HavenFall-f_wallvines-01_77": flowering_groundcover,
    "HavenFall-f_wallvines-01_78": flowering_groundcover,
    "HavenFall-f_wallvines-01_79": flowering_groundcover,
    "HavenFall-f_wallvines-01_86": flowering_groundcover,
    "HavenFall-f_wallvines-01_87": flowering_groundcover,
    "HavenFall-f_wallvines-02_100": blue_flower_pots,
    "HavenFall-f_wallvines-02_101": blue_flower_pots,
    "HavenFall-f_wallvines-02_102": potted_flowers,
    "HavenFall-f_wallvines-02_103": dried_arrangements,
    "HavenFall-f_wallvines-02_108": small_rose_crate,
    "HavenFall-f_wallvines-02_109": small_rose_crate,
    "HavenFall-f_wallvines-02_110": dried_arrangements,
    "HavenFall-f_wallvines-02_111": dried_arrangements,
    "HavenFall-f_wallvines-02_113": bird_nest,
    "HavenFall-f_wallvines-02_114": potted_flowers,
    "HavenFall-f_wallvines-02_115": potted_flowers,
    "HavenFall-f_wallvines-02_116": potted_flowers,
    "HavenFall-f_wallvines-02_117": potted_flowers,
    "HavenFall-f_wallvines-02_118": dried_arrangements,
    "HavenFall-f_wallvines-02_119": dried_arrangements,
    "HavenFall-f_wallvines-02_28": orange_timber_trough,
    "HavenFall-f_wallvines-02_29": orange_timber_trough,
    "HavenFall-f_wallvines-02_30": orange_timber_trough,
    "HavenFall-f_wallvines-02_31": orange_timber_trough,
    "HavenFall-f_wallvines-02_32": green_timber_planter,
    "HavenFall-f_wallvines-02_62": splayed_stool,
    "HavenFall-f_wallvines-02_63": splayed_stool,
    "HavenFall-f_wallvines-02_64": dark_trough,
    "HavenFall-f_wallvines-02_65": dark_trough,
    "HavenFall-f_wallvines-02_66": dark_trough,
    "HavenFall-f_wallvines-02_67": dark_trough,
    "HavenFall-f_wallvines-02_72": stepped_flower_rack,
    "HavenFall-f_wallvines-02_73": stepped_flower_rack,
    "HavenFall-f_wallvines-02_74": planted_trellis,
    "HavenFall-f_wallvines-02_75": planted_trellis,
    "HavenFall-f_wallvines-02_80": folding_trestle,
    "HavenFall-f_wallvines-02_81": folding_trestle,
    "HavenFall-f_wallvines-02_82": garden_bench,
    "HavenFall-f_wallvines-02_83": garden_bench,
    "HavenFall-f_wallvines-02_84": garden_bench,
    "HavenFall-f_wallvines-02_85": garden_bench,
    "HavenFall-f_wallvines-02_86": bouquet,
    "HavenFall-f_wallvines-02_87": bouquet,
    "HavenFall-f_wallvines-02_88": wooden_tool_rack,
    "HavenFall-f_wallvines-02_89": wooden_tool_rack,
    "HavenFall-f_wallvines-02_92": potted_flowers,
    "HavenFall-f_wallvines-02_93": dried_arrangements,
    "HavenFall-f_wallvines-02_96": potted_flowers,
    "HavenFall-f_wallvines-02_97": potted_flowers,
    "HavenFall-f_wallvines-02_98": blue_flower_pots,
    "HavenFall-f_wallvines-02_99": blue_flower_pots,
    "HavenFall-f_wallvines-02_104": supported_planters,
    "HavenFall-f_wallvines-02_105": supported_planters,
    "HavenFall-f_wallvines-02_106": supported_planters,
    "HavenFall-f_wallvines-02_107": supported_planters,
    "HavenFall-f_wallvines-02_24": supported_planters,
    "HavenFall-f_wallvines-02_25": supported_planters,
    "HavenFall-f_wallvines-02_26": supported_planters,
    "HavenFall-f_wallvines-02_27": supported_planters,
    "HavenFall-f_wallvines-02_68": trellis_and_mirror,
    "HavenFall-f_wallvines-02_69": trellis_and_mirror,
    "HavenFall-f_wallvines-02_70": trellis_and_mirror,
    "HavenFall-f_wallvines-02_71": trellis_and_mirror,
    "HavenFall-f_wallvines-02_94": supported_planters,
    "HavenFall-f_wallvines-02_95": supported_planters,
    "HavenFall-f_wallvines-03_10": trellis_and_mirror,
    "HavenFall-f_wallvines-03_11": trellis_and_mirror,
    "HavenFall-f_wallvines-03_8": trellis_and_mirror,
    "HavenFall-f_wallvines-03_9": trellis_and_mirror,
}


def apply_fit(m, grid, fit, pivot):
    x0, y0 = grid
    px, py = pivot
    sx, sy, sz, dx, dy, xy, yy = fit
    m.faces = [
        (
            [
                (
                    px + (x + x0 - px) * sx + dx + z * xy - x0,
                    py + (y + y0 - py) * sy + dy + z * yy - y0,
                    z * sz,
                )
                for x, y, z in ps
            ],
            mat,
            uv,
        )
        for ps, mat, uv in m.faces
    ]
    m.face_normals.clear()


def add_foot_contacts(m):
    z0 = min(z for ps, _, _ in m.faces for x, y, z in ps)
    if z0 < 0:
        m.faces = [
            ([(x, y, z - z0) for x, y, z in ps], key, uv) for ps, key, uv in m.faces
        ]
    low = defaultdict(list)
    known = {
        (x, y, z, mat)
        for ps, mat, _ in m.faces
        for x, y, z in ps
        if z <= max(z0, 0) + 0.024
    }
    for x, y, z, key in sorted(known):
        low[(x < 0, y < 0)].append((x, y, z, key))
    for foot in low.values():
        x = sum(p[0] for p in foot) / len(foot)
        y = sum(p[1] for p in foot) / len(foot)
        m.box(
            x - 0.031,
            x + 0.031,
            y - 0.028,
            y + 0.028,
            0,
            max(0.025, min(p[2] for p in foot) + 0.027),
            foot[0][3],
        )


def paint_complete(m, name, grid, tiles, values, image, images, art):
    oldx, oldy = grid
    if len(tiles) > 1:
        canvas = Image.new("RGBA", (128, 256))
        for other in tiles:
            pack, im = art[other]
            match = POSITIONS[other]
            x, y = match[0] - oldx, match[1] - oldy
            canvas.alpha_composite(im, (pack[4] + 64 * (x - y), pack[5] + 32 * (x + y)))
        values = (0, 0, 128, 256, 0, 0, 128, 256)
        image = canvas
    paint_observed_faces(m, name, values, image, images)


def verify_crop(name, values, image):
    packing, digest, _ = SOURCE[name]
    if (
        tuple(values) != packing
        or image.mode != "RGBA"
        or image.size != packing[2:4]
        or sha256(image.tobytes()).hexdigest() != digest
    ):
        raise ValueError(f"Audited HavenFall garden artwork changed: {name}")


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in SOURCE:
        return None
    original = {
        key: value
        for key, value in props.items()
        if key not in {"_GridCells", "_GridBounds", "_StandingPlaneFixed"}
    }
    encoded = json.dumps(original, sort_keys=True, separators=(",", ":")).encode()
    if sha256(encoded).hexdigest() != SOURCE[name][2]:
        raise ValueError(f"Audited HavenFall garden properties changed: {name}")
    if not source_art or name not in source_art:
        raise ValueError(f"Exact garden source art is required: {name}")
    verify_crop(name, values, image)
    verify_crop(name, *source_art[name])
    generator = GENERATORS[name]
    if generator is small_rose_crate:
        for tile in ("HavenFall-f_wallvines-02_108", "HavenFall-f_wallvines-02_109"):
            if tile not in source_art:
                raise ValueError(f"Exact neighboring crate art is required: {tile}")
            verify_crop(tile, *source_art[tile])
    materials = {}
    m, description = generator(
        owner, name, original, list(values), image, materials, source_art
    )
    if name in FITS:
        fit, pivot, tiles = FITS[name]
        grid = POSITIONS[name]
        apply_fit(m, grid, fit, pivot)
        if name in {"HavenFall-f_wallvines-02_80", "HavenFall-f_wallvines-02_81"}:
            add_foot_contacts(m)
        for tile in tiles:
            if tile not in source_art:
                raise ValueError(f"Exact neighboring tile art is required: {tile}")
            verify_crop(tile, *source_art[tile])
        paint_complete(m, name, grid, tiles, values, image, materials, source_art)
    # These fields coat real faces, so they need to keep their authored texel spacing.
    source_keys = {
        key: f"havenfall_garden_finish_{key}"
        for key in (name, name + "_opaque")
        if key in materials
    }
    if source_keys:
        m.faces = [
            (points, source_keys.get(material, material), uv)
            for points, material, uv in m.faces
        ]
        materials.update({alias: materials[key] for key, alias in source_keys.items()})
    images.update({mat: materials[mat] for _, mat, _ in m.faces if mat in materials})
    return m, description
