"""Run: python3 -m unittest discover tools"""
import unittest

import geometry as g


def square(x: float, y: float, size: float = 1.0, steps: int = 4) -> list[g.Point]:
    """A square with extra points on each side."""
    corners = [(x, y), (x + size, y), (x + size, y + size), (x, y + size), (x, y)]
    side = [(a[0] + (b[0] - a[0]) * i / steps, a[1] + (b[1] - a[1]) * i / steps) for a, b in zip(corners, corners[1:]) for i in range(steps)]
    return [*side, corners[0]]


def area(geometry: dict) -> float:
    return sum(g.area_of([tuple(p) for p in ring]) for polygon in geometry['coordinates'] for ring in polygon)


class Geometry(unittest.TestCase):
    def test_neighbors_share_one_border(self):
        borders = g.borders_of({'a': [square(0, 0)], 'b': [square(1, 0)]})
        self.assertEqual(len(set(borders['a']) & set(borders['b'])), 1)

    def test_joined_areas_lose_the_border_between_them(self):
        borders = g.borders_of({'a': [square(0, 0)], 'b': [square(1, 0)]})
        joined = g.shape(g.join(borders['a'] + borders['b']), 0.001)
        self.assertEqual(len(joined['coordinates']), 1)
        self.assertAlmostEqual(area(joined), 2)

    def test_a_simple_line_keeps_only_its_corners(self):
        borders = g.borders_of({'a': [square(0, 0)]})['a']
        self.assertEqual(len(g.shape(borders, 0.001)['coordinates'][0][0]), 5)

    def test_an_enclave_is_a_hole_that_runs_the_other_way(self):
        hole = square(1, 1)
        borders = g.borders_of({'land': [square(0, 0, 3), hole[::-1]], 'enclave': [hole]})
        land = g.shape(borders['land'], 0.001)['coordinates']
        self.assertEqual([len(land), len(land[0])], [1, 2])
        self.assertGreater(g.area_of(land[0][0]), 0)
        self.assertLess(g.area_of(land[0][1]), 0)

    def test_small_islands_go_but_a_small_country_stays(self):
        borders = g.borders_of({'a': [square(0, 0), square(5, 5, 0.01)], 'b': [square(9, 9, 0.01)]})
        self.assertEqual(len(g.shape(borders['a'], 0.1)['coordinates']), 1)
        self.assertAlmostEqual(area(g.shape(borders['b'], 0.1)), 0.0001)

    def test_a_point_is_inside_or_outside(self):
        ring = tuple(square(0, 0))
        self.assertEqual([g.holds(ring, (0.5, 0.4)), g.holds(ring, (1.5, 0.4))], [True, False])


if __name__ == '__main__':
    unittest.main()
