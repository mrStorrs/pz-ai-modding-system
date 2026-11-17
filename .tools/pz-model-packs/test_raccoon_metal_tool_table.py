"""Protect open workspace, drill orientation and outward motor casing."""

import unittest
from PIL import Image
from model_geometry import Mesh
from raccoon_metal_tool_table import make
from test_raccoon_bathroom import first_surface


def pieces(facing):
    image = Image.new("RGBA", (128, 256), (80, 110, 80, 255))
    values = [0, 0, 128, 256, 0, 0, 128, 256]
    art = {f"shisan_furniture_3_{i}": (values, image) for i in (40, 41)}
    result = []
    for cell, index in enumerate((40, 41) if facing == "S" else (42, 43)):
        props = {
            "Facing": facing,
            "SpriteGridPos": f"{cell},0" if facing == "S" else f"0,{1-cell}",
        }
        result.append(
            make(
                "RaccoonCityB42",
                f"shisan_furniture_3_{index}",
                props,
                values,
                image,
                {},
                art,
            )[0]
        )
    return result


class ToolTableTests(unittest.TestCase):
    def test_knee_bay_stays_open(self):
        whole = Mesh()
        for cell, m in enumerate(pieces("S")):
            whole.add(m.transformed(dx=cell))
        with self.assertRaises(AssertionError):
            first_surface(whole, (0.6, 2, 0.4), (0, -1, 0))
        self.assertAlmostEqual(min(p[2] for ps, k, u in whole.faces for p in ps), 0)

    def test_motor_stays_in_source_first_cell_in_both_facings(self):
        for facing in ("S", "E"):
            a, b = pieces(facing)
            self.assertTrue(any(k.endswith("motor_cover") for ps, k, u in a.faces))
            self.assertFalse(any(k.endswith("motor_cover") for ps, k, u in b.faces))

    def test_convex_motor_cover_faces_point_outward(self):
        m = pieces("S")[0]
        faces = [ps for ps, k, u in m.faces if k.endswith("motor_cover")]
        pts = [p for ps in faces for p in ps]
        center = [
            (min(p[i] for p in pts) + max(p[i] for p in pts)) / 2 for i in range(3)
        ]
        for ps in faces:
            a = [ps[1][i] - ps[0][i] for i in range(3)]
            b = [ps[2][i] - ps[0][i] for i in range(3)]
            normal = [
                a[(i + 1) % 3] * b[(i + 2) % 3] - a[(i + 2) % 3] * b[(i + 1) % 3]
                for i in range(3)
            ]
            offset = [sum(p[i] for p in ps) / len(ps) - center[i] for i in range(3)]
            self.assertGreater(sum(x * y for x, y in zip(normal, offset)), 0)


if __name__ == "__main__":
    unittest.main()
