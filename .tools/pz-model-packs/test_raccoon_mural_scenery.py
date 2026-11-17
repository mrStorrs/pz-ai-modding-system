"""Wall attachment and source projection must agree in centered tile coordinates."""

import unittest

from PIL import Image

from raccoon_mural_scenery import make


class MuralPlacementTests(unittest.TestCase):
    def mesh(self, suffix):
        image = Image.new("RGBA", (128, 256), (120, 100, 80, 255))
        return make(
            "RaccoonCityB42",
            f"shisan_livingroom_{suffix}",
            {"Facing": "S" if suffix == 48 else "E"},
            (0, 0, 128, 256, 0, 0, 128, 256),
            image,
            {},
        )[0]

    def test_frames_reach_original_wall_without_crossing_it(self):
        for suffix, axis in ((48, 1), (49, 0)):
            with self.subTest(suffix=suffix):
                points = [p for ps, _, _ in self.mesh(suffix).faces for p in ps]
                self.assertAlmostEqual(min(p[axis] for p in points), -0.497, places=5)
                self.assertLess(max(p[axis] for p in points), -0.45)
                self.assertGreater(min(p[1 - axis] for p in points), -0.51)
                self.assertLess(max(p[1 - axis] for p in points), 0.51)

    def test_wall_depth_preserves_original_art_height_and_bounds(self):
        for suffix, expected in (
            (48, (65.616, 42.328, 124.960, 111.520)),
            (49, (3.634, 41.821, 62.398, 110.723)),
        ):
            with self.subTest(suffix=suffix):
                points = [p for ps, _, _ in self.mesh(suffix).faces for p in ps]
                projected = [
                    (64 + 64 * (x - y), 224 + 32 * (x + y) - 78.383666 * z)
                    for x, y, z in points
                ]
                actual = (
                    min(p[0] for p in projected),
                    min(p[1] for p in projected),
                    max(p[0] for p in projected),
                    max(p[1] for p in projected),
                )
                for got, target in zip(actual, expected):
                    self.assertLess(abs(got - target), 1.25)


if __name__ == "__main__":
    unittest.main()
