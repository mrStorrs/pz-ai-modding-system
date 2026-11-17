"""Protect both genuinely empty extended drawer interiors."""

import unittest
from PIL import Image
from raccoon_metal_tool_box1 import make
from test_raccoon_bathroom import first_surface


class ToolDrawerTests(unittest.TestCase):
    def test_both_trays_are_open_above_their_floors(self):
        values = [0, 0, 92, 135, 24, 112, 128, 256]
        image = Image.new("RGBA", (128, 256), (150, 25, 25, 255))
        art = {"shisan_furniture_4_8": ([0, 0, 128, 256, 0, 0, 128, 256], image)}
        m, _ = make(
            "RaccoonCityB42",
            "shisan_furniture_4_8",
            {"Facing": "S"},
            values,
            Image.new("RGBA", (92, 135), (150, 25, 25, 255)),
            {},
            art,
        )
        floors = []
        for ps, k, _ in m.faces:
            if (
                k != "metal_tool_box1_drawer_inside"
                or len({round(p[2], 7) for p in ps}) != 1
            ):
                continue
            a, b, c = ps[:3]
            if (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) > 0:
                floors.append(ps)
        floors.sort(key=lambda ps: ps[0][2])
        self.assertEqual(len(floors), 6)
        for ps in floors[2:4]:
            x = sum(p[0] for p in ps) / len(ps)
            y = max(p[1] for p in ps) - 0.01
            z = 3 - first_surface(m, (x, y, 3), (0, 0, -1))
            self.assertAlmostEqual(z, ps[0][2])
        self.assertAlmostEqual(min(p[2] for ps, _, _ in m.faces for p in ps), 0)


if __name__ == "__main__":
    unittest.main()
