#!/usr/bin/env python3
"""Génère les visuels Leadlike d'un article : carré 1080x1080 (réseaux) et 1200x630 (partage OG).
Usage: make_visual.py <slug> "<Titre sur 2-3 lignes>" "<sous-titre>" [yellow|coral] ["<question ou appel à l'action de bas de visuel>"]
Sortie: sites/leadlike.fr/blog/img/<slug>.jpg (OG) et <slug>-square.jpg
"""
import sys, math, os
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
LOGO = Image.open(os.path.join(os.path.dirname(__file__), 'logo-leadlike.png')).convert('RGB')
from PIL import ImageChops
_bb = ImageChops.difference(LOGO, Image.new('RGB', LOGO.size, (255, 255, 255))).getbbox()
LOGO = LOGO.crop(_bb) if _bb else LOGO
FB = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
FM = '/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf'
YEL, COR, WHITE = (255, 225, 0), (255, 107, 87), (255, 255, 255)

def gradient(w, h):
    im = Image.new('RGB', (w, h)); px = im.load()
    c1, c2 = (0, 114, 188), (110, 40, 220)
    for y in range(h):
        for x in range(w):
            t = (x * 0.35 * h / w + y * 0.65) / h
            px[x, y] = tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))
    return im

def spark(d, cx, cy, r, col):
    pts = []
    for k in range(8):
        a = k * math.pi / 4; rr = r if k % 2 == 0 else r * 0.28
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=col)

def build(w, h, title, sub, accent, cta=''):
    s = w / 1080
    im = gradient(w, h); d = ImageDraw.Draw(im)
    a1, a2 = (YEL, COR) if accent == 'yellow' else (COR, YEL)
    sq = (w == h)
    # formes décoratives, loin de la zone de texte
    d.ellipse((w - 330 * s, -260 * s, w + 330 * s, 340 * s), fill=a1) if sq else d.ellipse((w - 250 * s, -300 * s, w + 350 * s, 300 * s), fill=a1)
    d.ellipse((-260 * s, h - 170 * s, 200 * s, h + 300 * s), fill=a2) if sq else d.ellipse((-230 * s, h - 40 * s, 40 * s, h + 230 * s), fill=a2)
    d.ellipse((w - 130 * s, h * 0.42, w + 20 * s, h * 0.42 + 150 * s), fill=a2 if a1 == YEL else YEL)
    spark(d, w - (100 if sq else 150) * s, h * (0.69 if sq else 0.45), (45 if sq else 60) * s, WHITE); spark(d, (150 if sq else 440) * s, (150 if sq else 100) * s, 40 * s, YEL)
    f = ImageFont.truetype(FM, int(34 * s))
    d.rounded_rectangle((70 * s, 70 * s, 400 * s, 134 * s), radius=int(32 * s), fill=WHITE)
    d.text((235 * s, 102 * s), "L'idée du jour", font=f, fill=(0, 114, 188), anchor='mm')
    size = int(100 * s) if sq else int(54 * s)
    ft = ImageFont.truetype(FB, size)
    ty = 230 * s if sq else 140 * s
    d.multiline_text((70 * s, ty), title, font=ft, fill=WHITE, spacing=int(12 * s))
    bb = d.multiline_textbbox((70 * s, ty), title, font=ft, spacing=int(12 * s))
    fs = ImageFont.truetype(FM, int(40 * s) if sq else int(26 * s))
    d.text((70 * s, bb[3] + (30 if sq else 22) * s), sub, font=fs, fill=YEL)
    lw = int(440 * s) if sq else int(300 * s)
    lg = LOGO.resize((lw, int(lw * LOGO.height / LOGO.width)), Image.LANCZOS)
    chip = Image.new('RGB', (lw + int(100 * s), lg.height + int(50 * s)), 'white'); chip.paste(lg, (int(50 * s), int(25 * s)))
    mask = Image.new('L', chip.size, 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, *chip.size), radius=int(44 * s), fill=255)
    im.paste(chip, ((w - chip.size[0]) // 2 if sq else w - int(70 * s) - chip.size[0], h - int(60 * s) - chip.size[1]), mask)
    if cta:
        fc = ImageFont.truetype(FB, int(40 * s) if sq else int(28 * s))
        if sq:
            d.text((w / 2, h - 60 * s - chip.size[1] - 40 * s), cta, font=fc, fill=WHITE, anchor='ms')
        else:
            d.text((70 * s, h - 60 * s - chip.size[1] / 2), cta, font=fc, fill=WHITE, anchor='lm')
    return im

if __name__ == '__main__':
    slug, title, sub = sys.argv[1], sys.argv[2].replace('\\\\n', '\n').replace('\\n', '\n'), sys.argv[3]
    accent = sys.argv[4] if len(sys.argv) > 4 else 'yellow'
    cta = sys.argv[5] if len(sys.argv) > 5 else ''
    out = os.path.join(ROOT, 'sites/leadlike.fr/blog/img'); os.makedirs(out, exist_ok=True)
    build(1080, 1080, title, sub, accent, cta).save(f'{out}/{slug}-square.jpg', quality=90)
    build(1200, 630, title, sub, accent, cta).save(f'{out}/{slug}.jpg', quality=90)
    print('ok', slug)
