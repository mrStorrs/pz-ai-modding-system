"""MK-BCH hanging cabinets, fitted separately to both original tile crops."""

from PIL import Image

from model_geometry import Mesh
from nearest_pixels import nearest_pixels


BOUNDS = {
    "robin_cooking01_28": (-.510, .510, -.5173, .1227, 1.8262, 2.4562),
    "robin_cooking01_29": (-.4856, .1118, -.4832, .5000, 1.8334, 2.4691),
}


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in BOUNDS:
        return None
    x0, x1, y0, y1, z0, z1 = BOUNDS[name]
    front_y = name == "robin_cooking01_28"
    door_face, side_face = (3, 5) if front_y else (5, 3)
    opaque = [
        (x, y) for y in range(image.height) for x in range(image.width)
        if image.getpixel((x, y))[3] == 255
    ]
    paint = image.copy()
    paint.putdata([image.getpixel(p) for p in nearest_pixels(opaque, *image.size)])

    def pixel(x, y, z):
        return (64 + 64 * (x-y) - values[4],
                224 + 32 * (x+y) - 78.383666 * z - values[5])

    def uv(point):
        u, v = pixel(*point)
        return (min(1, max(0, (u-.5)/(image.width-1))),
                min(1, max(0, (v-.5)/(image.height-1))))

    # Rectify the exposed end panel to carry its charcoal wear onto the back.
    finish = Image.new("RGBA", (28, 28))
    for j in range(28):
        for i in range(28):
            a = .18 + .62*i/27
            x, y = (x1, y0+(y1-y0)*a) if front_y else (x0+(x1-x0)*a, y1)
            u, v = pixel(x, y, z0+(z1-z0)*(.18+.56*j/27))
            finish.putpixel((i, 27-j), paint.getpixel((round(u), round(v))))

    art, wood = name+"_doors", name+"_charcoal"
    images[art], images[wood] = paint, finish
    mesh = Mesh()

    def box(bounds, projected):
        start = len(mesh.faces)
        mesh.box(*bounds, wood)
        for index, (points, _, _) in enumerate(mesh.faces[start:]):
            if index in projected:
                mesh.faces[start+index] = points, art, [uv(p) for p in points]
            else:
                mesh.faces[start+index] = points, wood, [(0,1), (1,1), (1,0), (0,0)]

    top = z1-.063
    box((x0, x1, y0, y1, top, z1), {1, 3, 5})
    box((x0, x1 if front_y else x1-.012, y0, y1-.012 if front_y else y1, z0, top), {side_face})
    lo, hi = (x0, x1) if front_y else (y0, y1)
    mid = (lo+hi)/2
    for a, b in ((lo+.009, mid-.004), (mid+.004, hi-.009)):
        if front_y:
            bounds = a, b, y1-.013, y1+.006, z0+.006, top-.003
        else:
            bounds = x1-.013, x1+.006, a, b, z0+.006, top-.003
        box(bounds, {door_face})
    return mesh, "Wall-mounted charcoal cabinet with twin teal louver doors, original finish and continuous back panel"
