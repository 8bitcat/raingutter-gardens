# -*- coding: utf-8 -*-
"""A2 – bakgrunden bakom taket: himmel, stad långt bort och nära, regn, ljusglimt."""
from lib import *
import town as T

# Drömgården-stilen: ljus dagshimmel i platta band (övergångarna ditheras), varm vid horisonten
SKY_RAMP = ['#6fb6e4', '#86c6ea', '#a0d6ee', '#bce4ee', '#d8efe6', '#e6f2f2', '#fff4dc']
SKY_STOPS = [0.0, 0.2, 0.38, 0.55, 0.7, 0.85, 1.0]


def sky_strip(hh=300, w=8):
    im = new(w, hh)
    himmel(im, 0, 0, w, hh, band=11)
    return im


def wrap_draw(w, fn):
    """Rita med fn(im, dx) tre gånger (dx = -w, 0, w) så att bilden kaklas i sidled."""
    im = new(w, 1)
    return im


def city_far():
    """Staden långt bort: två lager tak, torn och skorstenar i diset, med stackmoln bakom."""
    W, H = 128, 90
    im = new(W, H)
    stackmoln(im, 6, 46, 54, 17, seed=4, tone=('#f4fbf6', '#e6f4f0', '#cfe6ee', '#bcdcea'), wrap=W)
    stackmoln(im, 78, 34, 38, 12, seed=8, tone=('#f4fbf6', '#e6f4f0', '#cfe6ee', '#bcdcea'), wrap=W)
    for lager, (c, cl, lo, hi) in enumerate((('#b9dfe9', '#cdeaee', 40, 62), ('#9fcfe2', '#b9dfe9', 24, 44))):
        rnd = random.Random(21 + lager)
        x = 0
        hus = []
        while x < W:
            w = min(W - x, rnd.choice([11, 13, 15, 17, 20]))
            if W - x - w < 9:
                w = W - x
            hus.append((x, w, rnd.randint(lo, hi), rnd.random(), rnd.random() < 0.5))
            x += w
        for dx in (-W, 0, W):
            for (x, w, hgt, k, sk) in hus:
                x += dx
                top = H - hgt
                rect(im, x, top, w, hgt, c); vl(im, x, top, H - 1, cl)
                if k < 0.5:
                    for j in range(w // 2):
                        hl(im, x + j, x + w - 1 - j, top - 1 - j, c); px(im, x + j, top - 1 - j, cl)
                elif k < 0.6:
                    for j in range(14):
                        hl(im, x + w // 2 - (14 - j) // 4, x + w // 2 + (14 - j) // 4, top - 1 - j, c)
                else:
                    for j in range(4):
                        hl(im, x + j, x + w - 1 - j, top - 1 - j, c if j else cl)
                if sk:
                    rect(im, x + w - 5, top - 8, 3, 8, c); hl(im, x + w - 6, x + w - 2, top - 8, cl)
                for yy in range(top + 5, H - 4, 7):
                    for xx in range(x + 3, x + w - 3, 5):
                        if (xx * 7 + yy * 3 + int(hgt)) % 5 < 2:
                            px(im, xx - 0, yy, cl); px(im, xx, yy + 1, cl)
    return im


def city_near():
    """Husen bakom spelplanen: samma byggsats som startbilden, med träd vid foten."""
    W, H = 128, 120
    im = new(W, H)
    specs = [(0, 23, 60, 'gable', 13), (24, 27, 72, 'hip', 12), (52, 19, 50, 'gable', 11),
             (72, 27, 74, 'mansard', 11), (100, 26, 58, 'hip', 11)]
    walls = [('cream', 'plaster'), ('rose', 'plaster'), ('ochre', 'plaster'), ('blue', 'plaster'), ('brick', 'brick')]
    roofs = ['tile', 'tile', 'slate', 'copper', 'tile']
    for dx in (-W, 0, W):
        for i, (x, w, wh, kind, rh) in enumerate(specs):
            r = random.Random(100 + i)
            T.house(im, x + dx, H, w, wh, kind, rh, walls[i][0], walls[i][1], roofs[i], r, detail=2,
                    chim=(r.randint(3, max(4, w - 8)), 10) if kind != 'mansard' else (3, 9),
                    smoke=0, gut=False, lit=0.12, win=(3, 4), dormers=1 if kind == 'hip' else 0,
                    glow=False, sparse=0.1, sill=True, hz=0.10, hzc='n1')
        for (x, r, k) in ((23, 7, 'rund'), (51, 6, 'smal'), (99, 8, 'rund'), (125, 5, 'smal')):
            T.trad(im, x + dx, H, r, k, seed=x, hz=0.1, hzc='n1')
    return im


def rain_frames():
    W = 64
    rnd = random.Random(5)
    drops = [(rnd.randint(0, 63), rnd.randint(0, 63), rnd.choice([4, 5, 6]), rnd.random()) for _ in range(26)]
    out = []
    for f in range(4):
        im = new(W, W)
        for (x0, y0, L, b) in drops:
            for k in range(L):
                y = (y0 + f * 16 + k) % W
                x = (x0 - (f * 16 + k) // 4) % W
                a = int(90 + 110 * (k / float(L)) * (0.6 + 0.4 * b))
                c = 'w1' if k == L - 1 else 'w4'
                bl(im, x, y, A(c, a))
        out.append(im)
    return strip(out)


def glint_frames():
    out = []
    for f in range(4):
        im = new(16, 16)
        c = 7.5
        r = [1, 3, 5, 3][f]
        a = [200, 255, 255, 140][f]
        for k in range(-r, r + 1):
            if k == 0:
                continue
            fall = 1 - abs(k) / (r + 1.0)
            aa = int(a * (0.45 + 0.55 * fall))
            im.putpixel((int(c + k + 0.5), 8), A('cu1' if abs(k) > 1 else 'white', aa))
            im.putpixel((8, int(c + k + 0.5)), A('cu1' if abs(k) > 1 else 'white', aa))
        if f in (1, 2):
            for d in (1, 2) if f == 2 else (1,):
                for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
                    im.putpixel((8 + sx * d, 8 + sy * d), A('y1', 180 if d == 1 else 110))
        im.putpixel((8, 8), A('white', a))
        if f == 0:
            im.putpixel((8, 8), A('w1', 220))
        out.append(im)
    return strip(out)


def build(reg):
    reg.add('sky', sky_strip(), 'bg')
    reg.add('city_far', city_far(), 'bg')
    reg.add('city_near', city_near(), 'bg')
    reg.add('rain', rain_frames(), 'bg', 4, 14, clean=False)
    reg.add('title_glint', glint_frames(), 'bg', 4, 10, clean=False)


def scene(W=264, H=506, reg=None):
    """Hur bakgrunden ser ut bakom en bana (för granskning)."""
    im = new(W, H)
    sky = sky_strip(300)
    for x in range(0, W, 8):
        im.alpha_composite(sky.resize((8, H), Image.NEAREST) if H != 300 else sky, (x, 0))
    far = city_far(); near = city_near()
    for x in range(0, W + 128, 128):
        im.alpha_composite(far, (x - 20, H - 90 - 60))
        im.alpha_composite(near, (x - 50, H - 120))
    rain = rain_frames().crop((0, 0, 64, 64))
    for y in range(0, H, 64):
        for x in range(0, W, 64):
            im.alpha_composite(rain, (x, y))
    return opaque(im)


def previews(reg):
    I = reg.images
    save_prev('a_bg_scene', scene(), 2)
    preview('a_bg_parts', [I['city_far'], I['city_near']], scale=3, cols=2, bg='#5b7f99')
    preview('a_bg_rain', frames_of(I['rain'], 64), scale=3, cols=4, bg='#2b4257')
    preview('a_bg_glint', frames_of(I['title_glint'], 16), scale=8, cols=4, bg='#a3542f')
    gif('a_rain', [im.crop((0, 0, 64, 64)) for im in [I['rain'].crop((i * 64, 0, i * 64 + 64, 64)) for i in range(4)]], 4, 90, '#2b4257')
    gif('a_title_glint', frames_of(I['title_glint'], 16), 8, 120, '#a3542f')
