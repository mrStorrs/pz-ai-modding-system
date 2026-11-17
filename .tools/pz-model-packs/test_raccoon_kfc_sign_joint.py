"""The two sign families must remain one continuous six-cell physical fascia."""

from collections import Counter, defaultdict
import unittest

from PIL import Image

import raccoon_kfc_sign1 as sign1
import raccoon_kfc_sign2 as sign2


def point_key(point):
    return tuple(round(v, 6) for v in point)


class SignJointTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        art = {
            f"shisan_kfc_{i}": (
                (0, 0, 128, 256, 0, 0, 128, 256),
                Image.new("RGBA", (128, 256), (160, 8, 7, 255)),
            )
            for i in range(6)
        }
        cls.faces = []
        cls.normal_maps = [defaultdict(set), defaultdict(set)]
        images = {}
        for i in range(6):
            family = 0 if i < 3 else 1
            module = sign1 if family == 0 else sign2
            gy = 2 - i if family == 0 else 5 - i
            name = f"shisan_kfc_{i}"
            mesh, _ = module.make(
                "RaccoonCityB42",
                name,
                {"SpriteGridPos": f"0,{gy}"},
                *art[name],
                images,
                art,
            )
            mesh = mesh.transformed(dy=gy + (3 if family == 0 else 0))
            for j, (points, _, _) in enumerate(mesh.faces):
                cls.faces.append([point_key(p) for p in points])
                for p, normal in zip(points, mesh.face_normals[j]):
                    cls.normal_maps[family][point_key(p)].add(
                        tuple(round(v, 7) for v in normal)
                    )

    def test_combined_geometry_is_one_closed_component_without_duplicate_caps(self):
        edges = Counter()
        directed = Counter()
        faces = Counter()
        neighbors = defaultdict(set)
        for points in self.faces:
            faces[tuple(sorted(points))] += 1
            for a, b in zip(points, points[1:] + points[:1]):
                edges[tuple(sorted((a, b)))] += 1
                directed[a, b] += 1
                neighbors[a].add(b)
                neighbors[b].add(a)
        self.assertEqual(set(edges.values()), {2})
        self.assertEqual(set(faces.values()), {1})
        self.assertTrue(all(n == directed[b, a] for (a, b), n in directed.items()))
        pending = [next(iter(neighbors))]
        reached = set(pending)
        while pending:
            for neighbor in neighbors[pending.pop()] - reached:
                reached.add(neighbor)
                pending.append(neighbor)
        self.assertEqual(reached, set(neighbors))

    def test_both_families_share_identical_surface_normals_at_the_join(self):
        left, right = self.normal_maps
        shared = left.keys() & right.keys()
        self.assertTrue(shared)
        self.assertTrue(all(left[p] == right[p] for p in shared))


if __name__ == "__main__":
    unittest.main()
