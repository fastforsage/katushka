#!/usr/bin/env python3
"""Детальный план тракта нити и укладчика — накладывает подписи на механизм_top.png.

Запуск из корня проекта:
  python3 models/make_detail.py

Исходник: docs/nagra/mechanism_top.png (генерируется OpenSCAD:
  DISPLAY=:99 openscad -o docs/nagra/mechanism_top.png \
    models/nagra_mechanism.scad --camera 150,0,900,150,0,0 --viewall --imgsize 1800,850)
"""
from PIL import Image, ImageDraw, ImageFont

import os
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', 'docs', 'nagra', 'mechanism_top.png')
im = Image.open(SRC).convert('RGB')

px0, py1 = 533, 597
SX0, SY0 = -110, -122.5
S = (1266 - 533) / 520.0  # px per scene-mm

def PXC(scene_x): return px0 + (scene_x - SX0) * S
def PYC(scene_y): return py1 - (scene_y - SY0) * S

# Crop window (scene coords)
cx0, cy_top, cx1, cy_bot = -5, 85, 215, -85
crop_img = im.crop((int(PXC(cx0)), int(PYC(cy_top)), int(PXC(cx1)), int(PYC(cy_bot))))
SCALE = 3
crop_img = crop_img.resize((crop_img.width*SCALE, crop_img.height*SCALE), Image.LANCZOS)

PAD_X, PAD_T, PAD_B = 110, 85, 75
canvas = Image.new('RGB', (crop_img.width + 2*PAD_X, crop_img.height + PAD_T + PAD_B), (255, 255, 229))
canvas.paste(crop_img, (PAD_X, PAD_T))

def CW(scene_x): return PAD_X + (scene_x - cx0) * S * SCALE
def CH(scene_y): return PAD_T + (cy_top - scene_y) * S * SCALE

draw = ImageDraw.Draw(canvas)
INK = (28, 28, 34); ACCENT = (10, 132, 255); RED = (231, 76, 60)
ORANGE = (224, 123, 57); GREY = (70, 70, 78)

font = ImageFont.truetype('/usr/share/fonts/opensans/OpenSans-SemiBold.ttf', 24)
title_font = ImageFont.truetype('/usr/share/fonts/opensans/OpenSans-Bold.ttf', 30)

canvas_w = canvas.width

def leader(ax, ay, bx, by, color):
    """anchor (canvas px) -> target (canvas px)"""
    draw.line([(ax, ay), (bx, by)], fill=color, width=3)
    r = 4
    draw.ellipse([bx-r, by-r, bx+r, by+r], fill=color)

# Title (centered strip above top labels)
draw.text((canvas_w//2, 24), "Тракт нити и укладчик — Nagra", font=title_font, fill=INK, anchor='mm')

# Top labels (canvas y = 60)
top_labels = [
    ("Натяжитель с V-канавкой", 0.22, INK, 80, 30),
    ("Рычаг сервы",            0.52, ACCENT, 140, 18),
    ("Пруток 175 мкм",          0.82, ORANGE, 205, 26),
]
for text, frac, color, s_x, s_y in top_labels:
    lx, ly = canvas_w * frac, 60
    draw.text((lx, ly), text, font=font, fill=color, anchor='mm')
    leader(lx, ly + 18, CW(s_x), CH(s_y), color)

# Bottom labels (canvas y = canvas.height - 38)
bot_labels = [
    ("KY-010 (датчик прутка)", 0.22, RED, 55, 14),
    ("Глазок рычага",          0.50, ACCENT, 100, 20),
    ("Канавка нити, 6 мм",     0.80, GREY, 160, 16),
]
for text, frac, color, s_x, s_y in bot_labels:
    lx, ly = canvas_w * frac, canvas.height - 38
    draw.text((lx, ly), text, font=font, fill=color, anchor='mm')
    leader(lx, ly - 18, CW(s_x), CH(s_y), color)

canvas.save(os.path.join(HERE, '..', 'docs', 'nagra', 'mechanism_detail.png'))
print("saved", canvas.size)
