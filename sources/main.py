#Projet : Résistance
#Auteurs : Louison GOULARD, Timothé CORMIER

import ward, random
from simulation import Simulation
from patient import HEALTHY, INFECTED_RESISTANT, INFECTED_SENSITIVE, RECOVERED
from simulation import TREAT_CURED, TREAT_MUTATED, TREAT_REFUSED, TREAT_WASTED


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
        print(f"ID: {p.patient_id}, {LABELS[p.state] if p.detected else '?'} {'[isolé]' if p.isolated else ''}")

def play(simulation):
    while True:
        if simulation.day >= 30 or simulation.ward.infected_ids() == []:
                    print("Fin de partie, limite de temps atteint ou l'infection s'est arrêtée.")
                    break
        show_ward(simulation)
        command = input(">").split()
        if not command:
            continue
        elif command == ['help']:
            print("-=-=- COMMANDES -=-=-\n> t [ID] --- traite le patient portant ledit ID\n> i [ID] --- isole le patient portant ledit ID\n> r [ID] --- sort le patient portant ledit ID d'isolation\n> n --- termine la journée\n> q --- quitter\n-=-=-=-=-=-=-=-=-=-=-=-")
        elif command == ['q']:
            break
        elif command == ['n']:
            result = simulation.step()
            if not result:
                print("Personne de nouveau infecté.")
            else:
                print(f"Les patients aux ID suivants ont été infectés : {result}")
        elif len(command) != 2:
            print("Commande inconnue! entrez 'help' pour la liste des commandes")
        elif not command[1].isdigit():
            print("L'ID doit être un nombre entier!")
        elif command[0] == 't':
            try:
                patient_id = int(command[1])
                result = simulation.treat(patient_id)
                if result == TREAT_CURED:
                    print(f"Le patient avec ID {patient_id} a été soigné.")
                elif result == TREAT_WASTED:
                    print(f"Le traitement du patient avec ID {patient_id} a été ineffectif.")
                elif result == TREAT_MUTATED:
                    print(f"Le patient avec ID {patient_id} est devenu résistant au traitement.")
                else:
                    print("Le traitement n'a pas pu être effectué, à court d'antibiotiques.")
            except ValueError:
                print("Il n'existe pas de patient avec cet ID.")
        elif command[0] == 'i':
            try:
                patient_id = int(command[1])
                result = simulation.isolate(patient_id)
                if not result:
                    print(f"Le patient avec ID {patient_id} n'a pas pu être isolé. (plus de place en isolement/patient déjà isolé)")
                else:
                    print(f"Le patient avec ID {patient_id} est maintenant isolé.")
            except ValueError:
                print("Il n'existe pas de patient avec cet ID.")
        elif command[0] == 'r':
            try:
                patient_id = int(command[1])
                result = simulation.release(patient_id)
                if result == False:
                    print(f"Le patient avec ID {patient_id} n'est pas en isolement.")
                else:
                    print(f"Le patient avec ID {patient_id} a été relaché d'isolement.")
            except ValueError:
                print("Il n'existe pas de patient avec cet ID.")
        else:
            print("Commande inconnue! entrez 'help' pour la liste des commandes")

    summary = simulation.ward.count_by_state()
    for s in summary:
        print(f"{LABELS[s]} : {summary[s]}")


if __name__ == "__main__":
    the_ward = build_ward(seed=0)
    simulation = Simulation(the_ward, seed=0)
    play(simulation)