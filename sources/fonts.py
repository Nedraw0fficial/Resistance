#Projet : Résistance
#Auteurs : Louison GOULARD

import sys, ctypes


def load_font_file(path):
    if sys.platform == "win32":
        ctypes.windll.gdi32.AddFontResourceExW(str(path), 0x10, 0)

def choose_family(preferred, fallbacks, installed):
    if preferred in installed:
        return preferred
    elif fallbacks:
        for f in fallbacks:
            if f in installed:
                return f
        return "TkDefaultFont"
    return "TkDefaultFont"
