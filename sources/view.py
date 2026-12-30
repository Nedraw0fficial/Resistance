#Projet : Résistance
#Auteurs : Louison GOULARD

from settings import MIN_ZOOM, MAX_ZOOM


class View:

    def __init__(self, zoom=1.0, offset_x=0.0, offset_y=0.0):
        self.zoom = zoom
        self.offset_x = offset_x
        self.offset_y = offset_y

    def world_to_scren(self, x, y):
        return (x * self.zoom + self.offset_x, y * self.zoom + self.offset_x)

    def screen_to_world(self, sx, sy):
        return ((sx - self.offset_x) / self.zoom, (sy - self.offset_y) / self.zoom)

    def pan(self, dx, dy):
        self.offset_x += dx
        self.offset_y += dy

    def zoom_at(self, factor, cursor_x, cursor_y):
        if factor <= 0:
            raise ValueError(f"Expected positive zoom factor but got '{factor}'")
        (x, y) = self.screen_to_world(cursor_x, cursor_y)
        self.zoom = max(MIN_ZOOM, min(self.zoom * factor, MAX_ZOOM))
        self.offset_x = cursor_x - x * self.zoom
        self.offset_y = cursor_y - y * self.zoom

def fit_view(positions, width, height, margin):
    ...