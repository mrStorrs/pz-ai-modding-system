"""Source-specific geometry for inspected gaps in the exported depth meshes."""

import math, re
from model_geometry import Mesh
from furniture_templates import sampled_material
from grid_layout import canonical_grid


def planar(name, props, values, fixed=-0.47):
    _, _, w, h, ox, oy, ow, oh = values
    scale = 1 if (ow, oh) == (64, 128) else 2
    if any(k in props for k in ("attachedW", "attachedE")):
        west = True
    elif any(k in props for k in ("attachedN", "attachedS")):
        west = False
    else:
        west = props.get("Facing") in ("E", "W")
    points = []
    for px, py in ((0, h), (w, h), (w, 0), (0, 0)):
        a = (ox + px - ow / 2) / (32 * scale)
        if west:
            x, y = fixed, fixed - a
        else:
            x, y = fixed + a, fixed
        z = (oh - 16 * scale + 16 * scale * (x + y) - oy - py) / (39.191833 * scale)
        points.append((x, y, z))
    m = Mesh()
    uv = [(0, 1), (1, 1), (1, 0), (0, 0)]
    m.face(points, name, uv)
    m.face(points[::-1], name, uv[::-1])
    return m


def pole_base(values, image):
    _, _, w, h, ox, oy, ow, oh = values
    scale = 1 if (ow, oh) == (64, 128) else 2
    mask = image.getchannel("A").point(lambda a: 255 if a > 200 else 0)
    box = mask.getbbox()
    if box is None:
        return None
    py = box[3] - 1
    xs = [x for x in range(box[0], box[2]) if mask.getpixel((x, py))]
    if max(xs) - min(xs) > max(8, w * 0.15):
        return None
    a = (ox + sum(xs) / len(xs) - ow / 2) / (32 * scale)
    b = (oy + py - (oh - 16 * scale)) / (16 * scale)
    return (a + b) / 2, (b - a) / 2


def project_front(mesh, name, values, image, solid=None):
    _, _, w, h, ox, oy, ow, oh = values
    scale = 1 if (ow, oh) == (64, 128) else 2
    texture = name
    if solid is not None:
        material = sampled_material(image, solid)
        canvas = solid[material].resize(image.size)
        canvas.alpha_composite(image)
        texture = name + "_opaque"
        solid[texture] = canvas
    faces = []
    for ps, material, uv in mesh.faces:
        p, q, r = ps[:3]
        a = [q[i] - p[i] for i in range(3)]
        b = [r[i] - p[i] for i in range(3)]
        normal = (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )
        projected = [
            (
                (32 * scale * (x - y) + ow / 2 - ox) / w,
                (oh - 16 * scale + 16 * scale * (x + y) - 39.191833 * scale * z - oy)
                / h,
            )
            for x, y, z in ps
        ]
        probes = projected + [
            (
                sum(u for u, v in projected) / len(ps),
                sum(v for u, v in projected) / len(ps),
            )
        ]
        opaque = all(
            0 <= u <= 1
            and 0 <= v <= 1
            and image.getpixel((min(w - 1, int(u * w)), min(h - 1, int(v * h))))[3]
            > 200
            for u, v in probes
        )
        inside = all(-0.04 <= u <= 1.04 and -0.04 <= v <= 1.04 for u, v in projected)
        if (opaque or solid is not None and inside) and normal[0] + normal[1] + normal[
            2
        ] * 0.8164966 > 0:
            faces.append(
                (
                    ps,
                    texture,
                    [(max(0, min(1, u)), max(0, min(1, v))) for u, v in projected],
                )
            )
        else:
            faces.append((ps, material, uv))
    mesh.faces = faces
    return mesh


def make(owner, name, props, values, image, solid):
    label = props.get("CustomName", "").lower()
    if owner == "LiuDing_Tiles" and name.startswith("LiuDing_Tiles_TrompeLoeil_Floor_"):
        props = dict(props, MoveType="FloorRug")
    if owner == "HavenFall" and label == "eshf_flower wall":
        return planar(name, props, values), "wall-climbing vine artwork"
    if owner == "HavenFall" and label == "eshf_flower floor":
        props = dict(props, MoveType="FloorRug")
    if (
        owner == "RaccoonCityB42"
        and props.get("GroupName") == "Navy Seals"
        and label == "plane"
    ):
        return planar(name, props, values), "wall-mounted eagle and trident emblem"
    if owner == "Constown42" and (
        props.get("GroupName") == "Summer tree" or label == "roadsign"
    ):
        fixed = props.get("_StandingPlaneFixed", 0)
        m = planar(name, props, values, fixed)
        base = pole_base(values, image)
        if base:
            x, y = base
            top = max(p[2] for ps, mat, uv in m.faces for p in ps)
            m.segment((x, y, 0), (x, y, max(0.2, top - 0.15)), 0.024, "metal", 8)
        return m, "standing sign section with source-aligned pole"
    if (
        owner == "Constown42"
        and props.get("MoveType") == "WallObject"
        and (label in ("moulage", "artwork") or label.startswith("skateboards"))
    ):
        return planar(name, props, values), "wall display artwork"
    if owner == "Roccos_Tiles" and name in (
        "Roccos_Tiles_Plants_03_22",
        "Roccos_Tiles_Plants_03_30",
        "Roccos_Tiles_Plants_03_38",
        "Roccos_Tiles_Plants_03_42",
    ):
        return planar(name, props, values), "source wall-flower decoration"
    if (
        owner == "HavenFall"
        and "hanging" in props.get("GroupName", "").lower()
        and label == "singlebed"
    ):
        m = Mesh()
        body = sampled_material(image, solid)
        (gx, gy), cells = canonical_grid(props)
        lo_y, hi_y = min(y for x, y in cells), max(y for x, y in cells)
        middle = (lo_y + hi_y) / 2
        half = (hi_y - lo_y + 1) / 2

        def height(y):
            return 0.3 + 0.45 * ((gy + y - middle) / half) ** 2

        for i in range(8):
            y0 = -0.5 + i / 8
            y1 = y0 + 0.125
            ps = [
                (-0.32, y0, height(y0)),
                (0.32, y0, height(y0)),
                (0.32, y1, height(y1)),
                (-0.32, y1, height(y1)),
            ]
            m.face(ps, body)
            m.face(ps[::-1], body)
        for end, edge in ((lo_y, -0.5), (hi_y, 0.5)):
            if gy == end:
                m.segment((0, edge, 0), (0, edge, 0.9), 0.04, "wood")
                for x in (-0.32, 0.32):
                    m.segment((x, edge, 0.75), (0, edge, 0.9), 0.009, "darkwood", 5)
        return (
            m.transformed(
                {"S": 0, "E": 270, "N": 180, "W": 90}.get(props.get("Facing"), 0)
            ),
            "hammock section with sagging fabric",
        )
    if (
        owner == "RaccoonCityB42"
        and props.get("GroupName") == "Speaker"
        and label == "cabinet"
    ):
        m = Mesh()
        body = sampled_material(image, solid)
        frame = sampled_material(image, solid, 0.5)
        m.box(-0.35, 0.10, -0.25, 0.25, 0, 1.25, body)
        m.box(0.10, 0.52, -0.25, 0.25, 0, 0.5, body)
        for z in (0.33, 0.88):
            m.segment((-0.125, 0.25, z), (-0.125, 0.27, z), 0.14, frame, 12)
        m = m.transformed(
            {"S": 0, "E": 270, "N": 180, "W": 90}.get(props.get("Facing"), 0)
        )
        return (
            project_front(m, name, values, image, solid),
            "stacked speakers and subwoofer",
        )
    if (
        owner == "RaccoonCityB42"
        and props.get("GroupName") in ("Bar", "Bar Middle", "Bar Corner")
        and "counter" in label
        and (
            props.get("GroupName") in ("Bar Corner", "Bar Middle")
            or label.startswith(("counter w", "counter e"))
            or label.startswith("counter")
            and label[-1:] in ("1", "2", "3")
            and props.get("GroupName") == "Bar"
        )
    ):
        m = Mesh()
        body = sampled_material(image, solid)
        frame = sampled_material(image, solid, 0.6)
        top = sampled_material(
            image.crop((0, 0, image.width, max(1, image.height // 3))), solid
        )
        m.box(-0.47, 0.47, -0.4, 0.4, 0.92, 0.98, top)
        m.box(-0.28, 0.28, -0.22, 0.22, 0, 0.035, frame)
        a, b, c, d = (
            (-0.12, -0.05, 0.035),
            (0.12, -0.05, 0.035),
            (0.39, -0.05, 0.92),
            (-0.39, -0.05, 0.92),
        )
        back = [(x, 0.05, z) for x, y, z in (a, b, c, d)]
        m.face([a, b, c, d], body)
        m.face(back[::-1], body)
        for i in range(4):
            j = (i + 1) % 4
            m.face([[a, b, c, d][i], back[i], back[j], [a, b, c, d][j]], body)
        m = m.transformed(
            {"S": 0, "E": 270, "N": 180, "W": 90}.get(props.get("Facing"), 0)
        )
        return (
            project_front(m, name, values, image, solid),
            "tapered bar support and countertop",
        )
    if owner == "Erikas_Tiles" and "folding" in props.get("GroupName", "").lower():
        frame = sampled_material(image, solid, 0.7)
        body = sampled_material(image, solid)
        m = Mesh()
        for x in (-0.25, 0.25):
            m.segment((x, -0.32, 0.02), (x, 0.20, 0.51), 0.016, frame)
            m.segment((x, 0.32, 0.02), (x, -0.24, 0.94), 0.016, frame)
        for y, z in ((-0.29, 0.06), (0.29, 0.06), (-0.19, 0.78)):
            m.segment((-0.25, y, z), (0.25, y, z), 0.014, frame)
        m.ellipsoid(0, 0.01, 0.47, 0.25, 0.22, 0.025, body, 12, 3)
        m.box(-0.24, 0.24, -0.25, -0.22, 0.70, 0.91, body)
        m = m.transformed(
            {"S": 0, "E": 270, "N": 180, "W": 90}.get(props.get("Facing"), 0)
        )
        return project_front(m, name, values, image, solid), "folding metal chair"
    if props.get("MoveType") == "FloorRug":
        _, _, w, h, ox, oy, ow, oh = values
        scale = 1 if (ow, oh) == (64, 128) else 2
        z = 0.008
        ps = []
        for px, py in ((0, h), (w, h), (w, 0), (0, 0)):
            a = (ox + px - ow / 2) / (32 * scale)
            b = (oy + py - (oh - 16 * scale) + 39.191833 * scale * z) / (16 * scale)
            ps.append(((a + b) / 2, (b - a) / 2, z))
        uv = [(0, 1), (1, 1), (1, 0), (0, 0)]
        if (ps[1][0] - ps[0][0]) * (ps[2][1] - ps[0][1]) - (ps[1][1] - ps[0][1]) * (
            ps[2][0] - ps[0][0]
        ) < 0:
            ps.reverse()
            uv.reverse()
        m = Mesh()
        m.face(ps, name, uv)
        return m, "floor rug/decal"
    attached = (
        props.get("MoveType") == "WallObject"
        or "WallOverlay" in props
        or any(k.startswith("attached") for k in props)
    )
    whole_label = (props.get("GroupName", "") + " " + label).lower()
    volumetric = any(
        word in label
        for word in (
            "toilet",
            "bath",
            "sink",
            "cabinet",
            "locker",
            "shelves",
            "chair",
            "table",
            "bed",
            "fridge",
            "planter",
            "flowerpot",
        )
    )
    wall_graphic = (
        attached
        and not volumetric
        and any(
            word in whole_label
            for word in (
                "painting",
                "poster",
                "sign",
                "vines",
                "flower",
                "plaque",
                "portrait",
                "logo",
                "mural",
                "wallpaper",
                "bunting",
                "neon",
                "photo",
                "badge",
                "wallboard",
            )
        )
    )
    if (
        re.fullmatch(r"(painting|poster|wallpaper)\d*", label)
        or label == "melos wallpapers"
        or wall_graphic
        or (label == "sign" and any(k.startswith("attached") for k in props))
        or props.get("GroupName") == "Emoji"
        or (owner == "Roccos_Tiles" and "_Poster_" in name)
        or (owner == "Constown42" and name.startswith("pineville_artworks_"))
        or (
            owner == "RaccoonCityB42"
            and (
                name.startswith("shisan_poster_")
                or props.get("GroupName") in ("Navy Seals", "Patriot", "Casino", "God")
                or props.get("CustomName", "").startswith("ProductDisplay")
                or props.get("GroupName") == "Photo"
            )
        )
        or (
            owner == "Cathaya Valley 2.0 B42 version"
            and (props.get("GroupName") == "Guangzhou" or label == "paper")
        )
    ):
        return planar(name, props, values), "wall artwork"
    if owner == "Estate 39":
        if label in ("painting", "sign") or name in (
            "robin_furniture_light01_14",
            "robin_furniture_light01_15",
        ):
            return planar(name, props, values), "wall artwork"
        m = Mesh()
        if (
            name.startswith("robin_furniture03_")
            and props.get("GroupName") == "Ro-Miku FS-BL"
        ):
            body = sampled_material(image, solid)
            metal = sampled_material(image, solid, 0.55)
            for z in (0.03, 0.39, 0.75):
                m.box(-0.5, 0.5, -0.38, 0.38, z, z + 0.045, body)
            m.box(-0.5, 0.5, -0.42, -0.38, 0, 0.79, metal)
            # Grid partners share open edges; only the two terminal pieces get end panels.
            (gx, gy), cells = canonical_grid(props)
            if gx == min(x for x, y in cells):
                m.box(-0.5, -0.46, -0.38, 0.38, 0, 0.79, metal)
            if gx == max(x for x, y in cells):
                m.box(0.46, 0.5, -0.38, 0.38, 0, 0.79, metal)
            m = m.transformed({"S": 0, "E": 270, "N": 180, "W": 90}[props["Facing"]])
            return (
                project_front(m, name, values, image, solid),
                "three-level shelf section",
            )
        if name in ("robin_furniture_light01_5", "robin_furniture_light01_7"):
            body = sampled_material(image, solid)
            frame = sampled_material(image, solid, 0.35)
            m.box(-0.437, 0.437, -0.297, 0.297, 0, 1.5813, frame)
            m.box(-0.41, 0.41, 0.297, 0.32, 0.04, 1.54, body)
            return (
                project_front(m, name, values, image, solid),
                "fridge south orientation",
            )
    return None
