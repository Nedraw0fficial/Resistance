#Projet : Résistance
#Auteurs : Timothé CORMIER

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "sources"))

from scenario import build_ward
from patient import HEALTHY, INFECTED_SENSITIVE


class TestBuildWard(unittest.TestCase):

    def test_default_ward(self):
        ward = build_ward()
        self.assertEqual(len(ward.patients), 12)
        self.assertEqual(sorted(ward.patients), list(range(1, 13)))
        counts = ward.count_by_state()
        self.assertEqual(counts[INFECTED_SENSITIVE], 1)
        self.assertEqual(counts[HEALTHY], 11)

    def test_patient_count(self):
        ward = build_ward(patient_count=30)
        self.assertEqual(len(ward.patients), 30)

    def test_initial_infected_count(self):
        ward = build_ward(patient_count=20, initial_infected=7, seed=4)
        self.assertEqual(len(ward.infected_ids()), 7)
        self.assertEqual(ward.count_by_state()[HEALTHY], 13)

    def test_everyone_infected(self):
        ward = build_ward(patient_count=5, initial_infected=5)
        self.assertEqual(ward.infected_ids(), [1, 2, 3, 4, 5])

    def test_infected_are_sensitive(self):
        ward = build_ward(patient_count=10, initial_infected=4)
        self.assertEqual(ward.count_by_state()[INFECTED_SENSITIVE], 4)

    def test_same_seed_same_ward(self):
        first = build_ward(seed=3)
        second = build_ward(seed=3)
        self.assertEqual(first.contacts, second.contacts)
        self.assertEqual(first.infected_ids(), second.infected_ids())

    def test_different_seeds_differ(self):
        wards = [build_ward(seed=seed) for seed in range(10)]
        layouts = [str(ward.contacts) for ward in wards]
        self.assertGreater(len(set(layouts)), 1)

    def test_contacts_are_mutual_and_not_self(self):
        ward = build_ward(patient_count=25, min_contacts=2, max_contacts=5, seed=8)
        for patient_id, contacts in ward.contacts.items():
            self.assertNotIn(patient_id, contacts)
            for other in contacts:
                self.assertIn(patient_id, ward.contacts[other])

    def test_zero_contacts(self):
        ward = build_ward(patient_count=6, min_contacts=0, max_contacts=0)
        for patient_id in ward.patients:
            self.assertEqual(ward.get_contacts(patient_id), [])

    def test_more_contacts_means_denser_ward(self):
        sparse = build_ward(patient_count=30, min_contacts=1, max_contacts=1, seed=2)
        dense = build_ward(patient_count=30, min_contacts=6, max_contacts=8, seed=2)
        sparse_links = sum(len(c) for c in sparse.contacts.values())
        dense_links = sum(len(c) for c in dense.contacts.values())
        self.assertGreater(dense_links, sparse_links)

    def test_single_patient(self):
        ward = build_ward(patient_count=1)
        self.assertEqual(ward.infected_ids(), [1])
        self.assertEqual(ward.get_contacts(1), [])

    def test_invalid_patient_count(self):
        with self.assertRaises(ValueError):
            build_ward(patient_count=0)

    def test_invalid_initial_infected(self):
        with self.assertRaises(ValueError):
            build_ward(initial_infected=0)
        with self.assertRaises(ValueError):
            build_ward(patient_count=3, initial_infected=4)

    def test_invalid_contact_range(self):
        with self.assertRaises(ValueError):
            build_ward(min_contacts=-1)
        with self.assertRaises(ValueError):
            build_ward(min_contacts=5, max_contacts=2)


if __name__ == "__main__":
    unittest.main()