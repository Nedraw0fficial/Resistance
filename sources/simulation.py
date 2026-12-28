#Projet : Résistance
#Auteurs : Louison GOULARD

import random
from patient import HEALTHY, INFECTED_RESISTANT, RECOVERED

TREAT_CURED = "cured"
TREAT_MUTATED = "mutated"
TREAT_WASTED = "wasted"
TREAT_REFUSED = "refused"


class Simulation:

    def __init__(self, ward, seed=0, spread_probability=0.3, antibiotic_stock=10, mutation_probability=0.2, isolation_capacity=3, detection_delay=2):
        self.ward = ward
        self.spread_probability = spread_probability
        self.mutation_probability = mutation_probability
        self.antibiotic_stock = antibiotic_stock
        self.isolation_capacity = isolation_capacity
        self.detection_delay = detection_delay
        self.day = 0
        self.rng = random.Random(seed)

    def spread(self):
        new_infections = {}
        for p in self.ward.infected_ids():
            src_patient = self.ward.patients[p]
            if src_patient.isolated:
                continue
            for c in self.ward.get_contacts(p):
                contact_patient = self.ward.patients[c]
                if contact_patient.isolated or contact_patient.state != HEALTHY:
                    continue
                if c in new_infections:
                    continue
                if self.rng.random() < self.spread_probability:
                    new_infections[c] = src_patient.state == INFECTED_RESISTANT
        for n in new_infections:
            self.ward.patients[n].infect(new_infections[n])
        return sorted(new_infections)

    def treat(self, patient_id):
        if patient_id not in self.ward.patients:
            raise ValueError(f"Patient with ID {patient_id} doesn't exist")
        patient = self.ward.patients[patient_id]
        if self.antibiotic_stock == 0:
            return TREAT_REFUSED
        else:
            self.antibiotic_stock -= 1
            if patient.state in [INFECTED_RESISTANT, HEALTHY, RECOVERED]:
                return TREAT_WASTED
            elif self.rng.random() < self.mutation_probability:
                patient.become_resistant()
                return TREAT_MUTATED
            else:
                patient.recover()
                return TREAT_CURED

    def isolate(self, patient_id):
        if patient_id not in self.ward.patients:
            raise ValueError(f"Patient with ID {patient_id} doesn't exist")
        patient = self.ward.patients[patient_id]
        if patient.isolated:
            return False
        capacity = self.isolation_capacity
        for p in self.ward.patients.values():
            if p.isolated:
                capacity -= 1
        if capacity <= 0:
            return False
        patient.isolated = True
        return True

    def release(self, patient_id):
        if patient_id not in self.ward.patients:
            raise ValueError(f"Patient with ID {patient_id} doesn't exist")
        patient = self.ward.patients[patient_id]
        if not patient.isolated:
            return False
        patient.isolated = False
        return True

    def step(self):
        for p in self.ward.patients.values():
            p.next_day()
            if p.is_infected() and p.days_infected >= self.detection_delay:
                p.detected = True
        newly_infected = self.spread()
        self.day += 1
        return newly_infected
