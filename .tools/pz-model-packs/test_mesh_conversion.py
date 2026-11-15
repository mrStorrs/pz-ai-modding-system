"""Regression checks for native sign panels and closed furniture volumes."""

import unittest
from PIL import Image
from model_geometry import Atlas, Mesh
from build_native import mesh_from_native
from render_preview import render
from grid_layout import canonical_grid
from pianos import make as piano_model
from mesh_clip import partition, world_geometry_key
from clutter_hulls import make as clutter_model
from inspected_furniture import make as furniture_model
from authored_models import make as artwork_model


def native(mesh):
    data = []
    for ps, material, uv in mesh.faces:
        for i in range(1, len(ps) - 1):
            triangle = [ps[0], ps[i], ps[i + 1]]
            for x, y, z in triangle:
                data.extend((x, z, y, 32, 64, 1, 0, 0))
    return data


class MeshConversionTests(unittest.TestCase):
    def test_wall_attachment_does_not_turn_solid_furniture_into_flat_art(self):
        image = Image.new("RGBA", (128, 256), (190, 190, 190, 255))
        values = (0, 0, 128, 256, 0, 0, 128, 256)
        for owner, name, props in (
            (
                "HavenFall",
                "HavenFall-bathroom-01_10",
                {
                    "CustomName": "Toilet",
                    "GroupName": "ESHF_flower_ad",
                    "MoveType": "WallObject",
                    "attachedE": "",
                },
            ),
            (
                "Estate 39",
                "wall_cabinet",
                {"CustomName": "Cabinet", "MoveType": "WallObject"},
            ),
        ):
            self.assertIsNone(artwork_model(owner, name, props, values, image, {}))

    def test_rotating_a_two_piece_bathtub_does_not_add_internal_end_walls(self):
        image = Image.new("RGBA", (128, 256), (190, 190, 190, 255))
        totals = []
        for facing, cells in (("S", [(0, 0), (0, 1)]), ("E", [(0, 0), (1, 0)])):
            meshes = []
            for x, y in cells:
                props = {
                    "CustomName": "bathtub",
                    "Facing": facing,
                    "SpriteGridPos": f"{x},{y}",
                    "_GridCells": cells,
                }
                mesh, _ = furniture_model(
                    "Cathaya Valley 2.0 B42 version",
                    "tub",
                    props,
                    (0, 0, 128, 256, 0, 0, 128, 256),
                    image,
                    {},
                )
                meshes.append(mesh)
            totals.append(sum(m.triangles() for m in meshes))
        self.assertEqual(*totals)

    def test_clutter_visual_hull_merges_a_solid_volume_to_six_outer_sides(self):
        image = Image.new("RGBA", (512, 1024), (90, 75, 50, 255))
        mesh, _ = clutter_model(
            "UnofficialMappersCommunityTilePack",
            "clutter",
            {"CustomName": "Junkpile"},
            (0, 0, 512, 1024, -192, -384, 128, 256),
            image,
            {},
        )
        self.assertEqual(mesh.triangles(), 12)
        self.assertLessEqual(
            max(abs(p[i]) for ps, mat, uv in mesh.faces for p in ps for i in (0, 1)),
            0.5,
        )

    def test_repeated_whole_object_proxies_are_partitioned_without_extra_surface(self):
        source = Mesh()
        source.box(-0.4, 1.4, -0.3, 0.3, 0, 0.2, "bag")
        shifted = source.transformed(dx=-1)
        self.assertEqual(
            world_geometry_key(native(source), (0, 0)),
            world_geometry_key(native(shifted), (1, 0)),
        )

        def area(mesh):
            total = 0
            for ps, mat, uv in mesh.faces:
                for i in range(1, len(ps) - 1):
                    a = [ps[i][j] - ps[0][j] for j in range(3)]
                    b = [ps[i + 1][j] - ps[0][j] for j in range(3)]
                    cross = (
                        a[1] * b[2] - a[2] * b[1],
                        a[2] * b[0] - a[0] * b[2],
                        a[0] * b[1] - a[1] * b[0],
                    )
                    total += sum(x * x for x in cross) ** 0.5 / 2
            return total

        left = partition(
            source, {"SpriteGridPos": "0,0", "_GridCells": [(0, 0), (1, 0)]}
        )
        right = partition(
            shifted, {"SpriteGridPos": "1,0", "_GridCells": [(0, 0), (1, 0)]}
        )
        self.assertAlmostEqual(area(left) + area(right), area(source), places=6)
        self.assertLessEqual(max(p[0] for ps, mat, uv in left.faces for p in ps), 0.5)
        self.assertGreaterEqual(
            min(p[0] for ps, mat, uv in right.faces for p in ps), -0.5
        )

    def test_rotated_source_grids_have_the_same_furniture_footprint(self):
        south = [(x, y) for x in range(2) for y in range(3)]
        east = [(x, y) for x in range(3) for y in range(2)]
        layouts = []
        for facing, cells in (("S", south), ("E", east)):
            _, canonical = canonical_grid({"Facing": facing, "_GridCells": cells})
            lo_x = min(x for x, y in canonical)
            lo_y = min(y for x, y in canonical)
            layouts.append({(x - lo_x, y - lo_y) for x, y in canonical})
        self.assertEqual(layouts[0], layouts[1])

    def test_piano_sections_do_not_each_duplicate_the_complete_instrument(self):
        image = Image.new("RGBA", (128, 256), (60, 50, 40, 255))
        for facing, width, height in (("S", 2, 3), ("E", 3, 2)):
            cells = [(x, y) for x in range(width) for y in range(height)]
            for x, y in cells:
                props = {
                    "GroupName": "Piano",
                    "CustomName": "Black",
                    "Facing": facing,
                    "SpriteGridPos": f"{x},{y}",
                    "_GridCells": cells,
                }
                mesh, _ = piano_model(
                    "RaccoonCityB42",
                    "test_piano",
                    props,
                    (0, 0, 128, 256, 0, 0, 128, 256),
                    image,
                    {},
                )
                self.assertTrue(mesh.faces)
                self.assertLessEqual(
                    max(
                        abs(p[i])
                        for ps, mat, uv in mesh.faces
                        for p in ps
                        for i in (0, 1)
                    ),
                    0.56,
                )

    def test_disconnected_sign_panels_remain_visible_from_behind(self):
        source = Mesh()
        for bottom, top in ((0.3, 0), (-0.3, -0.05)):
            source.face(
                [(bottom, -0.4, 0), (bottom, 0.4, 0), (top, 0.4, 1), (top, -0.4, 1)],
                "sign",
            )
        image = Image.new("RGBA", (64, 128), (190, 70, 50, 255))
        converted, _ = mesh_from_native(
            native(source), "sign", (0, 0, 64, 128, 0, 0, 64, 128)
        )
        atlas = Atlas({"sign": image})
        for rear in (False, True):
            visible = sum(
                p != (33, 38, 45) for p in render(converted, atlas, rear).getdata()
            )
            self.assertGreater(visible, 1000)

    def test_closed_furniture_does_not_gain_duplicate_inner_faces(self):
        source = Mesh()
        source.box(-0.4, 0.4, -0.4, 0.4, 0, 1, "cabinet")
        converted, _ = mesh_from_native(
            native(source), "cabinet", (0, 0, 64, 128, 0, 0, 64, 128)
        )
        self.assertEqual(converted.triangles(), source.triangles())


if __name__ == "__main__":
    unittest.main()
