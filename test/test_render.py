#Projet : Résistance
#Auteurs : Timothé CORMIER

import math
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "sources"))

from PIL import Image, ImageColor, ImageChops

from patient import HEALTHY, INFECTED_SENSITIVE, INFECTED_RESISTANT, RECOVERED
from render import to_pixels, dash_segments, render_ward, load_font
from settings import BACKGROUND_COLOR, UNKNOWN_COLOR, STATE_COLORS, EDGE_COLOR, NODE_RADIUS, ISOLATED_COLOR
from simulation import Simulation
from view import View
from ward import Ward


def rgb(color):
    return ImageColor.getrgb(color)


def close(first, second, tolerance=30):
    return all(abs(a - b) <= tolerance for a, b in zip(first, second))


def make_simulation(patient_count=3):
    ward = Ward()
    for patient_id in range(1, patient_count + 1):
        ward.add_patient(patient_id)
    for patient_id in range(1, patient_count):
        ward.add_contact(patient_id, patient_id + 1)
    return Simulation(ward, seed=0)


POSITIONS = {1: (100, 100), 2: (300, 100), 3: (500, 100)}


def render(simulation, view=None, width=600, height=200, supersample=2):
    return render_ward(simulation, POSITIONS, view or View(), width, height, supersample)


class TestToPixels(unittest.TestCase):

    def test_identity_view(self):
        self.assertEqual(to_pixels((10, 20), View(), 1), (10, 20))

    def test_supersample_multiplies(self):
        self.assertEqual(to_pixels((10, 20), View(), 3), (30, 60))

    def test_zoom_and_offset(self):
        view = View(zoom=2.0, offset_x=5.0, offset_y=-10.0)
        self.assertEqual(to_pixels((10, 20), view, 1), (25, 30))
        self.assertEqual(to_pixels((10, 20), view, 2), (50, 60))


class TestDashSegments(unittest.TestCase):

    def test_zero_length_line(self):
        self.assertEqual(dash_segments((5, 5), (5, 5), 4, 2), [])

    def test_horizontal_known_result(self):
        self.assertEqual(dash_segments((0, 0), (10, 0), 4, 2), [((0, 0), (4, 0)), ((6, 0), (10, 0))])

    def test_last_dash_is_cut_at_the_end(self):
        segments = dash_segments((0, 0), (9, 0), 4, 2)
        self.assertEqual(segments[-1], ((6, 0), (9, 0)))

    def test_line_shorter_than_one_dash(self):
        self.assertEqual(dash_segments((0, 0), (3, 0), 4, 2), [((0, 0), (3, 0))])

    def test_vertical_and_reversed(self):
        self.assertEqual(dash_segments((0, 10), (0, 0), 4, 2), [((0, 10), (0, 6)), ((0, 4), (0, 0))])

    def test_diagonal_lengths_and_gaps(self):
        start, end = (0, 0), (30, 40)
        segments = dash_segments(start, end, 6, 4)
        self.assertEqual(len(segments), 5)
        for index, (a, b) in enumerate(segments):
            self.assertAlmostEqual(math.dist(a, b), 6)
            self.assertAlmostEqual(math.dist(start, a), index * 10)
        for (a, b), (c, d) in zip(segments, segments[1:]):
            self.assertAlmostEqual(math.dist(b, c), 4)

    def test_segments_stay_on_the_line(self):
        for a, b in dash_segments((0, 0), (30, 40), 6, 4):
            self.assertAlmostEqual(a[0] * 4, a[1] * 3)
            self.assertAlmostEqual(b[0] * 4, b[1] * 3)

    def test_no_gap_gives_continuous_dashes(self):
        segments = dash_segments((0, 0), (10, 0), 5, 0)
        self.assertEqual(segments, [((0, 0), (5, 0)), ((5, 0), (10, 0))])


class TestLoadFont(unittest.TestCase):

    def test_same_size_is_cached(self):
        self.assertIs(load_font(13), load_font(13))

    def test_float_size_is_rounded(self):
        self.assertIs(load_font(13.2), load_font(13))


class TestRenderWard(unittest.TestCase):

    def test_size_and_mode_are_the_requested_ones(self):
        image = render(make_simulation(), width=600, height=200)
        self.assertEqual(image.size, (600, 200))
        self.assertEqual(image.mode, "RGB")

    def test_size_does_not_depend_on_supersample(self):
        for supersample in (1, 2, 3):
            image = render(make_simulation(), width=300, height=100, supersample=supersample)
            self.assertEqual(image.size, (300, 100))

    def test_background_colour(self):
        image = render(make_simulation())
        self.assertEqual(image.getpixel((2, 2)), rgb(BACKGROUND_COLOR))
        self.assertEqual(image.getpixel((597, 197)), rgb(BACKGROUND_COLOR))

    def test_empty_ward_is_only_background(self):
        simulation = Simulation(Ward(), seed=0)
        image = render_ward(simulation, {}, View(), 50, 40)
        self.assertEqual(image.getcolors(), [(50 * 40, rgb(BACKGROUND_COLOR))])

    def test_hidden_patient_is_neutral(self):
        simulation = make_simulation()
        simulation.ward.patients[1].infect()
        image = render(simulation)
        self.assertEqual(image.getpixel((100, 100)), rgb(UNKNOWN_COLOR))

    def test_hidden_infection_is_not_revealed(self):
        healthy = make_simulation()
        infected = make_simulation()
        infected.ward.patients[2].infect()
        infected.ward.patients[3].infect(resistant=True)
        difference = ImageChops.difference(render(healthy), render(infected))
        self.assertIsNone(difference.getbbox())

    def test_detected_patients_show_their_state(self):
        simulation = make_simulation()
        simulation.ward.patients[1].infect()
        simulation.ward.patients[1].detected = True
        simulation.ward.patients[2].infect(resistant=True)
        simulation.ward.patients[2].detected = True
        image = render(simulation)
        self.assertEqual(image.getpixel((100, 100)), rgb(STATE_COLORS[INFECTED_SENSITIVE]))
        self.assertEqual(image.getpixel((300, 100)), rgb(STATE_COLORS[INFECTED_RESISTANT]))
        self.assertEqual(image.getpixel((500, 100)), rgb(UNKNOWN_COLOR))

    def test_recovered_patient_is_visible_without_detection(self):
        simulation = make_simulation()
        simulation.ward.patients[3].infect()
        simulation.ward.patients[3].recover()
        image = render(simulation)
        self.assertEqual(image.getpixel((500, 100)), rgb(STATE_COLORS[RECOVERED]))

    def test_contact_is_drawn_between_patients(self):
        image = render(make_simulation())
        self.assertTrue(close(image.getpixel((200, 100)), rgb(EDGE_COLOR)))
        self.assertEqual(image.getpixel((200, 160)), rgb(BACKGROUND_COLOR))

    def test_patients_without_contact_have_no_line(self):
        simulation = Simulation(Ward(), seed=0)
        simulation.ward.add_patient(1)
        simulation.ward.add_patient(2)
        image = render_ward(simulation, {1: (100, 100), 2: (300, 100)}, View(), 600, 200)
        self.assertEqual(image.getpixel((200, 100)), rgb(BACKGROUND_COLOR))

    def test_discs_are_drawn_over_the_lines(self):
        image = render(make_simulation())
        self.assertEqual(image.getpixel((100 + NODE_RADIUS - 6, 100)), rgb(UNKNOWN_COLOR))

    def test_disc_radius_follows_the_zoom(self):
        simulation = make_simulation(1)
        small = render_ward(simulation, {1: (100, 100)}, View(), 300, 400)
        big = render_ward(simulation, {1: (100, 100)}, View(zoom=2.0), 300, 400)
        inside = rgb(UNKNOWN_COLOR)
        self.assertEqual(small.getpixel((100 + NODE_RADIUS + 10, 100)), rgb(BACKGROUND_COLOR))
        self.assertEqual(big.getpixel((200 + NODE_RADIUS + 10, 200)), inside)

    def test_offset_moves_the_drawing(self):
        simulation = make_simulation(1)
        image = render_ward(simulation, {1: (100, 100)}, View(offset_x=50.0, offset_y=20.0), 300, 200)
        self.assertEqual(image.getpixel((150, 120)), rgb(UNKNOWN_COLOR))
        self.assertEqual(image.getpixel((100, 100)), rgb(BACKGROUND_COLOR))

    def test_far_away_patients_do_not_crash(self):
        simulation = make_simulation(2)
        positions = {1: (-5000, -5000), 2: (9000, 9000)}
        image = render_ward(simulation, positions, View(), 300, 200)
        self.assertEqual(image.size, (300, 200))

    def test_strong_zoom_out_keeps_lines_visible(self):
        simulation = make_simulation(2)
        view = View(zoom=0.2)
        image = render_ward(simulation, {1: (100, 100), 2: (1000, 100)}, view, 400, 100)
        self.assertTrue(close(image.getpixel((120, 20)), rgb(EDGE_COLOR), 40))

    def test_isolated_links_are_dashed(self):
        simulation = make_simulation()
        simulation.isolate(2)
        image = render(simulation)
        colours = [image.getpixel((x, 100)) for x in range(60 + 100, 300 - NODE_RADIUS - 20)]
        self.assertTrue(any(close(c, rgb(BACKGROUND_COLOR), 12) for c in colours))
        self.assertTrue(any(close(c, rgb(ISOLATED_COLOR), 20) for c in colours))

    def test_normal_links_are_continuous(self):
        image = render(make_simulation())
        colours = [image.getpixel((x, 100)) for x in range(100 + NODE_RADIUS + 3, 300 - NODE_RADIUS - 3)]
        self.assertFalse(any(close(c, rgb(BACKGROUND_COLOR), 12) for c in colours))

    def test_isolated_patient_is_marked(self):
        normal = render(make_simulation())
        simulation = make_simulation()
        simulation.isolate(1)
        isolated = render(simulation)
        self.assertIsNotNone(ImageChops.difference(normal, isolated).getbbox())


if __name__ == "__main__":
    unittest.main()