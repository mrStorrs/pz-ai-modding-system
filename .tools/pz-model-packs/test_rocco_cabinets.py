"""Protect source cabinet layouts and distinguish storage openings from solid proxies."""

import unittest
from rocco_cabinets import make
from rocco_displays import make as make_shop_counter
from rocco_counter_geometry import COUNTER_TOP, TOP_THICKNESS


class RoccoCabinetTests(unittest.TestCase):
    def test_locker_color_uses_source_art_when_its_label_is_wrong(self):
        mesh, images = self.build("Roccos_Tiles_Locker_01_49", "Red", "4 Doors Locker")
        r, g, b, a = images["begonia_rocco_locker_48"].getpixel((8, 8))
        self.assertGreater(g, r * 0.8)
        self.assertLess(b, g * 0.8)
        mesh, images = self.build(
            "Roccos_Tiles_Locker_01_61", "Green", "4 Doors Locker"
        )
        rgb = images["begonia_rocco_locker_60"].getpixel((8, 8))[:3]
        self.assertLess(max(rgb) - min(rgb), 20)

    def test_filing_a_has_three_drawer_handles(self):
        mesh, images = self.build(
            "Roccos_Tiles_Office_01_1", "A Yellow", "Filing Cabinet"
        )
        heights = sorted(
            {
                round(sum(p[2] for p in ps) / len(ps), 3)
                for ps, mat, uv in mesh.faces
                if mat == "begonia_rocco_hardware"
            }
        )
        groups = []
        for h in heights:
            if not groups or h - groups[-1][-1] > 0.1:
                groups.append([])
            groups[-1].append(h)
        self.assertEqual(len(groups), 3)

    def test_mail_locker_keeps_eight_rows(self):
        mesh, images = self.build(
            "Roccos_Tiles_Locker_01_125", "16 Slots", "Mail Locker"
        )
        heights = {
            round(sum(p[2] for p in ps) / len(ps), 3)
            for ps, mat, uv in mesh.faces
            if mat == "begonia_rocco_label"
            and max(p[1] for p in ps) - min(p[1] for p in ps) < 1e-8
        }
        self.assertEqual(len(heights), 8)

    def build(self, name, group, custom="Counter", facing="S"):
        images = {}
        mesh, label = make(
            "Roccos_Tiles",
            name,
            {"GroupName": group, "CustomName": custom, "Facing": facing},
            None,
            None,
            images,
        )
        return mesh, images

    def test_counter_a_and_b_keep_opposite_open_bays(self):
        for index, group, positive in ((1, "A Blue", True), (9, "B Blue", False)):
            mesh, images = self.build("Roccos_Tiles_Counters_03_" + str(index), group)
            hardware = [
                p[0]
                for ps, mat, uv in mesh.faces
                if mat == "begonia_rocco_hardware"
                for p in ps
            ]
            self.assertTrue(hardware)
            self.assertEqual(sum(hardware) / len(hardware) > 0, positive)

    def test_counter_runs_join_in_every_orientation(self):
        layouts = {
            "S": ((1, 0, "S"), (0, 1, "E")),
            "E": ((0, -1, "E"), (1, 0, "N")),
            "N": ((-1, 0, "N"), (0, -1, "W")),
            "W": ((0, 1, "W"), (-1, 0, "S")),
        }
        for build, prefix, group, custom, height, thickness in (
            (
                make,
                "Roccos_Tiles_Counters_01_",
                "A Raw",
                "Counter",
                COUNTER_TOP,
                TOP_THICKNESS,
            ),
            (
                make,
                "Roccos_Tiles_Counters_01_",
                "C Raw",
                "Counter",
                COUNTER_TOP,
                TOP_THICKNESS,
            ),
            (make, "Roccos_Tiles_Counters_01_", "A Raw", "Wall Counter", 2.43, 0.64),
            (
                make_shop_counter,
                "Roccos_Tiles_StoreCounters_01_",
                "A Raw",
                "Store Counter",
                COUNTER_TOP,
                TOP_THICKNESS,
            ),
        ):

            def mesh(label, facing):
                props = {"GroupName": label, "CustomName": custom, "Facing": facing}
                return build("Roccos_Tiles", prefix + "1", props, None, None, {})[0]

            for facing, joins in layouts.items():
                corner = mesh(group + " Corner", facing)
                for dx, dy, neighbor in joins:
                    with self.subTest(
                        kind=custom, group=group, facing=facing, offset=(dx, dy)
                    ):
                        straight = mesh(group, neighbor).transformed(dx=dx, dy=dy)
                        axis = 0 if dx else 1
                        plane = (dx or dy) / 2
                        for z in (height, height - thickness):

                            def cross_section(piece):
                                return {
                                    round(p[1 - axis], 4)
                                    for points, _, _ in piece.faces
                                    for p in points
                                    if abs(p[axis] - plane) < 1e-6
                                    and abs(p[2] - z) < 1e-6
                                }

                            self.assertTrue(cross_section(corner))
                            self.assertTrue(cross_section(straight))
                            self.assertEqual(
                                (
                                    min(cross_section(corner)),
                                    max(cross_section(corner)),
                                ),
                                (
                                    min(cross_section(straight)),
                                    max(cross_section(straight)),
                                ),
                            )

    def test_wall_cabinet_is_horizontal_and_mounted(self):
        mesh, images = self.build(
            "Roccos_Tiles_Counters_03_65", "A Blue", "Wall Counter"
        )
        vertices = [p for ps, mat, uv in mesh.faces for p in ps]
        self.assertGreater(min(p[2] for p in vertices), 1.2)
        self.assertLess(max(p[2] for p in vertices) - min(p[2] for p in vertices), 0.7)
        self.assertGreater(
            max(p[0] for p in vertices) - min(p[0] for p in vertices), 0.9
        )

    def test_blue_filing_cabinet_cap_is_painted_metal(self):
        mesh, images = self.build(
            "Roccos_Tiles_Office_01_9", "A Blue", "Filing Cabinet"
        )
        r, g, b, a = images["begonia_rocco_painted_top_bluefiling"].getpixel((8, 8))
        self.assertGreater(b, r)

    def test_military_locker_has_painted_solid_rear(self):
        mesh, images = self.build(
            "Roccos_Tiles_Locker_01_1", "Green", "Military Small Locker"
        )
        rear = [
            mat
            for ps, mat, uv in mesh.faces
            if all(abs(p[1] + 0.26) < 1e-6 for p in ps)
        ]
        self.assertTrue(rear)
        self.assertIn("begonia_rocco_locker_0", rear)
        self.assertNotIn("begonia_rocco_recess", rear)

    def test_countertop_slab_does_not_gain_a_cabinet_body(self):
        mesh, images = self.build("Roccos_Tiles_Counters_02_33", "Surface Brown")
        vertices = [p for ps, mat, uv in mesh.faces for p in ps]
        self.assertGreater(min(p[2] for p in vertices), 0.8)
        self.assertLess(max(p[2] for p in vertices) - min(p[2] for p in vertices), 0.1)


if __name__ == "__main__":
    unittest.main()
