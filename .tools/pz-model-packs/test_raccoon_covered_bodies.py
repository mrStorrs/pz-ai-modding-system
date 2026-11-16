"""Protect full assemblies, actual draping, gathered ends and authored E poses."""

import unittest
from PIL import Image
from raccoon_covered_bodies import make, photograph
from model_geometry import Mesh
from test_raccoon_bedroom import area
from test_raccoon_bathroom import first_surface


def build(index, **props):
    values = [0, 0, 128, 256, 0, 0, 128, 256]
    image = Image.new("RGBA", (128, 256), (170, 165, 145, 255))
    art = {f"shisan_furnace_{i}": (values, image) for i in range(56, 64)}
    return make(
        "RaccoonCityB42",
        f"shisan_furnace_{index}",
        props,
        values,
        image,
        {},
        source_art=art,
    )[0]


class CoveredBodiesTests(unittest.TestCase):
    def test_texture_crop_keeps_source_pixels_aligned_with_the_world_surface(self):
        source = Image.new("RGBA", (512, 384))
        for y in range(190, 239):
            for x in range(168, 209):
                source.putpixel((x, y), (x % 256, y, 0, 255))
        mesh = Mesh()
        mesh.face(
            [(-0.1, 0.1, 0.1), (-0.1, 0.1, 0.3), (0.1, 0.1, 0.3), (0.1, 0.1, 0.1)],
            "linen",
        )
        images = {}
        photograph(mesh, source, images, "reference", (190, 180, 160))
        points, key, uv = mesh.faces[0]
        self.assertEqual(key, "reference_opaque")
        texture = images[key]
        self.assertLess(texture.width, source.width / 2)
        self.assertLess(texture.height, source.height / 2)
        for (x, y, z), (u, v) in zip(points, uv):
            color = texture.getpixel((int(u * texture.width), int(v * texture.height)))
            self.assertAlmostEqual(color[0], int(64 * (x - y) + 192) % 256, delta=1)
            self.assertAlmostEqual(
                color[1], int(224 + 32 * (x + y) - 78.383666 * z), delta=1
            )

    def test_two_cells_preserve_each_complete_surface_once(self):
        for index in (56, 60):
            for facing, cells in (("S", ((0, 0), (1, 0))), ("E", ((0, 0), (0, 1)))):
                whole = build(index, Facing=facing)
                pieces = [
                    build(
                        index, Facing=facing, SpriteGridPos=f"{x},{y}", _GridCells=cells
                    )
                    for x, y in cells
                ]
                self.assertAlmostEqual(
                    sum(area(m) for m in pieces), area(whole), delta=0.0001
                )
                self.assertEqual(min(p[2] for ps, m, u in whole.faces for p in ps), 0)

    def test_cloth_covers_a_raised_head_and_keeps_a_rectangular_foot_drape(self):
        mesh = build(56, Facing="S")
        head = 1 - first_surface(mesh, (-0.18, 0, 1), (0, 0, -1))
        foot = 1 - first_surface(mesh, (1.27, 0, 1), (0, 0, -1))
        self.assertGreater(head, foot + 0.12)
        self.assertGreater(1 - first_surface(mesh, (1.40, 0.26, 1), (0, 0, -1)), 0.07)

    def test_gathered_wrap_does_not_end_in_an_opaque_disc(self):
        mesh = build(60, Facing="S")
        self.assertGreater(-2 + first_surface(mesh, (-2, 0.14, 0.15), (1, 0, 0)), 0.3)
        neck = 1 - first_surface(mesh, (-0.33, 0, 1), (0, 0, -1))
        torso = 1 - first_surface(mesh, (1.10, 0, 1), (0, 0, -1))
        self.assertGreater(torso, neck + 0.10)

    def test_e_art_keeps_the_cloth_head_in_the_first_source_cell(self):
        mesh = build(59, Facing="E")
        head = 1 - first_surface(mesh, (0, -0.18, 1), (0, 0, -1))
        foot = 1 - first_surface(mesh, (0, 1.27, 1), (0, 0, -1))
        self.assertGreater(head, foot + 0.12)


if __name__ == "__main__":
    unittest.main()
