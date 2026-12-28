#!/usr/bin/env python3
"""Детальный план тракта нити — накладывает подписи на механизм_top.png.

Запуск из корня проекта:
  python3 models/make_detail.py

Исходник: docs/nagra/mechanism_top.png (генерируется OpenSCAD)
"""
from PIL import Image, ImageDraw, ImageFont
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', 'docs', 'nagra', 'mechanism_top.png')
im = Image.open(SRC).convert('RGB')

# калибровка сцены (px0, py1 — нижний левый угол сцены; SX0, SY0 — координаты сцены)
# по центру кадра и масштабу: проверено на снимке (сцена 520x245 в 1800x850)
px0, py1 = 532, 596
SX0, SY0 = -110, -122.5
S = 736.0 / 520.0

def PXC(scene_x): return px0 + (scene_x - SX0) * S
def PYC(scene_y): return py1 - (scene_y - SY0) * S

# Crop window (scene coords)
cx0, cy_top, cx1, cy_bot = -90, 105, 390, -105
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
    draw.line([(ax, ay), (bx, by)], fill=color, width=3)
    r = 4
    draw.ellipse([bx-r, by-r, bx+r, by+r], fill=color)

draw.text((canvas_w//2, 24), "Тракт нити — Nagra (плоские катушки, без канавок)",
          font=title_font, fill=INK, anchor='mm')

top_labels = [
    ("Натяжитель с V-вырезом", 0.20, GREY, 150, 45),
    ("Пруток 1.75 мм по деке", 0.52, ORANGE, 172, 20),
    ("Натяжитель",            0.80, GREY, 168, 45),
]
for text, frac, color, s_x, s_y in top_labels:
    lx, ly = canvas_w * frac, 60
    draw.text((lx, ly), text, font=font, fill=color, anchor='mm')
    leader(lx, ly + 18, CW(s_x), CH(s_y), color)

bot_labels = [
    ("KY-010 (датчик прутка)", 0.22, RED, 126, 20),
    ("Плоский диск Ø200",     0.50, ACCENT, 20, -78),
    ("Приёмник (спираль)",    0.80, ACCENT, 280, -78),
]
for text, frac, color, s_x, s_y in bot_labels:
    lx, ly = canvas_w * frac, canvas.height - 38
    draw.text((lx, ly), text, font=font, fill=color, anchor='mm')
    leader(lx, ly - 18, CW(s_x), CH(s_y), color)

canvas.save(os.path.join(HERE, '..', 'docs', 'nagra', 'mechanism_detail.png'))
print("saved", canvas.size)
