#Projet : Résistance
#Auteurs : Timothé CORMIER, Louison GOULARD

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "sources"))

from appearance import STATE_LABELS, is_visible, node_color, state_label
from patient import Patient, HEALTHY, INFECTED_SENSITIVE, INFECTED_RESISTANT, RECOVERED
from settings import STATE_COLORS, UNKNOWN_COLOR


def make_patient(state, detected=False):
    patient = Patient(1)
    patient.state = state
    patient.detected = detected
    return patient


class TestVisibility(unittest.TestCase):

    def test_healthy_is_hidden(self):
        self.assertFalse(is_visible(make_patient(HEALTHY)))

    def test_undetected_infected_is_hidden(self):
        self.assertFalse(is_visible(make_patient(INFECTED_SENSITIVE)))
        self.assertFalse(is_visible(make_patient(INFECTED_RESISTANT)))

    def test_detected_infected_is_visible(self):
        self.assertTrue(is_visible(make_patient(INFECTED_SENSITIVE, detected=True)))
        self.assertTrue(is_visible(make_patient(INFECTED_RESISTANT, detected=True)))

    def test_recovered_is_visible_even_if_not_detected(self):
        self.assertTrue(is_visible(make_patient(RECOVERED)))

    def test_new_patient_is_hidden(self):
        self.assertFalse(is_visible(Patient(1)))


class TestNodeColor(unittest.TestCase):

    def test_hidden_patients_share_the_unknown_color(self):
        colors = {
            node_color(make_patient(HEALTHY)),
            node_color(make_patient(INFECTED_SENSITIVE)),
            node_color(make_patient(INFECTED_RESISTANT)),
        }
        self.assertEqual(colors, {UNKNOWN_COLOR})

    def test_detected_patients_use_their_state_color(self):
        for state in (INFECTED_SENSITIVE, INFECTED_RESISTANT):
            patient = make_patient(state, detected=True)
            self.assertEqual(node_color(patient), STATE_COLORS[state])

    def test_recovered_uses_its_color(self):
        self.assertEqual(node_color(make_patient(RECOVERED)), STATE_COLORS[RECOVERED])

    def test_colors_do_not_depend_on_the_id(self):
        first = Patient(1)
        second = Patient(99)
        self.assertEqual(node_color(first), node_color(second))

    def test_real_patient_cycle(self):
        patient = Patient(1)
        self.assertEqual(node_color(patient), UNKNOWN_COLOR)
        patient.infect()
        self.assertEqual(node_color(patient), UNKNOWN_COLOR)
        patient.detected = True
        self.assertEqual(node_color(patient), STATE_COLORS[INFECTED_SENSITIVE])
        patient.recover()
        self.assertEqual(node_color(patient), STATE_COLORS[RECOVERED])


class TestStateLabel(unittest.TestCase):

    def test_hidden_patient_shows_question_mark(self):
        self.assertEqual(state_label(make_patient(HEALTHY)), "?")
        self.assertEqual(state_label(make_patient(INFECTED_RESISTANT)), "?")

    def test_detected_labels(self):
        self.assertEqual(state_label(make_patient(INFECTED_SENSITIVE, detected=True)), "infecté (sensible)")
        self.assertEqual(state_label(make_patient(INFECTED_RESISTANT, detected=True)), "infecté (résistant)")

    def test_recovered_label(self):
        self.assertEqual(state_label(make_patient(RECOVERED)), "rétabli")

    def test_hidden_labels_never_reveal_the_state(self):
        for state in (HEALTHY, INFECTED_SENSITIVE, INFECTED_RESISTANT):
            label = state_label(make_patient(state))
            for text in STATE_LABELS.values():
                self.assertNotEqual(label, text)


class TestSettingsConsistency(unittest.TestCase):

    def test_every_state_has_a_color_and_a_label(self):
        for state in (HEALTHY, INFECTED_SENSITIVE, INFECTED_RESISTANT, RECOVERED):
            self.assertIn(state, STATE_COLORS)
            self.assertIn(state, STATE_LABELS)

    def test_state_colors_are_all_different(self):
        colors = list(STATE_COLORS.values())
        self.assertEqual(len(colors), len(set(colors)))
        self.assertNotIn(UNKNOWN_COLOR, colors)


if __name__ == "__main__":
    unittest.main()