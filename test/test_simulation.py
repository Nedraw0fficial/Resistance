#Projet : Résistance
#Auteurs : Louison GOULARD

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "sources"))

from simulation import Simulation, TREAT_CURED, TREAT_MUTATED, TREAT_WASTED, TREAT_REFUSED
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


class TestTreat(unittest.TestCase):

    def setUp(self):
        self.ward = Ward()
        for patient_id in range(1, 4):
            self.ward.add_patient(patient_id)

    def make_simulation(self, mutation_probability, stock=10, seed=0):
        return Simulation(
            self.ward,
            seed=seed,
            antibiotic_stock=stock,
            mutation_probability=mutation_probability,
        )

    def test_default_values(self):
        simulation = Simulation(self.ward)
        self.assertEqual(simulation.antibiotic_stock, 10)
        self.assertEqual(simulation.mutation_probability, 0.2)

    def test_cure_sensitive_patient(self):
        self.ward.patients[1].infect()
        simulation = self.make_simulation(0.0)
        self.assertEqual(simulation.treat(1), TREAT_CURED)
        self.assertEqual(self.ward.patients[1].state, RECOVERED)
        self.assertEqual(simulation.antibiotic_stock, 9)

    def test_mutation_makes_patient_resistant(self):
        self.ward.patients[1].infect()
        simulation = self.make_simulation(1.0)
        self.assertEqual(simulation.treat(1), TREAT_MUTATED)
        self.assertEqual(self.ward.patients[1].state, INFECTED_RESISTANT)
        self.assertEqual(simulation.antibiotic_stock, 9)

    def test_treating_resistant_patient_is_wasted(self):
        self.ward.patients[1].infect(resistant=True)
        simulation = self.make_simulation(0.0)
        self.assertEqual(simulation.treat(1), TREAT_WASTED)
        self.assertEqual(self.ward.patients[1].state, INFECTED_RESISTANT)
        self.assertEqual(simulation.antibiotic_stock, 9)

    def test_healthy_patient_wasted(self):
        simulation = self.make_simulation(0.0)
        self.assertEqual(simulation.treat(1), TREAT_WASTED)
        self.assertEqual(self.ward.patients[1].state, HEALTHY)
        self.assertEqual(simulation.antibiotic_stock, 9)

    def test_recovered_patient_wasted(self):
        self.ward.patients[1].infect()
        self.ward.patients[1].recover()
        simulation = self.make_simulation(0.0)
        self.assertEqual(simulation.treat(1), TREAT_WASTED)
        self.assertEqual(self.ward.patients[1].state, RECOVERED)
        self.assertEqual(simulation.antibiotic_stock, 9)

    def test_empty_stock_refused_for_healthy_patient(self):
        simulation = self.make_simulation(0.0, stock=0)
        self.assertEqual(simulation.treat(1), TREAT_REFUSED)
        self.assertEqual(simulation.antibiotic_stock, 0)

    def test_treat_result_does_not_reveal_healthy(self):
        self.ward.patients[2].infect(resistant=True)
        simulation = self.make_simulation(0.0)
        self.assertEqual(simulation.treat(1), simulation.treat(2))

    def test_empty_stock_refused(self):
        self.ward.patients[1].infect()
        simulation = self.make_simulation(0.0, stock=0)
        self.assertEqual(simulation.treat(1), TREAT_REFUSED)
        self.assertEqual(self.ward.patients[1].state, INFECTED_SENSITIVE)
        self.assertEqual(simulation.antibiotic_stock, 0)

    def test_stock_runs_out(self):
        for patient_id in (1, 2, 3):
            self.ward.patients[patient_id].infect()
        simulation = self.make_simulation(0.0, stock=2)
        self.assertEqual(simulation.treat(1), TREAT_CURED)
        self.assertEqual(simulation.treat(2), TREAT_CURED)
        self.assertEqual(simulation.treat(3), TREAT_REFUSED)
        self.assertEqual(self.ward.patients[3].state, INFECTED_SENSITIVE)
        self.assertEqual(simulation.antibiotic_stock, 0)

    def test_unknown_patient_raises(self):
        simulation = self.make_simulation(0.0)
        with self.assertRaises(ValueError):
            simulation.treat(99)

    def test_refused_and_wasted_do_not_use_the_rng(self):
        self.ward.patients[2].infect(resistant=True)
        simulation = self.make_simulation(0.5, seed=7)
        reference = Simulation(Ward(), seed=7)
        simulation.treat(1)
        simulation.treat(2)
        self.assertEqual(simulation.rng.random(), reference.rng.random())

    def test_sensitive_treatment_uses_one_roll(self):
        self.ward.patients[1].infect()
        simulation = self.make_simulation(0.5, seed=7)
        reference = Simulation(Ward(), seed=7)
        reference.rng.random()
        simulation.treat(1)
        self.assertEqual(simulation.rng.random(), reference.rng.random())

    def test_same_seed_same_outcomes(self):
        outcomes = []
        for _ in range(2):
            ward = Ward()
            for patient_id in range(1, 21):
                ward.add_patient(patient_id)
                ward.patients[patient_id].infect()
            simulation = Simulation(ward, seed=3, antibiotic_stock=20, mutation_probability=0.5)
            outcomes.append([simulation.treat(patient_id) for patient_id in range(1, 21)])
        self.assertEqual(outcomes[0], outcomes[1])
        self.assertIn(TREAT_MUTATED, outcomes[0])
        self.assertIn(TREAT_CURED, outcomes[0])


class TestIsolation(unittest.TestCase):

    def setUp(self):
        self.ward = Ward()
        for patient_id in range(1, 6):
            self.ward.add_patient(patient_id)

    def make_simulation(self, capacity=3):
        return Simulation(self.ward, isolation_capacity=capacity)

    def test_default_capacity(self):
        self.assertEqual(Simulation(self.ward).isolation_capacity, 3)

    def test_isolate_sets_flag(self):
        simulation = self.make_simulation()
        self.assertTrue(simulation.isolate(1))
        self.assertTrue(self.ward.patients[1].isolated)

    def test_isolate_twice_refused(self):
        simulation = self.make_simulation()
        simulation.isolate(1)
        self.assertFalse(simulation.isolate(1))
        self.assertTrue(self.ward.patients[1].isolated)

    def test_capacity_limit(self):
        simulation = self.make_simulation(capacity=2)
        self.assertTrue(simulation.isolate(1))
        self.assertTrue(simulation.isolate(2))
        self.assertFalse(simulation.isolate(3))
        self.assertFalse(self.ward.patients[3].isolated)

    def test_release_frees_a_place(self):
        simulation = self.make_simulation(capacity=1)
        simulation.isolate(1)
        self.assertFalse(simulation.isolate(2))
        self.assertTrue(simulation.release(1))
        self.assertFalse(self.ward.patients[1].isolated)
        self.assertTrue(simulation.isolate(2))

    def test_release_not_isolated_refused(self):
        simulation = self.make_simulation()
        self.assertFalse(simulation.release(1))
        self.assertFalse(self.ward.patients[1].isolated)

    def test_zero_capacity_refuses_everything(self):
        simulation = self.make_simulation(capacity=0)
        self.assertFalse(simulation.isolate(1))
        self.assertFalse(self.ward.patients[1].isolated)

    def test_negative_capacity_refuses_everything(self):
        simulation = self.make_simulation(capacity=-1)
        self.assertFalse(simulation.isolate(1))

    def test_isolate_unknown_patient_raises(self):
        simulation = self.make_simulation()
        with self.assertRaises(ValueError):
            simulation.isolate(99)

    def test_release_unknown_patient_raises(self):
        simulation = self.make_simulation()
        with self.assertRaises(ValueError):
            simulation.release(99)

    def test_isolating_healthy_patient_allowed(self):
        simulation = self.make_simulation()
        self.assertEqual(self.ward.patients[1].state, HEALTHY)
        self.assertTrue(simulation.isolate(1))

    def test_isolated_patient_is_not_infected_by_spread(self):
        self.ward.add_contact(1, 2)
        self.ward.patients[1].infect()
        simulation = Simulation(self.ward, spread_probability=1.0)
        simulation.isolate(2)
        self.assertEqual(simulation.step(), [])
        simulation.release(2)
        self.assertEqual(simulation.step(), [2])


class TestDetection(unittest.TestCase):

    def setUp(self):
        self.ward = Ward()
        for patient_id in range(1, 4):
            self.ward.add_patient(patient_id)

    def test_default_delay(self):
        self.assertEqual(Simulation(self.ward).detection_delay, 2)

    def test_not_detected_at_first(self):
        self.ward.patients[1].infect()
        self.assertFalse(self.ward.patients[1].detected)

    def test_detected_after_delay(self):
        self.ward.patients[1].infect()
        simulation = Simulation(self.ward, spread_probability=0.0, detection_delay=2)
        simulation.step()
        self.assertFalse(self.ward.patients[1].detected)
        simulation.step()
        self.assertTrue(self.ward.patients[1].detected)

    def test_healthy_patient_never_detected(self):
        simulation = Simulation(self.ward, spread_probability=0.0, detection_delay=2)
        for _ in range(5):
            simulation.step()
        self.assertFalse(self.ward.patients[1].detected)

    def test_healthy_patient_not_detected_with_zero_delay(self):
        self.ward.patients[1].infect()
        simulation = Simulation(self.ward, spread_probability=0.0, detection_delay=0)
        simulation.step()
        self.assertTrue(self.ward.patients[1].detected)
        self.assertFalse(self.ward.patients[2].detected)
        self.assertFalse(self.ward.patients[3].detected)

    def test_new_infection_is_hidden_for_a_while(self):
        self.ward.add_contact(1, 2)
        self.ward.patients[1].infect()
        simulation = Simulation(self.ward, spread_probability=1.0, detection_delay=2)
        self.assertEqual(simulation.step(), [2])
        self.assertFalse(self.ward.patients[2].detected)
        simulation.step()
        self.assertFalse(self.ward.patients[2].detected)
        simulation.step()
        self.assertTrue(self.ward.patients[2].detected)

    def test_cure_clears_detection(self):
        self.ward.patients[1].infect()
        simulation = Simulation(self.ward, spread_probability=0.0, detection_delay=1, mutation_probability=0.0)
        simulation.step()
        self.assertTrue(self.ward.patients[1].detected)
        simulation.treat(1)
        self.assertFalse(self.ward.patients[1].detected)

    def test_mutation_keeps_detection(self):
        self.ward.patients[1].infect()
        simulation = Simulation(self.ward, spread_probability=0.0, detection_delay=1, mutation_probability=1.0)
        simulation.step()
        simulation.treat(1)
        self.assertEqual(self.ward.patients[1].state, INFECTED_RESISTANT)
        self.assertTrue(self.ward.patients[1].detected)


if __name__ == "__main__":
    unittest.main()