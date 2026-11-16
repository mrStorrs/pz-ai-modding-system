"""Protect single ownership of faces that lie exactly on cell boundaries."""

import unittest
from model_geometry import Mesh
from mesh_clip import partition
from test_raccoon_bedroom import area


def sections(mesh, cells):
    return [
        partition(
            mesh.transformed(dx=-x, dy=-y),
            {"SpriteGridPos": f"{x},{y}", "_GridCells": cells},
        )
        for x, y in cells
    ]


class MeshClipTests(unittest.TestCase):
    def test_shared_axis_and_diagonal_faces_have_one_owner(self):
        cases = [
            (
                [(0.5, -0.2, 0), (0.5, 0.2, 0), (0.5, 0.2, 1), (0.5, -0.2, 1)],
                ((0, 0), (1, 0)),
            ),
            (
                [(-0.2, 0.5, 0), (0.2, 0.5, 0), (0.2, 0.5, 1), (-0.2, 0.5, 1)],
                ((0, 0), (0, 1)),
            ),
            (
                [(0.25, 0.75, 0), (0.75, 0.25, 0), (0.75, 0.25, 1), (0.25, 0.75, 1)],
                ((0, 0), (1, 1)),
            ),
        ]
        for points, cells in cases:
            mesh = Mesh()
            mesh.face(points, "wood")
            parts = sections(mesh, cells)
            self.assertEqual([len(m.faces) for m in parts], [1, 0])
            self.assertAlmostEqual(sum(area(m) for m in parts), area(mesh))

    def test_nearby_faces_are_not_lost_to_a_boundary_tolerance(self):
        for x in (0.5 - 1e-6, 0.5 + 1e-6):
            mesh = Mesh()
            mesh.face([(x, -0.2, 0), (x, 0.2, 0), (x, 0.2, 1), (x, -0.2, 1)], "wood")
            parts = sections(mesh, ((0, 0), (1, 0)))
            self.assertEqual(sum(len(m.faces) for m in parts), 1)
            self.assertAlmostEqual(sum(area(m) for m in parts), area(mesh))

    def test_crossing_surfaces_keep_their_area_and_shared_texture_coordinates(self):
        mesh = Mesh()
        mesh.face(
            [
                (-0.25, -0.2, 0.7),
                (1.25, -0.2, 0.7),
                (1.25, 0.2, 0.7),
                (-0.25, 0.2, 0.7),
            ],
            "wood",
            [(0, 0), (1, 0), (1, 1), (0, 1)],
        )
        parts = sections(mesh, ((0, 0), (1, 0)))
        self.assertAlmostEqual(sum(area(m) for m in parts), area(mesh))
        for index, part in enumerate(parts):
            edge = [
                u
                for ps, mat, uv in part.faces
                for p, u in zip(ps, uv)
                if abs(p[0] + index - 0.5) < 1e-8
            ]
            self.assertTrue(edge)
            self.assertTrue(all(abs(u[0] - 0.5) < 1e-8 for u in edge))


if __name__ == "__main__":
    unittest.main()
