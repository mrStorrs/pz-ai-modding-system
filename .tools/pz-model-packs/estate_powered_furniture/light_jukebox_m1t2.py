"""Rounded low-profile M1-T2 jukebox with distinct wood and teal finishes."""

from PIL import Image

from model_geometry import Mesh

from estate_tabletop.light_jukebox_m1t1 import (
    build_e,
    project_front,
    scale_height,
)


NAMES = {"robin_furniture_light01_10", "robin_furniture_light01_11"}


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in NAMES:
        return None
    print_key = f"estate_m1t2_{name}_print"
    glass_key = "estate_m1t2_tinted_window"
    field = Image.new("RGBA", (128, 256), (47, 43, 38, 255))
    field.alpha_composite(image, (values[4], values[5]))
    images[print_key] = field
    images[glass_key] = Image.new("RGBA", (4, 4), (39, 108, 105, 112))
    mesh = build_e(images, print_key, glass_key)
    wood = next(key for key in images if key.endswith("_wood"))
    rear = Mesh()
    for points, material, uv in mesh.faces:
        if (
            material.endswith("_dark")
            and min(x for x, _, _ in points) < -0.346
            and min(z for _, _, z in points) > 0.832
        ):
            rear.face(points, wood, uv)
        else:
            rear.face(points, material, uv)
    mesh = rear
    for point_index, (points, material, uv) in enumerate(mesh.faces):
        if material.endswith("_plastic") and any(z > 0.83 for _, _, z in points):
            mesh.faces[point_index] = (points, wood, uv)
    if props["Facing"] == "S":
        mesh = mesh.transformed(90)
    mesh = scale_height(mesh, 1.100)
    mesh = project_front(mesh, print_key, {glass_key})
    return (
        mesh,
        "Curved M1-T2 wooden jukebox with separate teal window, supported records, selector and colored equalizer.",
    )
