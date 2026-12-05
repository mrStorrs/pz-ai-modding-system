"""Source-painted door leaves for custom sprites placed by the active maps."""

from hashlib import sha256
from itertools import groupby
from pathlib import Path
from statistics import median

from PIL import Image

from match_semantics import art_hash
from model_geometry import Mesh
from source_assets import tiledefs

K = 78.383666
SOURCE_GROUPS = {
    "Estate 39": {"robin_wallspecial01": (*range(4, 8), *range(12, 16))},
    "RaccoonCityB42": {
        "shisan_furnace": (*range(40, 56), *range(64, 80)),
        "shisan_rpd": range(48, 56),
        "shisan_rpd2": range(104, 108),
        "shisan_rpd3": range(93, 96),
        "shisan_rpd7": (*range(80, 86), *range(88, 94)),
    },
    "HavenFall": {
        "HavenFall-doors-01": tuple(
            index
            for start in (8, 12, 16, 20, 24, 32, 36, 80, 84, 88, 92, 96, 100, 108)
            for index in range(start, start + 4)
        )
    },
    "LiuDing_Tiles": {"LiuDing_Tiles_door": range(8)},
    "UnofficialMappersCommunityTilePack": {
        "location_farm_accesories_spyjack_01": range(8, 16)
    },
    "melos_tiles_for_miles_pack": {
        "melos_tiles_doors_01": (*range(52, 56), *range(108, 112)),
        "melos_tiles_doors_02": range(64, 68),
    },
}
NAMES = {
    owner: {f"{sheet}_{index}" for sheet, indices in groups.items() for index in indices}
    for owner, groups in SOURCE_GROUPS.items()
}
JILL = "shisan_resident_53"
JILL_ART = "777107de2bbc317105ec30c74eb02c5220ccc577ad75e4d8005e249dedaee037"
# The blank +2 slot is selected by IsoDoor. The closed tile supplies its artwork.
ART_SOURCE = {"shisan_rpd3_95": "shisan_rpd3_93"}


def catalogue_entries(report, owner):
    wanted = NAMES.get(owner, set())
    records = {}
    for entry in report["tilefiles"]:
        if entry["mod"] != owner or not wanted:
            continue
        path = Path(entry["path"])
        if sha256(path.read_bytes()).hexdigest() != entry["sha256"]:
            raise ValueError(f"Door tile definitions changed: {path}")
        records.update(
            (name, {"owner": owner, "properties": props, "tiledef": str(path)})
            for name, props in tiledefs(path).items()
            if name in wanted
        )
    if records.keys() != wanted:
        raise ValueError(f"Missing door tile definitions: {sorted(wanted - records.keys())}")
    return records


def add_blank_slot_art(art):
    for target, source in ART_SOURCE.items():
        if source in art:
            art.setdefault(target, art[source])


def measure(image, u0, v0):
    alpha = image.getchannel("A").load()
    columns = [
        (x + u0 + 0.5, [y + v0 + 0.5 for y in range(image.height) if alpha[x, y] >= 100])
        for x in range(image.width // 5, image.width - image.width // 5)
    ]
    candidates = []
    for sign in (-1, 1):
        top = [min(ys) - sign * x / 2 for x, ys in columns if ys]
        bottom = [max(ys) - sign * x / 2 for x, ys in columns if ys]
        if not top:
            raise ValueError("Door source lacks a visible central profile")
        a, b = median(top), median(bottom)
        error = median(abs(y - a) for y in top) + median(abs(y - b) for y in bottom)
        candidates.append((error, sign, b))
    _, sign, bottom = min(candidates)
    return sign, bottom


def rectify(image, u0, v0, slope, threshold, preserve_alpha=False):
    """Remove the isometric shear while preserving the source's openings."""
    shifts = [round(slope * (x + u0 + 0.5)) for x in range(image.width)]
    row0 = v0 - max(shifts)
    height = image.height + max(shifts) - min(shifts)
    canvas = Image.new("RGBA", (image.width, height))
    occupied = set()
    src, dst = image.load(), canvas.load()
    for x, shift in enumerate(shifts):
        for y in range(image.height):
            r, g, b, a = src[x, y]
            if a >= threshold:
                row = y + v0 - shift - row0
                dst[x, row] = (r, g, b, a if preserve_alpha else 255)
                occupied.add((x, row))
    return canvas, occupied, row0


def add_estate_glazing(mesh, name, image, u0, v0, sign, point, images):
    glass, _, _ = rectify(image, u0, v0, sign * 0.5, 70, preserve_alpha=True)
    glass.putdata([
        color if color[3] < 180 else (*color[:3], 0)
        for color in glass.getdata()
    ])
    bounds = glass.getbbox()
    if bounds is None:
        return False
    x0, y0, x1, y1 = bounds
    key = f"{name}_glass"
    images[key] = glass.crop(bounds)
    rect = ((x0, y0), (x1, y0), (x1, y1), (x0, y1))
    uv = ((0, 0), (1, 0), (1, 1), (0, 1))
    # Keep the tint inside the frame and visible from either side.
    for depth, order in ((0.002, slice(None)), (-0.002, slice(None, None, -1))):
        mesh.face([point(x, y, depth) for x, y in rect[order]], key, uv[order])
    return True


def finish_estate_slider(mesh, texture, key, index, point, images, thickness):
    bounds=texture.getbbox()
    left,top,right,bottom=bounds
    handle_x={4:64,5:2,6:22,7:43}[index]
    middle=(top+bottom)//2
    rows=[y for y in range(middle-37,middle+37)
          if texture.getpixel((handle_x,y))[3]>220 and texture.getpixel((handle_x,y))[0]<92]
    if not rows:
        raise ValueError(f"Missing door pull at {index}")
    # Lift the pull off the painted leaf so the grip clears the timber on either side.
    pull=key+"_pull"
    images[pull]=texture.crop((handle_x,min(rows),handle_x+1,max(rows)+1)).resize((4,24))
    def block(x0,y0,x1,y1,d0,d1,material):
        a,b=point(x0,y0,d0),point(x1,y1,d1)
        mesh.box(min(a[0],b[0]),max(a[0],b[0]),min(a[1],b[1]),max(a[1],b[1]),
                 min(a[2],b[2]),max(a[2],b[2]),material)
    first,last=min(rows),max(rows)+1
    for side in (-1,1):
        for y in (first,last-2):
            block(handle_x-1,y,handle_x+1,y+2,side*thickness/2,side*0.054,pull)
        block(handle_x-1,first,handle_x+1,last,side*0.049,side*0.066,pull)
    rail=key+"_head"
    colors=[texture.getpixel((x,top+4)) for x in range(left+3,right-3)]
    swatch=Image.new("RGBA",(len(colors),1))
    swatch.putdata([c if c[3]==255 else (114,76,49,255) for c in colors])
    images[rail]=swatch.resize((len(colors),5))
    block(left+2,top+2,right-2,top+5,-0.034,0.034,rail)


def spans(indices):
    for _, run in groupby(enumerate(sorted(indices)), key=lambda pair: pair[1] - pair[0]):
        values = [value for _, value in run]
        yield values[0], values[-1] + 1


def profile_mesh(image, pixels, key, point, thickness):
    """Extrude occupied texels, merging coplanar runs and leaving through-holes."""
    mesh = Mesh()
    width, height = image.size
    rows = {}
    for x, y in pixels:
        rows.setdefault(y, []).append(x)
    active = {}
    half = thickness / 2

    def uv(x, y):
        return (
            min(1, max(0, (x - 0.5) / (width - 1))),
            min(1, max(0, (y - 0.5) / (height - 1))),
        )

    def panel(x0, x1, y0, y1):
        rect = ((x0, y0), (x1, y0), (x1, y1), (x0, y1))
        for depth, corners in ((half, rect), (-half, rect[::-1])):
            mesh.face(
                [point(x, y, depth) for x, y in corners],
                key,
                [uv(x, y) for x, y in corners],
            )

    for y in range(height + 1):
        current = set(spans(rows.get(y, ())))
        for left, right in active.keys() - current:
            panel(left, right, active.pop((left, right)), y)
        for span in sorted(current):
            active.setdefault(span, y)

    boundaries = {}
    for x, y in pixels:
        for dx, dy in ((0, -1), (1, 0), (0, 1), (-1, 0)):
            if (x + dx, y + dy) not in pixels:
                line = y + (dy > 0) if dy else x + (dx > 0)
                boundaries.setdefault((dx, dy, line), []).append(x if dy else y)
    for (dx, dy, line), offsets in sorted(boundaries.items()):
        for first, last in spans(offsets):
            if dy:
                a, b = (first, line), (last, line)
            else:
                a, b = (line, first), (line, last)
            if dy > 0 or dx < 0:
                a, b = b, a
            edge_uv = [uv(x - dx * 0.5, y - dy * 0.5) for x, y in (a, b)]
            mesh.face(
                [point(*b, half), point(*a, half), point(*a, -half), point(*b, -half)],
                key,
                edge_uv[::-1] + edge_uv,
            )
    return mesh


def jill_display(name, values, image, images):
    if art_hash(values, image) != JILL_ART:
        raise ValueError("Jill display source changed")
    u0, v0 = values[4:6]
    feet = v0 + 121
    texture, pixels, row0 = rectify(image, u0, v0, 0, 100)
    key = "jill_original_display"
    images[key] = texture

    def point(x, y, offset):
        across = (u0 + x - 64) / 128
        return across + offset, -across + offset, (feet - row0 - y) / K

    return (
        profile_mesh(texture, pixels, key, point, 0.025),
        "Shallow two-sided display using the original Jill Valentine tile silhouette and artwork",
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner == "RaccoonCityB42" and name == JILL:
        return jill_display(name, values, image, images)
    if name not in NAMES.get(owner, ()):
        return None

    sheet, tile = name.rsplit("_", 1)
    index = int(tile)
    # The thin edge-on artwork gives hinge placement, while the closed view supplies the leaf.
    source_name = {
        "LiuDing_Tiles_door_6": "LiuDing_Tiles_door_4",
        "LiuDing_Tiles_door_7": "LiuDing_Tiles_door_5",
        **ART_SOURCE,
    }.get(name, name)
    if source_name != name:
        values, image = source_art[source_name]
    u0, v0 = values[4:6]
    if tuple(values[-2:]) != (128, 256):
        raise ValueError(f"Unexpected door sprite canvas: {source_name}")
    sign, bottom = measure(image, u0, v0)
    anchor = 192 if sign == 1 else 256
    edge = max(-0.5, min(0.5, (bottom - anchor) / 64))
    thickness = 0.035

    estate_slider = sheet == "robin_wallspecial01"
    if estate_slider or "doorN" in props or "doorW" in props:
        edge = -0.5
    if "GarageDoor" in props:
        thickness = 0.075
    if "DoubleDoor" in props:
        thickness = 0.09
        if "attachedS" in props or "attachedE" in props:
            edge = 0.5
    if sheet == "location_farm_accesories_spyjack_01":
        thickness = 0.065
        if index in (14, 15):
            edge = 0.5
    if sheet == "shisan_rpd" or name.startswith("shisan_rpd3_"):
        thickness = 0.027

    floor_intercept = anchor + edge * 64
    if abs(floor_intercept - bottom) < 5 and int(props.get("GarageDoor", 0)) < 4:
        floor_intercept = bottom
    # Keep the stained wood and metal hardware without filling the clear glass.
    texture, occupied, row0 = rectify(image, u0, v0, sign * 0.5, 180 if estate_slider else 100)
    if sheet == "location_farm_accesories_spyjack_01" and 8 <= index <= 11:
        floor_intercept = row0 + max(y for _, y in occupied) + 1
    scale_x = scale_y = 1.0
    if "GarageDoor" in props:
        width, height = texture.size
        texture = texture.resize(((width + 1) // 2, (height + 1) // 2), Image.Resampling.BOX)
        scale_x, scale_y = width / texture.width, height / texture.height
        alpha = texture.getchannel("A").load()
        occupied = {
            (x, y)
            for y in range(texture.height)
            for x in range(texture.width)
            if alpha[x, y] >= 100
        }
    key = f"{name}_door_finish"
    images[key] = texture

    def point(x, y, offset):
        across = (u0 + x * scale_x - 64) / 64
        height = (floor_intercept - row0 - y * scale_y) / K
        if sign == 1:
            return across + edge, edge + offset, height
        return edge + offset, edge - across, height

    mesh = profile_mesh(texture, occupied, key, point, thickness)
    if estate_slider and index in (4,5,6,7):
        finish_estate_slider(mesh,texture,key,index,point,images,thickness)
    glazed = estate_slider and index not in (14, 15) and add_estate_glazing(
        mesh, name, image, u0, v0, sign, point, images
    )
    if source_name != name:
        rotation, dx, dy = {
            "LiuDing_Tiles_door_6": (-90, 0, 0),
            "LiuDing_Tiles_door_7": (-90, 0, 0),
            "shisan_rpd3_95": (-90, 0.26, 0),
        }[name]
        mesh = mesh.transformed(degrees=rotation, dx=dx, dy=dy)
    if not 0 < mesh.triangles() < 5000:
        raise ValueError(f"Invalid door detail budget: {name}, {mesh.triangles()} triangles")
    if estate_slider:
        glass = " and source-tinted glazing in the leaf" if glazed else ""
        return mesh, f"Timber sliding door with source-painted frame, track and handle{glass}"
    return mesh, "Source-painted door or gate with finite panel thickness and through-openings"
