"""Protect empty containers, bounded source foliage, and complete grid assemblies."""

import unittest
from PIL import Image, ImageDraw
from model_geometry import Mesh
from rocco_planters import make, planted_cutout
from source_foliage import make as foliage
from rocco_windowboxes import make as windowbox
from rocco_leaf_plants import make as blades


class RoccoPlanterTests(unittest.TestCase):
    def test_blade_plants_have_no_disconnected_floating_tips(self):
        for index in (24, 32, 34, 35):
            mesh = blades(index, 0.34, {})
            graph = {}
            for ps, mat, uv in mesh.faces:
                for p in ps:
                    graph.setdefault(p, set()).update(ps)
            remaining = set(graph)
            while remaining:
                component = {remaining.pop()}
                queue = list(component)
                while queue:
                    for p in graph[queue.pop()]:
                        if p in remaining:
                            remaining.remove(p)
                            component.add(p)
                            queue.append(p)
                self.assertLessEqual(min(p[2] for p in component), 0.34)
                self.assertGreater(max(p[2] for p in component), 0.42)

    def test_trailing_foliage_does_not_move_the_wall_container(self):
        heights = []
        for bottom in (173, 225):
            image = Image.new("RGBA", (128, 256))
            ImageDraw.Draw(image).rectangle(
                (60, 120, 110, bottom), fill=(60, 110, 40, 255)
            )
            mesh, _ = windowbox(
                "Roccos_Tiles",
                "Roccos_Tiles_Plants_03_17",
                {"Facing": "S"},
                [0, 0, 128, 256, 0, 0, 128, 256],
                image,
                {},
            )
            heights.append(
                {p[2] for ps, mat, uv in mesh.faces if mat == "soil" for p in ps}
            )
        self.assertEqual(heights[0], heights[1])
        self.assertEqual(heights[0], {0.825})

    def test_empty_wall_box_matches_source_opaque_silhouette(self):
        image = Image.new("RGBA", (128, 256))
        mesh, _ = windowbox(
            "Roccos_Tiles",
            "Roccos_Tiles_Plants_03_0",
            {"Facing": "E"},
            [0, 0, 128, 256, 0, 0, 128, 256],
            image,
            {},
        )
        pixels = [
            (64 * (x - y) + 64, 224 + 32 * (x + y) - 78.383666 * z)
            for ps, mat, uv in mesh.faces
            for x, y, z in ps
        ]
        bounds = (
            min(x for x, y in pixels),
            min(y for x, y in pixels),
            max(x for x, y in pixels),
            max(y for x, y in pixels),
        )
        for got, reference in zip(bounds, (14, 131, 66, 173)):
            self.assertAlmostEqual(got, reference, delta=2)

    def test_potted_canopy_cannot_create_leaf_fragments_below_the_rim(self):
        image = Image.new("RGBA", (64, 96), (55, 110, 45, 255))
        mesh = foliage(
            "pot_rim",
            [0, 0, 64, 96, 32, 130, 128, 256],
            image,
            {},
            0.4,
            roots=(),
            min_leaf_z=0.36,
        )
        self.assertTrue(mesh.faces)
        self.assertGreaterEqual(
            min(p[2] for ps, mat, uv in mesh.faces for p in ps), 0.36
        )

    def test_empty_reference_removes_box_but_keeps_cream_flowers(self):
        values = [0, 0, 20, 20, 30, 140, 128, 256]
        base = Image.new("RGBA", (20, 20))
        ImageDraw.Draw(base).rectangle((2, 12, 18, 19), fill=(125, 90, 50, 255))
        planted = base.copy()
        ImageDraw.Draw(planted).ellipse((4, 2, 12, 10), fill=(150, 130, 110, 255))
        cutout = planted_cutout(
            {"Facing": "S", "SpriteGridPos": "0,0"},
            values,
            planted,
            {"Roccos_Tiles_Plants_01_2": (values, base)},
        )
        self.assertEqual(cutout.getpixel((5, 16))[3], 0)
        self.assertEqual(cutout.getpixel((8, 6)), (150, 130, 110, 255))
        images = {}
        mesh = foliage("cream_flowers", values, cutout, images, 0.8, pre_masked=True)
        self.assertTrue(mesh.faces)

    def test_source_leaves_anchor_to_the_actual_wall_box_axis(self):
        image = Image.new("RGBA", (80, 80), (55, 110, 45, 255))
        images = {}
        mesh = foliage(
            "axis_test",
            [0, 0, 80, 80, 24, 100, 128, 256],
            image,
            images,
            0.7,
            roots=(),
            plant_axis="y",
            plant_plane=-0.38,
        )
        self.assertTrue(mesh.faces)
        self.assertLessEqual(mesh.triangles(), 5000)
        for ps, mat, uv in mesh.faces[::4]:
            self.assertLess(abs(sum(p[1] for p in ps) / len(ps) + 0.38), 0.061)

    def build(self, index, props=None, sheet="02"):
        images = {}
        image = Image.new("RGBA", (100, 150))
        values = [0, 0, 100, 150, 14, 90, 128, 256]
        result = make(
            "Roccos_Tiles",
            f"Roccos_Tiles_Plants_{sheet}_{index}",
            props or {},
            values,
            image,
            images,
        )
        return result[0], images

    def test_empty_pots_keep_recessed_soil_without_invented_foliage(self):
        for index in range(5):
            mesh, images = self.build(index)
            self.assertFalse(any(k.endswith("_foliage") for k in images))
            soil = [p[2] for ps, mat, uv in mesh.faces if mat == "soil" for p in ps]
            self.assertTrue(soil)
            self.assertLess(
                max(soil), max(p[2] for ps, mat, uv in mesh.faces for p in ps) - 0.02
            )

    def test_four_empty_barrels_remain_four_separate_pots(self):
        mesh, images = self.build(105)
        self.assertFalse(any(k.endswith("_foliage") for k in images))
        self.assertEqual(sum(mat == "soil" for ps, mat, uv in mesh.faces), 4)

    def test_misleading_tainted_water_label_builds_reference_rubbish(self):
        mesh, images = self.build(
            102,
            {
                "Facing": "S",
                "SpriteGridPos": "0,0",
                "_GridCells": ((0, 0), (1, 0)),
                "CustomName": "Tainted Water",
                "GroupName": "Planter",
            },
            "01",
        )
        self.assertFalse(any(key.endswith("planter_water") for key in images))
        rubbish = [
            p
            for ps, mat, uv in mesh.faces
            if mat.endswith("planter_waste_paper")
            for p in ps
        ]
        self.assertTrue(rubbish)
        self.assertGreater(max(p[2] for p in rubbish), 0.8)

    def test_planter_grid_sections_form_one_long_open_trough(self):
        assembly = Mesh()
        for x in (0, 1):
            mesh, images = self.build(
                2 + x,
                {
                    "Facing": "S",
                    "SpriteGridPos": f"{x},0",
                    "_GridCells": ((0, 0), (1, 0)),
                    "CustomName": "Empty",
                    "GroupName": "Planter",
                },
                "01",
            )
            self.assertTrue(mesh.faces)
            assembly.add(mesh.transformed(dx=x))
        vertices = [p for ps, mat, uv in assembly.faces for p in ps]
        width = max(p[0] for p in vertices) - min(p[0] for p in vertices)
        depth = max(p[1] for p in vertices) - min(p[1] for p in vertices)
        self.assertGreater(width, 1.8)
        self.assertLess(depth, 0.8)
        self.assertTrue(any(mat == "soil" for ps, mat, uv in assembly.faces))

    def test_source_canopy_has_bounded_deterministic_depth(self):
        image = Image.new("RGBA", (90, 100))
        draw = ImageDraw.Draw(image)
        for x in range(4, 85, 10):
            for y in range(4, 95, 10):
                draw.ellipse((x, y, x + 5, y + 7), fill=(60, 110, 40, 255))
        values = [0, 0, 90, 100, 19, 80, 128, 256]
        first = foliage("test", values, image, {}, 0.3)
        second = foliage("test", values, image, {}, 0.3)
        self.assertEqual(first.faces, second.faces)
        self.assertLess(first.triangles(), 5000)
        vertices = [p for ps, mat, uv in first.faces for p in ps]
        self.assertGreater(
            max(p[0] + p[1] for p in vertices) - min(p[0] + p[1] for p in vertices), 0.3
        )
        self.assertTrue(all(len(ps) >= 3 for ps, mat, uv in first.faces))


if __name__ == "__main__":
    unittest.main()
