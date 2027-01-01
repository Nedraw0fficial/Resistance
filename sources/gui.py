#Projet : Résistance
#Auteurs : Timothé CORMIER, Louison GOULARD

import tkinter as tk
from PIL import ImageTk
from view import fit_view
from render import render_ward
import scenario
from simulation import Simulation
from layout import spring_layout
from settings import WIDTH, HEIGHT, MARGIN, ICON_PATH, SUPERSAMPLE, BACKGROUND_COLOR
from view import wheel_factor


def show_image(canvas, item, image):
    photo = ImageTk.PhotoImage(image)
    canvas.itemconfigure(item, image=photo)
    canvas.photo = photo


def main():

    root = tk.Tk()
    root.title("Résistance")
    root.geometry(f"{WIDTH}x{HEIGHT}")
    root.minsize(400, 300)
    root.configure(background=BACKGROUND_COLOR)
    try:
        root.iconbitmap(ICON_PATH)
    except tk.TclError:
        pass

    ward = scenario.build_ward(seed=0)
    simulation = Simulation(ward, seed=0)
    positions = spring_layout(simulation.ward.patients, simulation.ward.contacts, WIDTH, HEIGHT, MARGIN)
    simulation.isolate(7)
    canvas = tk.Canvas(root, highlightthickness=0, borderwidth=0, background=BACKGROUND_COLOR)
    canvas.pack(fill="both", expand=True)
    item = canvas.create_image(0, 0, anchor="nw")

    view = None
    auto_fit = True

    def redraw(quality=SUPERSAMPLE):
        nonlocal view
        width = canvas.winfo_width()
        height = canvas.winfo_height()
        if width < 2 or height < 2:
            return
        if view is None or auto_fit:
            view = fit_view(positions, width, height, MARGIN)
        show_image(canvas, item, render_ward(simulation, positions, view, width, height, quality))

    start = [0, 0]
    offset = [0, 0]

    def on_press(event):
        start[0] = event.x_root
        start[1] = event.y_root
        offset[0] = 0
        offset[1] = 0

    def on_drag(event):
        offset[0] = event.x_root - start[0]
        offset[1] = event.y_root - start[1]
        canvas.coords(item, offset[0], offset[1])
    
    def on_release(event):
        nonlocal auto_fit
        if offset[0] == 0 and offset[1] == 0:
            return
        auto_fit = False
        view.pan(offset[0], offset[1])
        redraw()
        canvas.coords(item, 0, 0)

    canvas.bind("<ButtonPress-1>", on_press)
    canvas.bind("<B1-Motion>", on_drag)
    canvas.bind("<ButtonRelease-1>", on_release)

    zoom_job = None
    sharp_job = None

    def draw_zoom():
        nonlocal zoom_job
        zoom_job = None
        redraw(1)

    def draw_sharp():
        nonlocal sharp_job
        sharp_job = None
        redraw()

    def on_wheel(event):
        nonlocal auto_fit, zoom_job, sharp_job
        factor = wheel_factor(getattr(event, "delta", 0), getattr(event, "num", 0))
        if factor == 1.0:
            return
        auto_fit = False
        view.zoom_at(factor, event.x, event.y)
        if zoom_job is None:
            zoom_job = root.after_idle(draw_zoom)
        if sharp_job is not None:
            root.after_cancel(sharp_job)
        sharp_job = root.after(200, draw_sharp)

    canvas.bind("<MouseWheel>", on_wheel)
    canvas.bind("<Button-4>", on_wheel)
    canvas.bind("<Button-5>", on_wheel)

    pending = None

    def on_resize(event):
        nonlocal pending
        if pending is not None:
            root.after_cancel(pending)
        pending = root.after(60, redraw)

    canvas.bind("<Configure>", on_resize)


    root.mainloop()


if __name__ == "__main__":
    main()
