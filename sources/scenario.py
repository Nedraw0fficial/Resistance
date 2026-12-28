#Projet : Résistance
#Auteurs : Timothé CORMIER, Louison GOULARD

import random
from ward import Ward


def build_ward(patient_count=12, min_contacts=1, max_contacts=3, initial_infected=1, seed=0):
    if patient_count < 1 or initial_infected < 1 or initial_infected > patient_count or min_contacts < 0 or min_contacts > max_contacts:
        raise ValueError("Impossible paremeter values were used!")
    rng = random.Random(seed)
    w = Ward()
    for patient_id in range(1, patient_count+1):
        w.add_patient(patient_id)
    for patient in w.patients.values():
        amount_of_contacts = rng.randint(min_contacts, max_contacts)
        for i in range(amount_of_contacts):
            contact = rng.randint(1, patient_count)
            if contact == patient.patient_id:
                continue
            w.add_contact(patient.patient_id, contact)
    infected_patients = rng.sample(range(1, patient_count + 1), initial_infected)
    for infected in infected_patients:
        w.patients[infected].infect()
    return w

w = build_ward(patient_count=5, initial_infected=5)
print(len(w.patients))
print(w.count_by_state())
print(w.infected_ids())
print(w.contacts)