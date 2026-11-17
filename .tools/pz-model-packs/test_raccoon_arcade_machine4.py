"""Motorcycle cabinet walls point outward and the round tire rests on its treads."""

import unittest
from collections import Counter
from model_geometry import Mesh
from raccoon_arcade_machine4 import cabinet_shell, make, NAMES
from PIL import Image


class MotorcycleArcadeTests(unittest.TestCase):
    def test_cabinet_shell_is_closed_and_outward(self):
        mesh = Mesh()
        cabinet_shell(mesh)
        edges = Counter()
        directed = Counter()
        volume = 0
        for ps, _, _ in mesh.faces:
            for i in range(1, len(ps) - 1):
                a, b, c = ps[0], ps[i], ps[i + 1]
                volume += (
                    sum(
                        a[j]
                        * (
                            b[(j + 1) % 3] * c[(j + 2) % 3]
                            - b[(j + 2) % 3] * c[(j + 1) % 3]
                        )
                        for j in range(3)
                    )
                    / 6
                )
                for p, q in ((a, b), (b, c), (c, a)):
                    p = tuple(round(v, 9) for v in p)
                    q = tuple(round(v, 9) for v in q)
                    edges[tuple(sorted((p, q)))] += 1
                    directed[(p, q)] += 1
        self.assertTrue(all(n == 2 for n in edges.values()))
        self.assertTrue(all(n == directed[(q, p)] for (p, q), n in directed.items()))
        self.assertGreater(volume, 0)

    def test_simulator_tire_stays_round_and_grounded_on_its_treads(self):
        source = {
            name: (
                [0, 0, 128, 256, 0, 0, 128, 256],
                Image.new("RGBA", (128, 256), (150, 155, 160, 255)),
            )
            for name in NAMES
        }
        name = "shisan_furniture_5_97"
        values, image = source[name]
        mesh, _ = make(
            "RaccoonCityB42",
            name,
            {"Facing": "S", "SpriteGridPos": "1,0"},
            values,
            image,
            {},
            source,
        )
        tire = [
            p
            for points, material, _ in mesh.faces
            if material == "arcade_machine4_rubber"
            for p in points
        ]
        width = max(p[0] for p in tire) - min(p[0] for p in tire)
        height = max(p[2] for p in tire) - min(p[2] for p in tire)
        self.assertAlmostEqual(width, height)
        axle_x = (max(p[0] for p in tire) + min(p[0] for p in tire)) / 2
        tread = [
            p
            for points, material, _ in mesh.faces
            if material == "arcade_machine4_dark"
            for p in points
            if abs(p[0] - axle_x) < width * 0.04
        ]
        self.assertTrue(tread)
        self.assertAlmostEqual(min(p[2] for p in tread), 0)


if __name__ == "__main__":
    unittest.main()
