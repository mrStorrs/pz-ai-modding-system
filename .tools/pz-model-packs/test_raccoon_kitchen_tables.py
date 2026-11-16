"""Protect whole-table partitioning, open loop supports and stable cloth artwork."""

import unittest
from PIL import Image
from raccoon_kitchen_tables import make, cloth_reference
from test_raccoon_bedroom import area
from test_raccoon_bathroom import first_surface


def source_art():
    values = [0, 0, 128, 256, 0, 0, 128, 256]
    image = Image.new("RGBA", (128, 256))
    for y in range(256):
        for x in range(128):
            image.putpixel(
                (x, y), (180 + x % 60, 180 + y % 60, 180 + (x + y) % 60, 255)
            )
    return {f"shisan_kitchen_{i}": (values, image) for i in (0, 1, 16, 17)}


def build(index, **props):
    return make(
        "RaccoonCityB42",
        f"shisan_kitchen_{index}",
        props,
        [],
        None,
        {},
        source_art=source_art(),
    )[0]


class KitchenTableTests(unittest.TestCase):
    def test_grid_sections_retain_each_table_surface_once_in_both_facings(self):
        for index in (0, 16):
            total = area(build(index, Facing="S"))
            for facing, cells in (("S", ((0, 0), (1, 0))), ("E", ((0, 1), (0, 0)))):
                parts = [
                    build(
                        index, Facing=facing, SpriteGridPos=f"{x},{y}", _GridCells=cells
                    )
                    for x, y in cells
                ]
                self.assertAlmostEqual(sum(area(m) for m in parts), total, delta=0.0001)

    def test_marble_support_is_a_floor_contacting_open_loop(self):
        mesh = build(0, Facing="S")
        self.assertAlmostEqual(
            -1 + first_surface(mesh, (-0.27, 0, -1), (0, 0, 1)), 0, delta=0.0001
        )
        with self.assertRaises(AssertionError):
            first_surface(mesh, (-2, 0, 0.4), (1, 0, 0))
        self.assertAlmostEqual(2 - first_surface(mesh, (0.5, 0, 2), (0, 0, -1)), 0.81)

    def test_printed_cloth_covers_a_solid_table_with_grounded_legs(self):
        mesh = build(16, Facing="S")
        self.assertAlmostEqual(min(p[2] for ps, mat, uv in mesh.faces for p in ps), 0)
        self.assertAlmostEqual(-1 + first_surface(mesh, (0.5, 0, -1), (0, 0, 1)), 0.625)

    def test_repeated_variant_builds_do_not_resample_and_blur_the_shared_print(self):
        images = {}
        art = source_art()
        key, full, white, green = cloth_reference(images, art)
        before = images[key].tobytes()
        for i in range(4):
            other, again, w, g = cloth_reference(images, art)
            self.assertIs(again, full)
            self.assertEqual(images[key].tobytes(), before)


if __name__ == "__main__":
    unittest.main()
