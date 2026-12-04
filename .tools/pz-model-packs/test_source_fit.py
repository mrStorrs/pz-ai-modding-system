"""Projection, rasterization and scoring checks for source_fit."""

import unittest

import numpy as np
from PIL import Image

from model_geometry import Mesh
import source_fit as sf

VALUES = [0, 0, 128, 256, 0, 0, 128, 256]


def _box_mesh():
    m = Mesh()
    m.box(-0.2, 0.2, -0.2, 0.2, 0, 0.5, "box")
    return m


class SourceFitTests(unittest.TestCase):
    def test_projection_anchors(self):
        assert sf.project((0, 0, 0)) == (64, 224)
        assert sf.project((0.5, 0.5, 0)) == (64, 256)
        assert sf.project((0.5, -0.5, 0)) == (128, 224)
        x, y = sf.project((0, 0, 1))
        assert x == 64 and abs(y - (224 - sf.K)) < 1e-9


    def test_self_render_scores_perfectly(self):
        mesh = _box_mesh()
        sil, _ = sf.render(mesh, VALUES)
        rgba = np.zeros((256, 128, 4), np.uint8)
        rgba[sil] = (200, 200, 200, 255)
        image = Image.fromarray(rgba)
        result = sf.score(mesh, VALUES, image)
        assert result["silhouette_iou"] == 1.0 and result["fit"] == 1.0


    def test_tolerance_forgives_one_pixel_but_not_missing_parts(self):
        sil, _ = sf.render(_box_mesh(), VALUES)
        shifted = np.roll(sil, 1, axis=1)
        assert sf.tolerant_fit(shifted, sil) == 1.0
        assert sf.iou(shifted, sil) < 1.0
        half = sil.copy()
        half[: half.shape[0] * 7 // 8] = False
        assert sf.tolerant_fit(half, sil) < 0.8


    def test_nearer_face_wins_depth(self):
        near, far = Mesh(), Mesh()
        near.box(0.1, 0.3, 0.1, 0.3, 0, 0.2, "near")
        far.box(-0.3, -0.1, -0.3, -0.1, 0, 0.6, "far")
        near.add(far)
        _, lab = sf.render(near, VALUES, lambda m: 1 if m == "near" else 2)
        x, y = sf.project((0.2, 0.3, 0.1))
        assert lab[int(y) - 1, int(x)] == 1


if __name__ == "__main__":
    unittest.main()
