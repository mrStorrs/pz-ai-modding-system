from estate_service_cabinets.light_csl_cabinet import make, _source_canvas, _screen_uv
from estate_powered_lamps import LampMesh
from model_geometry import Atlas


def build_page(art, props_of):
    images = {}
    models = []
    for idx in (36, 37):
        name = f"robin_furniture_light01_{idx}"
        east = props_of(name)["Facing"] == "E"
        mesh, _ = make("Estate 39", name, props_of(name), *art[name], images, art)
        overlay = _source_canvas(*art[name.replace("01_", "01_on_")])
        lit_material = name + "_lit_glazing"
        base = _source_canvas(*art[name])
        dim_material = name + "_unlit_glazing"
        # Retain the shelf labels from the tile while letting the stocked mesh show through.
        base.putalpha(base.getchannel("A").point(lambda alpha: alpha * 2 // 3))
        images[dim_material] = base
        bright = base.copy()
        bright.alpha_composite(overlay)
        images[lit_material] = bright
        out = LampMesh()
        axis = 0 if east else 1
        glass_front = max(p[axis] for points, key, uv in mesh.faces if key.endswith("_glass") for p in points)
        for i, (points, key, uv) in enumerate(mesh.faces):
            pane = key.endswith("_glass") and all(abs(p[axis] - glass_front) < 1e-6 for p in points)
            for tag in (("[!lit]", "[lit]") if pane else ("shared",)):
                lit = tag == "[lit]"
                out.face(points, (lit_material if lit else dim_material) if pane else key, [_screen_uv(p) for p in points] if pane else uv, mesh.face_normals.get(i))
                out.parts.append((tag, "atlas"))
        models.append((name, out))
    return "estate-csl-cabinet", Atlas(images, 1024), models
