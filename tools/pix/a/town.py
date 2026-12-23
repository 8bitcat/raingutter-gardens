# -*- coding: utf-8 -*-
"""Byggsats för Drizzlewicks hus (används av startbilden, kartorna, bakgrunden och växthusets utsikt).

Husen ritas sedda framifrån/från sidan med taket synligt, i dagsljus (Drömgården-stilen): varma ramper, fönster med
himmelsreflex och spröjs, kopparrännor.
"""
from lib import *

# väggfärger (ljus, mellan, mörk, skugga) – Drömgården-stilen: dagsljus, varma ramper utan skymning
WALLS = {
    'brick': ['#f8a070', '#e5744f', '#c04f47', '#8c3446'],
    'cream': ['#fffbea', '#fbecca', '#e8cfa4', '#c39a78'],
    'blue': ['#c8ecf2', '#98d0e4', '#6aa8d0', '#4a7eb4'],
    'green': ['#c0eec4', '#92d6ae', '#5fb39c', '#3f8586'],
    'ochre': ['#ffe48a', '#fbc85a', '#e39c40', '#b06a34'],
    'rose': ['#ffc8b4', '#fa9f8c', '#dd6f70', '#a84a62'],
    'stone': ['#f0e6d6', '#d3c6b8', '#a99ba0', '#7d6f86'],
    'wood': ['#eebb7c', '#cf9052', '#a56640', '#744036'],
}
ROOFS = {
    'tile': ['t1', 't2', 't3', 't4', 't5'],
    'slate': ['#a8d8ec', '#74aed6', '#5088bc', '#3b669c', '#32477a'],
    'copper': ['v1', 'v2', 'v3', 'v4', mix('v4', 'ink', 0.4)],
    'dark': ['t2', 't3', 't4', 't5', 't6'],
    'sno': ['#ffffff', '#f6fbfd', '#dfeef8', '#b9d6ec', '#86acd4'],
    'moss': ['#c6e868', '#94cc50', '#5fa64a', '#3f8248', '#2b5e40'],
}
WIN_LIT = ['o1', 'o2', 'o3', mix('o3', 'cu3', 0.4)]


def window(im, x, y, w, hh, lit, detail=1, frame='e4', glow=None, sill=True, shut=None, box=None):
    """Ett fönster: gräddvit karm, mörkt klart glas med himmelsreflex eller varmt lampljus. shut = luckfärg, box = blomlåda."""
    if detail == 0:
        for j in range(hh):
            for i in range(w):
                px(im, x + i, y + j, ('o1' if j == 0 else 'o2') if lit else ('n5' if j == 0 else 'n6'))
        return
    for j in range(hh):
        for i in range(w):
            if lit:
                c = 'o1' if j < hh / 3.0 else ('o2' if j < hh * 0.75 else 'o3')
            else:
                c = 'n4' if j == 0 else ('n5' if j < hh - 1 else 'n6')
                if i + j == 1:
                    c = 'w2'
            px(im, x + i, y + j, c)
    if detail >= 2 and w >= 4 and hh >= 4:
        vl(im, x + w // 2, y, y + hh - 1, 'n1' if not lit else 'o1')
    # karmen: ljus överkant och vänster, skuggad höger
    hl(im, x - 1, x + w, y - 1, 'n1')
    for j in range(hh):
        px(im, x - 1, y + j, 'n1'); px(im, x + w, y + j, 's1')
    hl(im, x - 1, x + w, y + hh, 's1' if sill else 'n1')
    if sill and detail >= 2:
        hl(im, x - 1, x + w, y + hh + 1, 's3')
    if shut:
        for j in range(-1, hh + 1):
            px(im, x - 2, y + j, shut[0] if j % 2 else shut[1]); px(im, x + w + 1, y + j, shut[1] if j % 2 else shut[2])
    if box:
        hl(im, x - 1, x + w, y + hh + 1, 'e4'); hl(im, x - 1, x + w, y + hh, 'g4')
        for i in range(-1, w + 1):
            if (i + x) % 2 == 0:
                px(im, x + i, y + hh, box); px(im, x + i, y + hh - 1, 'g3')


def wall(im, x, y0, w, hh, pal, tex, rnd):
    """Slät fasad med solkant till vänster, skuggsida till höger och takfotens skugga överst. Lite murverk, inget brus."""
    W = WALLS[pal] if isinstance(pal, str) else pal
    side = 2 if w >= 12 else 1
    for j in range(hh):
        for i in range(w):
            k = 1
            if i == 0:
                k = 0
            elif i >= w - side:
                k = 2
            c = W[k]
            if k == 1:
                if tex == 'brick' and j % 3 == 1 and ((i + (j // 3) * 5 + x) % 11) in (0, 1, 2):
                    c = mix(W[1], W[2], 0.55)
                elif tex == 'wood' and i % 4 == 3:
                    c = mix(W[1], W[2], 0.6)
                elif tex == 'plaster' and (i * 7 + j * 13 + x) % 61 == 0:
                    c = W[0]
            px(im, x + i, y0 + j, c)
    for i in range(w):                      # skuggan under takfoten och sockeln nere
        px(im, x + i, y0 + 1, W[3] if i < w - side else mix(W[3], 'ink', 0.25))
        if hh > 9:
            px(im, x + i, y0 + 2, W[2])
            px(im, x + i, y0 + hh - 1, W[2] if i < w - side else W[3])


def tegelrad(R, x, a, b, r, rad, u, steg=4):
    """Takpannornas färg: r = rad i pannan (0 nederkant, 1 mitten, 2 överkant), välvda pannor med solsida till vänster."""
    f = (x + (rad % 2) * (steg // 2)) % steg
    if r == 0:
        return R[3] if f != steg - 1 else R[4]
    if f == steg - 1:
        return R[3]
    k = 1 if f == 0 else 2
    if u < 0.35:
        k -= 1
    elif u > 0.85:
        k += 1
    if r == 2 and k > 0 and u < 0.6:
        k = max(0, k - 1) if f == 0 else k
    return R[max(0, min(4, k))]


def roof_hip(im, x0, x1, yb, rh, pal, inset=None, ridge_hi=True, sheen=True):
    """Valmat tak sett från takfoten: trapets från (x0..x1, yb) upp till nocken yb-rh+1, med rader av välvda pannor."""
    R = ROOFS[pal] if isinstance(pal, str) else pal
    inset = rh * 0.7 if inset is None else inset
    pts = []
    for j in range(rh):
        y = yb - j
        f = j / max(1.0, rh - 1)
        a = int(round(x0 + inset * f)); b = int(round(x1 - inset * f))
        for x in range(a, b + 1):
            u = (x - a) / max(1.0, b - a)
            c = tegelrad(R, x, a, b, j % 3, j // 3, u)
            if x <= a + 1 and inset > 0:
                c = R[0] if x == a else R[1]
            if x >= b - 1 and inset > 0:
                c = R[3] if x == b - 1 else R[4]
            px(im, x, y, c)
        pts.append((a, b, y))
    if ridge_hi:
        a, b, y = pts[-1]
        for x in range(a, b + 1):
            px(im, x, y, R[0] if (x - a) % 4 != 3 else R[2])
    return pts


def roof_gable(im, cx, yb, half, rh, pal, wallpal, tex, rnd, detail=1, attic=True):
    """Gavel mot betraktaren: triangelvägg under ett tjockt tak med solig vänstersida och skuggad högersida."""
    R = ROOFS[pal] if isinstance(pal, str) else pal
    W = WALLS[wallpal] if isinstance(wallpal, str) else wallpal
    top = yb - rh + 1
    tj = 4 if detail >= 2 else (3 if detail else 2)
    for j in range(rh):
        y = top + j
        f = (j + 1) / float(rh)
        hw = half * f
        a = int(round(cx - hw)); b = int(round(cx + hw))
        for x in range(a, b + 1):
            px(im, x, y, W[1] if x < b - tj - 1 else W[2])
        for k in range(tj):
            if a + k <= b:
                px(im, a + k, y, R[0] if k == 0 else (R[1] if k < tj - 1 else R[2]))
            if b - k >= a + k:
                px(im, b - k, y, R[4] if k == 0 else (R[2] if (j % 3) else R[3]))
        if a + tj < b - tj:
            px(im, a + tj, y, W[3])          # takets slagskugga på gaveln
    px(im, cx, top - 1, R[0]); px(im, cx + 1, top - 1, R[2])
    if attic and rh >= 9 and detail >= 1:
        ay = top + int(rh * 0.62)
        lit = rnd.random() < 0.3
        ell(im, cx, ay, 1.6, 1.6, 'n1')
        px(im, int(cx), ay, 'o2' if lit else 'n5'); px(im, int(cx) + 1, ay, 'o3' if lit else 'n6')


def chimney(im, x, ytop, w, hh, smoke=0, rnd=None, pal='brick'):
    W = WALLS[pal]
    for j in range(hh):
        for i in range(w):
            c = W[0] if i == 0 else (W[3] if i == w - 1 else (W[1] if i < w - 2 or w < 4 else W[2]))
            if w >= 8 and 0 < i < w - 1 and (j % 4 == 3 or (i + (j // 4) * 3) % 6 == 0):
                c = W[2] if i < w - 3 else W[3]
            elif w < 8 and j % 4 == 3 and 0 < i < w - 1:
                c = W[2]
            px(im, x + i, ytop + j, c)
    hl(im, x - 1, x + w, ytop, 's1'); px(im, x + w, ytop, 's2')
    hl(im, x - 1, x + w, ytop + 1, 's3'); hl(im, x, x + w - 1, ytop + 2, W[3])
    if w >= 4:
        px(im, x + 1, ytop - 1, 't3'); px(im, x + 2, ytop - 1, 't5')
    if smoke:
        puff(im, x + w / 2.0, ytop - 3, smoke, rnd or random.Random(x))


def trad(im, x, by, r, kind='rund', seed=0, hz=0.0, hzc='n2'):
    """Ett träd mellan husen: rund krona i tre bollar, eller en smal cypress. (x, by) = fot."""
    lay = layer(im)
    G = ['g1', 'g2', 'g3', 'g4', 'g5', 'g6']
    if kind == 'smal':
        hh = int(r * 3.4)
        for j in range(hh):
            hw = r * 0.62 * math.sin(math.pi * min(1.0, (j + 1.2) / hh * 0.86 + 0.02)) ** 0.8
            for xx in range(int(round(x - hw)), int(round(x + hw)) + 1):
                u = (xx - x) / max(0.8, hw)
                k = 2 if u < -0.35 else (3 if u < 0.35 else 4)
                if (xx * 3 + j * 2 + seed) % 7 == 0:
                    k = max(1, k - 1)
                px(lay, xx, by - hh + j, G[k])
        vl(lay, x, by - 2, by - 1, 'e5')
    else:
        th = max(2, int(r * 0.7))
        for j in range(th):
            px(lay, x, by - 1 - j, 'e3'); px(lay, x + 1, by - 1 - j, 'e5')
        cy = by - th - r * 0.75
        rnd = random.Random(seed * 31 + 5)
        for (dx, dy, s) in ((0.55, 0.15, 0.68), (-0.55, 0.2, 0.68), (0.0, -0.3, 0.85)):
            cx, yy0, q = x + 0.5 + dx * r, cy + dy * r, s * r
            for yy in range(int(yy0 - q) - 1, int(yy0 + q) + 2):
                for xx in range(int(cx - q) - 1, int(cx + q) + 2):
                    nx, ny = (xx - cx) / q, (yy - yy0) / q
                    if nx * nx + ny * ny > 1:
                        continue
                    v = nx * 0.55 + ny * 0.8
                    k = 1 if v < -0.62 else (2 if v < -0.12 else (3 if v < 0.5 else 4))
                    px(lay, xx, yy, G[k])
        for _ in range(int(r * 1.6)):          # lövtofsar: små ljusa och mörka v-former
            a = rnd.random() * math.tau; d = rnd.random() * r * 0.8
            xx, yy = int(x + math.cos(a) * d), int(cy + math.sin(a) * d * 0.8)
            if get(lay, xx, yy)[3]:
                px(lay, xx, yy, 'g1' if math.sin(a) < -0.2 else 'g5'); px(lay, xx + 1, yy, 'g2' if math.sin(a) < -0.2 else 'g5')
    outline(lay, 'inkgreen')
    if hz:
        haze(lay, hz, hzc, False)
    im.alpha_composite(lay)


def puff(im, x, y, n, rnd):
    """Rök: tre–fyra runda puffar som växer uppåt åt höger, platta och lite genomskinliga."""
    for k in range(max(2, n // 2 + 1)):
        cx = x + k * 2.6 + (k % 2); cy = y - k * 3.4
        r = 1.2 + k * 0.75
        a = max(0.25, 0.8 - k * 0.14)
        for yy in range(int(cy - r) - 1, int(cy + r) + 2):
            for xx in range(int(cx - r) - 1, int(cx + r) + 2):
                d = math.hypot(xx - cx, yy - cy) / r
                if d < 1:
                    c = 'n1' if (xx - cx) + (yy - cy) * 1.4 < r * 0.35 else 'n2'
                    if get(im, xx, yy)[3]:
                        tint(im, xx, yy, c, a)
                    else:
                        px(im, xx, yy, A(c, 255)) if k < 2 else None


def gutter_line(im, x0, x1, y, rnd, glints=True, pipe_x=None, pipe_to=None, thick=2):
    hl(im, x0, x1, y, 'cu2')
    if thick >= 2:
        hl(im, x0, x1, y + 1, 'cu4')
    px(im, x0, y, 'cu3'); px(im, x1, y, 'cu4')
    if glints:
        for x in range(x0 + 2, x1, 9):
            px(im, x, y, 'cu1')
            if rnd.random() < 0.3:
                px(im, x + 1, y, 'cu1')
    if pipe_x is not None and pipe_to is not None:
        for yy in range(y + thick, pipe_to + 1):
            px(im, pipe_x, yy, 'cu3')
            if thick >= 2:
                px(im, pipe_x + 1, yy, 'cu5')
            if (yy - y) % 11 == 6:
                px(im, pipe_x, yy, 'cu1')
        px(im, pipe_x, pipe_to, 'cu2')


def pot(im, x, y, bloom, rnd, kind=None):
    """Kruka med fot på (x..x+2, y). bloom: True blommande, False vissen."""
    grid(im, x, y - 2, ['tTt', '.t.'] if not bloom else ['tTt', '.t.'], {'t': 't4', 'T': 't3'})
    px(im, x, y - 2, 't3'); px(im, x + 2, y - 2, 't5')
    if bloom:
        kind = kind or rnd.choice(['p', 'y', 'p', 'r', 'l'])
        hh = rnd.choice([2, 3, 3, 4])
        for j in range(hh):
            px(im, x + 1, y - 3 - j, 'g4' if j % 2 else 'g3')
        px(im, x, y - 3 - hh // 2, 'g3'); px(im, x + 2, y - 4, 'g4')
        top = y - 3 - hh
        c1, c2 = {'p': ('p2', 'p3'), 'y': ('y2', 'y3'), 'r': ('r2', 'r3'), 'l': ('l2', 'l3')}[kind]
        px(im, x + 1, top, c1); px(im, x, top + 1, c2); px(im, x + 2, top + 1, c1)
        px(im, x + 1, top - 1, c2)
        if rnd.random() < 0.5:
            px(im, x - 1, top + 2, c1)
    else:
        hh = rnd.choice([2, 3])
        for j in range(hh):
            px(im, x + 1 + (1 if j == hh - 1 else 0), y - 3 - j, 's4' if j % 2 else 'd1')
        px(im, x + 2, y - 3 - hh + 1, 's3')
        px(im, x, y - 3, 'd2')


# Startskärmens stad ritas två gånger (torra och blommande takträdgårdar, rapporten s4). Då får trädgårdarna
# en egen slump, så att resten av staden blir pixel för pixel likadan i båda.
STABLE_GARDEN = False


def garden(im, x0, x1, y, bloom, rnd, density=0.6, bed=True):
    if STABLE_GARDEN:
        rnd = random.Random(x0 * 131 + y * 7 + 1)
    """En liten takträdgård: odlingslåda och krukor längs y (fotlinje)."""
    x = x0
    while x <= x1 - 3:
        r = rnd.random()
        if bed and r < 0.25 and x + 7 <= x1:
            w = rnd.choice([6, 7, 8])
            hl(im, x, x + w - 1, y - 1, 'e3'); hl(im, x, x + w - 1, y, 'e4')
            px(im, x, y - 1, 'e2')
            for i in range(w):
                if bloom:
                    hh = 1 + (i * 7 + x) % 3
                    for j in range(hh):
                        px(im, x + i, y - 2 - j, 'g3' if (i + j) % 2 else 'g4')
                    if (i + x) % 2 == 0:
                        px(im, x + i, y - 2 - hh, rnd.choice(['p2', 'y2', 'p3', 'y3', 'r2']))
                else:
                    if (i + x) % 2 == 0:
                        px(im, x + i, y - 2, 's4' if i % 3 else 'd1')
                        if i % 4 == 0:
                            px(im, x + i + 1, y - 3, 's3')
            x += w + 1
        elif r < 0.25 + density * 0.75:
            pot(im, x, y, bloom, rnd)
            x += 4 + rnd.choice([0, 1, 2])
        else:
            x += 2


def garden2(im, x0, x1, y, bloom, rnd, sc=1.0, lights=False):
    """Frodigare takträdgård (buskar, krukor, stänger). bloom: rosa/gult; annars gråbrunt och vissnat."""
    if STABLE_GARDEN:
        rnd = random.Random(x0 * 131 + y * 7 + 2)
    if lights and x1 - x0 > 8:
        # ljusslinga mellan två stänger
        vl(im, x0, y - 9, y - 1, 'e4'); vl(im, x1, y - 9, y - 1, 'e4')
        for x in range(x0, x1 + 1):
            t = (x - x0) / float(x1 - x0)
            yy = int(y - 9 + 3 * math.sin(t * math.pi))
            px(im, x, yy, 'e5')
            if (x - x0) % 3 == 1:
                px(im, x, yy + 1, 'o1' if (x // 3) % 2 else 'y2')
    x = x0
    while x <= x1 - 2:
        r = rnd.random()
        if r < 0.5:
            rr = rnd.uniform(1.6, 2.8) * sc
            if x + 2 * rr > x1 + 1:
                rr = max(1.2, (x1 + 1 - x) / 2.0)
            cx = x + rr; cy = y - rr + 0.4
            if bloom:
                ball(im, cx, cy, rr + 0.3, rr, ['g2', 'g3', 'g4', 'g5'])
                n = max(2, int(rr * 2.2))
                for _ in range(n):
                    fx = cx + rnd.uniform(-rr, rr) * 0.8; fy = cy + rnd.uniform(-rr, rr * 0.3) * 0.8
                    k = rnd.random()
                    c1, c2 = (('p2', 'p1') if k < 0.45 else (('y2', 'y1') if k < 0.85 else ('r2', 'p1')))
                    px(im, fx, fy, c1)
                    if rr > 2 and rnd.random() < 0.5:
                        px(im, fx, fy - 1, c2)
            else:
                ball(im, cx, cy + rr * 0.3, rr + 0.2, rr * 0.7, [mix('s3', 'd1', 0.4), 's4', 'd2', 'd3'])
                for _ in range(2):
                    sx = int(cx + rnd.uniform(-rr, rr) * 0.6)
                    vl(im, sx, int(cy - rr * 0.9), int(cy), 's4')
                    px(im, sx + 1, int(cy - rr * 0.9), 'd1')
            x = int(cx + rr) + 1 + rnd.choice([0, 0, 1])
        elif r < 0.8:
            pot(im, x, y, bloom, rnd)
            x += 4
        elif r < 0.9:
            hh = int(rnd.randint(4, 7) * sc)
            vl(im, x, y - hh, y - 1, 'e3')
            if bloom:
                for j in range(0, hh, 2):
                    px(im, x + (1 if j % 4 else -1), y - 1 - j, 'g3')
                px(im, x, y - hh - 1, 'r3')
            else:
                px(im, x + 1, y - hh + 1, 'd1')
            x += 2
        else:
            x += 1


def haze(im, f, c='n5', keep_warm=True):
    """Tona bilden mot himlen (avstånd). Fönster tonas mindre."""
    if f <= 0:
        return im
    p = im.load()
    cc = col(c)
    bb = im.getchannel('A').getbbox()
    if not bb:
        return im
    for y in range(bb[1], bb[3]):
        for x in range(bb[0], bb[2]):
            r, g, b, a = p[x, y]
            if a == 0:
                continue
            ff = f * 0.35 if (keep_warm and r > b + 60 and r > 180) else f
            p[x, y] = (int(r + (cc[0] - r) * ff), int(g + (cc[1] - g) * ff), int(b + (cc[2] - b) * ff), a)
    return im


def house(im, x, base, w, wh, roof='hip', rh=8, wallpal='brick', tex='brick', roofpal='tile', rnd=None,
          detail=1, chim=None, smoke=0, garden_state=None, gut=True, lit=0.55, win=(2, 3), oc='ink',
          dormers=0, door=False, hz=0.0, hzc='n5', glow=True, flat_rail=True, sparse=0.0, sill=True):
    """Ett hus. x = vänsterkant, base = marklinje (första raden under huset). Returnerar en info-dict."""
    rnd = rnd or random.Random(x * 31 + base)
    lay = layer(im)
    y0 = base - wh
    wall(lay, x, y0, w, wh, wallpal, tex, rnd)
    # fönster
    ww, wwh = win
    luck = detail >= 1 and w >= 14 and rnd.random() < 0.45
    LF = rnd.choice([('g3', 'g4', 'g5'), ('w3', 'w4', 'w5'), ('r2', 'r3', 'r4'), ('e2', 'e3', 'e4'), ('v2', 'v3', 'v4')])
    gx = ww + (3 if detail else 2) + (1 if detail >= 2 else 0) + (2 if luck else 0)
    gy = wwh + (4 if detail else 2) + (1 if detail >= 2 else 0)
    ncol = max(1, (w - 2) // gx)
    nrow = max(1, (wh - 2) // gy)
    offx = x + (w - (ncol * gx - (gx - ww))) // 2
    for r in range(nrow):
        for c in range(ncol):
            wy = y0 + (4 if detail else 3) + r * gy
            if wy + wwh > base - (2 if detail else 1):
                continue
            if door and r == nrow - 1 and c == ncol // 2:
                continue
            if sparse and rnd.random() < sparse:
                continue
            window(lay, offx + c * gx, wy, ww, wwh, rnd.random() < lit, detail, frame='e4', glow=glow, sill=sill,
                   shut=LF if luck else None, box=rnd.choice(['p2', 'y3', 'r3', 'p3']) if (detail >= 1 and not luck and rnd.random() < 0.3) else None)
    if door:
        dx = offx + (ncol // 2) * gx
        rect(lay, dx, base - wwh - 2, ww, wwh + 2, 'e3')
        px(lay, dx + ww - 1, base - 3, 'y3')
    info = {'x': x, 'w': w, 'base': base, 'top': y0}
    # tak
    if roof == 'hip':
        pts = roof_hip(lay, x - 2, x + w + 1, y0 - 1, rh, roofpal, inset=min(rh * 0.8, w * 0.3))
        info['ridge'] = pts[-1]
        if gut:
            gutter_line(lay, x - 2, x + w + 1, y0, rnd, detail > 0, pipe_x=(x + w - 2) if rnd.random() < 0.5 else x + 1,
                        pipe_to=base - 1, thick=2 if detail else 1)
        for d in range(dormers):
            dw = 5 if detail else 3
            dxx = x + (d + 1) * w // (dormers + 1) - dw // 2
            dyb = y0 - 2
            dh = min(rh - 2, 6)
            rect(lay, dxx, dyb - dh + 2, dw, dh - 1, WALLS[wallpal][1] if isinstance(wallpal, str) else wallpal[1])
            window(lay, dxx + 1, dyb - dh + 3, dw - 2, dh - 3, rnd.random() < lit + 0.15, 1, frame='e4')
            R = ROOFS[roofpal] if isinstance(roofpal, str) else roofpal
            for i in range(-1, dw + 1):
                px(lay, dxx + i, dyb - dh + 1, R[1] if i < dw // 2 else R[2])
            hl(lay, dxx, dxx + dw - 1, dyb - dh, R[0])
    elif roof == 'gable':
        roof_gable(lay, x + (w - 1) / 2.0, y0 - 1, w / 2.0 + 1.5, rh, roofpal, wallpal, tex, rnd, detail)
        info['ridge'] = (int(x + w / 2), int(x + w / 2), y0 - rh)
        if gut:
            gutter_line(lay, x - 2, x + w + 1, y0, rnd, detail > 0, pipe_x=x + w - 2, pipe_to=base - 1, thick=2 if detail else 1)
    elif roof == 'flat':
        # platt tak med sten-/järnräcke och trädgård
        hl(lay, x - 1, x + w, y0 - 1, 's1')
        hl(lay, x - 1, x + w, y0, 's3')
        info['ridge'] = (x, x + w - 1, y0 - 1)
        if flat_rail and detail:
            for xx in range(x - 1, x + w + 1, 3):
                vl(lay, xx, y0 - 4, y0 - 2, 's3')
            hl(lay, x - 1, x + w, y0 - 4, 's2')
        if gut:
            gutter_line(lay, x - 1, x + w, y0 + 1, rnd, detail > 0, pipe_x=x + 1, pipe_to=base - 1, thick=1)
    elif roof == 'mansard':
        R = ROOFS[roofpal] if isinstance(roofpal, str) else roofpal
        for j in range(rh):
            y = y0 - 1 - j
            a = x - 1 + j // 3; b = x + w - j // 3
            for xx in range(a, b + 1):
                px(lay, xx, y, R[1] if (xx + j) % 4 else R[2])
            px(lay, a, y, R[0]); px(lay, b, y, R[3])
        topy = y0 - rh
        hl(lay, x - 1 + (rh - 1) // 3, x + w - (rh - 1) // 3, topy, R[0])
        info['ridge'] = (x - 1 + (rh - 1) // 3, x + w - (rh - 1) // 3, topy)
        nd = max(1, dormers or (w // 9))
        for d in range(nd):
            dw = 4 if detail else 3
            dxx = x + (d + 1) * w // (nd + 1) - dw // 2
            window(lay, dxx, y0 - rh + 3, dw, max(2, rh - 5), rnd.random() < lit + 0.1, detail, frame=R[3])
        if gut:
            gutter_line(lay, x - 2, x + w + 1, y0, rnd, detail > 0, pipe_x=x + w - 1, pipe_to=base - 1, thick=2 if detail else 1)
    if chim:
        cx, ch = chim
        ridge = info.get('ridge')
        ry = ridge[2] if ridge else y0
        chimney(lay, x + cx, ry - ch + 4, 3 if detail == 0 else 4, ch, smoke, rnd)
    if garden_state is not None and info.get('ridge'):
        a, b, ry = info['ridge']
        if b - a >= 4:
            if detail >= 1:
                lr = rnd.random() if (STABLE_GARDEN and roof == 'flat') else None   # samma slump för torr och blommande
                garden2(lay, a + 1, b - 1, ry, garden_state == 'bloom', rnd, sc=1.0 if detail == 1 else 1.25,
                        lights=(roof == 'flat' and garden_state == 'bloom' and (lr if lr is not None else rnd.random()) < 0.5))
            else:
                garden(lay, a + 1, b - 1, ry - 1, garden_state == 'bloom', rnd, bed=(b - a) > 10)
    if oc:
        outline(lay, oc)
    if hz:
        haze(lay, hz, hzc)
    im.alpha_composite(lay)
    return info
