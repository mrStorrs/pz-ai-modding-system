"""Rounded body-bag sections using verified source depth bounds."""

from model_geometry import Mesh
from furniture_templates import sampled_material
from authored_models import project_front
from mesh_clip import partition


def make(owner, name, props, values, image, solid, data):
    if (
        owner != "PertsPartyTiles"
        or props.get("GroupName")
        not in ("Body Bag", "Containment Bag", "Wrapped Corpse")
        or not data
    ):
        return None
    gx, gy = map(int, props.get("SpriteGridPos", "0,0").split(","))
    points = [
        (data[i] + gx, data[i + 2] + gy, data[i + 1]) for i in range(0, len(data), 8)
    ]
    x0, x1 = [round(fn(p[0] for p in points), 3) for fn in (min, max)]
    y0, y1 = [round(fn(p[1] for p in points), 3) for fn in (min, max)]
    z0, z1 = [round(fn(p[2] for p in points), 3) for fn in (min, max)]
    m = Mesh()
    body = sampled_material(image, solid)
    m.ellipsoid(
        (x0 + x1) / 2 - gx,
        (y0 + y1) / 2 - gy,
        (z0 + z1) / 2,
        (x1 - x0) / 2,
        (y1 - y0) / 2,
        (z1 - z0) / 2,
        body,
        12,
        4,
    )
    m.faces = [
        ([(x, y, z0 if z < z0 + (z1 - z0) * 0.2 else z) for x, y, z in ps], mat, uv)
        for ps, mat, uv in m.faces
    ]
    m = partition(m, props)
    return (
        project_front(m, name, values, image, solid),
        "rounded bag section from source bounds",
    )
