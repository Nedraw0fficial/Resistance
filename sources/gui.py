#Projet : Résistance
#Auteurs : Timothé CORMIER

import tkinter as tk

WIDTH = 900
HEIGHT = 600

def main():
    root = tk.Tk()
    root.title("Résistance")

    canvas = tk.Canvas(root, height=HEIGHT, width=WIDTH, background="#cbc8f7")
    canvas.pack()

    root.mainloop()


if __name__ == "__main__":
    main()
