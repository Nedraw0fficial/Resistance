#Projet : Résistance
#Auteurs : Louison GOULARD

from settings import MIN_ZOOM, MAX_ZOOM, ZOOM_STEP


class View:

    def __init__(self, zoom=1.0, offset_x=0.0, offset_y=0.0):
        self.zoom = zoom
        self.offset_x = offset_x
        self.offset_y = offset_y

    def world_to_screen(self, x, y):
        return (x * self.zoom + self.offset_x, y * self.zoom + self.offset_y)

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
    if not positions:
        return View()
    xs = [p[0] for p in positions.values()]
    ys = [p[1] for p in positions.values()]
    min_x = min(xs)
    min_y = min(ys)
    max_x = max(xs)
    max_y = max(ys)
    box_width = max_x - min_x
    box_height = max_y - min_y
    candidates = []
    if box_width > 0:
        candidates.append((width - 2 * margin) / box_width)
    if box_height > 0:
        candidates.append((height - 2 * margin) / box_height)
    if not candidates:
        zoom = 1.0
    else:
        zoom = max(MIN_ZOOM, min(min(candidates), MAX_ZOOM))
    center_x = (min_x + max_x) / 2
    center_y = (min_y + max_y) / 2
    offset_x = width / 2 - center_x * zoom
    offset_y = height / 2 - center_y * zoom
    return View(zoom, offset_x, offset_y)

def wheel_factor(delta=0, button=0):
    zoom_step = ZOOM_STEP
    if delta > 0 or button == 4:
        zoom_step *= 1.2
        return zoom_step
    if delta < 0 or button == 5:
        zoom_step *= 1.2
        return 1 / zoom_step
    return 1.0