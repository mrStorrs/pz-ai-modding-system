"""Keep the sculpture closed, outward and supported by its intended feet."""

import unittest
from collections import Counter
from raccoon_knight_sculpture import sculpture


class EquestrianSculptureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = sculpture()

    def test_adapted_mesh_has_no_open_or_unpaired_edges(self):
        vertices = self.data["vertices"]
        edges = Counter()
        directed = Counter()
        volume = 0
        for tri in self.data["faces"]:
            a, b, c = (vertices[i] for i in tri)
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
            for x, y in zip(tri, (tri[1], tri[2], tri[0])):
                edges[tuple(sorted((x, y)))] += 1
                directed[x, y] += 1
        self.assertTrue(all(n in (2, 4) for n in edges.values()))
        self.assertTrue(all(n == directed[y, x] for (x, y), n in directed.items()))
        self.assertGreater(volume, 0)

    def test_two_soles_touch_the_plinth_while_the_tail_stays_clear(self):
        used = {i for tri in self.data["faces"] for i in tri}
        vertices = [self.data["vertices"][i] for i in used]
        feet = [p for p in vertices if p[2] < 0.1505]
        self.assertTrue(any(x < 0.8 for x, y, z in feet))
        self.assertTrue(any(x > 0.8 for x, y, z in feet))
        for x, y, z in feet:
            self.assertTrue(-0.46 < x < 2.48 and -0.44 < y < 0.44 and 0.148 < z < 0.151)
        self.assertGreater(min(z for x, y, z in vertices if x < -0.05), 0.30)
