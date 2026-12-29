#Projet : Résistance
#Auteurs : Louison GOULARD

import sys, ctypes
import tkinter.font as tkfont


def load_font_file(path):
    if sys.platform == "win32":
        ctypes.windll.gdi32.AddFontRessourceExW(str(path), 0x10, 0)

def choose_family(preferred, fallbacks):
    if preferred in tkfont.families():
        return preferred
    elif fallbacks:
        return fallbacks[0]
    return "TkDefaultFont"
