# -*- coding: utf-8 -*-
"""A2 – bakgrunden bakom taket: himmel, stad långt bort och nära, regn, ljusglimt."""
from lib import *
import town as T

SKY_RAMP = ['n7', mix('n7', 'n6', 0.5), 'n6', mix('n6', 'n5', 0.5), 'n5', mix('n5', 'n4', 0.5), 'n4',
            mix('n4', 'o3', 0.22), mix('n4', 'o2', 0.38)]
SKY_STOPS = [0.0, 0.14, 0.28, 0.42, 0.56, 0.7, 0.86, 0.95, 1.0]


def sky_strip(hh=300, w=8):
    im = new(w, hh)
    dgrad(im, 0, 0, w, hh, SKY_RAMP, SKY_STOPS, sharp=0.3)
    return im


def wrap_draw(w, fn):
    """Rita med fn(im, dx) tre gånger (dx = -w, 0, w) så att bilden kaklas i sidled."""
    im = new(w, 1)
    return im


def city_far():
    W, H = 128, 90
    im = new(W, H)
    rnd = random.Random(21)
    sil = col('n6'); sil2 = mix('n6', 'n5', 0.35); dk = mix('n6', 'n7', 0.4)
    # husprofiler: (x, bredd, höjd, taktyp)
    houses = []
    x = 0
    while x < W:
        w = rnd.choice([10, 12, 14, 16, 18, 22])
        hgt = rnd.randint(34, 66)
        houses.append((x, w, hgt, rnd.choice(['gable', 'hip', 'flat', 'gable', 'spire' if rnd.random() < 0.2 else 'hip'])))
        x += w - rnd.choice([0, 1, 2])
    for dx in (-W, 0, W):
        for (x, w, hgt, kind) in houses:
            x += dx
            top = H - hgt
            for yy in range(top, H):
                for xx in range(x, x + w):
                    px(im, xx, yy, sil if xx > x else sil2)
            if kind == 'gable':
                rh = w // 2
                for j in range(rh):
                    hl(im, x + j, x + w - 1 - j, top - 1 - j, sil)
                    px(im, x + j, top - 1 - j, sil2)
            elif kind == 'hip':
                for j in range(4):
                    hl(im, x + j + 1, x + w - 2 - j, top - 1 - j, sil)
            elif kind == 'spire':
                for j in range(10):
                    hl(im, x + w // 2 - max(0, 3 - j // 3), x + w // 2 + max(0, 3 - j // 3), top - 1 - j, sil)
            # skorstenar
            if rnd.random() < 0.7:
                cx = x + rnd.randint(1, max(1, w - 4))
                for yy in range(top - 7, top):
                    hl(im, cx, cx + 1, yy, sil)
                hl(im, cx - 1, cx + 2, top - 7, sil2)
            # svaga fönsterljus
            for yy in range(top + 3, H - 2, 5):
                for xx in range(x + 2, x + w - 2, 3):
                    if rnd.random() < 0.13:
                        c = mix('o3', 'n6', 0.45) if rnd.random() < 0.6 else mix('o2', 'n6', 0.35)
                        px(im, xx, yy, c)
                        if rnd.random() < 0.4:
                            px(im, xx, yy + 1, mix('o3', 'n6', 0.6))
    # mörkare längst ner (dis vid marken)
    for yy in range(H - 20, H):
        for xx in range(W):
            if im.getpixel((xx, yy))[3] and bay(xx, yy) < (yy - (H - 20)) / 26.0:
                p = im.getpixel((xx, yy))
                if p[0] < 150:
                    px(im, xx, yy, dk)
    return im


def city_near():
    W, H = 128, 120
    im = new(W, H)
    rnd = random.Random(7)
    # husen (x, w, väggens höjd, taktyp, takhöjd)
    specs = [(0, 22, 58, 'gable', 13), (21, 30, 70, 'hip', 10), (50, 18, 48, 'gable', 10),
             (67, 26, 76, 'mansard', 9), (92, 20, 52, 'hip', 8), (111, 18, 64, 'gable', 10)]
    wallc = [mix('n7', 't5', 0.18), mix('n7', 'n8', 0.3), mix('n8', 't6', 0.25), mix('n8', 'ink2', 0.5)]
    roofc = [mix('n6', 'n5', 0.4), 'n6', mix('n7', 'n6', 0.4), 'n8', 'ink2']
    for dx in (-W, 0, W):
        for i, (x, w, wh, kind, rh) in enumerate(specs):
            r = random.Random(100 + i)
            T.house(im, x + dx, H, w, wh, kind, rh, wallc, 'brick', roofc, r, detail=1,
                    chim=(r.randint(2, max(3, w - 7)), r.randint(8, 12)) if kind != 'mansard' else (3, 9),
                    smoke=5 if i in (1, 4) else 0, gut=False, lit=0.45, win=(3, 4), oc='ink2', dormers=1 if kind == 'hip' else 0,
                    glow=True, sparse=0.4, sill=False)
    # tvättlina mellan två hus
    for dx in (-W, 0, W):
        y0 = H - 58; x0 = 52 + dx; x1 = 66 + dx
        for x in range(x0, x1 + 1):
            t = (x - x0) / float(x1 - x0)
            y = int(y0 + 3 * math.sin(t * math.pi))
            px(im, x, y, mix('s3', 'n6', 0.5))
        for (xx, c, hh) in ((55, 'r4', 4), (58, 'n4', 3), (62, 'y5', 4)):
            t = (xx - x0) / float(x1 - x0)
            y = int(y0 + 3 * math.sin(t * math.pi)) + 1
            rect(im, xx + dx, y, 2, hh, mix(c, 'n7', 0.35))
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
                a = int(70 + 70 * (k / float(L)) * (0.6 + 0.4 * b))
                c = 'w1' if k == L - 1 else 'n2'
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
