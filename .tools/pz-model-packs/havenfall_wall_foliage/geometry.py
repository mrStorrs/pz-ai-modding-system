"""Wall-seated HavenFall greenery with simplified leaf contours and solid backing."""

from PIL import ImageFilter

from havenfall_fanzong_wall_art import _components
from havenfall_paintings.geometry import add_panel, finish
from havenfall_windows.geometry import store
from model_geometry import Mesh

OWNER = "HavenFall"
WALL = -0.50


def connected_edges(image):
    mask = (
        image.getchannel("A")
        .filter(ImageFilter.MaxFilter(3))
        .filter(ImageFilter.MinFilter(3))
    )
    support = image.copy()
    support.putalpha(mask)
    groups = _components(support)
    active = {point for group in groups for point in group}
    for x, y in sorted(active):
        for a, b in ((x - 1, y - 1), (x, y - 1), (x - 1, y), (x, y)):
            nw, ne, sw, se = (a, b), (a + 1, b), (a, b + 1), (a + 1, b + 1)
            covered = active.intersection((nw, ne, sw, se))
            if covered == {nw, se}:
                support.putpixel(ne, (0, 0, 0, 255))
                active.add(ne)
            elif covered == {ne, sw}:
                support.putpixel(nw, (0, 0, 0, 255))
                active.add(nw)
    return _components(support)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or props.get("CustomName") != "ESHF_flower wall":
        return None
    if not name.startswith(("HavenFall-f_wallvines-01_", "HavenFall-f_wallvines-02_")):
        return None
    front = store(images, "wall_foliage_front", finish(image, "S"))
    back_art = image.copy()
    back_art.putdata(
        [
            (round(r * 0.68), round(g * 0.68), round(b * 0.68), a)
            for r, g, b, a in image.getdata()
        ]
    )
    back = store(images, "wall_foliage_back", back_art)
    mesh = Mesh()
    for group in connected_edges(image):
        extent = max(p[0] for p in group) - min(p[0] for p in group)
        depth = WALL + min(0.089, 0.031 + 0.0009 * extent)
        add_panel(
            mesh, [group], name, values, "S", depth, WALL, front, back, image.size
        )
    if not mesh.faces or mesh.triangles() > 5000:
        raise ValueError(f"Cannot reconstruct compact HavenFall foliage: {name}")
    return (
        mesh,
        "Wall-climbing foliage with finite, independently seated leaf clusters and original branch and blossom colors",
    )
