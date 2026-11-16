"""Protect empty containers, bounded source foliage, and complete grid assemblies."""

import unittest
from PIL import Image, ImageDraw
from model_geometry import Mesh
from rocco_planters import make, planted_cutout, pot, project_pot, pot_canopy
from source_foliage import make as foliage
from rocco_windowboxes import make as windowbox
from rocco_leaf_plants import make as blades
from rocco_special_planters import make as special_planter


class RoccoPlanterTests(unittest.TestCase):
    def test_rose_can_weathering_wraps_once_instead_of_repeating_per_panel(self):
        mesh, _ = special_planter(
            "Roccos_Tiles",
            "Roccos_Tiles_Plants_02_42",
            {},
            [0, 0, 128, 256, 0, 0, 128, 256],
            Image.new("RGBA", (128, 256)),
            {},
        )
        panels = [
            uv
            for ps, mat, uv in mesh.faces
            if mat == "rocco_discarded_rose_can_surface"
            and max(p[2] for p in ps) - min(p[2] for p in ps) > 0.10
        ]
        self.assertTrue(panels)
        self.assertTrue(
            all(max(u for u, v in uv) - min(u for u, v in uv) <= 0.063 for uv in panels)
        )
        self.assertLess(min(u for uv in panels for u, v in uv), 0.01)
        self.assertGreater(max(u for uv in panels for u, v in uv), 0.99)

    def test_pot_rim_pixels_do_not_become_floating_leaves(self):
        image = Image.new("RGBA", (128, 256))
        image.putpixel((64, 195), (165, 85, 40, 255))
        image.putpixel((65, 195), (55, 110, 40, 255))
        image.putpixel((64, 170), (210, 190, 160, 255))
        masked = pot_canopy([0, 0, 128, 256, 0, 0, 128, 256], image, 30)
        self.assertEqual(masked.getpixel((64, 195))[3], 0)
        self.assertEqual(masked.getpixel((65, 195)), image.getpixel((65, 195)))
        self.assertEqual(masked.getpixel((64, 170)), image.getpixel((64, 170)))
        self.assertEqual(image.getpixel((64, 195))[3], 255)

    def test_painted_pot_art_keeps_original_detail_and_solid_surfaces(self):
        image = Image.new("RGBA", (128, 256), (175, 135, 85, 255))
        ImageDraw.Draw(image).rectangle((63, 208, 67, 212), fill=(0, 0, 0, 0))
        images = {"pot_base": Image.new("RGBA", (32, 32), (100, 120, 130, 255))}
        mesh = pot("pot_base", 0.2, 0.4, "ceramic")
        project_pot(
            mesh, "painted_pot", [0, 0, 128, 256, 0, 0, 128, 256], image, images
        )
        surface = images["painted_pot_pot_surface"]
        self.assertLess(surface.height, image.height)
        self.assertEqual(surface.getchannel("A").getextrema(), (255, 255))
        self.assertIn((175, 135, 85, 255), set(surface.getdata()))

    def test_foreground_pot_leaves_survive_below_the_screen_origin(self):
        image = Image.new("RGBA", (8, 8), (60, 110, 40, 255))
        images = {}
        mesh = foliage(
            "foreground",
            [0, 0, 8, 8, 60, 228, 128, 256],
            image,
            images,
            0.3,
            roots=((0.6, 0.6),),
            root_specs=((0.6, 0.6, 0.3, 0.45, 0.25),),
        )
        self.assertTrue(mesh.faces)
        self.assertIn("foreground_foliage", images)

    def test_sunflower_centers_keep_dark_pixels_and_real_alpha_holes(self):
        image = Image.new("RGBA", (20, 20))
        draw = ImageDraw.Draw(image)
        draw.ellipse((2, 2, 17, 17), fill=(210, 150, 40, 255))
        draw.ellipse((6, 6, 13, 13), fill=(35, 30, 20, 255))
        image.putpixel((4, 7), (0, 0, 0, 0))
        images = {}
        foliage(
            "sunflower_center",
            [0, 0, 20, 20, 54, 100, 128, 256],
            image,
            images,
            0.1,
            dark_centers=True,
        )
        texture = images["sunflower_center_foliage"]
        self.assertEqual(texture.getpixel((8, 8)), (35, 30, 20, 255))
        self.assertEqual(texture.getpixel((2, 5))[3], 0)

    def test_lower_drawn_box_variants_keep_their_plants(self):
        image = Image.new("RGBA", (128, 256))
        ImageDraw.Draw(image).rectangle((15, 155, 65, 221), fill=(60, 110, 40, 255))
        for index in (22, 30, 38, 42):
            images = {}
            mesh, _ = windowbox(
                "Roccos_Tiles",
                "Roccos_Tiles_Plants_03_" + str(index),
                {"Facing": "E"},
                [0, 0, 128, 256, 0, 0, 128, 256],
                image,
                images,
            )
            self.assertTrue(any(mat.endswith("_foliage") for ps, mat, uv in mesh.faces))
            body = [
                p[2]
                for ps, mat, uv in mesh.faces
                if mat.startswith("begonia_windowbox_")
                for p in ps
            ]
            self.assertAlmostEqual(min(body), 0.19, delta=0.01)
            self.assertAlmostEqual(max(body), 0.41, delta=0.01)
            projected = [
                224 + 32 * (x + y) - 78.383666 * z
                for ps, mat, uv in mesh.faces
                if mat.startswith("begonia_windowbox_")
                for x, y, z in ps
            ]
            self.assertAlmostEqual(max(projected), 209, delta=2)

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
            source_art={
                f"Roccos_Tiles_Plants_02_{i}": (values, image) for i in range(9, 39)
            },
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

    def test_grouped_plants_require_matching_source_art(self):
        with self.assertRaisesRegex(ValueError, "Matching source plant art"):
            make(
                "Roccos_Tiles",
                "Roccos_Tiles_Plants_02_106",
                {},
                [0, 0, 128, 256, 0, 0, 128, 256],
                Image.new("RGBA", (128, 256)),
                {},
            )

    def test_mixed_arrangements_107_and_110_have_three_source_pots(self):
        for index in (107, 110):
            mesh, images = self.build(index)
            self.assertEqual(sum(mat == "soil" for ps, mat, uv in mesh.faces), 3)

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
