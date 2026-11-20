"""HavenFall wall prints with finite backs and recessed carved frames."""

from statistics import median

from PIL import Image, ImageDraw

from havenfall_fanzong_wall_art import _components, _profile
from havenfall_windows.geometry import profiles, store, tilespace
from model_geometry import Mesh

OWNER = "HavenFall"
WALL = -0.50
PRINT = -0.470
ORNATE = -0.439
INSET = {
    "E": ((16, 55), (50, 37), (50, 112), (16, 129)),
    "S": ((77, 39), (110, 56), (110, 132), (77, 115)),
}


def finish(image, facing):
    light = 0.755 if facing == "E" else 0.790
    paint = Image.new("RGBA", image.size)
    paint.putdata(
        [
            (
                min(255, round(r / light)),
                min(255, round(g / light)),
                min(255, round(b / light)),
                a,
            )
            for r, g, b, a in image.getdata()
        ]
    )
    return paint


def profiles_for_print(group, name, ornate):
    if not ornate:
        try:
            contour = list(_profile(group, name, False))
        except ValueError:
            return profiles(group, name)
        return [
            (
                [(a, b) for ring in rings for a, b in zip(ring, ring[1:] + ring[:1])],
                points,
                triangles,
            )
            for rings, points, triangles in contour
        ]
    return profiles(group, name)


def add_panel(
    mesh,
    groups,
    name,
    values,
    facing,
    shape_depth,
    back_depth,
    display,
    backing,
    dimensions,
    ornate=False,
):
    width, height = dimensions
    projection = "W" if facing == "E" else "N"

    def at(p, depth):
        return tilespace(p, projection, depth, values)

    for group in groups:
        for boundaries, points, triangles in profiles_for_print(group, name, ornate):
            near = [at(p, shape_depth) for p in points]
            far = [at(p, back_depth) for p in points]
            uv = [
                (
                    max(0, min(1, (u - 0.5) / max(1, width - 1))),
                    max(0, min(1, (v - 0.5) / max(1, height - 1))),
                )
                for u, v in points
            ]
            for triangle in triangles:
                mesh.face(
                    [near[i] for i in triangle], display, [uv[i] for i in triangle]
                )
                mesh.face(
                    [far[i] for i in reversed(triangle)],
                    backing,
                    [uv[i] for i in reversed(triangle)],
                )
            for a, b in boundaries:
                mesh.face(
                    [
                        at(b, shape_depth),
                        at(a, shape_depth),
                        at(a, back_depth),
                        at(b, back_depth),
                    ],
                    backing,
                    [(0.5, 0.5)] * 4,
                )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or not name.startswith("HavenFall-decorate-02_"):
        return None
    facing = props["Facing"]
    if facing not in ("E", "S"):
        raise ValueError(f"Unobserved print orientation for {name}")
    pixels = [p for p in image.getdata() if p[3] >= 96]
    tint = tuple(
        max(12, min(96, round(median(p[j] for p in pixels) * 0.58))) for j in range(3)
    )
    paint = store(images, "poster", finish(image, facing))
    backing = store(images, "poster_back", Image.new("RGBA", (1, 1), (*tint, 255)))
    shape = image
    bridge = {52: (13, 29), 54: (1, 116)}.get(int(name.rsplit("_", 1)[1]))
    if bridge is not None:
        # Adjacent paper sections touch at a corner. Join the backing without retouching its ink.
        shape = image.copy()
        shape.putpixel(bridge, (0, 0, 0, 255))
    base = _components(shape)
    mesh = Mesh()
    add_panel(mesh, base, name, values, facing, PRINT, WALL, paint, backing, image.size)
    number = int(name.rsplit("_", 1)[1])
    if number in (74, 75, 76, 77):
        raised = image.copy()
        mask = raised.getchannel("A")
        inner = [(u - values[4], v - values[5]) for u, v in INSET[facing]]
        ImageDraw.Draw(mask).polygon(inner, fill=0)
        raised.putalpha(mask)
        add_panel(
            mesh,
            _components(raised),
            name,
            values,
            facing,
            ORNATE,
            PRINT - 0.004,
            paint,
            store(images, "gilt_liner", Image.new("RGBA", (1, 1), (105, 76, 38, 255))),
            image.size,
            ornate=True,
        )
        description = "Gold relief picture frame with a real aperture and recessed portrait on a wall-seated panel"
    else:
        description = "Source-shaped wall print with a finite wall-seated backing and original independently mapped artwork"
    if not mesh.faces or mesh.triangles() > 5000:
        raise ValueError(
            f"Print silhouette cannot be exported within the Viewpoint budget: {name}"
        )
    return mesh, description
