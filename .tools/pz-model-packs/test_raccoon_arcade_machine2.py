"""Flight-cabinet entry stays open and both observed livery sides survive export."""

import unittest
from PIL import Image
from test_raccoon_bathroom import first_surface
from raccoon_arcade_machine2 import whole, make, NAMES, PREFIX


class FlightArcadeTests(unittest.TestCase):
    def test_footwell_ray_reaches_actual_inner_back(self):
        mesh = whole("metal", "dark", "paint", "red", "seat", "badge")
        self.assertAlmostEqual(first_surface(mesh, (0.30, 0.28, 0.4), (-1, 0, 0)), 0.71)

    def test_each_monitor_facing_retains_both_observed_body_sides(self):
        source = {
            name: (
                [0, 0, 128, 256, 0, 0, 128, 256],
                Image.new("RGBA", (128, 256), (150, 155, 160, 255)),
            )
            for name in NAMES
        }
        images = {}
        for name, facing in (
            ("shisan_furniture_5_88", "S"),
            ("shisan_furniture_5_91", "E"),
        ):
            values, image = source[name]
            mesh, _ = make(
                "RaccoonCityB42",
                name,
                {"Facing": facing, "SpriteGridPos": "0,0"},
                values,
                image,
                images,
                source,
            )
            self.assertTrue(
                {PREFIX + "whole_S", PREFIX + "whole_E"}.issubset(
                    {key for _, key, _ in mesh.faces}
                )
            )


if __name__ == "__main__":
    unittest.main()
