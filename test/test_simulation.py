#Projet : Résistance
#Auteurs : Louison GOULARD

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "sources"))

from simulation import Simulation
from ward import Ward
from patient import HEALTHY, INFECTED_RESISTANT, INFECTED_SENSITIVE, RECOVERED


def make_chain(size):
    ward = Ward()
    for patient_id in range(1, size + 1):
        ward.add_patient(patient_id)
    for patient_id in range(1, size):
        ward.add_contact(patient_id, patient_id + 1)
    return ward


def make_ring(size):
    ward = Ward()
    for patient_id in range(1, size + 1):
        ward.add_patient(patient_id)
    for patient_id in range(1, size + 1):
        ward.add_contact(patient_id, patient_id % size + 1)
        ward.add_contact(patient_id, (patient_id + 6) % size + 1)
    return ward


def run_ring(seed, days):
    ward = make_ring(30)
    ward.patients[1].infect()
    simulation = Simulation(ward, seed=seed, spread_probability=0.3)
    return [simulation.step() for _ in range(days)]


class TestSimulation(unittest.TestCase):

    def setUp(self):
        self.ward = make_chain(3)

    def test_starting_day(self):
        simulation = Simulation(self.ward)
        self.assertEqual(simulation.day, 0)

    def test_spread_reaches_only_direct_contacts(self):
        self.ward.patients[1].infect()
        simulation = Simulation(self.ward, spread_probability=1.0)
        self.assertEqual(simulation.step(), [2])
        self.assertEqual(self.ward.infected_ids(), [1, 2])
        self.assertEqual(self.ward.patients[3].state, HEALTHY)

    def test_spread_continues_the_next_day(self):
        self.ward.patients[1].infect()
        simulation = Simulation(self.ward, spread_probability=1.0)
        simulation.step()
        self.assertEqual(simulation.step(), [3])
        self.assertEqual(self.ward.infected_ids(), [1, 2, 3])

    def test_zero_probability_spreads_nothing(self):
        self.ward.patients[1].infect()
        simulation = Simulation(self.ward, spread_probability=0.0)
        self.assertEqual(simulation.step(), [])
        self.assertEqual(self.ward.infected_ids(), [1])

    def test_nobody_infected_means_nothing_spreads(self):
        simulation = Simulation(self.ward, spread_probability=1.0)
        self.assertEqual(simulation.step(), [])
        self.assertEqual(self.ward.infected_ids(), [])

    def test_isolated_patient_is_not_infected(self):
        self.ward.patients[2].infect()
        self.ward.patients[3].isolated = True
        simulation = Simulation(self.ward, spread_probability=1.0)
        self.assertEqual(simulation.step(), [1])
        self.assertEqual(self.ward.patients[3].state, HEALTHY)

    def test_isolated_patient_does_not_infect(self):
        self.ward.patients[1].infect()
        self.ward.patients[1].isolated = True
        simulation = Simulation(self.ward, spread_probability=1.0)
        self.assertEqual(simulation.step(), [])
        self.assertEqual(self.ward.patients[2].state, HEALTHY)

    def test_sensitive_infection_is_passed_on(self):
        self.ward.patients[1].infect(resistant=False)
        simulation = Simulation(self.ward, spread_probability=1.0)
        simulation.step()
        self.assertEqual(self.ward.patients[2].state, INFECTED_SENSITIVE)

    def test_resistant_infection_is_passed_on(self):
        self.ward.patients[1].infect(resistant=True)
        simulation = Simulation(self.ward, spread_probability=1.0)
        simulation.step()
        self.assertEqual(self.ward.patients[2].state, INFECTED_RESISTANT)

    def test_patient_with_two_sources_is_infected_once(self):
        ward = Ward()
        for patient_id in (1, 2, 3):
            ward.add_patient(patient_id)
        ward.add_contact(1, 3)
        ward.add_contact(2, 3)
        ward.patients[1].infect()
        ward.patients[2].infect(resistant=True)
        simulation = Simulation(ward, spread_probability=1.0)
        self.assertEqual(simulation.step(), [3])
        self.assertTrue(ward.patients[3].is_infected())

    def test_recovered_patient_is_not_reinfected(self):
        self.ward.patients[1].infect()
        self.ward.patients[2].infect()
        self.ward.patients[2].recover()
        simulation = Simulation(self.ward, spread_probability=1.0)
        self.assertEqual(simulation.step(), [])
        self.assertEqual(self.ward.patients[2].state, RECOVERED)

    def test_newly_infected_patient_starts_at_zero_days(self):
        self.ward.patients[1].infect()
        simulation = Simulation(self.ward, spread_probability=1.0)
        simulation.step()
        self.assertEqual(self.ward.patients[2].days_infected, 0)
        self.assertEqual(self.ward.patients[1].days_infected, 1)

    def test_day_counter_increases(self):
        simulation = Simulation(self.ward)
        simulation.step()
        simulation.step()
        self.assertEqual(simulation.day, 2)

    def test_same_seed_gives_same_simulation(self):
        self.assertEqual(run_ring(42, 8), run_ring(42, 8))

    def test_different_seeds_give_different_simulations(self):
        self.assertNotEqual(run_ring(42, 8), run_ring(7, 8))


if __name__ == "__main__":
    unittest.main()