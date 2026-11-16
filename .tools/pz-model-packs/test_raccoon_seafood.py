"""Protect open water surfaces, distinct stepped levels and reference-variant drift."""

import unittest
from PIL import Image
from raccoon_seafood import make
from test_raccoon_bathroom import first_surface


def art():
    values = [0, 0, 128, 256, 0, 0, 128, 256]
    image = Image.new("RGBA", (128, 256), (180, 190, 200, 255))
    return {f"shisan_kitchen_{i}": (values, image) for i in (36, 37, 48, 49, 52, 53)}


def build(index, facing="S"):
    source = art()
    values, image = source[f"shisan_kitchen_{index}"]
    return make(
        "RaccoonCityB42",
        f"shisan_kitchen_{index}",
        {"Facing": facing},
        values,
        image,
        {},
        source_art=source,
    )[0]


class SeafoodTests(unittest.TestCase):
    def test_stepped_case_ground_corner_matches_the_two_source_origins(self):
        for index, facing, expected_x in ((36, "S", 76.8), (37, "E", 51.2)):
            mesh = build(index, facing)
            floor = [p for ps, mat, uv in mesh.faces for p in ps if abs(p[2]) < 1e-7]
            x, y, z = max(floor, key=lambda p: p[0] + p[1])
            self.assertAlmostEqual(64 * (x - y) + 64, expected_x)
            self.assertAlmostEqual(224 + 32 * (x + y), 246.4)

    def test_glass_is_low_alpha_instead_of_a_painted_source_background(self):
        source = art()
        values, image = source["shisan_kitchen_48"]
        images = {}
        make(
            "RaccoonCityB42",
            "shisan_kitchen_48",
            {"Facing": "S"},
            values,
            image,
            images,
            source_art=source,
        )
        self.assertEqual(
            images["raccoon_seafood_clear_glass"].getchannel("A").getextrema(), (64, 64)
        )

    def test_blue_case_has_a_lower_water_surface_inside_an_open_glass_frame(self):
        mesh = build(48)
        self.assertAlmostEqual(2 - first_surface(mesh, (0, 0, 2), (0, 0, -1)), 0.71)
        self.assertAlmostEqual(min(p[2] for ps, mat, uv in mesh.faces for p in ps), 0)

    def test_stepped_case_keeps_the_front_pool_ledge_and_red_cap_separate(self):
        mesh = build(36)
        for y, height in ((0.1, 0.40), (-0.30, 0.73), (-0.47, 1.08)):
            self.assertAlmostEqual(
                2 - first_surface(mesh, (-0.1, y, 2), (0, 0, -1)), height
            )
        self.assertAlmostEqual(min(p[2] for ps, mat, uv in mesh.faces for p in ps), 0)

    def test_showcase3_cannot_silently_reuse_changed_source_art(self):
        source = art()
        values, image = source["shisan_kitchen_52"]
        changed = image.copy()
        changed.putpixel((40, 40), (255, 0, 0, 255))
        with self.assertRaisesRegex(ValueError, "artwork differs"):
            make(
                "RaccoonCityB42",
                "shisan_kitchen_52",
                {"Facing": "S"},
                values,
                changed,
                {},
                source_art=source,
            )


if __name__ == "__main__":
    unittest.main()
