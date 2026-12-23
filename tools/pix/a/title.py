# -*- coding: utf-8 -*-
"""A2 – startskärmens stora bild (264×460): Drizzlewick i regn och skymning, tak på tak uppför kullen,
takträdgårdar (gråa och blommande), kopparrännor, varma fönster och högst upp ett lysande glasväxthus.

Zoner: himlen y 0–~170 (logotypen, lugn), staden y ~170–350, närmaste taket y 350–460 (knapparna).
Viktigt innehåll inom x 32–232.
"""
from lib import *
import town as T

W, H = 264, 460
GX, GY = 140, 196        # växthusets fotpunkt (mitt, nederkant)
FG_Y = 352               # närmaste takets ås


def hill_y(x):
    return GY + 6 + 0.0036 * (x - GX) ** 2


def sky(im):
    himmel(im, 0, 0, W, 285, band=10)
    # stackmoln: små högt upp vid sidorna, stora bakom staden (lugnt bakom logotypen i mitten)
    for (x0, by, w, hh, t) in ((-24, 40, 58, 11, 0.55), (222, 30, 62, 10, 0.5), (-34, 176, 104, 20, 0.85), (186, 168, 110, 22, 0.85),
                               (30, 128, 44, 7, 0.45), (206, 112, 40, 7, 0.45)):
        stackmoln(im, x0, by, w, hh, seed=by, t=t)


def glow(im, cx, cy, r, c, amt, sky_only=False, ymax=None):
    for y in range(int(cy - r), int(cy + r) + 1):
        if ymax is not None and y > ymax:
            break
        for x in range(int(cx - r * 1.3), int(cx + r * 1.3) + 1):
            d = math.hypot((x - cx) / 1.3, y - cy) / r
            if d >= 1:
                continue
            t = (1 - d) ** 1.8 * amt
            if t > 0.02:
                tint(im, x, y, c, t)


def far_town(im):
    """Kyrktorn och tak långt bort i diset på båda sidor om kullen, i två blå toner."""
    rnd = random.Random(8)
    for (base0, c, cl, lo, hi) in ((246, '#b4dcea', '#cbe9ee', 18, 34), (258, '#97c8e0', '#b4dcea', 14, 26)):
        lay = layer(im)
        x = -6
        while x < W + 6:
            w = rnd.randint(9, 17)
            hh = rnd.randint(lo, hi) + int(abs(x - GX) * 0.05)
            top = base0 - hh
            rect(lay, x, top, w, H - top, c)
            vl(lay, x, top, H, cl)
            k = rnd.random()
            if k < 0.5:
                for j in range(w // 2 + 1):
                    hl(lay, x - 1 + j, x + w - j, top - 1 - j, c); px(lay, x - 1 + j, top - 1 - j, cl)
            elif k < 0.62:
                for j in range(12):
                    hl(lay, x + w // 2 - (12 - j) // 4, x + w // 2 + (12 - j) // 4, top - 1 - j, c)
            else:
                hl(lay, x + 1, x + w - 2, top - 1, c); hl(lay, x + 2, x + w - 3, top - 2, cl)
            for yy in range(top + 4, base0, 5):
                for xx in range(x + 3, x + w - 2, 4):
                    if rnd.random() < 0.3:
                        px(lay, xx, yy, cl)
            x += w + rnd.choice([0, 0, 1, 3])
        im.alpha_composite(lay)


def hill(im):
    """Den gröna kullen under husen: syns mellan raderna, ljus kant mot solen."""
    lay = layer(im)
    for x in range(W):
        y0 = int(hill_y(x)) - 2
        for y in range(y0, H):
            k = 'g3' if y < y0 + 2 else ('g4' if y < y0 + 26 else 'g5')
            px(lay, x, y, mix(k, 'n3', max(0.0, 0.42 - (y - y0) * 0.004)))
    im.alpha_composite(lay)


def greenhouse(im, cx, by, sc=1.0):
    """Det lilla lysande glasväxthuset (fot (cx, by)), ca 40×30."""
    lay = layer(im)
    w = 34; wh = 13; rh = 11
    x0 = cx - w // 2
    top = by - wh
    # sockel av sten
    for x in range(x0 - 1, x0 + w + 1):
        px(lay, x, by - 1, 's3' if x % 4 else 's4')
        px(lay, x, by - 2, 's2' if x % 4 else 's3')
    # glasväggar: varmt ljus inifrån, plantor
    for y in range(top, by - 2):
        for x in range(x0, x0 + w):
            t = (y - top) / float(wh)
            c = 'o1' if t < 0.25 else ('o2' if t < 0.7 else 'o3')
            px(lay, x, y, c)
    # plantor inne i växthuset (silhuetter och blommor)
    rnd = random.Random(12)
    for x in range(x0 + 1, x0 + w - 1):
        hh = 3 + int(2.5 + 2.5 * math.sin(x * 0.9) + rnd.random() * 2)
        for j in range(hh):
            y = by - 3 - j
            px(lay, x, y, 'g4' if j < hh - 1 else 'g3')
        if rnd.random() < 0.35:
            px(lay, x, by - 3 - hh, rnd.choice(['p2', 'y2', 'r2', 'p3']))
    # glastak (sadeltak av glas)
    for j in range(rh):
        y = top - 1 - j
        a = x0 - 1 + j * 17 // rh
        b = x0 + w - (j * 17 // rh)
        for x in range(a, b + 1):
            t = j / float(rh)
            px(lay, x, y, 'o1' if (x + y) % 9 else 'white')
            if t < 0.3 and (x - a) % 5 == 2:
                px(lay, x, y, 'y1')
    # spröjs (vitmålat järn)
    fr = 'n1'; frd = 'n3'
    for x in range(x0, x0 + w + 1, 5):
        vl(lay, x, top, by - 3, fr)
    hl(lay, x0, x0 + w, top, fr)
    hl(lay, x0, x0 + w, top + 5, frd)
    vl(lay, x0, top, by - 3, fr); vl(lay, x0 + w, top, by - 3, frd)
    for j in range(rh + 1):
        y = top - 1 - j
        a = x0 - 1 + j * 17 // rh
        b = x0 + w - (j * 17 // rh)
        px(lay, a, y, fr); px(lay, b, y, frd)
    hl(lay, cx - 2, cx + 2, top - rh - 1, fr)
    for x in range(x0 + 4, x0 + w, 6):
        # takspröjs som löper mot åsen
        for j in range(rh):
            y = top - 1 - j
            a = x0 - 1 + j * 17 // rh
            b = x0 + w - (j * 17 // rh)
            xx = int(a + (x - x0) / float(w) * (b - a))
            px(lay, xx, y, frd)
    # dörr och vindflöjel
    rect(lay, cx - 2, by - 9, 5, 7, 'o2')
    vl(lay, cx - 2, by - 9, by - 3, fr); vl(lay, cx + 2, by - 9, by - 3, fr); hl(lay, cx - 2, cx + 2, by - 9, fr)
    vl(lay, cx, top - rh - 6, top - rh - 2, 'cu3')
    grid(lay, cx - 2, top - rh - 7, ['.ccc', 'cc..'], {'c': 'cu2'})
    px(lay, cx, top - rh - 7, 'cu1')
    outline(lay, 'ink')
    im.alpha_composite(lay)
    return (x0, top - rh, w)


PALS = ['brick', 'cream', 'blue', 'cream', 'ochre', 'rose', 'stone', 'green', 'cream', 'ochre', 'brick']
RPALS = ['tile', 'slate', 'copper', 'tile', 'dark', 'tile', 'tile']


GMODE = None    # None = som ritat, 'bloom' = alla takträdgårdar blommar (rapporten s4)


def row(im, off, sc, hz, seed, detail, lit, xr=(-8, W + 8), gard_p=0.6, bloom_p=0.5, wbase=(16, 26), hbase=(14, 20)):
    rnd = random.Random(seed)
    x = xr[0] + rnd.randint(-6, 0)
    infos = []
    tr = random.Random(seed + 9)
    while x < xr[1]:
        w = int(rnd.randint(*wbase) * sc)
        cxm = x + w / 2.0
        base = int(hill_y(cxm) + off) + rnd.randint(-2, 3)
        wh = int(rnd.randint(*hbase) * sc) + rnd.choice([0, 0, 4, 8])
        roof = rnd.choice(['hip', 'hip', 'gable', 'flat', 'mansard', 'gable', 'flat', 'hip'])
        if w < 13 and roof == 'mansard':
            roof = 'gable'
        rh = max(5, int(rnd.randint(9, 14) * sc)) if roof != 'gable' else max(6, int(w * 0.5))
        if roof == 'mansard':
            rh = max(5, int(rnd.randint(8, 11) * sc))
        wp = rnd.choice(PALS)
        rp = rnd.choice(RPALS)
        tex = {'brick': 'brick', 'wood': 'wood', 'stone': 'brick'}.get(wp, 'plaster')
        gs = None
        if roof in ('flat', 'mansard') or (roof == 'hip' and rnd.random() < 0.3):
            if rnd.random() < gard_p:
                gs = 'bloom' if rnd.random() < bloom_p else 'gray'
        if gs and GMODE:
            gs = GMODE
        gs0 = gs
        chim = None
        if roof != 'flat' and rnd.random() < 0.55:
            chim = (rnd.randint(2, max(3, w - 6)), int(rnd.randint(8, 12) * sc))
        win = (1, 2) if detail == 0 else ((2, 3) if detail == 1 else (3, 4))
        info = T.house(im, x, base + 4, w, wh + 4, roof, rh, wp, tex, rp, rnd, detail=detail, chim=chim,
                       smoke=(4 if rnd.random() < 0.3 else 0), garden_state=gs, lit=lit, win=win,
                       oc='ink', hz=hz * 0.8, hzc='n2',
                       dormers=1 if (roof == 'hip' and w > 20 and rnd.random() < 0.5) else 0, sparse=0.2)
        info['gs'] = gs0
        info['off'] = off
        infos.append(info)
        x += w + rnd.choice([0, 1, 2, 3])
        # ett träd i gluggen framför husen
        if tr.random() < 0.42:
            r = tr.uniform(4.5, 7.0) * sc
            T.trad(im, int(x - 1), int(hill_y(x) + off) + 3, max(2.6, r), 'smal' if tr.random() < 0.35 else 'rund', seed=int(x) + seed, hz=hz * 0.6)
            x += int(r * 0.9)
    return infos


def foreground(im):
    """Närmaste taket (y 352–460): stora välvda tegelpannor i lugna, soliga toner (knapparna ligger här)."""
    lay = layer(im)
    y, hh, ri = FG_Y, 9, 0
    while y < H:
        t = min(1.0, ri / 6.0)
        R = [mix(c, d, t * 0.55) for c, d in (('#ffb088', '#d9707a'), ('#f28a64', '#b9566c'), ('#dd6a54', '#98465f'), ('#b84a4c', '#7a3554'), ('#8a3246', '#5e2848'))]
        cw = 12 + ri * 2
        off = (cw // 2) if ri % 2 else 0
        for x in range(W):
            i = (x + off) % cw
            u = (i + 0.5) / cw
            buk = int(round((hh * 0.42) * (1 - math.sqrt(max(0.0, 1 - (2 * u - 1) ** 2)))))     # rundad nederkant
            for j in range(hh + 3):
                yy = y + j
                kant = hh + 2 - buk
                if j > kant:
                    continue
                if i == cw - 1:
                    c = R[4]
                elif j >= kant - 1:
                    c = R[3] if j == kant else R[2]
                elif j < 2:
                    c = R[3] if j == 0 else R[2]
                elif u < 0.14:
                    c = R[1]
                elif u < 0.34:
                    c = R[0] if j < hh - 3 else R[1]
                elif u < 0.72:
                    c = R[1]
                else:
                    c = R[2]
                px(lay, x, yy, c)
        # skuggan under pannornas läpp
        for x in range(W):
            i = (x + off) % cw
            u = (i + 0.5) / cw
            buk = int(round((hh * 0.42) * (1 - math.sqrt(max(0.0, 1 - (2 * u - 1) ** 2)))))
            for j in range(hh + 3 - buk, hh + 4):
                if get(lay, x, y + j)[3] == 0:
                    px(lay, x, y + j, R[4])
        y += hh; hh += 2; ri += 1
    # nockpannorna: gräddljus överkant, rundade delar
    for x in range(W):
        k = x % 14
        px(lay, x, FG_Y - 5, '#ffd0a4' if 1 < k < 11 else '#f28a64')
        px(lay, x, FG_Y - 4, '#ffb088' if k < 5 else '#f28a64')
        px(lay, x, FG_Y - 3, '#f28a64' if k < 9 else '#dd6a54')
        px(lay, x, FG_Y - 2, '#dd6a54'); px(lay, x, FG_Y - 1, '#b84a4c'); px(lay, x, FG_Y, '#8a3246')
        if k == 13:
            for j in range(-5, 0):
                px(lay, x, FG_Y + j, '#8a3246')
    hl(lay, 0, W - 1, FG_Y - 6, selout(col('#f28a64'), True))
    im.alpha_composite(lay)


def fg_props(im):
    """Detaljer vid sidorna av närmaste taket (utanför knapparnas mitt)."""
    rnd = random.Random(31)
    # skorsten till vänster med kopparhuv
    lay = layer(im)
    T.chimney(lay, 6, 300, 16, 56, smoke=7, rnd=rnd)
    for x in range(4, 25):
        px(lay, x, 296, 'cu2' if x < 12 else 'cu3')
        px(lay, x, 297, 'cu4')
    for j in range(5):
        hl(lay, 8 + j, 19 - j, 295 - j, 'cu3' if j % 2 else 'cu2')
    px(lay, 9, 294, 'cu1'); px(lay, 10, 294, 'white')
    outline(lay, 'ink')
    im.alpha_composite(lay)
    # krukor på åsen till höger: blommande
    lay = layer(im)
    for (x, k) in ((222, 'p'), (233, 'y'), (244, 'p')):
        big_pot(lay, x, FG_Y - 4, k, rnd)
    # och till vänster vissna
    for (x, k) in ((26, None), (37, None)):
        big_pot(lay, x, FG_Y - 4, k, rnd)
    outline(lay, 'ink')
    im.alpha_composite(lay)


def big_pot(im, x, y, kind, rnd, s=1):
    """Kruka (8 px bred) med fot på rad y. kind: 'p','y','r' blommande, None vissen."""
    grid(im, x, y - 7, ['TTTTTTTT', 'tttttt55', '.tttt55.', '.ttt555.', '.ttt555.', '..t555..', '..5555..'],
         {'T': 't2', 't': 't3', '5': 't5'})
    px(im, x, y - 7, 't1'); px(im, x + 1, y - 7, 't1')
    hl(im, x + 1, x + 6, y - 8, 'd3')
    if kind:
        c1, c2, c0 = {'p': ('p2', 'p3', 'p1'), 'y': ('y2', 'y4', 'y1'), 'r': ('r2', 'r3', 'r1')}[kind]
        grid(im, x - 1, y - 14, ['..gG.Gg...', '.gGGgGGg..', 'gGgggggGg.', '.ggkgkgg..', '..k.k.k...'],
             {'g': 'g4', 'G': 'g3', 'k': 'g5'})
        for (fx, fy) in ((1, 16), (5, 17), (3, 19), (7, 15)):
            ell(im, x + fx, y - fy, 1.5, 1.3, c1)
            px(im, x + fx - 1, y - fy - 1, c0)
            px(im, x + fx, y - fy, 'y3' if kind != 'y' else 'e4')
            vl(im, x + fx, y - fy + 2, y - 13, 'g4')
    else:
        for (dx, dy, c) in ((3, 8, 'd1'), (3, 9, 'd1'), (4, 10, 's4'), (5, 11, 's3'), (6, 11, 's3'), (7, 12, 'd2'),
                            (2, 9, 's4'), (1, 10, 's3'), (0, 11, 'd1'), (4, 9, 'd2'), (5, 9, 's4')):
            px(im, x + dx, y - dy, c)


def rain(im, n=420, seed=9):
    rnd = random.Random(seed)
    for _ in range(n):
        x = rnd.randint(0, W + 40); y = rnd.randint(-10, H)
        L = rnd.choice([3, 4, 5, 6])
        a = rnd.uniform(0.25, 0.45)
        for k in range(L):
            yy = y + k; xx = x - (y + k) // 4 + y // 4 - k // 4
            tint(im, xx, yy, 'n2', a * (0.5 + 0.5 * k / L))


def sparkles(im, pts):
    for (x, y, s) in pts:
        px(im, x, y, 'white')
        for d in range(1, s + 1):
            a = 0.8 - d * 0.25
            for (dx, dy) in ((d, 0), (-d, 0), (0, d), (0, -d)):
                tint(im, x + dx, y + dy, 'cu1' if d > 1 else 'y1', a)


def tower(im):
    """Huset högst upp som bär växthuset."""
    rnd = random.Random(55)
    T.house(im, GX - 22, GY + 34, 44, 33, 'flat', 0, 'stone', 'brick', 'tile', rnd, detail=1, lit=0.8, win=(2, 4),
            oc='ink', hz=0.3, flat_rail=False, sparse=0.0)


def mist(im, off, th, amt, c='n4'):
    """Dimslöja som följer kullen (ger djup mellan husraderna)."""
    for x in range(W):
        yb = hill_y(x) + off + math.sin(x * 0.07 + off) * 3
        for k in range(th):
            y = int(yb - k)
            f = (1 - k / float(th)) ** 1.5
            if bay(x, y) < f * 0.9:
                tint(im, x, y, c, amt * f)


def build_title():
    im = new(W, H, col('#6fb6e4'))
    sky(im)
    glow(im, GX, GY - 16, 84, 'o1', 0.45)
    glow(im, GX, GY - 16, 42, 'o1', 0.30)
    far_town(im)
    hill(im)
    infos = []
    infos += row(im, 4, 0.5, 0.42, 91, 0, 0.3, xr=(-10, 114), gard_p=0.6, bloom_p=0.5)
    infos += row(im, 4, 0.5, 0.42, 92, 0, 0.3, xr=(166, W + 10), gard_p=0.6, bloom_p=0.5)
    tower(im)
    greenhouse(im, GX, GY + 1)
    glow(im, GX, GY - 8, 34, 'o2', 0.16, ymax=GY + 40)
    infos += row(im, 26, 0.62, 0.28, 202, 0, 0.3, xr=(-8, 118), gard_p=0.8, bloom_p=0.55)
    infos += row(im, 26, 0.62, 0.28, 212, 0, 0.3, xr=(162, W + 8), gard_p=0.8, bloom_p=0.55)
    infos += row(im, 54, 0.76, 0.17, 303, 1, 0.28, gard_p=0.85, bloom_p=0.5)
    infos += row(im, 88, 0.92, 0.08, 404, 1, 0.28, gard_p=0.85, bloom_p=0.45)
    infos += row(im, 122, 1.08, 0.02, 505, 1, 0.25, gard_p=0.9, bloom_p=0.5)
    infos += row(im, 158, 1.24, 0.0, 606, 2, 0.25, gard_p=0.9, bloom_p=0.5, wbase=(20, 26))
    foreground(im)
    fg_props(im)
    # blänk på kopparrännor
    rnd = random.Random(77)
    pts = []
    for inf in infos:
        if FG_Y - 6 > inf['top'] > 190 and rnd.random() < 0.2:
            pts.append((inf['x'] + rnd.randint(1, max(1, inf['w'] - 2)), inf['top'], rnd.choice([1, 2])))
    pts += [(12, 296, 2), (205, FG_Y - 3, 1)]
    sparkles(im, pts)
    LAST_INFOS[:] = infos
    return opaque(im)


LAST_INFOS = []


ROW_K = {}


def bloom_patches(base, full, infos):
    """De torra takträdgårdarna som lappar ur den blommande staden: en remsa + platserna."""
    bp, fp = base.load(), full.load()
    used = set()
    patches = []
    # främre hus först (ritade sist), så att en synlig pixel hör till trädgården man ser
    for inf in reversed(infos):
        if inf.get('gs') != 'gray' or not inf.get('ridge'):
            continue
        a, b, ry = inf['ridge']
        x0, x1, y0, y1 = max(0, a - 3), min(W - 1, b + 3), max(0, ry - 16), min(H - 1, ry + 3)
        px_ = [(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1) if (x, y) not in used and bp[x, y] != fp[x, y]]
        if len(px_) < 4:
            continue
        used.update(px_)
        xs = [q[0] for q in px_]; ys = [q[1] for q in px_]
        patches.append((min(xs), min(ys), max(xs) - min(xs) + 1, max(ys) - min(ys) + 1, ROW_K.get(inf['off'], 'k4'), px_))
    # Kopparbacken (det första kvarteret) får de trädgårdar som syns bäst: inte bakom Spela (y > 332) och inte
    # utanför en smal telefon (x < 16, x > 248). Sedan Bladgränd, Luckhusen och sist de små längst bak.
    def syns(p):
        x, y, w, h = p[:4]
        return w * h * (1.0 if (x >= 16 and x + w <= 248 and y + h <= 332) else 0.2)
    patches.sort(key=lambda p: -syns(p))
    patches = [p[:4] + (('k1', 'k2', 'k3')[i // 6] if i < 18 else 'k4', p[5]) for i, p in enumerate(patches)]
    tw = sum(p[2] for p in patches) or 1
    th = max([p[3] for p in patches] or [1])
    sheet = new(tw, th)
    sp = sheet.load()
    spots = []
    sx = 0
    for (x, y, w, h, k, px_) in patches:
        for (qx, qy) in px_:
            sp[sx + qx - x, qy - y] = fp[qx, qy]
        spots.append([sx, x, y, w, h, k])
        sx += w
    return sheet, spots


def build(reg):
    global GMODE
    T.STABLE_GARDEN = True
    GMODE = 'gray'     # en ny spelare ser en torr stad som blommar ut tak för tak
    base = build_title()
    infos = LAST_INFOS[:]
    GMODE = 'bloom'
    full = build_title()
    GMODE = None
    T.STABLE_GARDEN = False
    reg.add('title_bg', base, 'bg')
    sheet, spots = bloom_patches(base, full, infos)
    reg.add('title_bloom', sheet, 'bg', clean=False)
    reg.sprites['title_bloom']['spots'] = spots
    reg.images['title_bg_bloom'] = full


def previews(reg):
    im = reg.images['title_bg']
    save_prev('a_title_bg', im, 2)
    # med markerade zoner (logga, knappar, beskärning)
    z = big(im, 2).convert('RGB')
    d = ImageDraw.Draw(z)
    d.rectangle([32 * 2, 0, 232 * 2, H * 2 - 1], outline=(255, 80, 80))
    d.line([(0, 153 * 2), (W * 2, 153 * 2)], fill=(255, 200, 80))
    d.line([(0, 340 * 2), (W * 2, 340 * 2)], fill=(255, 200, 80))
    z.save(os.path.join(PREV, 'a_title_bg_zones.png'))
