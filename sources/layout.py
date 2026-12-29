#Projet : Résistance
#Auteurs : Timothé CORMIER

import math


def circle_layout(patient_ids, width, height, margin=60):
    ids = sorted(patient_ids)
    if not ids:
        return {}
    centre = (round(width/2), round(height/2))
    if len(ids) == 1:
        return {ids[0]: centre}
    radius = min(width, height) / 2 - margin
    patient_positions = {}
    for index, patient_id in enumerate(ids):
        angle = 2 * math.pi * index / len(ids) - math.pi / 2
        x = centre[0] + radius * math.cos(angle)
        y = centre[1] + radius * math.sin(angle)
        patient_positions[patient_id] = (round(x), round(y))
    return patient_positions
