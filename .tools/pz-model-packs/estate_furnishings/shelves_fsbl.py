"""Source-matched three-bay Ro-Miku FS-BL shelving fixture."""

from PIL import Image
from mesh_clip import partition
from model_geometry import Mesh

OWNER = "Estate 39"
NAMES = {f"robin_furniture03_{i}" for i in (40, 42, 44, 48, 50, 52)}
GRID = {
    40: (0, 0),
    42: (1, 0),
    44: (2, 0),
    48: (0, 2),
    50: (0, 1),
    52: (0, 0),
}
CELLS = {"N": ((0, 0), (1, 0), (2, 0)), "W": ((0, 0), (0, 1), (0, 2))}
FACING = {"N": ("x", "+y"), "W": ("y", "+x")}


def image_texture(images, art, key, source, crop, size):
    if key not in images:
        sample = art[source][1].crop(crop).convert("RGBA")
        if sample.getchannel("A").getextrema()[0] < 255:
            raise ValueError(f"Non-opaque sample crop for {key}")
        images[key] = sample.resize(size, Image.Resampling.NEAREST)
    return key


def sampled_solid(images, art, key, source, crop, predicate):
    if key not in images:
        pixels = [
            p[:3]
            for p in art[source][1].crop(crop).convert("RGBA").getdata()
            if p[3] >= 240 and predicate(p[:3])
        ]
        if not pixels:
            raise ValueError(f"No source pixels for {key}")
        rgb = tuple(sorted(p[i] for p in pixels)[len(pixels) // 2] for i in range(3))
        images[key] = Image.new("RGBA", (12, 12), rgb + (255,))
    return key


def make_textures(images, art):
    if "estate_shelves_wood_top" in images:
        return
    image_texture(
        images,
        art,
        "estate_shelves_wood_top",
        "robin_furniture03_42",
        (18, 42, 40, 48),
        (32, 16),
    )
    sampled_solid(
        images,
        art,
        "estate_shelves_wood_edge",
        "robin_furniture03_42",
        (12, 40, 40, 48),
        lambda c: c[0] > c[1] * 1.1 and c[1] > c[2] * 1.1,
    )
    sampled_solid(
        images,
        art,
        "estate_shelves_back",
        "robin_furniture03_42",
        (10, 28, 16, 38),
        lambda c: 60 < max(c) < 100 and max(c) - min(c) < 15,
    )
    sampled_solid(
        images,
        art,
        "estate_shelves_frame",
        "robin_furniture03_42",
        (14, 30, 18, 35),
        lambda c: max(c) < 66,
    )
    sampled_solid(
        images,
        art,
        "estate_shelves_top_dark",
        "robin_furniture03_42",
        (15, 2, 90, 28),
        lambda c: max(c) < 48,
    )
    sampled_solid(
        images,
        art,
        "estate_shelves_top_line",
        "robin_furniture03_42",
        (15, 2, 90, 28),
        lambda c: 90 < max(c) < 150 and max(c) - min(c) < 20,
    )
    sampled_solid(
        images,
        art,
        "estate_shelves_vent",
        "robin_furniture03_44",
        (72, 55, 96, 100),
        lambda c: 95 < max(c) < 155 and max(c) - min(c) < 24,
    )


def oriented_box(mesh, axis, s0, s1, w0, w1, z0, z1, material):
    if axis == "x":
        mesh.box(s0, s1, w0, w1, z0, z1, material)
    else:
        mesh.box(w0, w1, s0, s1, z0, z1, material)


def shelf_board(mesh, axis, s0, s1, w0, w1, z0, z1, front, mats):
    start = len(mesh.faces)
    oriented_box(mesh, axis, s0, s1, w0, w1, z0, z1, mats["edge"])
    top = start + 1
    points = mesh.faces[top][0]
    uv = []
    for x, y, z in points:
        long = x if axis == "x" else y
        wide = y if axis == "x" else x
        uv.append(((long - s0) / (s1 - s0), 1 - (wide - w0) / (w1 - w0)))
    mesh.faces[top] = (points, mats["wood"], uv)
    front_face = start + (
        3
        if (axis, front) == ("x", "+y")
        else 2
        if (axis, front) == ("x", "-y")
        else 5
        if (front == "+x")
        else 4
    )
    pts, _, face_uv = mesh.faces[front_face]
    mesh.faces[front_face] = (pts, mats["frame"], face_uv)


def whole_mesh(facing, images):
    axis, front = FACING[facing]
    depth0, depth1 = -0.015, 0.385
    length0, length1 = -0.5, 2.5
    back0, back1 = depth0, depth0 + 0.025
    front1 = depth1
    post = 0.058
    joint = 0.006
    z_base0, z_base1 = 0.0, 0.085
    z_middle0, z_middle1 = 0.405, 0.485
    z_top0, z_top1 = 0.78, 0.85
    intervals = ((z_base1, z_middle0), (z_middle1, z_top0))
    mats = {
        "wood": "estate_shelves_wood_top",
        "edge": "estate_shelves_wood_edge",
        "back": "estate_shelves_back",
        "frame": "estate_shelves_frame",
        "top": "estate_shelves_top_dark",
        "line": "estate_shelves_top_line",
        "vent": "estate_shelves_vent",
    }
    mesh = Mesh()
    seams = (length0, 0.5, 1.5, length1)
    inner = [
        (
            seams[i] + (post / 2 if i else post),
            seams[i + 1] - (post / 2 if i + 1 < len(seams) - 1 else post),
        )
        for i in range(3)
    ]

    # Continuous boards overlap the narrow supports at both tile seams.
    for low, high in ((z_base0, z_base1), (z_middle0, z_middle1)):
        shelf_board(
            mesh,
            axis,
            length0 + post - joint,
            length1 - post + joint,
            back1 - joint,
            front1 - 0.019,
            low,
            high,
            front,
            mats,
        )
    for s0, s1 in inner:
        for low, high in intervals:
            oriented_box(
                mesh,
                axis,
                s0,
                s1,
                back0,
                back1,
                low - joint,
                high + joint,
                mats["back"],
            )

    roof_start = len(mesh.faces)
    oriented_box(
        mesh, axis, length0, length1, depth0, depth1, z_top0, z_top1, mats["top"]
    )
    roof_face = roof_start + (3 if front == "+y" else 5)
    roof_points, _, roof_uv = mesh.faces[roof_face]
    mesh.faces[roof_face] = (roof_points, mats["edge"], roof_uv)
    roof_key = "estate_shelves_roof_slats"
    if roof_key not in images:
        dark = images[mats["top"]].getpixel((0, 0))
        line = images[mats["line"]].getpixel((0, 0))
        texture = Image.new("RGBA", (240, 16), dark)
        for index in range(30):
            texture.paste(line, (index * 8 + 3, 1, index * 8 + 5, 15))
        images[roof_key] = texture
    points, _, _ = mesh.faces[roof_start + 1]
    uv = (
        [(0, 0), (1, 0), (1, 1), (0, 1)]
        if axis == "x"
        else [(0, 0), (0, 1), (1, 1), (1, 0)]
    )
    mesh.faces[roof_start + 1] = (points, roof_key, uv)

    # Uprights are split around the two shelf boards; their edges carry each level.
    for index, seam in enumerate(seams):
        s0, s1 = seam - post / 2, seam + post / 2
        if index == 0:
            s0, s1 = length0, length0 + post
        elif index == len(seams) - 1:
            s0, s1 = length1 - post, length1
        outer = index == 0 or index == len(seams) - 1
        material = mats["back"] if index == len(seams) - 1 else mats["frame"]
        depths = (
            ((back0, front1),)
            if outer
            else (
                (back0, back1 + joint),
                (front1 - 0.051, front1 + 0.003),
            )
        )
        for low, high in depths:
            oriented_box(
                mesh,
                axis,
                s0,
                s1,
                low,
                high,
                z_base0,
                z_top0 + joint,
                material,
            )

    # The end matching the last cell has the observed slatted vent over a solid lower panel.
    end = length1
    if axis == "x":
        count = 13
        spacing = (depth1 - depth0) / count
        for i in range(count):
            w = depth0 + (i + 0.5) * spacing
            mesh.box(
                end - joint,
                end + 0.004,
                w - 0.006,
                w + 0.006,
                z_middle1 + 0.006,
                z_top0 - 0.006,
                mats["vent"],
            )
    else:
        count = 13
        spacing = (depth1 - depth0) / count
        for i in range(count):
            w = depth0 + (i + 0.5) * spacing
            mesh.box(
                w - 0.006,
                w + 0.006,
                end - joint,
                end + 0.004,
                z_middle1 + 0.006,
                z_top0 - 0.006,
                mats["vent"],
            )
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("All six shelf sources are required")
    if tuple(values[-2:]) != (128, 256) or image.size != tuple(values[2:4]):
        raise ValueError("Unexpected shelf source canvas scale or trim")
    index = int(name.rsplit("_", 1)[1])
    facing = props.get("Facing")
    if facing not in FACING:
        raise ValueError("Unexpected shelf facing")
    position = tuple(map(int, props.get("SpriteGridPos", "0,0").split(",")))
    if position != GRID[index]:
        raise ValueError(f"Shelf grid metadata changed for {name}: {position}")
    make_textures(images, source_art)
    gx, gy = position
    whole = whole_mesh(facing, images)
    local = whole.transformed(dx=-gx, dy=-gy)
    part = partition(local, dict(props, _GridCells=CELLS[facing]))
    if not part.faces:
        raise ValueError(f"Empty shelf section: {name}")
    return (
        part,
        "Finite three-bay wood shelving unit with dark backs, supported boards, slatted top, and source-matched vented positive end",
    )
