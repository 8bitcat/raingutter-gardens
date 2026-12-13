# -*- coding: utf-8 -*-
"""Byggsats för Drizzlewicks hus (används av startbilden, kartorna, bakgrunden och växthusets utsikt).

Husen ritas sedda framifrån/från sidan med taket synligt, skymningsljus, varma fönster och kopparrännor.
"""
from lib import *

# väggfärger (ljus, mellan, mörk, skugga) – dämpade av skymningen
WALLS = {
    'brick': [mix('t3', 'n5', 0.25), mix('t4', 'n6', 0.2), mix('t5', 'n7', 0.15), mix('t5', 'n8', 0.45)],
    'cream': [mix('e1', 'n4', 0.35), mix('e2', 'n5', 0.4), mix('e3', 'n6', 0.4), mix('e4', 'n7', 0.5)],
    'blue': [col('n4'), col('n5'), col('n6'), col('n7')],
    'green': [mix('v3', 'n5', 0.3), mix('v4', 'n6', 0.25), mix('v4', 'n7', 0.5), mix('g6', 'n8', 0.5)],
    'ochre': [mix('y4', 'n5', 0.35), mix('y5', 'n6', 0.3), mix('y6', 'n7', 0.3), mix('y6', 'n8', 0.55)],
    'rose': [mix('r2', 'n5', 0.45), mix('r3', 'n6', 0.45), mix('r4', 'n7', 0.4), mix('r5', 'n8', 0.5)],
    'stone': [mix('s2', 'n4', 0.4), mix('s3', 'n5', 0.4), mix('s4', 'n6', 0.4), mix('s5', 'n8', 0.4)],
    'wood': [mix('e2', 'n5', 0.35), mix('e3', 'n6', 0.35), mix('e4', 'n7', 0.35), mix('e5', 'n8', 0.4)],
}
ROOFS = {
    'tile': ['t2', 't3', 't4', 't5', 't6'],
    'slate': [mix('n4', 'n5', 0.3), 'n5', 'n6', 'n7', 'n8'],
    'copper': ['v1', 'v2', 'v3', 'v4', mix('v4', 'n8', 0.5)],
    'dark': ['t3', 't4', 't5', 't6', 'inkwarm'],
    'moss': ['g3', 'g4', 'g5', 'g6', 'inkgreen'],
}
WIN_LIT = ['o1', 'o2', 'o3', mix('o3', 'cu3', 0.4)]


def window(im, x, y, w, hh, lit, detail=1, frame='ink', glow=None, sill=True):
    """Ett fönster: tänt (varmt) eller mörkt (speglar himlen)."""
    if detail == 0:
        for j in range(hh):
            for i in range(w):
                px(im, x + i, y + j, ('o2' if j == 0 else 'o3') if lit else 'n7')
        return
    if lit:
        for j in range(hh):
            for i in range(w):
                t = (i + j) / max(1.0, (w + hh - 2))
                px(im, x + i, y + j, WIN_LIT[min(2, int(t * 2.6))])
        px(im, x, y, 'o1')
    else:
        for j in range(hh):
            for i in range(w):
                px(im, x + i, y + j, 'n7' if (i + j) % 5 else 'n6')
        px(im, x, y, 'n5')
    if detail >= 2 and w >= 4 and hh >= 4:
        mc = mix('e5', 'n8', 0.3)
        vl(im, x + w // 2, y, y + hh - 1, mc)
        hl(im, x, x + w - 1, y + hh // 2 - 1, mc)
    # karm runt och fönsterbräda
    for i in range(-1, w + 1):
        px(im, x + i, y - 1, frame)
    for j in range(hh):
        px(im, x - 1, y + j, frame); px(im, x + w, y + j, frame)
    hl(im, x - 1, x + w, y + hh, (mix('s2', 'n5', 0.3) if detail else frame) if sill else frame)
    if glow and lit:
        for i in range(-1, w + 1):
            tint(im, x + i, y + hh + 1, 'o3', 0.35)
            tint(im, x + i, y + hh + 2, 'o3', 0.18)


def wall(im, x, y0, w, hh, pal, tex, rnd):
    W = WALLS[pal] if isinstance(pal, str) else pal
    for j in range(hh):
        for i in range(w):
            t = j / max(1.0, hh - 1)
            k = 1
            if i == 0:
                k = 0
            elif i >= w - 2:
                k = 2
            if t > 0.75 and (bay(x + i, y0 + j) < (t - 0.75) * 3):
                k = min(3, k + 1)
            c = W[k]
            if tex == 'brick' and k < 3:
                if j % 3 == 2 or ((i + (j // 3) * 3) % 6 == 0):
                    c = W[min(3, k + 1)]
            elif tex == 'wood':
                if i % 3 == 2:
                    c = W[min(3, k + 1)]
            elif tex == 'plaster':
                if rnd.random() < 0.05:
                    c = W[min(3, k + 1)]
            px(im, x + i, y0 + j, c)


def roof_hip(im, x0, x1, yb, rh, pal, inset=None, ridge_hi=True, sheen=True):
    """Valmat/sadeltak sett från takfoten: trapets från (x0..x1, yb) upp till nocken yb-rh+1."""
    R = ROOFS[pal] if isinstance(pal, str) else pal
    inset = rh * 0.7 if inset is None else inset
    pts = []
    for j in range(rh):
        y = yb - j
        f = j / max(1.0, rh - 1)
        a = int(round(x0 + inset * f)); b = int(round(x1 - inset * f))
        r = j % 3
        for x in range(a, b + 1):
            u = (x - a) / max(1.0, b - a)
            if r == 0:
                c = R[3]
            elif r == 1:
                c = R[2] if u > 0.45 else R[1]
            else:
                c = R[1] if u > 0.6 else R[0]
            if r != 0 and (x + (j // 3) * 2) % 5 == 0:
                c = R[3] if r == 1 else R[2]
            if x == a and inset > 0:
                c = R[0]
            if x == b and inset > 0:
                c = R[3]
            px(im, x, y, c)
        pts.append((a, b, y))
    if ridge_hi:
        a, b, y = pts[-1]
        hl(im, a, b, y, R[0])
    if sheen:
        # regnblankt: en diagonal ljus strimma
        for j in range(rh):
            y = yb - j
            a, b, _ = pts[j]
            sx = int(a + (b - a) * 0.28) - j // 2
            for x in (sx, sx + 1):
                if a < x < b:
                    tint(im, x, y, 'n2', 0.4)
    return pts


def roof_gable(im, cx, yb, half, rh, pal, wallpal, tex, rnd, detail=1, attic=True):
    """Gavel mot betraktaren: triangelvägg med taklister längs sidorna."""
    R = ROOFS[pal] if isinstance(pal, str) else pal
    W = WALLS[wallpal] if isinstance(wallpal, str) else wallpal
    top = yb - rh + 1
    for j in range(rh):
        y = top + j
        f = (j + 1) / float(rh)
        hw = half * f
        a = int(round(cx - hw)); b = int(round(cx + hw))
        for x in range(a, b + 1):
            px(im, x, y, W[1] if x < cx + 1 else W[2])
        # taklisterna (takets kant) 2–3 px
        for k in range(3 if detail else 2):
            px(im, a + k, y, R[0] if k == 0 else R[1])
            px(im, b - k, y, R[2] if k == 0 else R[3])
        px(im, a - 1, y, R[3]); px(im, b + 1, y, R[4])
    px(im, cx, top - 1, R[1])
    if attic and rh >= 9:
        ay = top + rh // 2
        if detail >= 1:
            ell(im, cx, ay, 1.6, 1.6, 'o2' if rnd.random() < 0.6 else 'n7')
            px(im, int(cx) - 1, ay - 1, 'o1')


def chimney(im, x, ytop, w, hh, smoke=0, rnd=None, pal='brick'):
    W = WALLS[pal]
    for j in range(hh):
        for i in range(w):
            c = W[0] if i == 0 else (W[2] if i == w - 1 else W[1])
            if j % 3 == 2 and i not in (0,):
                c = W[2]
            px(im, x + i, ytop + j, c)
    hl(im, x - 1, x + w, ytop, mix('s2', 'n4', 0.3))
    hl(im, x - 1, x + w, ytop + 1, mix('s3', 'n5', 0.3))
    px(im, x + w, ytop + 1, mix('s4', 'n7', 0.3))
    if smoke:
        puff(im, x + w / 2.0, ytop - 2, smoke, rnd or random.Random(x))


def puff(im, x, y, n, rnd):
    """Rök som stiger och driver åt höger (blandas in)."""
    for k in range(n):
        cx = x + k * 1.6 + math.sin(k * 0.9) * 1.2
        cy = y - k * 2.6
        r = 1.3 + k * 0.45
        a = max(0.08, 0.42 - k * 0.05)
        for yy in range(int(cy - r) - 1, int(cy + r) + 2):
            for xx in range(int(cx - r) - 1, int(cx + r) + 2):
                d = math.hypot(xx - cx, yy - cy) / r
                if d < 1 and bay(xx, yy) < (1 - d * 0.7):
                    tint(im, xx, yy, 'n3' if d < 0.6 else 'n4', a)


def gutter_line(im, x0, x1, y, rnd, glints=True, pipe_x=None, pipe_to=None, thick=2):
    hl(im, x0, x1, y, 'cu2')
    if thick >= 2:
        hl(im, x0, x1, y + 1, 'cu4')
    px(im, x0, y, 'cu3'); px(im, x1, y, 'cu4')
    if glints:
        for x in range(x0 + 2, x1, 7):
            px(im, x, y, 'cu1')
            if rnd.random() < 0.3:
                px(im, x + 1, y, 'white')
    if pipe_x is not None and pipe_to is not None:
        for yy in range(y + thick, pipe_to + 1):
            px(im, pipe_x, yy, 'cu3')
            if thick >= 2:
                px(im, pipe_x + 1, yy, 'cu5')
            if (yy - y) % 9 == 4:
                px(im, pipe_x - 1, yy, 'cu5')
                px(im, pipe_x + (2 if thick >= 2 else 1), yy, 'cu5')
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


def garden(im, x0, x1, y, bloom, rnd, density=0.6, bed=True):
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
    if lights and x1 - x0 > 8:
        # ljusslinga mellan två stänger
        vl(im, x0, y - 9, y - 1, 'e4'); vl(im, x1, y - 9, y - 1, 'e4')
        for x in range(x0, x1 + 1):
            t = (x - x0) / float(x1 - x0)
            yy = int(y - 9 + 3 * math.sin(t * math.pi))
            px(im, x, yy, mix('n8', 'e5', 0.4))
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
    for y in range(im.height):
        for x in range(im.width):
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
    gx = ww + (2 if detail else 1) + (1 if detail >= 2 else 0)
    gy = wwh + (3 if detail else 2)
    ncol = max(1, (w - 2) // gx)
    nrow = max(1, (wh - 3) // gy)
    offx = x + (w - (ncol * gx - (gx - ww))) // 2
    for r in range(nrow):
        for c in range(ncol):
            wy = y0 + 2 + r * gy
            if wy + wwh > base - 1:
                continue
            if door and r == nrow - 1 and c == ncol // 2:
                continue
            if sparse and rnd.random() < sparse:
                continue
            window(lay, offx + c * gx, wy, ww, wwh, rnd.random() < lit, detail, frame=mix('n8', 'e6', 0.4), glow=glow, sill=sill)
    if door:
        dx = offx + (ncol // 2) * gx
        rect(lay, dx, base - wwh - 2, ww, wwh + 2, mix('e4', 'n7', 0.3))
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
            window(lay, dxx + 1, dyb - dh + 3, dw - 2, dh - 3, rnd.random() < lit + 0.15, 1, frame=mix('n8', 'e6', 0.4))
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
        st = mix('s2', 'n5', 0.3)
        hl(lay, x - 1, x + w, y0 - 1, st)
        hl(lay, x - 1, x + w, y0, mix('s4', 'n6', 0.3))
        info['ridge'] = (x, x + w - 1, y0 - 1)
        if flat_rail and detail:
            for xx in range(x - 1, x + w + 1, 3):
                vl(lay, xx, y0 - 4, y0 - 2, mix('s4', 'n7', 0.3))
            hl(lay, x - 1, x + w, y0 - 4, mix('s3', 'n6', 0.3))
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
                garden2(lay, a + 1, b - 1, ry, garden_state == 'bloom', rnd, sc=1.0 if detail == 1 else 1.25,
                        lights=(roof == 'flat' and garden_state == 'bloom' and rnd.random() < 0.5))
            else:
                garden(lay, a + 1, b - 1, ry - 1, garden_state == 'bloom', rnd, bed=(b - a) > 10)
    if oc:
        outline(lay, oc)
    if hz:
        haze(lay, hz, hzc)
    im.alpha_composite(lay)
    return info
