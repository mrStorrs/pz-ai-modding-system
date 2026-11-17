"""The reduced anatomical body remains one closed outward surface."""

import unittest
from collections import Counter
from PIL import Image
from raccoon_sculpture_knight2 import unified_body, stone_wear, opaque_source


class CavalryBodyTests(unittest.TestCase):
    def test_surface_wear_is_opaque_without_changing_source_mask(self):
        image = Image.new("RGBA", (8, 8), (225, 220, 210, 255))
        image.putpixel((3, 3), (0, 0, 0, 0))
        original = image.tobytes()
        result = stone_wear(image)
        self.assertEqual(result.getchannel("A").getextrema(), (255, 255))
        self.assertFalse(opaque_source([0, 0, 8, 8, 0, 0], image, (3, 3)))
        self.assertTrue(opaque_source([0, 0, 8, 8, 0, 0], image, (2, 2)))
        self.assertEqual(image.tobytes(), original)

    def test_reduced_body_is_closed_connected_and_outward(self):
        data = unified_body()
        self.assertLessEqual(len(data["faces"]), 2000)
        vertices = data["vertices"]
        edges = Counter()
        neighbours = {i: set() for i in range(len(vertices))}
        volume = 0
        for face in data["faces"]:
            a, b, c = [vertices[i] for i in face]
            u = [b[j] - a[j] for j in range(3)]
            v = [c[j] - a[j] for j in range(3)]
            cross = [
                u[(j + 1) % 3] * v[(j + 2) % 3] - u[(j + 2) % 3] * v[(j + 1) % 3]
                for j in range(3)
            ]
            self.assertGreater(sum(n * n for n in cross), 1e-20)
            volume += sum(a[j] * cross[j] for j in range(3)) / 6
            for p, q in zip(face, face[1:] + face[:1]):
                edges[p, q] += 1
                neighbours[p].add(q)
                neighbours[q].add(p)
        self.assertTrue(all(n == 1 and edges[q, p] == 1 for (p, q), n in edges.items()))
        self.assertGreater(volume, 0)
        seen = set()
        stack = [0]
        while stack:
            i = stack.pop()
            if i in seen:
                continue
            seen.add(i)
            stack.extend(neighbours[i] - seen)
        self.assertEqual(len(seen), len(vertices))


if __name__ == "__main__":
    unittest.main()
