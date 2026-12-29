#Projet : Résistance
#Auteurs : Timothé CORMIER, Louison GOULARD

import tkinter as tk
import scenario
from simulation import Simulation
from layout import circle_layout
from appearance import node_color, label_color
from settings import WIDTH, HEIGHT, MARGIN, NODE_RADIUS, BACKGROUND_COLOR, OUTLINE_COLOR, ICON_PATH, GLOBAL_FONT, MONOTONE_FONT


def draw_ward(canvas, simulation):
    canvas.delete("all")
    patients = simulation.ward.patients
    positions = circle_layout(patients, WIDTH, HEIGHT, MARGIN)
    for patient_id in sorted(patients):
        patient = patients[patient_id]
        x, y = positions[patient_id]
        canvas.create_oval(x - NODE_RADIUS, y - NODE_RADIUS, x + NODE_RADIUS, y + NODE_RADIUS, fill=node_color(patient), outline=OUTLINE_COLOR, width=2)
        canvas.create_text(x, y, text=str(patient_id), fill=label_color(patient), font=(GLOBAL_FONT, 13))


def main():
    root = tk.Tk()
    root.title("Résistance")
    try:
        root.iconbitmap(ICON_PATH)
    except tk.TclError:
        pass

    canvas = tk.Canvas(root, height=HEIGHT, width=WIDTH, background=BACKGROUND_COLOR)
    canvas.pack()
    ward = scenario.build_ward(seed=0)
    simulation = Simulation(ward, seed=0)
    draw_ward(canvas, simulation)

    root.mainloop()


if __name__ == "__main__":
    main()
