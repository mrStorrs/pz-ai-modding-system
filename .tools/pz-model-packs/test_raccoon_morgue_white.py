"""Keep the draped sheet closed and the source grid interpretation render-only."""

import unittest
from collections import Counter
from model_geometry import Mesh
from raccoon_morgue_white import covered
from inspected_labels import apply


class CoveredTrolleyTests(unittest.TestCase):
    def test_sheet_is_closed_and_outward(self):
        square = Mesh()
        covered(square, "linen")
        mesh = square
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

    def test_grid_correction_cannot_mutate_source_properties_or_other_sprites(self):
        source = {"Facing": "E", "SpriteGridPos": "0,1"}
        self.assertEqual(
            apply("RaccoonCityB42", "shisan_furniture_4_87", source)["SpriteGridPos"],
            "0,0",
        )
        self.assertEqual(source["SpriteGridPos"], "0,1")
        self.assertIs(apply("RaccoonCityB42", "shisan_furniture_4_86", source), source)
        self.assertIs(apply("OtherOwner", "shisan_furniture_4_87", source), source)


if __name__ == "__main__":
    unittest.main()
