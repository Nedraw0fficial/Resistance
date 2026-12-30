#Projet : Résistance
#Auteurs : Timothé CORMIER

import math
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "sources"))

import itertools
import statistics

import scenario
from layout import circle_layout, spring_layout


def count_crossings(positions, contacts):
    edges = [(a, b) for a in contacts for b in contacts[a] if b > a]

    def side(p, q, r):
        return (r[1] - p[1]) * (q[0] - p[0]) - (q[1] - p[1]) * (r[0] - p[0])

    def cross(first, second):
        a, b = first
        c, d = second
        if len({a, b, c, d}) < 4:
            return False
        p, q, r, s = positions[a], positions[b], positions[c], positions[d]
        return (side(p, r, s) > 0) != (side(q, r, s) > 0) and (side(p, q, r) > 0) != (side(p, q, s) > 0)

    return sum(cross(first, second) for first, second in itertools.combinations(edges, 2))


def mean_distance(positions, pairs):
    return statistics.mean(math.dist(positions[a], positions[b]) for a, b in pairs)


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


class TestSpringLayout(unittest.TestCase):

    def chain(self, length):
        contacts = {i: set() for i in range(1, length + 1)}
        for i in range(1, length):
            contacts[i].add(i + 1)
            contacts[i + 1].add(i)
        return contacts

    def test_empty(self):
        self.assertEqual(spring_layout([], {}, 900, 600), {})

    def test_single_patient_in_centre(self):
        positions = spring_layout([4], {4: set()}, 900, 600)
        self.assertEqual(positions, {4: (450, 300)})

    def test_two_patients(self):
        positions = spring_layout([1, 2], {1: {2}, 2: {1}}, 900, 600)
        self.assertEqual(len(positions), 2)
        self.assertNotEqual(positions[1], positions[2])

    def test_same_seed_same_result(self):
        ward = scenario.build_ward(seed=3)
        first = spring_layout(ward.patients, ward.contacts, 900, 600)
        second = spring_layout(ward.patients, ward.contacts, 900, 600)
        self.assertEqual(first, second)

    def test_different_seeds_give_different_layouts(self):
        ward = scenario.build_ward(seed=3)
        first = spring_layout(ward.patients, ward.contacts, 900, 600, seed=1)
        second = spring_layout(ward.patients, ward.contacts, 900, 600, seed=2)
        self.assertNotEqual(first, second)

    def test_returns_every_patient_with_integer_positions(self):
        ward = scenario.build_ward(patient_count=15, seed=2)
        positions = spring_layout(ward.patients, ward.contacts, 900, 600)
        self.assertEqual(sorted(positions), list(range(1, 16)))
        for x, y in positions.values():
            self.assertIsInstance(x, int)
            self.assertIsInstance(y, int)

    def test_layout_is_not_clamped_to_the_window(self):
        ward = scenario.build_ward(patient_count=60, seed=1)
        positions = spring_layout(ward.patients, ward.contacts, 900, 600)
        xs = [x for x, y in positions.values()]
        ys = [y for x, y in positions.values()]
        self.assertGreater(max(xs) - min(xs), 840)
        self.assertTrue(min(xs) < 60 or max(xs) > 840 or min(ys) < 60 or max(ys) > 540)

    def test_small_ward_keeps_a_reasonable_size(self):
        ward = scenario.build_ward(seed=0)
        positions = spring_layout(ward.patients, ward.contacts, 900, 600)
        for x, y in positions.values():
            self.assertLess(math.dist((x, y), (450, 300)), 600)
    def test_layout_is_centred_on_the_window(self):
        for width, height in ((900, 600), (400, 300), (1600, 900)):
            positions = spring_layout(range(1, 21), {}, width, height, margin=20)
            mean_x = statistics.mean(x for x, y in positions.values())
            mean_y = statistics.mean(y for x, y in positions.values())
            self.assertAlmostEqual(mean_x, width / 2, delta=width / 5)
            self.assertAlmostEqual(mean_y, height / 2, delta=height / 5)
    def test_patients_do_not_overlap(self):
        ward = scenario.build_ward(patient_count=12, seed=0)
        positions = spring_layout(ward.patients, ward.contacts, 900, 600)
        self.assertEqual(len(set(positions.values())), 12)
        for first, second in itertools.combinations(positions.values(), 2):
            self.assertGreater(math.dist(first, second), 20)

    def test_contacts_are_closer_than_strangers(self):
        for seed in range(3):
            ward = scenario.build_ward(seed=seed)
            positions = spring_layout(ward.patients, ward.contacts, 900, 600)
            ids = sorted(ward.patients)
            linked = [(a, b) for a in ids for b in ward.contacts[a] if b > a]
            strangers = [(a, b) for a, b in itertools.combinations(ids, 2) if b not in ward.contacts[a]]
            self.assertLess(mean_distance(positions, linked), mean_distance(positions, strangers))

    def test_chain_ends_are_far_apart(self):
        contacts = self.chain(6)
        positions = spring_layout(list(contacts), contacts, 900, 600)
        neighbours = mean_distance(positions, [(i, i + 1) for i in range(1, 6)])
        self.assertGreater(math.dist(positions[1], positions[6]), neighbours)

    def test_two_groups_are_separated(self):
        contacts = {1: {2, 3}, 2: {1, 3}, 3: {1, 2}, 4: {5, 6}, 5: {4, 6}, 6: {4, 5}}
        positions = spring_layout(list(contacts), contacts, 900, 600)
        inside = mean_distance(positions, [(1, 2), (1, 3), (2, 3), (4, 5), (4, 6), (5, 6)])
        between = mean_distance(positions, [(a, b) for a in (1, 2, 3) for b in (4, 5, 6)])
        self.assertLess(inside, between)

    def test_fewer_crossings_than_the_circle(self):
        for seed in range(3):
            ward = scenario.build_ward(seed=seed)
            circle = circle_layout(ward.patients, 900, 600)
            spring = spring_layout(ward.patients, ward.contacts, 900, 600)
            self.assertLess(count_crossings(spring, ward.contacts), count_crossings(circle, ward.contacts))

    def test_unknown_contacts_are_ignored(self):
        positions = spring_layout([1, 2], {1: {2, 99}, 2: {1}}, 900, 600)
        self.assertEqual(sorted(positions), [1, 2])

    def test_missing_contact_entries_are_allowed(self):
        positions = spring_layout([1, 2, 3], {}, 900, 600)
        self.assertEqual(sorted(positions), [1, 2, 3])

    def test_input_order_and_type_do_not_matter(self):
        contacts = self.chain(5)
        expected = spring_layout([1, 2, 3, 4, 5], contacts, 900, 600)
        self.assertEqual(spring_layout([5, 3, 1, 4, 2], contacts, 900, 600), expected)
        self.assertEqual(spring_layout(set(contacts), contacts, 900, 600), expected)
        self.assertEqual(spring_layout(contacts, contacts, 900, 600), expected)

    def test_zero_iterations_still_gives_valid_positions(self):
        ward = scenario.build_ward(seed=0)
        positions = spring_layout(ward.patients, ward.contacts, 900, 600, iterations=0)
        self.assertEqual(len(positions), 12)
        for x, y in positions.values():
            self.assertGreaterEqual(x, 60)
            self.assertLessEqual(x, 840)

    def test_gravity_keeps_free_patients_close_to_the_centre(self):
        positions = spring_layout(range(1, 21), {}, 900, 600)
        self.assertEqual(len(positions), 20)
        for position in positions.values():
            self.assertLess(math.dist(position, (450, 300)), 900)
    def test_two_free_patients_settle_apart_and_around_the_centre(self):
        positions = spring_layout([1, 2], {}, 900, 600)
        self.assertGreater(math.dist(positions[1], positions[2]), 90)
        middle_x = (positions[1][0] + positions[2][0]) / 2
        middle_y = (positions[1][1] + positions[2][1]) / 2
        self.assertAlmostEqual(middle_x, 450, delta=60)
        self.assertAlmostEqual(middle_y, 300, delta=60)

    def test_minimum_spacing_on_a_large_ward(self):
        ward = scenario.build_ward(patient_count=60, seed=1)
        positions = spring_layout(ward.patients, ward.contacts, 900, 600)
        for first, second in itertools.combinations(positions.values(), 2):
            self.assertGreater(math.dist(first, second), 40)
    def test_larger_ward_stays_valid(self):
        ward = scenario.build_ward(patient_count=40, min_contacts=1, max_contacts=3, seed=4)
        positions = spring_layout(ward.patients, ward.contacts, 900, 600)
        self.assertEqual(len(positions), 40)
        self.assertEqual(len(set(positions.values())), 40)


if __name__ == "__main__":
    unittest.main()