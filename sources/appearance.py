#Projet : Résistance
#Auteurs : Louison GOULARD, Timothé CORMIER

from settings import STATE_COLORS, STATE_TEXT_COLORS, UNKNOWN_COLOR, TEXT_COLOR
from patient import HEALTHY, INFECTED_RESISTANT, INFECTED_SENSITIVE, RECOVERED

STATE_LABELS = {
    HEALTHY:"sain",
    INFECTED_RESISTANT:"infecté (résistant)",
    INFECTED_SENSITIVE:"infecté (sensible)",
    RECOVERED:"rétabli"
}

def is_visible(patient):
    return patient.detected or patient.state == RECOVERED

def node_color(patient):
    return STATE_COLORS[patient.state] if is_visible(patient) else UNKNOWN_COLOR

def state_label(patient):
    return STATE_LABELS[patient.state] if is_visible(patient) else "?"

def label_color(patient):
    return STATE_TEXT_COLORS[patient.state] if is_visible(patient) else TEXT_COLOR