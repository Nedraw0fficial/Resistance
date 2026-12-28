#Projet : Résistance
#Auteurs : Louison GOULARD

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "sources"))

from patient import Patient, HEALTHY, INFECTED_SENSITIVE, INFECTED_RESISTANT, RECOVERED


class TestPatient(unittest.TestCase):

    def test_starting_state(self):
        p = Patient(1)
        self.assertEqual(p.state, HEALTHY)
        self.assertFalse(p.is_infected())
        self.assertEqual(p.days_infected, 0)

    def test_patient_infection(self):
        p = Patient(1)
        self.assertTrue(p.infect())
        self.assertTrue(p.is_infected())
        self.assertEqual(p.state, INFECTED_SENSITIVE)

    def test_patient_infection_again(self):
        p = Patient(1)
        p.infect()
        self.assertFalse(p.infect())
        self.assertEqual(p.state, INFECTED_SENSITIVE)

    def test_recover_on_sensitive_patient(self):
        p = Patient(1)
        p.infect(False)
        self.assertTrue(p.recover())
        self.assertFalse(p.is_infected())
        self.assertEqual(p.state, RECOVERED)

    def test_recover_on_resistant_patient(self):
        p = Patient(1)
        p.infect(True)
        self.assertFalse(p.recover())
        self.assertTrue(p.is_infected())
        self.assertEqual(p.state, INFECTED_RESISTANT)
        
    def test_days_infected_increase(self):
        p = Patient(1)
        p.next_day()
        self.assertEqual(p.days_infected, 0)
        self.assertFalse(p.is_infected())
        p.infect()
        p.next_day()
        self.assertEqual(p.days_infected, 1)
        self.assertTrue(p.is_infected())

    def test_days_infected_reset_after_recover(self):
        p = Patient(1)
        p.infect()
        p.next_day()
        p.recover()
        self.assertEqual(p.days_infected, 0)

    def test_next_day_on_recovered_patient(self):
        p = Patient(1)
        p.infect()
        p.recover()
        p.next_day()
        self.assertEqual(p.days_infected, 0)

    def test_become_resistant_from_sensitive(self):
        p = Patient(1)
        p.infect()
        self.assertTrue(p.become_resistant())
        self.assertEqual(p.state, INFECTED_RESISTANT)
        self.assertTrue(p.is_infected())

    def test_become_resistant_keeps_days_infected(self):
        p = Patient(1)
        p.infect()
        p.next_day()
        p.next_day()
        p.become_resistant()
        self.assertEqual(p.days_infected, 2)

    def test_become_resistant_refused_when_healthy(self):
        p = Patient(1)
        self.assertFalse(p.become_resistant())
        self.assertEqual(p.state, HEALTHY)

    def test_become_resistant_refused_when_already_resistant(self):
        p = Patient(1)
        p.infect(resistant=True)
        self.assertFalse(p.become_resistant())
        self.assertEqual(p.state, INFECTED_RESISTANT)

    def test_become_resistant_refused_when_recovered(self):
        p = Patient(1)
        p.infect()
        p.recover()
        self.assertFalse(p.become_resistant())
        self.assertEqual(p.state, RECOVERED)
    def test_detected_defaults_to_false(self):
        p = Patient(1)
        self.assertFalse(p.detected)
        p.infect()
        self.assertFalse(p.detected)

    def test_recover_clears_detected(self):
        p = Patient(1)
        p.infect()
        p.detected = True
        p.recover()
        self.assertFalse(p.detected)

    def test_become_resistant_keeps_detected(self):
        p = Patient(1)
        p.infect()
        p.detected = True
        p.become_resistant()
        self.assertTrue(p.detected)


if __name__ == "__main__":
    unittest.main()