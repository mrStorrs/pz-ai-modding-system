import unittest

from compare_furniture import source_painter_order


class SourcePainterOrderTests(unittest.TestCase):
    def test_grid_depth_controls_overlapping_source_art(self):
        sprites = {
            "bar_40": {"properties": {"SpriteGridPos": "0,1"}},
            "bar_41": {"properties": {"SpriteGridPos": "0,0"}},
            "bar_42": {"properties": {"SpriteGridPos": "-1,0"}},
        }
        expected = ["bar_42", "bar_41", "bar_40"]
        self.assertEqual(source_painter_order(list(sprites), sprites), expected)
        self.assertEqual(
            source_painter_order(list(reversed(sprites)), sprites), expected
        )


if __name__ == "__main__":
    unittest.main()
