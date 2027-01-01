#Projet : Résistance
#Auteurs : Timothé CORMIER, Louison GOULARD

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "sources"))

import scenario
from layout import spring_layout
from settings import MIN_ZOOM, MAX_ZOOM
from view import View, fit_view, wheel_factor


class TestViewBasics(unittest.TestCase):

    def test_defaults(self):
        view = View()
        self.assertEqual(view.zoom, 1.0)
        self.assertEqual(view.offset_x, 0.0)
        self.assertEqual(view.offset_y, 0.0)

    def test_world_to_screen(self):
        view = View(zoom=2.0, offset_x=10, offset_y=-5)
        self.assertEqual(view.world_to_screen(3, 4), (16, 3))

    def test_x_and_y_use_their_own_offsets(self):
        view = View(zoom=1.0, offset_x=100, offset_y=7)
        self.assertEqual(view.world_to_screen(0, 0), (100, 7))
        self.assertEqual(view.screen_to_world(100, 7), (0, 0))

    def test_screen_to_world(self):
        view = View(zoom=2.0, offset_x=10, offset_y=-5)
        self.assertEqual(view.screen_to_world(16, 3), (3, 4))

    def test_round_trip(self):
        view = View(zoom=1.7, offset_x=-33.5, offset_y=120.25)
        for point in [(0, 0), (12.5, -8), (300, 450)]:
            screen = view.world_to_screen(*point)
            world = view.screen_to_world(*screen)
            self.assertAlmostEqual(world[0], point[0])
            self.assertAlmostEqual(world[1], point[1])

    def test_pan(self):
        view = View(zoom=2.0, offset_x=1, offset_y=2)
        view.pan(10, -4)
        self.assertEqual((view.offset_x, view.offset_y), (11, -2))
        self.assertEqual(view.zoom, 2.0)

    def test_pan_moves_everything_by_the_same_amount(self):
        view = View(zoom=3.0)
        before = view.world_to_screen(5, 5)
        view.pan(20, 30)
        after = view.world_to_screen(5, 5)
        self.assertEqual((after[0] - before[0], after[1] - before[1]), (20, 30))


class TestZoomAt(unittest.TestCase):

    def assert_cursor_fixed(self, view, factor, cursor):
        world = view.screen_to_world(*cursor)
        view.zoom_at(factor, *cursor)
        screen = view.world_to_screen(*world)
        self.assertAlmostEqual(screen[0], cursor[0])
        self.assertAlmostEqual(screen[1], cursor[1])

    def test_zoom_in_changes_zoom(self):
        view = View()
        view.zoom_at(2.0, 100, 100)
        self.assertEqual(view.zoom, 2.0)

    def test_point_under_cursor_does_not_move(self):
        for factor in (1.1, 2.0, 0.5, 0.9):
            self.assert_cursor_fixed(View(1.3, 40, -20), factor, (250, 180))

    def test_cursor_at_origin_and_corner(self):
        self.assert_cursor_fixed(View(), 2.0, (0, 0))
        self.assert_cursor_fixed(View(), 0.5, (900, 600))

    def test_point_stays_fixed_when_zoom_is_clamped(self):
        view = View(zoom=MAX_ZOOM, offset_x=12, offset_y=34)
        self.assert_cursor_fixed(view, 3.0, (300, 200))
        self.assertEqual(view.zoom, MAX_ZOOM)

    def test_zoom_is_capped_at_the_maximum(self):
        view = View()
        view.zoom_at(1000, 10, 10)
        self.assertEqual(view.zoom, MAX_ZOOM)

    def test_zoom_is_capped_at_the_minimum(self):
        view = View()
        view.zoom_at(0.0001, 10, 10)
        self.assertEqual(view.zoom, MIN_ZOOM)

    def test_zoom_in_then_out_returns_to_start(self):
        view = View(1.0, 15, 25)
        view.zoom_at(2.0, 300, 200)
        view.zoom_at(0.5, 300, 200)
        self.assertAlmostEqual(view.zoom, 1.0)
        self.assertAlmostEqual(view.offset_x, 15)
        self.assertAlmostEqual(view.offset_y, 25)

    def test_invalid_factor(self):
        view = View()
        for factor in (0, -1, -0.5):
            with self.assertRaises(ValueError):
                view.zoom_at(factor, 10, 10)
        self.assertEqual(view.zoom, 1.0)


class TestFitView(unittest.TestCase):

    def corners_on_screen(self, positions, view):
        return [view.world_to_screen(*point) for point in positions.values()]

    def test_empty_positions(self):
        view = fit_view({}, 900, 600, 60)
        self.assertEqual((view.zoom, view.offset_x, view.offset_y), (1.0, 0.0, 0.0))

    def test_single_point_is_centred(self):
        view = fit_view({1: (200, 300)}, 900, 600, 60)
        self.assertEqual(view.zoom, 1.0)
        self.assertEqual(view.world_to_screen(200, 300), (450, 300))

    def test_two_points_are_centred_and_fit(self):
        positions = {1: (0, 0), 2: (400, 200)}
        view = fit_view(positions, 900, 600, 60)
        first, second = self.corners_on_screen(positions, view)
        self.assertAlmostEqual((first[0] + second[0]) / 2, 450)
        self.assertAlmostEqual((first[1] + second[1]) / 2, 300)
        self.assertAlmostEqual(first[0], 60)
        self.assertAlmostEqual(second[0], 840)

    def test_everything_is_inside_the_margins(self):
        positions = {1: (-500, -300), 2: (700, 100), 3: (50, 900), 4: (-20, 10)}
        view = fit_view(positions, 900, 600, 60)
        for x, y in self.corners_on_screen(positions, view):
            self.assertGreaterEqual(x, 60 - 1e-9)
            self.assertLessEqual(x, 840 + 1e-9)
            self.assertGreaterEqual(y, 60 - 1e-9)
            self.assertLessEqual(y, 540 + 1e-9)

    def test_the_tighter_axis_decides_the_zoom(self):
        wide = {1: (0, 0), 2: (1000, 10)}
        view = fit_view(wide, 900, 600, 60)
        self.assertAlmostEqual(view.zoom, 780 / 1000)
        tall = {1: (0, 0), 2: (10, 1000)}
        view = fit_view(tall, 900, 600, 60)
        self.assertAlmostEqual(view.zoom, 480 / 1000)

    def test_zoom_is_capped_for_tiny_graphs(self):
        view = fit_view({1: (0, 0), 2: (100, 0)}, 900, 600, 60)
        self.assertEqual(view.zoom, MAX_ZOOM)

    def test_zoom_is_floored_for_huge_graphs(self):
        view = fit_view({1: (0, 0), 2: (100000, 0)}, 900, 600, 60)
        self.assertEqual(view.zoom, MIN_ZOOM)

    def test_horizontal_line_of_points(self):
        positions = {1: (0, 50), 2: (200, 50), 3: (400, 50)}
        view = fit_view(positions, 900, 600, 60)
        self.assertGreater(view.zoom, 0)
        for x, y in self.corners_on_screen(positions, view):
            self.assertAlmostEqual(y, 300)

    def test_vertical_line_of_points(self):
        positions = {1: (70, 0), 2: (70, 100), 3: (70, 200)}
        view = fit_view(positions, 900, 600, 60)
        for x, y in self.corners_on_screen(positions, view):
            self.assertAlmostEqual(x, 450)

    def test_identical_points(self):
        view = fit_view({1: (5, 5), 2: (5, 5)}, 900, 600, 60)
        self.assertEqual(view.zoom, 1.0)
        self.assertEqual(view.world_to_screen(5, 5), (450, 300))

    def test_real_ward_fits_in_the_window(self):
        for seed in range(3):
            ward = scenario.build_ward(patient_count=20, seed=seed)
            positions = spring_layout(ward.patients, ward.contacts, 900, 600)
            view = fit_view(positions, 900, 600, 60)
            for x, y in self.corners_on_screen(positions, view):
                self.assertGreaterEqual(x, 60 - 1e-6)
                self.assertLessEqual(x, 840 + 1e-6)
                self.assertGreaterEqual(y, 60 - 1e-6)
                self.assertLessEqual(y, 540 + 1e-6)

    def test_returns_a_view(self):
        self.assertIsInstance(fit_view({1: (1, 1), 2: (2, 2)}, 900, 600, 60), View)


class TestWheelFactor(unittest.TestCase):

    def test_wheel_up_zooms_in(self):
        self.assertGreater(wheel_factor(delta=120), 1.0)

    def test_wheel_down_zooms_out(self):
        self.assertLess(wheel_factor(delta=-120), 1.0)

    def test_linux_buttons(self):
        self.assertGreater(wheel_factor(button=4), 1.0)
        self.assertLess(wheel_factor(button=5), 1.0)

    def test_all_systems_agree(self):
        self.assertEqual(wheel_factor(delta=120), wheel_factor(button=4))
        self.assertEqual(wheel_factor(delta=-120), wheel_factor(button=5))

    def test_only_the_direction_counts(self):
        self.assertEqual(wheel_factor(delta=1), wheel_factor(delta=120))
        self.assertEqual(wheel_factor(delta=-1), wheel_factor(delta=-360))

    def test_down_is_the_inverse_of_up(self):
        self.assertAlmostEqual(wheel_factor(delta=120) * wheel_factor(delta=-120), 1.0)

    def test_no_movement_changes_nothing(self):
        self.assertEqual(wheel_factor(), 1.0)
        self.assertEqual(wheel_factor(delta=0, button=0), 1.0)
        self.assertEqual(wheel_factor(button=1), 1.0)
        self.assertEqual(wheel_factor(button=3), 1.0)

    def test_a_notch_up_then_down_keeps_the_view(self):
        view = View()
        view.zoom_at(wheel_factor(delta=120), 300, 200)
        view.zoom_at(wheel_factor(delta=-120), 300, 200)
        self.assertAlmostEqual(view.zoom, 1.0)
        self.assertAlmostEqual(view.offset_x, 0.0)
        self.assertAlmostEqual(view.offset_y, 0.0)

    def test_cursor_point_stays_fixed_while_zooming_with_the_wheel(self):
        view = View(zoom=1.3, offset_x=40.0, offset_y=-25.0)
        world = view.screen_to_world(500, 250)
        for _ in range(3):
            view.zoom_at(wheel_factor(delta=120), 500, 250)
        self.assertAlmostEqual(view.world_to_screen(*world)[0], 500)
        self.assertAlmostEqual(view.world_to_screen(*world)[1], 250)

    def test_zoom_stays_within_limits_after_many_notches(self):
        view = View()
        for _ in range(100):
            view.zoom_at(wheel_factor(delta=120), 10, 10)
        self.assertEqual(view.zoom, MAX_ZOOM)
        for _ in range(200):
            view.zoom_at(wheel_factor(delta=-120), 10, 10)
        self.assertEqual(view.zoom, MIN_ZOOM)


if __name__ == "__main__":
    unittest.main()