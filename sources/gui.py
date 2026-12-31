#Projet : Résistance
#Auteurs : Timothé CORMIER, Louison GOULARD

import tkinter as tk
from PIL import ImageTk
from view import fit_view
from render import render_ward
import scenario
from simulation import Simulation
from layout import spring_layout
from settings import WIDTH, HEIGHT, MARGIN, ICON_PATH


def show_image(label, image):
    photo = ImageTk.PhotoImage(image)
    label.configure(image=photo)
    label.photo = photo


def main():

    root = tk.Tk()
    root.title("Résistance")
    root.geometry(f"{WIDTH}x{HEIGHT}")
    root.minsize(400, 300)
    try:
        root.iconbitmap(ICON_PATH)
    except tk.TclError:
        pass

    ward = scenario.build_ward(seed=0)
    simulation = Simulation(ward, seed=0)
    positions = spring_layout(simulation.ward.patients, simulation.ward.contacts, WIDTH, HEIGHT, MARGIN)
    simulation.isolate(7)
    label = tk.Label(root, borderwidth=0)
    label.place(x=0, y=0, relwidth=1, relheight=1)

    def redraw():
        width = label.winfo_width()
        height = label.winfo_height()
        if width < 2 or height < 2:
            return
        view = fit_view(positions, width, height, MARGIN)
        show_image(label, render_ward(simulation, positions, view, width, height))

    pending = None
    def on_resize(event):
        nonlocal pending
        if pending is not None:
            root.after_cancel(pending)
        pending = root.after(60, redraw)

    label.bind("<Configure>", on_resize)


    root.mainloop()


if __name__ == "__main__":
    main()
