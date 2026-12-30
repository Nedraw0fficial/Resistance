#Projet : Résistance
#Auteurs : Timothé CORMIER, Louison GOULARD

import math, random
from settings import LAYOUT_MIN_SPACING, LAYOUT_GRAVITY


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

def spring_layout(patient_ids, contacts, width, height, margin=60, iterations=200, seed=0):
    ids = sorted(patient_ids)
    if not ids:
        return {}
    centre = (round(width/2), round(height/2))
    if len(ids) == 1:
        return {ids[0]: centre}
    rng = random.Random(seed)
    left, right, top, bottom = margin, width - margin, margin, height - margin
    patient_positions = {}
    for patient_id in ids:
        x = rng.uniform(left, right)
        y = rng.uniform(top, bottom)
        patient_positions[patient_id] = [x, y]
    area = ((right - left) * (bottom - top))
    n = len(ids)
    k = max(math.sqrt(area / n), LAYOUT_MIN_SPACING)
    t0 = width / 10
    for step in range(iterations):
        t = t0 * (1 - step / iterations)
        displacement = {patient_id: [0, 0] for patient_id in ids}
        for i in range(n):
            for j in range(i + 1, n):
                a = ids[i]
                b = ids[j]
                dx = patient_positions[a][0] - patient_positions[b][0]
                dy = patient_positions[a][1] - patient_positions[b][1]
                distance = max(math.hypot(dx, dy), 0.01)
                force = k * k / distance
                displacement[a][0] += dx / distance * force
                displacement[a][1] += dy / distance * force
                displacement[b][0] -= dx / distance * force
                displacement[b][1] -= dy / distance * force
        for a in ids:
            for b in contacts.get(a, ()):
                if b > a and b in patient_positions:
                    dx = patient_positions[a][0] - patient_positions[b][0]
                    dy = patient_positions[a][1] - patient_positions[b][1]
                    distance = max(math.hypot(dx, dy), 0.01)
                    force = distance * distance / k
                    displacement[a][0] -= dx / distance * force
                    displacement[a][1] -= dy / distance * force
                    displacement[b][0] += dx / distance * force
                    displacement[b][1] += dy / distance * force
        for patient_id in ids:
            displacement[patient_id][0] -= ((patient_positions[patient_id][0] - centre[0]) * LAYOUT_GRAVITY * k)
            displacement[patient_id][1] -= ((patient_positions[patient_id][1] - centre[1]) * LAYOUT_GRAVITY * k)
            length = math.hypot(displacement[patient_id][0], displacement[patient_id][1])
            if length > 0:
                move = min(length, t)
                patient_positions[patient_id][0] += displacement[patient_id][0] / length * move
                patient_positions[patient_id][1] += displacement[patient_id][1] / length * move
    return {patient_id: (round(patient_positions[patient_id][0]), round(patient_positions[patient_id][1])) for patient_id in ids}
