#Projet : Résistance
#Auteurs : Louison GOULARD, Timothé CORMIER

import ward, random
from simulation import Simulation
from patient import HEALTHY, INFECTED_RESISTANT, INFECTED_SENSITIVE, RECOVERED


LABELS = {HEALTHY:"sain", INFECTED_RESISTANT:"infecté (résistant)", INFECTED_SENSITIVE:"infecté (sensible)", RECOVERED:"rétabli"}

def build_ward(seed=0):
    w = ward.Ward()
    rng = random.Random(seed)
    for patient_id in range(1,13):
        w.add_patient(patient_id)
    for p in w.patients.values():
        for i in range(rng.randint(3, 8)):
            random_contact = rng.randint(1,12)
            if random_contact != p.patient_id:
                w.add_contact(p.patient_id, random_contact)
    w.patients[1].infect()
    return w

def show_ward(simulation):
    print(f"Jour {simulation.day}")
    print(f"Antibiotiques : {simulation.antibiotic_stock}")
    capacity = simulation.isolation_capacity
    for p in simulation.ward.patients.values():
        if p.isolated:
            capacity -= 1
    print(f"Isolements restants : {capacity}")
    for patient_id in sorted(simulation.ward.patients):
        p = simulation.ward.patients[patient_id]
        print(f"ID: {p.patient_id}, {LABELS[p.state]}, {'X' if p.isolated else ''}")
    

if __name__ == "__main__":
    ward = build_ward(seed=0)
    simulation = Simulation(ward, seed=0)
    show_ward(simulation)