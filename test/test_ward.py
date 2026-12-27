#Projet : Résistance
#Auteurs : Louison GOULARD

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "sources"))

from ward import Ward
from patient import HEALTHY, INFECTED_RESISTANT, INFECTED_SENSITIVE, RECOVERED


class TestWard(unittest.TestCase):

    def setUp(self):
        self.ward = Ward()
        self.ward.add_patient(1)
        self.ward.add_patient(2)
        self.ward.add_patient(3)
        self.ward.add_contact(1, 2)
        self.ward.add_contact(1, 3)

    def test_contacts_are_mutual_and_sorted(self):
        self.assertEqual(self.ward.get_contacts(1), [2, 3])
        self.assertEqual(self.ward.get_contacts(2), [1])

    def test_count_by_state(self):
        self.assertEqual(self.ward.count_by_state(), {HEALTHY:3, INFECTED_RESISTANT:0, INFECTED_SENSITIVE:0, RECOVERED:0})

    def test_duplicate_contact(self):
        self.ward.add_contact(1, 2)
        self.assertEqual(self.ward.get_contacts(2), [1])
        self.assertEqual(self.ward.get_contacts(1), [2, 3])

    def test_infected_ids(self):
        self.ward.patients[3].infect()
        self.assertEqual(self.ward.infected_ids(), [3])
        self.ward.patients[1].infect()
        self.assertEqual(self.ward.infected_ids(), [1, 3])

    def test_value_errors(self):
        with self.assertRaises(ValueError):
            self.ward.add_patient(1)
        with self.assertRaises(ValueError):
            self.ward.add_contact(1, 4)
        with self.assertRaises(ValueError):
            self.ward.add_contact(2, 2)
        with self.assertRaises(ValueError):
            self.ward.get_contacts(5)


if __name__ == "__main__":
    unittest.main()