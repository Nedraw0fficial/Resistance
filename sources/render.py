#Projet : Résistance
#Auteurs : Louison GOULARD

from PIL import Image, ImageDraw, ImageFont
import functools
import math
from settings import SUPERSAMPLE, GLOBAL_FONT_FILE, BACKGROUND_COLOR, NODE_RADIUS, OUTLINE_COLOR, ISOLATED_COLOR, EDGE_COLOR, EDGE_WIDTH, ISOLATED_DASH, ISOLATED_GAP, NODE_FONT_SIZE
from appearance import node_color, label_color

@functools.lru_cache(maxsize=None)
def cache_font(size):
    return ImageFont.truetype(str(GLOBAL_FONT_FILE), size)

def load_font(size):
    return cache_font(max(1, round(size)))

def fit_font_size(text, max_width, base_size):
    length = load_font(base_size).getlength(text)
    if length <= max_width:
        return base_size
    return base_size * max_width / length

def to_pixels(position, view, supersample):
    sx, sy = view.world_to_screen(position[0], position[1])
    return (sx * supersample, sy * supersample)

def dash_segments(start, end, dash_length, gap_length):
    dx = end[0] - start[0]
    dy = end[1] - start[1]
    length = math.hypot(dx, dy)
    if length == 0:
        return []
    ux, uy = (dx / length, dy / length)
    position = 0
    segments = []
    while position < length:
        sx = start[0] + ux * position
        sy = start[1] + uy * position
        distance = min(position + dash_length, length)
        ex = start[0] + ux * distance
        ey = start[1] + uy * distance
        segments.append(((sx, sy),(ex, ey)))
        position += dash_length + gap_length
    return segments

def render_ward(simulation, positions, view, width, height, supersample=SUPERSAMPLE):
    image = Image.new("RGB", (width * supersample, height * supersample), BACKGROUND_COLOR)
    draw = ImageDraw.Draw(image)

    patients = simulation.ward.patients
    for patient_id in sorted(patients):
            for contact_id in simulation.ward.get_contacts(patient_id):
                if contact_id > patient_id:
                    pPos = to_pixels(positions[patient_id], view, supersample)
                    cPos = to_pixels(positions[contact_id], view, supersample)
                    if patients[patient_id].isolated or patients[contact_id].isolated:
                        for a, b in dash_segments(pPos, cPos, ISOLATED_DASH * view.zoom * supersample, ISOLATED_GAP * view.zoom * supersample):
                            draw.line([a, b], fill=ISOLATED_COLOR, width=max(1,round(EDGE_WIDTH * view.zoom * supersample /2)))
                    else:
                        draw.line([pPos, cPos], fill=EDGE_COLOR, width=max(1, round(EDGE_WIDTH * view.zoom * supersample)))
    for patient_id in sorted(patients):
        patient = patients[patient_id]
        sx, sy = to_pixels(positions[patient_id], view, supersample)
        r = NODE_RADIUS * view.zoom * supersample
        draw.ellipse((sx - r, sy - r, sx + r, sy + r), fill=node_color(patient), width=(max(1, round(2 * supersample * 1.5))), outline=(OUTLINE_COLOR if not patient.isolated else ISOLATED_COLOR))
        draw.text((sx, sy), str(patient_id), fill=label_color(patient), font=load_font(fit_font_size(str(patient_id), 2 * NODE_RADIUS * view.zoom * supersample, NODE_FONT_SIZE * view.zoom * supersample)), anchor="mm")

    image = image.resize((width, height), Image.Resampling.LANCZOS)
    return image


if __name__ == "__main__":
    import scenario
    from simulation import Simulation
    from layout import spring_layout
    from view import fit_view
    ward = scenario.build_ward(seed=0)
    simulation = Simulation(ward, seed=0)
    simulation.isolate(7)
    positions = spring_layout(ward.patients, ward.contacts, 1280, 720)
    view = fit_view(positions, 1280, 720, 60)
    render_ward(simulation, positions, view, 1280, 720).save("test.png")