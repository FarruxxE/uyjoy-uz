import io
import random

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from PIL import Image, ImageDraw

from listings.models import Listing, ListingImage

W, H = 1000, 500

PALETTES = [
    {'top': (6, 95, 70), 'bottom': (4, 78, 59), 'accent': (212, 160, 23), 'line': (236, 253, 245)},
    {'top': (15, 28, 25), 'bottom': (10, 18, 16), 'accent': (251, 191, 36), 'line': (167, 243, 208)},
    {'top': (5, 150, 105), 'bottom': (6, 95, 70), 'accent': (253, 230, 138), 'line': (255, 255, 255)},
]

GROUND_Y = 440


def gradient_bg(draw, palette):
    top, bottom = palette['top'], palette['bottom']
    for y in range(H):
        t = y / H
        r = int(top[0] + (bottom[0] - top[0]) * t)
        g = int(top[1] + (bottom[1] - top[1]) * t)
        b = int(top[2] + (bottom[2] - top[2]) * t)
        draw.line([(0, y), (W, y)], fill=(r, g, b))


def draw_dots(draw):
    for x in range(20, W, 40):
        for y in range(20, H, 40):
            draw.ellipse([x, y, x + 2, y + 2], fill=(255, 255, 255, 20))


def windows(draw, bx, by, bw, bh, cols, rows, line, accent, margin=16, win_w=None, win_h=None):
    for c in range(cols):
        for r in range(rows):
            wx = bx + margin + c * ((bw - 2 * margin) / max(cols - 1, 1)) - (win_w or 20) / 2
            wy = by + margin + r * ((bh - 2 * margin) / max(rows - 1, 1)) - (win_h or 16) / 2
            lit = random.random() < 0.32
            draw.rectangle([wx, wy, wx + (win_w or 20), wy + (win_h or 16)],
                            fill=accent if lit else None, outline=line, width=2)


def draw_kvartira(draw, palette):
    line, accent = palette['line'], palette['accent']
    draw.line([(0, GROUND_Y), (W, GROUND_Y)], fill=line, width=4)
    b1 = (60, 130, 320, 310)
    draw.rectangle([b1[0], b1[1], b1[0] + b1[2], b1[1] + b1[3]], outline=line, width=6)
    windows(draw, *b1, cols=4, rows=6, line=line, accent=accent, win_w=34, win_h=26)
    b2 = (420, 60, 300, 380)
    draw.rectangle([b2[0], b2[1], b2[0] + b2[2], b2[1] + b2[3]], outline=line, width=6)
    windows(draw, *b2, cols=4, rows=8, line=line, accent=accent, win_w=32, win_h=24)
    b3 = (760, 190, 190, 250)
    draw.rectangle([b3[0], b3[1], b3[0] + b3[2], b3[1] + b3[3]], outline=line, width=6)
    windows(draw, *b3, cols=3, rows=5, line=line, accent=accent, win_w=28, win_h=22)


def draw_hovli(draw, palette):
    line, accent = palette['line'], palette['accent']
    draw.line([(0, GROUND_Y), (W, GROUND_Y)], fill=line, width=4)
    draw.polygon([(150, 260), (500, 90), (850, 260)], outline=line, width=7)
    draw.rectangle([220, 260, 780, GROUND_Y], outline=line, width=7)
    draw.rectangle([460, 320, 550, GROUND_Y], fill=accent)
    draw.rectangle([280, 320, 380, 400], outline=line, width=5)
    draw.rectangle([620, 320, 720, 400], outline=line, width=5)
    draw.line([(280, 360), (380, 360)], fill=line, width=3)
    draw.line([(330, 320), (330, 400)], fill=line, width=3)
    draw.ellipse([90, 340, 190, 440], outline=line, width=6)
    draw.ellipse([810, 350, 900, 440], outline=line, width=6)


def draw_ofis(draw, palette):
    line, accent = palette['line'], palette['accent']
    draw.line([(0, GROUND_Y), (W, GROUND_Y)], fill=line, width=4)
    towers = [(70, 210, 220, 230), (320, 120, 240, 320), (590, 170, 200, 270), (820, 90, 150, 350)]
    for i, (bx, by, bw, bh) in enumerate(towers):
        draw.rectangle([bx, by, bx + bw, by + bh], outline=line, width=6)
        windows(draw, bx, by, bw, bh, cols=3, rows=max(3, bh // 45), line=line, accent=accent, win_w=26, win_h=20)


def draw_yer(draw, palette):
    line, accent = palette['line'], palette['accent']
    draw.line([(60, GROUND_Y), (940, GROUND_Y)], fill=line, width=6)
    for gx in range(60, 941, 55):
        draw.line([(gx, GROUND_Y), (gx, GROUND_Y + 45)], fill=line, width=2)
    for gy in range(GROUND_Y, GROUND_Y + 46, 22):
        draw.line([(60, gy), (940, gy)], fill=line, width=2)
    for tx in (240, 500, 760):
        draw.rectangle([tx - 10, GROUND_Y - 70, tx + 10, GROUND_Y], fill=accent)
        draw.ellipse([tx - 65, GROUND_Y - 170, tx + 65, GROUND_Y - 55], outline=line, width=6)


def draw_tijorat(draw, palette):
    line, accent = palette['line'], palette['accent']
    draw.line([(0, GROUND_Y), (W, GROUND_Y)], fill=line, width=4)
    draw.rectangle([120, 220, 880, GROUND_Y], outline=line, width=6)
    segs = 10
    seg_w = (880 - 120) / segs
    for i in range(segs):
        x0 = 120 + i * seg_w
        draw.polygon([(x0, 220), (x0 + seg_w, 220), (x0 + seg_w - 14, 165), (x0 + 14, 165)],
                     fill=accent if i % 2 == 0 else None, outline=line, width=3)
    draw.rectangle([455, 320, 545, GROUND_Y], outline=line, width=5)
    draw.rectangle([180, 280, 340, 380], outline=line, width=4)
    draw.rectangle([660, 280, 820, 380], outline=line, width=4)


DRAWERS = {
    'kvartira': draw_kvartira,
    'hovli-uy': draw_hovli,
    'ofis': draw_ofis,
    'yer-uchastka': draw_yer,
    'tijorat': draw_tijorat,
}


class Command(BaseCommand):
    help = "Generate branded placeholder cover images for listings."

    def add_arguments(self, parser):
        parser.add_argument('--force', action='store_true', help='Regenerate even if images already exist')

    def handle(self, *args, **options):
        force = options['force']
        created = 0
        for listing in Listing.objects.all():
            if listing.images.exists():
                if not force:
                    continue
                listing.images.all().delete()
            drawer = DRAWERS.get(listing.property_type.slug, draw_kvartira)
            for i in range(2):
                palette = random.choice(PALETTES)
                img = Image.new('RGB', (W, H), palette['bottom'])
                draw = ImageDraw.Draw(img)
                gradient_bg(draw, palette)
                draw_dots(draw)
                drawer(draw, palette)
                buf = io.BytesIO()
                img.save(buf, format='JPEG', quality=87)
                ListingImage.objects.create(
                    listing=listing,
                    image=ContentFile(buf.getvalue(), name=f'{listing.slug}-{i}.jpg'),
                    order=i,
                )
            created += 1

        self.stdout.write(self.style.SUCCESS(f"Tayyor: {created} ta e'longa rasm generatsiya qilindi."))
