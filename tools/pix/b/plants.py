# -*- coding: utf-8 -*-
"""B1: fyra plantor i terrakottakrukor (16x32, 11 rutor) + ikoner 16x16.

Krukans geometri (spelets fysik räknar på den, ändra inte):
  * kanten/öppningen ligger på y 20-21 och är 16 px bred (x 0-15), väggarna x 0-1 och 14-15,
    öppningen (där vattnet faller ner) x 2-13 på rad 20,
  * krukan smalnar av nedåt till botten på y 31.
"""
import math
from lib import *

W, H = 16, 32
RIM = 20                      # öppningens rad
BASE = (7.5, 19.6)            # där stjälken går ner i jorden

# ------------------------------------------------------------------ krukan
# vänsterkant per rad (högerkanten = 15 - vänsterkant)
_XL = {22: 1, 23: 1, 24: 2, 25: 2, 26: 2, 27: 3, 28: 3, 29: 3, 30: 4}
SOIL = [  # (bas, ljus, blänk) per våthet 0..3
    ('soil0', 'dry1', 'dry2'),
    ('d1', 'e3', 'd2'),
    ('d2', 'd1', 'd3'),
    ('d3', 'd2', 'w2'),
]


def pot(wet=0, mood='smile'):
    im = new(W, H)
    # rad 20: öppningen (jord) mellan väggarna
    base, lite, acc = SOIL[wet]
    pts(im, [(0, 20), (15, 20)], 'inkwarm')
    px(im, 1, 20, 't1'); px(im, 14, 20, 't3')
    for x in range(2, 14):
        px(im, x, 20, base)
    # lite struktur i jorden
    for x in (3, 7, 10):
        px(im, x, 20, lite)
    if wet == 0:
        pts(im, [(5, 20), (11, 20)], acc)          # sprickor
    elif wet == 3:
        pts(im, [(4, 20), (9, 20)], acc)           # blänkande vatten
    else:
        px(im, 12, 20, acc)
    # rad 21: krukkantens framsida (läppen)
    row = ['inkwarm', 't2', 't1', 't1', 't1', 't2', 't2', 't2', 't2', 't2', 't2', 't2', 't3', 't3', 't4', 'inkwarm']
    for x, c in enumerate(row):
        px(im, x, 21, c)
    # kroppen
    for y in range(22, 31):
        xl = _XL[y]; xr = 15 - xl
        px(im, xl, y, 'inkwarm'); px(im, xr, y, 'inkwarm')
        for x in range(xl + 1, xr):
            i = x - xl; j = xr - x
            if y == 22:
                c = 't4' if i > 1 else 't3'
                if j == 1:
                    c = 't5'
            elif y == 30:
                c = 't3' if i <= 2 else ('t5' if j == 1 else 't4')
            else:
                if i == 1:
                    c = 't2'
                elif i == 2 and y <= 26:
                    c = 't1'
                elif j == 1:
                    c = 't4'
                elif j == 2:
                    c = 't4' if (x + y) % 2 == 0 else 't3'
                else:
                    c = 't3'
            px(im, x, y, c)
    for x in range(5, 11):
        px(im, x, 31, 'inkwarm')
    pot_face(im, mood)
    return im


def pot_face(im, mood):
    E = 'ink2'
    ex = (5, 10)
    if mood == 'sad':        # tittar ner, ledsen mun, sneda bryn
        pts(im, [(5, 26), (10, 26), (5, 27), (10, 27)], E)
        pts(im, [(4, 24), (5, 24), (10, 24), (11, 24)], 't5')
        pts(im, [(6, 29), (7, 28), (8, 28), (9, 29)], E)
        px(im, 11, 27, 'w2'); px(im, 11, 28, 'w3')     # en liten tår
        return
    if mood == 'meh':
        pts(im, [(5, 25), (10, 25), (5, 26), (10, 26)], E)
        pts(im, [(7, 28), (8, 28)], E)
        return
    if mood == 'wow':
        pts(im, [(5, 24), (10, 24), (5, 25), (10, 25), (5, 26), (10, 26)], E)
        pts(im, [(7, 27), (8, 27), (7, 29), (8, 29), (6, 28), (9, 28)], E)
        pts(im, [(7, 28), (8, 28)], 'r4')
        pts(im, [(4, 27), (11, 27)], 'r2')
        return
    if mood in ('joy', 'grin'):
        for x in ex:
            pts(im, [(x - 1, 26), (x, 25), (x + 1, 26)], E)
        pts(im, [(4, 27), (11, 27)], 'r2')
        if mood == 'joy':
            pts(im, [(6, 27), (7, 27), (8, 27), (9, 27), (6, 28), (9, 28), (7, 29), (8, 29)], E)
            pts(im, [(7, 28), (8, 28)], 'r3')
        else:
            pts(im, [(6, 27), (7, 28), (8, 28), (9, 27)], E)
        return
    up = 1 if mood == 'lookup' else 0
    pts(im, [(5, 25 - up), (10, 25 - up), (5, 26 - up), (10, 26 - up)], E)
    if mood in ('smile', 'lookup', 'smile2'):
        pts(im, [(6, 27), (7, 28), (8, 28), (9, 27)], E)
        if mood != 'smile2':
            pts(im, [(4, 27), (11, 27)], 'r2')
    elif mood == 'small':
        pts(im, [(7, 28), (8, 28), (6, 27)], E)
        px(im, 9, 27, E)


# ------------------------------------------------------------------ gemensamt för plantorna
PAL = [  # (blad ljus, blad, blad mörk, stjälk, stjälk skugga)
    ('dry1', 'dry2', 'dry3', 'dry2', 'dry3'),
    ('ol1', 'ol2', 'ol3', 'ol2', 'ol3'),
    ('g3', 'g4', 'g5', 'g4', 'g5'),
    ('g2', 'g3', 'g5', 'g3', 'g5'),
]


def lerp(a, b, t):
    return a + (b - a) * t


def lerpp(p, q, t):
    return (lerp(p[0], q[0], t), lerp(p[1], q[1], t))


def stem_ctrl(v, top, sway=0.0, wilt_dir=1, base=BASE):
    """Kontrollpunkter för huvudstjälken. v = 0 vissen (böjd åt sidan), 1 rak."""
    up1 = (base[0] + sway * 0.3, (base[1] + top) / 2)
    up2 = (base[0] + sway, top)
    w1 = (base[0] + wilt_dir * 0.8, top - 1.5)
    w2 = (base[0] + wilt_dir * 5.0, top + 6.5)
    e = v ** 0.8
    return base, lerpp(w1, up1, e), lerpp(w2, up2, e)


def thick_curve(im, p0, p1, p2, ca, cb, w=1):
    seen = set()
    for x, y, t in bez(p0, p1, p2, 90):
        xi, yi = int(math.floor(x)), int(round(y))
        if (xi, yi) in seen:
            continue
        seen.add((xi, yi))
        if w == 1:
            px(im, xi, yi, ca)
        else:
            px(im, xi, yi, ca); px(im, xi + 1, yi, cb)


def leaf_at(im, at, side, length, v, pal, width=1.6, lift=0.0, sway=0.0):
    """Blad som sitter i punkten at och pekar åt sidan side (-1/1). v styr om det slokar eller står piggt."""
    ang_perky = math.radians(32 + lift)
    ang_droop = math.radians(-62)
    a = lerp(ang_droop, ang_perky, v ** 0.9)
    dx, dy = math.cos(a) * side, -math.sin(a)
    tip = (at[0] + dx * length + sway, at[1] + dy * length)
    # böj bladet lite nedåt mot spetsen (som ett riktigt blad)
    mid = (at[0] + dx * length * 0.55, at[1] + dy * length * 0.55 - 1.2 * (0.5 + v * 0.5))
    hi, mi, lo = pal[0], pal[1], pal[2]
    leaf(im, at, mid, tip, width, hi, mi, mid=lo, taper=0.9)


# ------------------------------------------------------------------ blommorna (huvudena)
ROSE_OPEN = [
    '..2223..',
    '.212233.',
    '21133234',
    '21344334',
    '.233443.',
    '..3444..',
]
ROSE_BIG = [
    '..22223..',
    '.2112233.',
    '211223334',
    '213344334',
    '213433434',
    '.2334434.',
    '..34444..',
]
ROSE_BUD = [
    '.23.',
    '2334',
    'g34G',
    'gGGG',
]
ROSE_WILT = [   # hänger ner, brunrosa
    'abba',
    'bbcc',
    '.bc.',
    '.c..',
]
ROSE_LEG = {'1': 'p1', '2': 'p2', '3': 'p3', '4': 'p4', 'g': 'g3', 'G': 'g5',
            'a': 'dry1', 'b': 'r4', 'c': 'p5'}


def rose_head(lay_, kind, tip, scale=0):
    x, y = tip
    if kind == 'open':
        g = ROSE_BIG if scale else ROSE_OPEN
        w = len(g[0])
        grid(lay_, int(round(x - w / 2)), int(round(y - len(g) + 2)), g, ROSE_LEG)
    elif kind == 'bud':
        grid(lay_, int(round(x - 2)), int(round(y - 3)), ROSE_BUD, ROSE_LEG)
    elif kind == 'wilt':
        grid(lay_, int(round(x - 1.5)), int(round(y - 1)), ROSE_WILT, ROSE_LEG)


SUN_WILT = [
    '..aAa..',
    '.aaAAA.',
    'pPPPPPp',
    'PbdbdbP',
    '.p.P.p.',
]
SUN_WILT_LEG = {'a': 'dry1', 'A': 'dry2', 'p': 'y5', 'P': 'e3', 'b': 'e5', 'd': 'e4'}


def sun_head(lay_, kind, tip, scale=0, face_dir=0):
    cx, cy = tip[0], tip[1]
    if kind in ('wilt', 'wilt1'):   # hänger med ansiktet nedåt: baksidan, torra kronblad, brun skiva under
        g = SUN_WILT
        leg = dict(SUN_WILT_LEG)
        if kind == 'wilt1':
            leg.update({'a': 'ol1', 'A': 'ol2', 'p': 'y4', 'P': 'y5'})
        grid(lay_, max(1, min(8, int(round(cx - 3.5)))), int(round(cy)), g, leg)
        return
    if kind == 'bud':
        ball(lay_, cx, cy, 2.3, 2.1, 'g2', 'g3', 'g5')
        pts(lay_, [(int(round(cx)) - 1, int(round(cy)) - 3), (int(round(cx)) + 1, int(round(cy)) - 3)], 'y3')
        px(lay_, int(round(cx)), int(round(cy)) - 3, 'y2')
        return
    r = 2.4 + (0.6 if scale else 0)
    R = r + 2.3 + (0.6 if scale else 0)
    for yy in range(int(cy - R - 2), int(cy + R + 2)):
        for xx in range(int(cx - R - 2), int(cx + R + 2)):
            dx, dy = xx + 0.5 - (cx + 0.5), yy + 0.5 - (cy + 0.5)
            d = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            if d <= r:
                c = 'e5' if (xx + yy) % 2 else 'e4'
                if dx + dy < -r * 0.6:
                    c = 'e3' if (xx + yy) % 2 else 'e4'
                px(lay_, xx, yy, c)
            elif d <= R + 0.55 * math.cos(ang * 12 + 0.4):
                # kronblad: ljusast uppe till vänster
                s = (dx + dy) / max(d, 0.01)
                if s < -0.6:
                    c = 'y1' if d < R - 0.8 else 'y2'
                elif s < 0.2:
                    c = 'y2'
                elif s < 0.75:
                    c = 'y3'
                else:
                    c = 'y4'
                if d <= r + 0.9 and s > -0.3:
                    c = 'y4'
                px(lay_, xx, yy, c)


def lav_spike(lay_, top, length, kind, sway=0.0):
    x, y = top
    for k in range(length):
        yy = int(round(y + k))
        xx = int(round(x + sway * (1 - k / max(1, length))))
        if kind == 'open':
            c = ('l2', 'l3', 'l3', 'l4')[(k + (1 if xx % 2 else 0)) % 4]
            px(lay_, xx, yy, c)
            if k % 2 == 0 and k < length - 1:
                px(lay_, xx + 1, yy, 'l4' if k else 'l3')
            elif k < length - 1:
                px(lay_, xx - 1, yy, 'l1' if k < 3 else 'l2')
        elif kind == 'bud':
            c = 'l2' if k % 2 == 0 else 'v3'
            if k >= length - 2:
                c = 'v3'
            px(lay_, xx, yy, c)
        else:  # wilt
            px(lay_, xx, yy, 'dry2' if k % 2 else 'l4')


# ------------------------------------------------------------------ plantorna
def frame_states():
    """11 rutor: 0 vissen, 1-3 piggnar till, 4-6 knopp -> studs -> utslagen, 7-10 svajar glatt."""
    S = []
    S.append(dict(v=0.0, pal=0, head='wilt', wet=0, mood='sad'))
    S.append(dict(v=0.38, pal=1, head='wilt', wet=1, mood='meh'))
    S.append(dict(v=0.72, pal=2, head='none', wet=2, mood='small'))
    S.append(dict(v=1.0, pal=3, head='none', wet=3, mood='smile'))
    S.append(dict(v=1.0, pal=3, head='bud', wet=3, mood='lookup'))
    S.append(dict(v=1.0, pal=3, head='open', big=1, wet=3, mood='wow', lift=1))
    S.append(dict(v=1.0, pal=3, head='open', wet=3, mood='grin'))
    for k, sw in enumerate((0, 1, 0, -1)):
        S.append(dict(v=1.0, pal=3, head='open', wet=3, mood=('joy', 'grin', 'joy', 'grin')[k], sway=sw, k=k))
    return S


def plant_rose(st):
    v, pal = st['v'], PAL[st['pal']]
    sway = st.get('sway', 0); lift = st.get('lift', 0)
    top = 7 - lift
    p0, p1, p2 = stem_ctrl(v, top, sway)
    g = new(W, H)
    # blad (två par) längs stjälken
    for t, side, ln in ((0.3, -1, 5.0), (0.55, 1, 4.6), (0.78, -1, 3.4)):
        at = bezpt(p0, p1, p2, t)
        leaf_at(g, at, side, ln, v, pal, width=1.3, sway=sway * 0.5)
    thick_curve(g, p0, p1, p2, pal[3], pal[4], 1)
    if v > 0.9:   # små törnen
        for t in (0.42, 0.66):
            x, y = bezpt(p0, p1, p2, t)
            px(g, int(math.floor(x)) + 1, int(round(y)), 'g5')
    hd = new(W, H)
    head = st['head']
    if head != 'none':
        rose_head(hd, head, (p2[0], p2[1] + (2 if head == 'wilt' else 0)), st.get('big', 0))
    return g, hd, 'p5' if head in ('open', 'bud') else 'inkwarm'


def plant_sunflower(st):
    v, pal = st['v'], PAL[st['pal']]
    sway = st.get('sway', 0); lift = st.get('lift', 0)
    top = 6 - lift
    p0, p1, p2 = stem_ctrl(v, top, sway, wilt_dir=-1)
    g = new(W, H)
    for t, side, ln, wd in ((0.32, 1, 5.4, 2.0), (0.5, -1, 5.0, 1.9)):
        at = bezpt(p0, p1, p2, t)
        leaf_at(g, at, side, ln, v, pal, width=wd, sway=sway * 0.5)
    thick_curve(g, p0, p1, p2, pal[3], pal[4], 2)
    hd = new(W, H)
    head = st['head']
    if head == 'wilt':
        sun_head(hd, 'wilt' if st['pal'] == 0 else 'wilt1', (p2[0], p2[1]))
    elif head == 'none':
        if v > 0.5:   # liten grön knopp redan
            ball(hd, p2[0] + 0.5, p2[1] - 0.5, 1.4, 1.3, pal[0], pal[1], pal[2])
    elif head == 'bud':
        sun_head(hd, 'bud', (p2[0] + 0.5, p2[1] - 1))
    else:
        sun_head(hd, 'open', (p2[0] + 0.5, p2[1] - 0.5), st.get('big', 0))
    return g, hd, 'inkwarm'


def plant_tomato(st):
    v, pal = st['v'], PAL[st['pal']]
    sway = st.get('sway', 0); lift = st.get('lift', 0)
    k = st.get('k', 0)
    # bambupinne till höger
    stake = new(W, H)
    for y in range(3, 20):
        px(stake, 12, y, 'e1' if y % 5 else 'e3')
        px(stake, 13, y, 'e3')
    # rankan: slingrar sig uppför
    top = 5 - lift
    p0, p1, p2 = stem_ctrl(v, top, sway * 0.6, wilt_dir=-1, base=(7.0, 19.6))
    if v > 0.5:
        p1 = (p1[0] + 3.0 * v, p1[1])
    g = new(W, H)
    for t, side, ln in ((0.22, -1, 4.6), (0.45, 1, 3.6), (0.62, -1, 4.2), (0.86, 1, 3.0)):
        at = bezpt(p0, p1, p2, t)
        leaf_at(g, at, side, ln, v, pal, width=1.5, sway=sway * 0.5)
    thick_curve(g, p0, p1, p2, pal[3], pal[4], 1)
    # knyt fast rankan i pinnen
    if v > 0.6:
        x, y = bezpt(p0, p1, p2, 0.5)
        line(g, int(x) + 1, int(y), 11, int(y), 'e2')
    hd = new(W, H)
    head = st['head']
    fr = []
    if head == 'wilt':
        if st['pal'] == 0:
            x, y = bezpt(p0, p1, p2, 0.9)
            ball(hd, x - 0.5, y + 2, 1.1, 1.1, 'dry1', 'e3', 'e4', hl=False)
    elif head == 'bud':   # gula blommor och små gröna kart
        for t, dx, dy in ((0.55, 2.5, 1.5), (0.82, -2.5, 1.2)):
            x, y = bezpt(p0, p1, p2, t)
            ball(hd, x + dx, y + dy, 1.1, 1.1, 'g2', 'g3', 'g5')
        x, y = p2
        pts(hd, [(int(x), int(y) - 1), (int(x) - 1, int(y)), (int(x) + 1, int(y)), (int(x), int(y) + 1)], 'y3')
        px(hd, int(x), int(y), 'y5')
        fr = None
    elif head == 'open':
        big = 0.4 if st.get('big') else 0.0
        swing = (0, 0.5, 0, -0.5)[k] if 'k' in st else 0
        for t, dx, dy, r in ((0.5, 2.6, 2.0, 1.9), (0.78, -2.6, 2.0, 1.7), (0.98, 1.2, 0.6, 1.5)):
            x, y = bezpt(p0, p1, p2, t)
            ball(hd, x + dx + swing, y + dy, r + big, r + big, 'r1', 'r3', 'r4')
            # glans och foderblad
            px(hd, int(round(x + dx + swing - r * 0.4)), int(round(y + dy - r * 0.4)), 'w1')
            px(hd, int(round(x + dx + swing)), int(round(y + dy - r - big)), 'g4')
    return (stake, g), hd, 'r5' if head == 'open' else 'inkgreen'


LAV_TUFT = [
    '..a.....b..',
    '.a..a.b..b.',
    'a..aabb...b',
    '..aAABBb...',
]


def plant_lavender(st):
    v, pal = st['v'], PAL[st['pal']]
    sway = st.get('sway', 0); lift = st.get('lift', 0)
    head = st['head']
    g = new(W, H)
    hd = new(W, H)
    # tre långa stjälkar som står i en solfjäder
    stems = [(-4.5, 7), (0.0, 3), (4.5, 7)]
    tips = []
    e = v ** 0.8
    for i, (dx, tp) in enumerate(stems):
        tp -= lift
        base = (7.5 + dx * 0.12, 19.4)
        topu = (7.5 + dx + sway * (0.7 + 0.3 * (i == 1)), tp)
        side = -1 if dx < 0 else 1
        topw = (7.5 + side * (6.0 if dx else 4.0), tp + (8 if dx else 6))
        tip = lerpp(topw, topu, e)
        ctrl = lerpp((base[0] + dx * 0.5, tp - 1), (base[0] + dx * 0.35, (base[1] + tp) / 2 + 2), e)
        curve(g, base, ctrl, tip, pal[3])
        tips.append((tip, side if dx else 1))
    # grågröna smala blad nere vid jorden
    fol = ('v2', 'v3', 'v4') if st['pal'] >= 2 else (pal[0], pal[1], pal[2])
    tuft = LAV_TUFT if v > 0.5 else [r for r in LAV_TUFT[1:]]
    grid(g, 2, 20 - len(tuft), tuft, {'a': fol[0], 'b': fol[1], 'A': fol[1], 'B': fol[2]})
    if head != 'none':
        ln = 6 if head == 'open' else 4
        if st.get('big'):
            ln += 1
        for (tip, side) in tips:
            if head == 'wilt':
                for k in range(4):
                    px(hd, int(round(tip[0] + side * k * 0.5)), int(round(tip[1] + k)), ('dry2', 'l4', 'dry3', 'l4')[k] if st['pal'] == 0 else ('l3', 'l4', 'l3', 'l4')[k])
            else:
                lav_spike(hd, (tip[0], tip[1] - ln + 1), ln, head)
    return g, hd, 'l4' if head == 'open' else 'inkgreen'


PLANTS = [('tomato', plant_tomato), ('rose', plant_rose), ('sunflower', plant_sunflower), ('lavender', plant_lavender)]


def render(fn, st):
    out = new(W, H)
    g, hd, hink = fn(st)
    if isinstance(g, tuple):
        stake, g = g
        lay(out, stake, 'inkwarm')
    lay(out, g, 'inkgreen')
    lay(out, hd, hink)
    # plantan får inte gå ner bredvid krukan: under kanten syns bara krukan (fysiken räknar på den)
    pt = pot(st['wet'], st['mood'])
    for y in range(RIM, H):
        for x in range(W):
            if pt.getpixel((x, y))[3] == 0:
                out.putpixel((x, y), CLEAR)
    out.alpha_composite(pt)
    if st.get('big'):   # studsen: några glimtar runt blomman
        for (x, y) in ((1, 3), (14, 1), (2, 12)):
            if out.getpixel((x, y))[3] == 0:
                px(out, x, y, 'white')
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if out.getpixel((x + dx, y + dy))[3] == 0:
                        px(out, x + dx, y + dy, 'y2')
    return out


def frames(name):
    fn = dict(PLANTS)[name]
    return [render(fn, st) for st in frame_states()]


# ------------------------------------------------------------------ ikoner 16x16
def icon(name):
    im = new(16, 16)
    if name == 'tomato':
        t = new(16, 16)
        for y in range(16):
            for x in range(16):
                dx, dy = (x + 0.5 - 8.0) / 6.0, (y + 0.5 - 9.5) / 5.2
                d = dx * dx + dy * dy
                if d <= 1:
                    s = dx * 0.6 + dy * 0.8
                    c = 'r2' if s < -0.45 else 'r3' if s < 0.35 else 'r4'
                    if d > 0.7 and s > 0.2:
                        c = 'r4'
                    px(t, x, y, c)
        pts(t, [(4, 7), (5, 6), (4, 8)], 'r1')
        px(t, 5, 7, 'w1')
        pts(t, [(8, 5), (8, 6)], 'r4')     # fåra vid skaftet
        lay(im, t, 'r5')
        cal = gridim(['..G..', 'GgGgG', '.g.g.'], {'G': 'g4', 'g': 'g3'})
        cal2 = new(16, 16); blit(cal2, cal, 6, 3); px(cal2, 8, 2, 'g5'); px(cal2, 8, 1, 'g5')
        lay(im, cal2, 'inkgreen')
    elif name == 'rose':
        g = new(16, 16)
        leaf(g, (7, 12), (3, 13), (1, 10), 1.6, 'g2', 'g3', mid='g5')
        leaf(g, (8, 12), (12, 14), (14, 11), 1.6, 'g2', 'g3', mid='g5')
        lay(im, g, 'inkgreen')
        big = [
            '...22223...',
            '..2112233..',
            '.211122334.',
            '21112333334',
            '21133444334',
            '21342234434',
            '21344444434',
            '.233444434.',
            '..2334444..',
            '...34444...',
        ]
        r = new(16, 16)
        grid(r, 2, 2, big, ROSE_LEG)
        lay(im, r, 'p5')
    elif name == 'sunflower':
        s = new(16, 16)
        sun_head(s, 'open', (7.0, 7.0), 1)
        # skala upp: rita en egen större variant
        s = new(16, 16)
        cx, cy = 7.5, 7.5
        r, R = 3.2, 6.6
        for yy in range(16):
            for xx in range(16):
                dx, dy = xx - cx, yy - cy
                d = math.hypot(dx, dy); ang = math.atan2(dy, dx)
                if d <= r:
                    c = 'e5' if (xx + yy) % 2 else 'e4'
                    if dx + dy < -r * 0.5:
                        c = 'e3' if (xx + yy) % 2 else 'e4'
                    px(s, xx, yy, c)
                elif d <= R + 0.8 * math.cos(ang * 12):
                    sh = (dx + dy) / max(d, 0.01)
                    c = 'y1' if sh < -0.65 else 'y2' if sh < 0.1 else 'y3' if sh < 0.7 else 'y4'
                    if d <= r + 1.0:
                        c = 'y4' if sh > -0.4 else 'y3'
                    px(s, xx, yy, c)
        lay(im, s, 'inkwarm')
    elif name == 'lavender':
        g = new(16, 16)
        for x0, x1, top in ((7, 3, 3), (8, 8, 1), (8, 12, 3)):
            line(g, x0, 15, x1, top + 5, 'g4')
        lay(im, g, 'inkgreen')
        hd = new(16, 16)
        for x, top in ((3, 3), (8, 1), (12, 3)):
            lav_spike(hd, (x, top), 7, 'open')
        lay(im, hd, 'l4')
        rib = gridim(['GGG', 'g.g'], {'G': 'p3', 'g': 'p4'})
        bl = new(16, 16); blit(bl, rib, 7, 12)
        lay(im, bl, 'p5')
    return im
