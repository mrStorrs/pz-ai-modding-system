"""Protect wheel contact and both inclined/vertical open axle bores."""

import math
import unittest
from raccoon_offroad_tire8 import pair
from test_raccoon_bathroom import first_surface


class LeaningWheelTests(unittest.TestCase):
    def test_wheels_touch_without_floating_or_interpenetrating(self):
        lower, upper = pair({})
        gaps = []
        for x, y, z in {p for ps, _, _ in upper.faces for p in ps if p[2] < 0.5}:
            try:
                floor = 3 - first_surface(lower, (x, y, 3), (0, 0, -1))
            except AssertionError:
                continue
            gaps.append(z - floor)
        self.assertGreater(min(gaps), -0.005)
        self.assertLess(min(gaps), 0.01)
        self.assertAlmostEqual(min(p[2] for ps, _, _ in lower.faces for p in ps), 0)

    def test_both_wheel_axes_stay_open(self):
        lower, upper = pair({})
        axis = (
            0,
            -0.5,
            math.cos(math.radians(30)),
        )
        for mesh, center, direction in (
            (lower, (-0.025, 0.025, 0.136), (0, 0, 1)),
            (upper, (0.12, -0.20, 0.5015), axis),
        ):
            origin = tuple(center[i] + 3 * direction[i] for i in range(3))
            with self.assertRaises(AssertionError):
                first_surface(mesh, origin, tuple(-v for v in direction))


if __name__ == "__main__":
    unittest.main()
