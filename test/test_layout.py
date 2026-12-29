#Projet : Résistance
#Auteurs : Timothé CORMIER

import math
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "sources"))

from layout import circle_layout


class TestCircleLayout(unittest.TestCase):

    def test_empty(self):
        self.assertEqual(circle_layout([], 900, 600), {})

    def test_single_patient_in_centre(self):
        positions = circle_layout([7], 900, 600)
        self.assertEqual(list(positions), [7])
        x, y = positions[7]
        self.assertAlmostEqual(x, 450, delta=1)
        self.assertAlmostEqual(y, 300, delta=1)

    def test_single_patient_from_dict(self):
        positions = circle_layout({3: "x"}, 900, 600)
        self.assertEqual(list(positions), [3])

    def test_four_patients_known_positions(self):
        positions = circle_layout([1, 2, 3, 4], 900, 600)
        expected = {1: (450, 60), 2: (690, 300), 3: (450, 540), 4: (210, 300)}
        for patient_id, (ex, ey) in expected.items():
            x, y = positions[patient_id]
            self.assertAlmostEqual(x, ex, delta=1)
            self.assertAlmostEqual(y, ey, delta=1)

    def test_first_patient_is_at_the_top(self):
        positions = circle_layout([1, 2, 3, 4, 5, 6], 900, 600)
        x, y = positions[1]
        self.assertAlmostEqual(x, 450, delta=1)
        self.assertLess(y, 300)

    def test_ids_do_not_need_to_start_at_one(self):
        positions = circle_layout([5, 9, 12], 900, 600)
        self.assertEqual(len(set(positions.values())), 3)
        x, y = positions[5]
        self.assertAlmostEqual(x, 450, delta=1)
        self.assertLess(y, 300)

    def test_ids_far_apart_never_collide(self):
        positions = circle_layout([1, 5, 9, 13], 900, 600)
        self.assertEqual(len(set(positions.values())), 4)

    def test_order_of_input_does_not_matter(self):
        self.assertEqual(
            circle_layout([4, 2, 3, 1], 900, 600),
            circle_layout([1, 2, 3, 4], 900, 600),
        )

    def test_accepts_dict_and_set(self):
        from_list = circle_layout([1, 2, 3], 900, 600)
        self.assertEqual(circle_layout({1: "a", 2: "b", 3: "c"}, 900, 600), from_list)
        self.assertEqual(circle_layout({1, 2, 3}, 900, 600), from_list)

    def test_all_points_inside_the_window(self):
        width, height, margin = 900, 600, 60
        positions = circle_layout(range(1, 31), width, height, margin)
        for x, y in positions.values():
            self.assertGreaterEqual(x, margin - 1)
            self.assertLessEqual(x, width - margin + 1)
            self.assertGreaterEqual(y, margin - 1)
            self.assertLessEqual(y, height - margin + 1)

    def test_all_points_on_the_same_circle(self):
        width, height, margin = 900, 600, 60
        radius = min(width, height) / 2 - margin
        positions = circle_layout(range(1, 13), width, height, margin)
        for x, y in positions.values():
            distance = math.hypot(x - width / 2, y - height / 2)
            self.assertAlmostEqual(distance, radius, delta=1.5)

    def test_neighbours_are_evenly_spaced(self):
        positions = circle_layout(range(1, 9), 900, 600)
        points = [positions[i] for i in range(1, 9)]
        gaps = [math.dist(points[i], points[(i + 1) % 8]) for i in range(8)]
        self.assertAlmostEqual(max(gaps), min(gaps), delta=2)

    def test_margin_changes_radius(self):
        small = circle_layout([1, 2], 900, 600, margin=20)
        large = circle_layout([1, 2], 900, 600, margin=100)
        self.assertLess(small[1][1], large[1][1])

    def test_same_call_same_result(self):
        self.assertEqual(circle_layout(range(1, 20), 900, 600), circle_layout(range(1, 20), 900, 600))


if __name__ == "__main__":
    unittest.main()