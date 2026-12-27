#Projet : Résistance
#Auteurs : Louison GOULARD

import random
from patient import HEALTHY, INFECTED_RESISTANT, INFECTED_SENSITIVE, RECOVERED

class Simulation:

    def __init__(self, ward, seed=0, spread_probability=0.3):
        self.ward = ward
        self.spread_probability = spread_probability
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

    def step(self):
        for p in self.ward.patients.values():
            p.next_day()
        newly_infected = self.spread()
        self.day += 1
        return newly_infected
        
                            
