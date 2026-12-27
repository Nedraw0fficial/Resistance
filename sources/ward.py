#Projet : Résistance
#Auteurs : Louison GOULARD

from patient import Patient, HEALTHY, INFECTED_RESISTANT, INFECTED_SENSITIVE, RECOVERED


class Ward:

    def __init__(self):
        self.patients = {}
        self.contacts = {}

    def add_patient(self, patient_id):
        if patient_id in self.patients:
            raise ValueError(f"Patient with ID {patient_id} already taken")
        self.patients[patient_id] = Patient(patient_id)
        self.contacts[patient_id] = set()
        return self.patients[patient_id]

    def add_contact(self, id_a, id_b):
        if id_a not in self.patients or id_b not in self.patients:
            raise ValueError(f"Unknown patient: {id_a} or {id_b}")
        if id_a == id_b:
            raise ValueError("Cannot put a patient in contact with himself!")
        self.contacts[id_a].add(id_b)
        self.contacts[id_b].add(id_a)

    def get_contacts(self, patient_id):
        if patient_id not in self.patients:
            raise ValueError(f"Patient with ID {patient_id} does not exist")
        return sorted(self.contacts[patient_id])

    def count_by_state(self):
        counts = {HEALTHY:0, INFECTED_RESISTANT:0, INFECTED_SENSITIVE:0, RECOVERED:0}
        for p in self.patients.values():
            counts[p.state] += 1
        return counts

    def infected_ids(self):
        infected = []
        for p in self.patients.values():
            if p.is_infected():
                infected.append(p.patient_id)
        return sorted(infected)
