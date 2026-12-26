#Projet : Résistance
#Auteurs : Louison GOULARD

HEALTHY = "healthy"
INFECTED_SENSITIVE = "infected_sensitive"
INFECTED_RESISTANT = "infected_resistant"
RECOVERED = "recovered"

class Patient:

    def __init__(self, patient_id):
        self.patient_id = patient_id
        self.state = HEALTHY
        self.isolated = False
        self.days_infected = 0

    def is_infected(self):
        return self.state == INFECTED_RESISTANT or self.state == INFECTED_SENSITIVE

    def infect(self, resistant=False):
        if self.state == HEALTHY:
            if resistant: self.state = INFECTED_RESISTANT
            else: self.state = INFECTED_SENSITIVE
            return True
        else:
            return False

    def recover(self):
        if self.state == INFECTED_SENSITIVE:
            self.state = RECOVERED
            self.days_infected = 0
            return True
        else:
            return False

    def next_day(self):
        if self.state == INFECTED_RESISTANT or self.state == INFECTED_SENSITIVE:
            self.days_infected+=1
