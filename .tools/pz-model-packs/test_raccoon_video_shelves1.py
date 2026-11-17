"""Protect shelf openings and exclusive ownership of split display surfaces."""

import math
import unittest
from unittest.mock import patch
from PIL import Image
from model_geometry import Mesh
from raccoon_video_shelves1 import whole
from begonia_furniture import orient
from test_raccoon_bathroom import triangles, cross, dot, first_surface


def geometry():
    images = {"wood": Image.new("RGBA", (8, 8), (128, 75, 40, 255))}
    with patch("raccoon_video_shelves1.textures", return_value=("wood", "top")):
        return whole(images, {})


def area(mesh):
    return sum(
        math.sqrt(dot(n, n)) / 2
        for a, b, c in triangles(mesh)
        for n in [
            cross(
                tuple(b[i] - a[i] for i in range(3)),
                tuple(c[i] - a[i] for i in range(3)),
            )
        ]
    )


class MediaDisplayTests(unittest.TestCase):
    def test_split_facings_keep_every_surface_once(self):
        source = geometry()
        for facing, cells in [
            ("S", [(0, 0), (1, 0)]),
            ("E", [(0, 0), (0, 1)]),
            ("N", [(0, 0), (1, 0)]),
            ("W", [(0, 0), (0, 1)]),
        ]:
            assembled = Mesh()
            for gx, gy in cells:
                props = dict(
                    Facing=facing, SpriteGridPos=f"{gx},{gy}", _GridCells=cells
                )
                assembled.add(orient(source, props).transformed(dx=gx, dy=gy))
            self.assertAlmostEqual(area(assembled), area(source), places=6)
            keys = [
                tuple(sorted(tuple(round(v, 7) for v in p) for p in tri))
                for tri in triangles(assembled)
            ]
            self.assertEqual(len(keys), len(set(keys)))

    def test_all_seven_bays_are_recessed_above_real_decks(self):
        source = geometry()
        for j in range(7):
            z = 0.48 + j * 0.23 + 0.10
            front = 3 - first_surface(source, (0, 3, z), (0, -1, 0))
            self.assertLess(front, 0.27 - 0.05)
            deck = 0.48 + j * 0.23 + 0.025
            # Start inside each opening so upper shelves cannot mask a missing deck.
            from raccoon_video_shelves1 import front as outline

            top = deck + 0.06
            hit = top - first_surface(
                source, (0, outline(deck) - 0.04, top), (0, 0, -1)
            )
            self.assertAlmostEqual(hit, deck, places=6)
