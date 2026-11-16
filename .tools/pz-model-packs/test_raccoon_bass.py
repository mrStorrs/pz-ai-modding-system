"""Protect source-facing bass poses and floor placement."""

import unittest
from raccoon_bass import make


class BassPoseTests(unittest.TestCase):
    def test_reference_lean_is_opposite_in_the_two_supplied_views(self):
        for facing, index, sign in (("S", 32, 1), ("E", 33, -1)):
            mesh = make(
                "RaccoonCityB42",
                f"shisan_bedroom_{index}",
                {"Facing": facing},
                [],
                None,
                {},
            )[0]
            points = [p for ps, mat, uv in mesh.faces for p in ps]
            head = [x - y for x, y, z in points if z > 1.9]
            body = [x - y for x, y, z in points if z < 0.25]
            self.assertGreater(
                sign * (sum(head) / len(head) - sum(body) / len(body)), 0.10
            )
            self.assertAlmostEqual(min(p[2] for p in points), 0)


if __name__ == "__main__":
    unittest.main()
