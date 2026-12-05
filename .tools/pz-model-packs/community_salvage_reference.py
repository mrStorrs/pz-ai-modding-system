"""Reconstruct measured Cathaya salvage components in the source tile coordinate system."""

import math
from PIL import Image, ImageEnhance
from model_geometry import Mesh
from junkpile_materials import worn_finish

RISE = 78.383666


class Assembly:
    def __init__(self, name, values, source, images):
        self.name, self.source, self.images = name, source, images
        self.ox, self.oy = values[4:6]
        self.mesh = Mesh()
        self.count = 0
        self.tiles = {}

    def point(self, u, v, z):
        delta = (u + self.ox - 64) / 64
        total = (v + self.oy - 224 + RISE * z) / 32
        return ((total + delta) / 2, (total - delta) / 2, z)

    def tile(self, corners):
        # Rectify only the four corners of this individual material surface.
        coordinates = tuple(corners)
        if coordinates in self.tiles:
            return self.tiles[coordinates]
        key = f"salvage_{self.name}_{self.count}"
        self.count += 1
        a, b, c, d = corners
        size = tuple(max(4, round(math.dist(a, p))) for p in (b, d))
        image = self.source.transform(
            size,
            Image.Transform.QUAD,
            tuple(v for p in (a, d, c, b) for v in p),
            Image.Resampling.BILINEAR,
        )
        visible = [p for p in image.getdata() if p[3] > 127]
        if not visible:
            raise ValueError(key)
        median = tuple(
            sorted(p[i] for p in visible)[len(visible) // 2] for i in range(3)
        )
        bg = Image.new("RGB", size, median)
        bg.paste(image, mask=image.getchannel("A"))
        self.images[key] = ImageEnhance.Brightness(bg).enhance(1.12).convert("RGBA")
        self.tiles[coordinates] = key
        return key

    def box(self, u, v, left, right, height, z, top=None, leftmat=None, rightmat=None):
        # u,v is the nearest corner of the top. Widths are measured along the iso axes.
        xy = [
            (u, v),
            (u - left, v - left / 2),
            (u - left + right, v - (left + right) / 2),
            (u + right, v - right / 2),
        ]
        lower = [(x, y + height) for x, y in xy]
        topverts = [self.point(x, y, z + height / RISE) for x, y in xy]
        bottom = [(x, y, z) for x, y, _ in topverts]
        uv = [(0, 0), (1, 0), (1, 1), (0, 1)]

        def face(ps, mat):
            self.mesh.face(ps, mat, uv)

        top = top or self.tile(xy)
        leftmat = leftmat or self.tile([xy[1], xy[0], lower[0], lower[1]])
        rightmat = rightmat or self.tile([xy[0], xy[3], lower[3], lower[0]])
        face(topverts, top)
        face(bottom[::-1], leftmat)

        def reverse_finish(material):
            if material not in self.images:
                return material
            color = (
                self.images[material]
                .convert("RGB")
                .resize((1, 1), Image.Resampling.BOX)
                .getpixel((0, 0))
            )
            return worn_finish(self.images, color)

        for i, mat in enumerate(
            [leftmat, reverse_finish(rightmat), reverse_finish(leftmat), rightmat]
        ):
            j = (i + 1) % 4
            face([topverts[j], topverts[i], bottom[i], bottom[j]], mat)
        return z + height / RISE

    def panel(self, quad, z, depth, back="darkwood"):
        # Ordered TL,TR,BR,BL. Put artwork on the front of a thick freestanding panel.
        a, b, c, d = quad
        lo = self.point(*d, z)
        ro = self.point(*c, z)
        lt = self.point(*a, z + (d[1] - a[1]) / RISE)
        rt = self.point(*b, z + (c[1] - b[1]) / RISE)
        face = [lt, rt, ro, lo]
        dx, dy = ro[0] - lo[0], ro[1] - lo[1]
        length = math.hypot(dx, dy)
        rear = [
            (x - dy / length * depth, y + dx / length * depth, h) for x, y, h in face
        ]
        self.mesh.face(face, self.tile(quad), [(0, 0), (1, 0), (1, 1), (0, 1)])
        self.mesh.face(rear[::-1], back)
        for i in range(4):
            j = (i + 1) % 4
            self.mesh.face([face[j], face[i], rear[i], rear[j]], back)


def salvaged_door(s, idx, values):
    # Both door sprites are rebuilt from real parts; see their modules.
    if idx == 32:
        from community_salvaged_door_pile import make as pile
    else:
        from community_door_books_pile import make as pile

    mesh, _ = pile(s.name, values, s.source, s.images)
    s.mesh.add(mesh)


def pipe_carton(s, idx, values):
    # Rebuilt from real parts and fitted in world space; see its module.
    from community_pipe_carton_pile import make as pipe_carton_pile

    mesh, _ = pipe_carton_pile(s.name, values, s.source, s.images)
    s.mesh.add(mesh)


def flagged_fridge(s, idx, values):
    # Rebuilt from real parts and fitted in world space; see its module.
    from community_flagged_fridge_pile import make as flagged_fridge_pile

    mesh, _ = flagged_fridge_pile(s.name, values, s.source, s.images)
    s.mesh.add(mesh)


def chair_and_radio(s, idx, values):
    # Rebuilt from real parts and fitted in world space; see its module.
    from community_chair_radio_pile import make as chair_radio_pile

    mesh, _ = chair_radio_pile(s.name, values, s.source, s.images)
    s.mesh.add(mesh)


def filing_cabinet(s, idx, values):
    # Rebuilt from real parts and fitted in world space; see its module.
    from community_filing_cabinet_pile import make as filing_cabinet_pile

    mesh, _ = filing_cabinet_pile(s.name, values, s.source, s.images)
    s.mesh.add(mesh)


def salvage_shelf(s, idx, values):
    # Both shelf sprites are rebuilt from real parts; see their modules.
    if idx == 58:
        from community_rack_door_pile import make as pile
    else:
        from community_shelf_bin_pile import make as pile

    mesh, _ = pile(s.name, values, s.source, s.images)
    s.mesh.add(mesh)


def stacked_ovens(s, idx, values):
    # Rebuilt from real parts and fitted in world space; see its module.
    from community_stacked_ovens_pile import make as stacked_ovens_pile

    mesh, _ = stacked_ovens_pile(s.name, values, s.source, s.images)
    s.mesh.add(mesh)


def upholstered_chair(s, idx, values):
    # Both chair sprites are rebuilt from real parts; see their modules.
    if idx == 57:
        from community_wicker_chair_pile import make as pile
    else:
        from community_office_chair_pile import make as pile

    mesh, _ = pile(s.name, values, s.source, s.images)
    s.mesh.add(mesh)


def fenced_salvage(s, idx, values):
    # Both fenced sprites are rebuilt from real parts; see their modules.
    if idx == 63:
        from community_arcade_fence_pile import make as pile
    else:
        from community_fridge_cage_pile import make as pile

    mesh, _ = pile(s.name, values, s.source, s.images)
    s.mesh.add(mesh)


def crt_table(s, idx, values):
    from community_crt_table_pile import make as crt_table_pile

    mesh, _ = crt_table_pile(s.name, values, s.source, s.images)
    s.mesh.add(mesh)


def oven_and_tv(s, idx, values):
    from community_oven_tv_pile import make as oven_tv_pile

    mesh, _ = oven_tv_pile(s.name, values, s.source, s.images)
    s.mesh.add(mesh)


def boxed_tires(s, idx, values):
    # Rebuilt from real parts and fitted in world space; see its module.
    from community_boxed_tires_pile import make as boxed_tires_pile

    mesh, _ = boxed_tires_pile(s.name, values, s.source, s.images)
    s.mesh.add(mesh)


def generator_table(s, idx, values):
    # Rebuilt from real parts and fitted in world space; see its module.
    from community_generator_table_pile import make as generator_table_pile

    mesh, _ = generator_table_pile(s.name, values, s.source, s.images)
    s.mesh.add(mesh)


def tire_dresser(s, idx, values):
    # Rebuilt from real parts and fitted in world space; see its module.
    from community_tire_dresser_pile import make as tire_dresser_pile

    mesh, _ = tire_dresser_pile(s.name, values, s.source, s.images)
    s.mesh.add(mesh)


def tv_cabinet(s, idx, values):
    # Rebuilt from real parts and fitted in world space; see its module.
    from community_tv_cabinet_pile import make as tv_cabinet_pile

    mesh, _ = tv_cabinet_pile(s.name, values, s.source, s.images)
    s.mesh.add(mesh)


def medical_cart(s, idx, values):
    # Rebuilt from real parts and fitted in world space; see its module.
    from community_medical_cart_pile import make as medical_cart_pile

    mesh, _ = medical_cart_pile(s.name, values, s.source, s.images)
    s.mesh.add(mesh)


def blue_door(s, idx, values):
    # Rebuilt from real parts and fitted in world space; see its module.
    from community_blue_door_pile import make as blue_door_pile

    mesh, _ = blue_door_pile(s.name, values, s.source, s.images)
    s.mesh.add(mesh)


def shipping_crates(s, idx, values):
    # Rebuilt from real parts and fitted in world space; see its module.
    from community_shipping_crates_pile import make as shipping_crates_pile

    mesh, _ = shipping_crates_pile(s.name, values, s.source, s.images)
    s.mesh.add(mesh)


def vent_cabinet(s, idx, values):
    # Rebuilt from real parts and fitted in world space; see its module.
    from community_vent_cabinet_pile import make as vent_cabinet_pile

    mesh, _ = vent_cabinet_pile(s.name, values, s.source, s.images)
    s.mesh.add(mesh)


def stacked_cartons(s, idx, values):
    # Rebuilt from real parts and fitted in world space; see its module.
    from community_stacked_cartons_pile import make as stacked_cartons_pile

    mesh, _ = stacked_cartons_pile(s.name, values, s.source, s.images)
    s.mesh.add(mesh)


def signed_dresser(s, idx, values):
    # Rebuilt from real parts and fitted in world space; see its module.
    from community_signed_dresser_pile import make as signed_dresser_pile

    mesh, _ = signed_dresser_pile(s.name, values, s.source, s.images)
    s.mesh.add(mesh)


def green_cabinet(s, idx, values):
    # Rebuilt from real parts and fitted in world space; see its module.
    from community_green_cabinet_pile import make as green_cabinet_pile

    mesh, _ = green_cabinet_pile(s.name, values, s.source, s.images)
    s.mesh.add(mesh)


def tool_dresser(s, idx, values):
    # Rebuilt from real parts and fitted in world space; see its module.
    from community_tool_dresser_pile import make as tool_dresser_pile

    mesh, _ = tool_dresser_pile(s.name, values, s.source, s.images)
    s.mesh.add(mesh)


def brick_pedestal(s, idx, values):
    # Rebuilt from real parts and fitted in world space; see its module.
    from community_brick_pillar_pile import make as brick_pillar_pile

    mesh, _ = brick_pillar_pile(s.name, values, s.source, s.images)
    s.mesh.add(mesh)


def pallet_rubbish(s, idx, values):
    # Rebuilt from real parts and fitted in world space; see its module.
    from community_pallet_rubbish_pile import make as pallet_rubbish_pile

    mesh, _ = pallet_rubbish_pile(s.name, values, s.source, s.images)
    s.mesh.add(mesh)


def mailbox_and_toilet(s, idx, values):
    # Rebuilt from real parts and fitted in world space; see its module.
    from community_mailbox_toilet_pile import make as mailbox_toilet_pile

    mesh, _ = mailbox_toilet_pile(s.name, values, s.source, s.images)
    s.mesh.add(mesh)


SCENES = {
    "DylansJunkstacks01_53": stacked_ovens,
    "DylansJunkstacks01_24": pallet_rubbish,
    "DylansJunkstacks01_26": green_cabinet,
    "DylansJunkstacks01_27": tool_dresser,
    "DylansJunkstacks01_28": pipe_carton,
    "DylansJunkstacks01_32": salvaged_door,
    "DylansJunkstacks01_34": chair_and_radio,
    "DylansJunkstacks01_41": signed_dresser,
    "DylansJunkstacks01_42": flagged_fridge,
    "DylansJunkstacks01_43": salvaged_door,
    "DylansJunkstacks01_44": mailbox_and_toilet,
    "DylansJunkstacks01_45": filing_cabinet,
    "DylansJunkstacks01_46": boxed_tires,
    "DylansJunkstacks01_47": salvage_shelf,
    "DylansJunkstacks01_50": generator_table,
    "DylansJunkstacks01_52": tire_dresser,
    "DylansJunkstacks01_54": tv_cabinet,
    "DylansJunkstacks01_56": brick_pedestal,
    "DylansJunkstacks01_57": upholstered_chair,
    "DylansJunkstacks01_58": salvage_shelf,
    "DylansJunkstacks01_60": upholstered_chair,
    "DylansJunkstacks01_61": medical_cart,
    "DylansJunkstacks01_63": fenced_salvage,
    "DylansJunkstacks01_9": oven_and_tv,
    "DylansJunkstacks02_11": vent_cabinet,
    "DylansJunkstacks02_21": fenced_salvage,
    "DylansJunkstacks02_5": blue_door,
    "DylansJunkstacks02_50": crt_table,
    "DylansJunkstacks02_59": stacked_cartons,
    "DylansJunkstacks02_7": shipping_crates,
}


def fitted_pile(s, idx, values):
    # Rebuilt from real parts and fitted in world space; see PILES.
    import importlib

    module = importlib.import_module(PILES[s.name])
    mesh, _ = module.make(s.name, values, s.source, s.images)
    s.mesh.add(mesh)


# Junkstacks rebuilt from fitted parts that the junk generators used to make.
PILES = {
    "DylansJunkstacks02_15": "community_table_load_pile",
    "DylansJunkstacks02_28": "community_bar_stools_pile",
    "DylansJunkstacks01_20": "community_stacked_chairs_pile",
    "DylansJunkstacks02_40": "community_laundry_cart_pile",
    "DylansJunkstacks02_38": "community_microwave_pallet_pile",
    "DylansJunkstacks01_38": "community_carton_column_pile",
    "DylansJunkstacks01_59": "community_cloth_table_pile",
    "DylansJunkstacks02_12": "community_trash_can_pile",
    "DylansJunkstacks01_25": "community_leaning_door_pile",
    "DylansJunkstacks01_6": "community_carton_door_pile",
    "DylansJunkstacks01_62": "community_hotdog_desk_pile",
    "DylansJunkstacks01_35": "community_armchair_crate_pile",
    "DylansJunkstacks02_8": "community_steel_shelf_pile",
    "DylansJunkstacks01_4": "community_grill_microwave_pile",
    "DylansJunkstacks01_29": "community_red_stove_pile",
    "DylansJunkstacks01_21": "community_worklight_chair_pile",
    "DylansJunkstacks01_51": "community_anvil_stump_pile",
    "DylansJunkstacks02_32": "community_bin_armchair_pile",
    "DylansJunkstacks02_34": "community_flag_locker_pile",
    "DylansJunkstacks01_33": "community_toolchest_table_pile",
    "DylansJunkstacks02_0": "community_drum_chair_pile",
    "DylansJunkstacks02_20": "community_carton_desk_pile",
    "DylansJunkstacks02_52": "community_sink_stall_pile",
    "DylansJunkstacks01_40": "community_cone_cabinet_pile",
    "DylansJunkstacks01_5": "community_filing_door_pile",
    "DylansJunkstacks02_29": "community_cabinet_cart_pile",
    "DylansJunkstacks02_36": "community_toilet_tv_pile",
    "DylansJunkstacks02_44": "community_monitor_chair_pile",
    "DylansJunkstacks02_2": "community_bookcase_stand_pile",
    "DylansJunkstacks02_54": "community_carton_armchair_pile",
    "DylansJunkstacks02_9": "community_pallet_crate_pile",
    "DylansJunkstacks01_22": "community_mailbox_bin_pile",
    "DylansJunkstacks01_49": "community_jukebox_pile",
    "DylansJunkstacks01_17": "community_bin_chair_pile",
    "DylansJunkstacks01_23": "community_toolbox_crate_pile",
    "DylansJunkstacks01_3": "community_dresser_register_pile",
    "DylansJunkstacks02_1": "community_cabinet_carton_pile",
    "DylansJunkstacks01_11": "community_toilet_washer_pile",
    "DylansJunkstacks02_63": "community_door_filing_pile",
    "DylansJunkstacks02_35": "community_carton_mirror_pile",
    "DylansJunkstacks02_56": "community_cage_tank_pile",
    "DylansJunkstacks01_12": "community_drum_signs_pile",
    "DylansJunkstacks01_1": "community_carton_chest_pile",
    "DylansJunkstacks01_30": "community_cage_tv_pile",
    "DylansJunkstacks01_14": "community_washer_dryer_pile",
    "DylansJunkstacks02_47": "community_wardrobe_stool_pile",
    "DylansJunkstacks02_24": "community_barrel_case_pile",
    "DylansJunkstacks01_55": "community_table_freezer_pile",
}
SCENES.update({name: fitted_pile for name in PILES})
NAMES = frozenset(SCENES)


def make(name, values, source, images):
    s = Assembly(name, values, source, images)
    SCENES[name](s, int(name.rsplit("_", 1)[1]), values)
    return (
        s.mesh,
        "Individually measured salvage components reconstructed from tile artwork.",
    )
