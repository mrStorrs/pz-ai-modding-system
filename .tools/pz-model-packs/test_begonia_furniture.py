"""Protect solid furniture and multi-square assembly from the bulk-export defects."""

import math
import unittest

from begonia_furniture import make


class BegoniaFurnitureTests(unittest.TestCase):
    def build(self, owner, name, props):
        images = {}
        mesh, label = make(owner, name, props, None, None, images)
        return mesh, images

    def test_step_ladder_has_front_and_rear_ground_supports(self):
        mesh, images = self.build(
            "LiuDing_Tiles",
            "LiuDing_Tiles_aircraft_48",
            {"GroupName": "Ladder01", "Facing": "S"},
        )
        feet = {round(p[1], 2) for ps, mat, uv in mesh.faces for p in ps if p[2] < 0.02}
        self.assertLess(min(feet), -0.3)
        self.assertGreater(max(feet), 0.3)
        self.assertTrue(
            all(im.getchannel("A").getextrema() == (255, 255) for im in images.values())
        )

    def test_gas_stove_full_means_cartridge_and_color_variants_survive(self):
        meshes = []
        for index in (25, 29, 33, 37):
            mesh, images = self.build(
                "Roccos_Tiles",
                "Roccos_Tiles_Appliances_01_" + str(index),
                {"Facing": "S"},
            )
            self.assertLess(max(p[2] for ps, mat, uv in mesh.faces for p in ps), 0.21)
            meshes.append(mesh)
        self.assertGreater(meshes[0].triangles(), meshes[2].triangles())
        self.assertNotEqual(
            {mat for ps, mat, uv in meshes[0].faces},
            {mat for ps, mat, uv in meshes[1].faces},
        )

    def test_split_bench_assigns_each_surface_once(self):
        props = {
            "GroupName": "Long Bench",
            "Facing": "S",
            "_GridCells": [(0, 0), (1, 0), (2, 0)],
        }
        parts = []
        for x in range(3):
            mesh, _ = self.build(
                "LiuDing_Tiles",
                "LiuDing_Tiles_coffee_115",
                dict(props, SpriteGridPos=f"{x},0"),
            )
            self.assertTrue(mesh.faces)
            parts.append(mesh.transformed(dx=x))

        def area(mesh):
            total = 0
            for ps, mat, uv in mesh.faces:
                for i in range(1, len(ps) - 1):
                    a = [ps[i][j] - ps[0][j] for j in range(3)]
                    b = [ps[i + 1][j] - ps[0][j] for j in range(3)]
                    total += (
                        sum(
                            v * v
                            for v in (
                                a[1] * b[2] - a[2] * b[1],
                                a[2] * b[0] - a[0] * b[2],
                                a[0] * b[1] - a[1] * b[0],
                            )
                        )
                    ) ** 0.5 / 2
            return total

        # Moving the Voronoi split must not change the complete bench's exterior area.
        other = []
        for y in range(3):
            mesh, _ = self.build(
                "LiuDing_Tiles",
                "LiuDing_Tiles_coffee_115",
                dict(
                    props, _GridCells=[(0, 0), (0, 1), (0, 2)], SpriteGridPos=f"0,{y}"
                ),
            )
            other.append(mesh)
        self.assertAlmostEqual(sum(map(area, parts)), sum(map(area, other)), places=5)

    def test_portable_television_is_a_complete_low_cabinet_in_every_rotation(self):
        for index, facing in enumerate(("E", "S", "W", "N", "E", "S", "W", "N")):
            mesh, images = self.build(
                "Roccos_Tiles",
                "Roccos_Tiles_Television_01_" + str(index),
                {"Facing": facing},
            )
            vertices = [p for ps, mat, uv in mesh.faces for p in ps]
            self.assertLess(max(p[2] for p in vertices), 0.45)
            self.assertLess(min(p[2] for p in vertices), 0.01)
            self.assertGreater(mesh.triangles(), 200)
            self.assertTrue(all(mat in images for ps, mat, uv in mesh.faces))
            offset_mesh, _ = self.build(
                "Roccos_Tiles",
                "Roccos_Tiles_Television_01_" + str(index),
                {"Facing": facing, "IsTableTop": "", "IsSurfaceOffset": "", "Surface": "31"},
            )
            offset_min = min(point[2] for points, _, _ in offset_mesh.faces for point in points)
            original_min = min(point[2] for point in vertices)
            self.assertAlmostEqual(offset_min - 31 * math.sqrt(6) / 96, original_min)

    def test_barrel_stencils_triangulate_with_consistent_winding(self):
        mesh, images = self.build(
            "Roccos_Tiles", "Roccos_Tiles_Appliances_01_20", {"Facing": "S"}
        )
        for ps, mat, uv in mesh.faces:
            if mat != "begonia_ivory":
                continue
            normals = []
            for i in range(1, len(ps) - 1):
                a = [ps[i][j] - ps[0][j] for j in range(3)]
                b = [ps[i + 1][j] - ps[0][j] for j in range(3)]
                normals.append(
                    (
                        a[1] * b[2] - a[2] * b[1],
                        a[2] * b[0] - a[0] * b[2],
                        a[0] * b[1] - a[1] * b[0],
                    )
                )
            self.assertTrue(
                all(sum(a * b for a, b in zip(normals[0], n)) > 0 for n in normals)
            )

    def test_detailed_profiles_use_opaque_materials_on_every_face(self):
        for owner, name, props in [
            ("Roccos_Tiles", "Roccos_Tiles_Appliances_01_5", {"Facing": "S"}),
            ("Roccos_Tiles", "Roccos_Tiles_Case_01_1", {"Facing": "S"}),
            (
                "LiuDing_Tiles",
                "LiuDing_Tiles_coffee_02_2",
                {"GroupName": "coffee chari", "Facing": "S"},
            ),
        ]:
            with self.subTest(name=name):
                mesh, images = self.build(owner, name, props)
                self.assertTrue(mesh.faces)
                self.assertTrue(all(mat in images for ps, mat, uv in mesh.faces))
                self.assertTrue(
                    all(
                        im.getchannel("A").getextrema() == (255, 255)
                        for im in images.values()
                    )
                )


if __name__ == "__main__":
    unittest.main()
