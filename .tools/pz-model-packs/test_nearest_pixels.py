"""Nearest-pixel fields must retain exact colors and deterministic tie choices."""

import random
import unittest

from nearest_pixels import nearest_pixels


class NearestPixelTests(unittest.TestCase):
    def test_equidistant_pixels_keep_first_source(self):
        samples = [(4, 4), (0, 0), (4, 0), (0, 4)]
        self.assertEqual(nearest_pixels(samples, 5, 5)[12], samples[0])
        samples.reverse()
        self.assertEqual(nearest_pixels(samples, 5, 5)[12], samples[0])

    def test_matches_exhaustive_distance_search_with_duplicates_and_empty_rows(self):
        rng = random.Random(19483)
        for width, height in ((1, 1), (1, 9), (8, 1), (9, 7), (23, 19)):
            for count in (1, 2, 7, 31):
                samples = [
                    (rng.randrange(width), rng.randrange(height)) for _ in range(count)
                ]
                expected = [
                    min(samples, key=lambda p: (p[0] - x) ** 2 + (p[1] - y) ** 2)
                    for y in range(height)
                    for x in range(width)
                ]
                with self.subTest(width=width, height=height, count=count):
                    self.assertEqual(nearest_pixels(samples, width, height), expected)

    def test_rejects_missing_seeds_and_invalid_field_bounds(self):
        for samples, width, height in (
            ([], 2, 2),
            ([(0, 0)], 0, 2),
            ([(0, 0)], 2, 0),
            ([(-1, 0)], 2, 2),
            ([(2, 0)], 2, 2),
            ([(0, 2)], 2, 2),
        ):
            with self.subTest(samples=samples, width=width, height=height):
                with self.assertRaises(ValueError):
                    nearest_pixels(samples, width, height)
