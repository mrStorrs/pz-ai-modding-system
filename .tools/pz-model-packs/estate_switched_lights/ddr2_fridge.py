from PIL import Image
from estate_service_cabinets.light_fridge_ddr2 import _uv, _make_s, _canvas, _mapped
from estate_tabletop.light_arsenal_counter_s import _reflect_diagonal
from estate_powered_lamps import LampMesh
from model_geometry import Atlas


def build_page(art, props_of):
    images = {}
    models = []
    for idx in (6, 7):
        name = f"robin_furniture_light01_{idx}"
        east = props_of(name)["Facing"] == "E"
        canvas = _canvas(*art[name])
        mesh, mats = _make_s(name, "S", canvas, images)
        if east:
            mesh = _reflect_diagonal(mesh, dx=-0.015625, dy=0.015625)
        _mapped(mesh, {mats[k]: mats[k] for k in ("black", "side", "front", "teal", "trim", "base")})
        # Keep the door's paper labels and scratches even where the enamel changes colour.
        for label in ("front", "teal", "side"):
            images[mats[label]].alpha_composite(canvas)
        overlay = _canvas(*art[name.replace("01_", "01_on_")])
        lit_material = name + "_lit_glazing"
        images[lit_material] = overlay
        out = LampMesh()
        axis = 0 if east else 1
        glass_front = max(p[axis] for points, key, uv in mesh.faces if key == mats["glass"] for p in points)
        for i, (points, key, uv) in enumerate(mesh.faces):
            pane = key == mats["glass"] and all(abs(p[axis] - glass_front) < 1e-6 for p in points)
            for tag in (("[!lit]", "[lit]") if pane else ("shared",)):
                lit = tag == "[lit]"
                out.face(points, lit_material if lit else key, [_uv(p) for p in points] if lit else uv, mesh.face_normals.get(i))
                out.parts.append((tag, "atlas"))
        models.append((name, out))
    return "estate-ddr2-fridge", Atlas(images, 1024), models
