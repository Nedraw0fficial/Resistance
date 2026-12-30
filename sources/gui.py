#Projet : Résistance
#Auteurs : Timothé CORMIER, Louison GOULARD

import tkinter as tk
import tkinter.font as tkfont
import scenario
from fonts import load_font_file, choose_family
from simulation import Simulation
from layout import circle_layout
from appearance import node_color, label_color
from settings import WIDTH, HEIGHT, MARGIN, NODE_RADIUS, BACKGROUND_COLOR, OUTLINE_COLOR, ICON_PATH, NODE_FONT_SIZE, GLOBAL_FONT_FILE, GLOBAL_FONT_FALLBACKS, GLOBAL_FONT_FAMILY, EDGE_COLOR, EDGE_WIDTH


def draw_ward(canvas, simulation, font_used):
    canvas.delete("all")
    patients = simulation.ward.patients
    positions = circle_layout(patients, WIDTH, HEIGHT, MARGIN)
    for patient_id in sorted(patients):
        for contact_id in simulation.ward.get_contacts(patient_id):
            if contact_id > patient_id:
                x1, y1 = positions[patient_id]
                x2, y2 = positions[contact_id]
                canvas.create_line(x1, y1, x2, y2, fill=EDGE_COLOR, width=EDGE_WIDTH)
    for patient_id in sorted(patients):
        patient = patients[patient_id]
        x, y = positions[patient_id]
        canvas.create_oval(x - NODE_RADIUS, y - NODE_RADIUS, x + NODE_RADIUS, y + NODE_RADIUS, fill=node_color(patient), outline=OUTLINE_COLOR, width=2)
        canvas.create_text(x, y, text=str(patient_id), fill=label_color(patient), font=font_used)


def main():
    load_font_file(GLOBAL_FONT_FILE)

    root = tk.Tk()
    root.title("Résistance")
    try:
        root.iconbitmap(ICON_PATH)
    except tk.TclError:
        pass

    family = choose_family(GLOBAL_FONT_FAMILY, GLOBAL_FONT_FALLBACKS, tkfont.families())
    font = (family, NODE_FONT_SIZE)

    canvas = tk.Canvas(root, height=HEIGHT, width=WIDTH, background=BACKGROUND_COLOR)
    canvas.pack()
    ward = scenario.build_ward(seed=0)
    simulation = Simulation(ward, seed=0)
    draw_ward(canvas, simulation, font)

    root.mainloop()


if __name__ == "__main__":
    main()
