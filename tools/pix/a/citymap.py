# -*- coding: utf-8 -*-
"""A3 – stadskartan: fem kvarter (264×360), miniatyrer, noder och blixten.

Noderna ligger längs en slingrande väg nerifrån (bana 1) och upp. Varje kvarter får sin egen stämning.
Nodernas fotpunkter (nederkant mitten) skrivs till manifestet under "kvarter".
"""
from lib import *
import town as T

W, H = 264, 360

KV = {
    'k1': dict(name='Kopparbacken', n=15, seed=11, cycles=2.3, phase=0.2, amp=78),
    'k2': dict(name='Bladgränd', n=15, seed=22, cycles=2.2, phase=2.8, amp=76),
    'k3': dict(name='Luckhusen', n=15, seed=33, cycles=2.4, phase=1.3, amp=80),
    'k4': dict(name='Stuprörstorget', n=15, seed=44, cycles=2.0, phase=3.6, amp=74),
    'k5': dict(name='Pumphuset', n=15, seed=66, cycles=2.6, phase=5.0, amp=72),
    'k6': dict(name='Frostkvarteret', n=15, seed=77, cycles=2.2, phase=0.8, amp=76),
    'k7': dict(name='Ångbacken', n=15, seed=88, cycles=2.8, phase=2.4, amp=70),
    'storm': dict(name='Stormkvarteret', n=30, seed=55, cycles=4.2, phase=0.6, amp=86),
}


# ---------------------------------------------------------------- vägen och noderna
def path_points(cfg, y0=336, y1=44, steps=900):
    pts = []
    for i in range(steps + 1):
        t = i / float(steps)
        y = y0 + (y1 - y0) * t
        # lite mjukare vändningar: sinus med avplattade toppar
        s = math.sin(t * cfg['cycles'] * math.tau + cfg['phase'])
        s = math.copysign(abs(s) ** 0.8, s)
        x = 132 + cfg['amp'] * s * (0.82 + 0.18 * math.sin(t * 3.1))
        pts.append((x, y))
    return pts


def nodes_on(pts, n):
    L = [0.0]
    for a, b in zip(pts, pts[1:]):
        L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    tot = L[-1]
    out = []
    j = 0
    for k in range(n):
        target = tot * (0.02 + 0.96 * k / float(n - 1))
        while j < len(L) - 1 and L[j + 1] < target:
            j += 1
        out.append([int(round(pts[j][0])), int(round(pts[j][1]))])
    return out, L


PATHC = {'cobble': ('s2', 's3', 's1'), 'leaf': ('g3', 'g4', 'g2'), 'plank': ('e2', 'e3', 'e1'),
         'square': ('s2', 's3', 's1'), 'storm': (mix('l2', 's3', 0.5), mix('l3', 's4', 0.5), 'l1')}


def draw_path(im, pts, L, style, nodes):
    """Slingrande väg (band med kullersten/blad/plankor) mellan noderna."""
    c0, c1, c2 = PATHC[style]
    lay = layer(im)
    for i, (x, y) in enumerate(pts):
        ell(lay, x, y, 3.2, 2.2, c1)
    for i, (x, y) in enumerate(pts):
        ell(lay, x - 0.5, y - 0.6, 2.2, 1.3, c0)
    # mönster: stenar / plankor
    p = lay.load()
    for y in range(H):
        for x in range(W):
            if p[x, y][3]:
                if style in ('cobble', 'storm', 'square'):
                    if (x + (y // 2) * 2) % 4 == 0 and y % 2 == 0:
                        p[x, y] = col(c1)
                    elif (x * 3 + y * 5) % 17 == 0:
                        p[x, y] = col(c2)
                elif style == 'plank':
                    if y % 3 == 0:
                        p[x, y] = col(c1)
                    elif (x + y) % 11 == 0:
                        p[x, y] = col(c2)
                elif style == 'leaf':
                    if (x * 2 + y) % 7 == 0:
                        p[x, y] = col(c2)
                    elif (x + y * 3) % 9 == 0:
                        p[x, y] = col('g5')
    outline(lay, 'ink')
    im.alpha_composite(lay)
    # mjuk platta/skugga under varje nod
    for (nx, ny) in nodes:
        for yy in range(ny - 3, ny + 3):
            for xx in range(nx - 13, nx + 14):
                d = ((xx - nx) / 13.0) ** 2 + ((yy - ny + 0.5) / 3.2) ** 2
                if d < 1:
                    tint(im, xx, yy, '#1e1a14', 0.2 * (1 - d * 0.6))


# ---------------------------------------------------------------- kvarteren
THEMES = {
    'k1': dict(sky=['#86bcd8', '#acd4e8', '#e6f2f2'], walls=['brick', 'cream', 'ochre', 'brick', 'rose', 'stone'],
               roofs=['copper', 'tile', 'tile', 'copper', 'dark'], roof_k=['gable', 'gable', 'hip', 'gable', 'mansard'],
               wsc=(12, 18), path='cobble', ground=col('s3')),
    'k2': dict(sky=['#8cc4d4', '#b0dcd8', '#e4f2e8'], walls=['green', 'cream', 'stone', 'green', 'wood'],
               roofs=['moss', 'copper', 'tile', 'moss', 'slate'], roof_k=['hip', 'mansard', 'gable', 'hip', 'flat'],
               wsc=(16, 24), path='leaf', ground=col('g5')),
    'k3': dict(sky=['#90c0d8', '#b8d8e4', '#f4ecdc'], walls=['wood', 'wood', 'cream', 'brick', 'ochre'],
               roofs=['tile', 'dark', 'slate', 'tile', 'tile'], roof_k=['gable', 'hip', 'gable', 'flat', 'gable'],
               wsc=(14, 22), path='plank', ground=col('e4')),
    'k4': dict(sky=['#86bcd8', '#acd4e8', '#fff0d0'], walls=['blue', 'cream', 'rose', 'stone', 'ochre', 'brick'],
               roofs=['slate', 'tile', 'copper', 'slate', 'tile'], roof_k=['hip', 'mansard', 'gable', 'hip', 'flat'],
               wsc=(16, 24), path='square', ground=col('s3')),
    # Pumphuset: tegel och koppar, platta tak med vattentorn (rapporten s1)
    'k5': dict(sky=['#8cb8d0', '#b4d4e0', '#f6e8d4'], walls=['brick', 'stone', 'brick', 'wood', 'ochre'],
               roofs=['copper', 'slate', 'tile', 'copper', 'dark'], roof_k=['flat', 'gable', 'flat', 'hip', 'mansard'],
               wsc=(16, 24), path='square', ground=col('s3')),
    # Frostkvarteret: kall himmel, snö på taken och istappar (rapporten s5)
    'k6': dict(sky=['#a4c4dc', '#c8dcec', '#f4f4f0'], walls=['blue', 'cream', 'stone', 'blue', 'rose'],
               roofs=['slate', 'dark', 'slate', 'tile', 'copper'], roof_k=['gable', 'hip', 'gable', 'mansard', 'gable'],
               wsc=(14, 22), path='square', ground=col('s2')),
    # Ångbacken: varm dis, tegel och höga skorstenar med ånga (rapporten s5)
    'k7': dict(sky=['#b4a8c0', '#d4c4c8', '#f6e4d0'], walls=['brick', 'ochre', 'brick', 'stone', 'cream'],
               roofs=['tile', 'copper', 'dark', 'tile', 'slate'], roof_k=['hip', 'flat', 'gable', 'flat', 'hip'],
               wsc=(14, 22), path='cobble', ground=col('s3')),
    'storm': dict(sky=['#8c7cb4', '#a898c8', '#c8bcdc'],
                  walls=[[mix(c, 'l4', 0.25) for c in T.WALLS[k]] for k in ('blue', 'stone', 'brick', 'green', 'blue')],
                  roofs=['slate', 'copper', 'slate', 'dark', 'slate'], roof_k=['gable', 'hip', 'mansard', 'gable', 'hip'],
                  wsc=(14, 22), path='storm', ground=mix('l4', 's4', 0.5)),
}


def sky_band(im, th, kid):
    ramp = smooth_ramp(th['sky'], 8)
    dgrad(im, 0, 0, W, 70, ramp, sharp=0.3)
    rnd = random.Random(kid.__hash__() & 0xffff if False else len(kid) * 7)
    # avlägsna silhuetter
    x = -4
    sil = mix(th['sky'][1], 'n4', 0.25)
    while x < W:
        w = rnd.randint(8, 16); hh = rnd.randint(8, 18)
        for yy in range(52 - hh, 72):
            hl(im, x, x + w - 1, yy, sil)
        if rnd.random() < 0.5:
            for j in range(w // 2):
                hl(im, x + j, x + w - 1 - j, 52 - hh - 1 - j, sil)
        for yy in range(52 - hh + 3, 70, 4):
            for xx in range(x + 2, x + w - 1, 3):
                if rnd.random() < 0.15:
                    px(im, xx, yy, mix('o3', sil, 0.45))
        x += w


def city_rows(im, th, seed, storm=False, hook=None, avoid=None):
    rnd = random.Random(seed)
    infos = []
    # rader: (bas-y, skala, dis)
    rows = [(78, 0.62, 0.38), (110, 0.7, 0.3), (144, 0.78, 0.22), (180, 0.86, 0.15), (218, 0.94, 0.09),
            (258, 1.02, 0.04), (300, 1.1, 0.0), (344, 1.18, 0.0), (388, 1.26, 0.0)]
    for ri, (base0, sc, hz) in enumerate(rows):
        if hook:
            hook(im, base0)
        x = rnd.randint(-14, -2)
        while x < W + 4:
            w = int(rnd.randint(*th['wsc']) * sc) + 4
            base = base0 + rnd.randint(-5, 5)
            if avoid and avoid(x + w / 2.0, base):
                x += w + 1
                continue
            wh = int(rnd.randint(22, 32) * sc)
            roof = rnd.choice(th['roof_k'])
            rh = max(6, int(rnd.randint(10, 15) * sc)) if roof != 'gable' else max(7, int(w * 0.55))
            if roof == 'flat':
                rh = 0
            wp = rnd.choice(th['walls'])
            rp = rnd.choice(th['roofs'])
            if roof == 'mansard' and w < 14:
                roof = 'gable'; rh = max(7, int(w * 0.55))
            chim = (rnd.randint(2, max(3, w - 6)), int(rnd.randint(8, 12) * sc)) if roof != 'flat' and rnd.random() < 0.55 else None
            gs = None
            if roof in ('flat', 'mansard') and rnd.random() < 0.8:
                gs = 'bloom' if rnd.random() < 0.4 else 'gray'
            tex = 'brick' if (isinstance(wp, str) and wp in ('brick', 'stone')) else ('wood' if wp == 'wood' else 'plaster')
            detail = 0 if sc < 0.75 else (1 if sc < 1.15 else 2)
            info = T.house(im, x, base, w, wh, roof, rh, wp, tex, rp, rnd, detail=detail, chim=chim,
                           smoke=4 if rnd.random() < 0.25 else 0, garden_state=gs, lit=0.5,
                           win=(1, 2) if detail == 0 else ((2, 3) if detail == 1 else (3, 4)),
                           oc='ink', hz=hz, hzc=th['sky'][2],
                           dormers=1 if (roof == 'hip' and w > 20 and rnd.random() < 0.5) else 0, sparse=0.2)
            info['roof'] = roof; info['rh'] = rh; info['sc'] = sc; info['ri'] = ri
            infos.append(info)
            x += w + rnd.choice([-2, -1, 0, 1, 2, 3])
    return infos


def gaps_fill(im, color):
    """Fyll genomskinliga hål (gränder) under himlen med en mörk ton."""
    p = im.load()
    for y in range(60, H):
        for x in range(W):
            if p[x, y][3] == 0:
                p[x, y] = col(color)


# ---- teman: tillbehör
def lamp(im, x, by, hh=14):
    lay = layer(im)
    vl(lay, x, by - hh, by - 1, 'ink2')
    grid(lay, x - 1, by - hh - 3, ['.c.', 'cyc', 'cYc', '.c.'], {'c': 'n8', 'y': 'o1', 'Y': 'o2'})
    outline(lay, 'ink')
    im.alpha_composite(lay)
    for yy in range(by - hh - 10, by - hh + 6):
        for xx in range(x - 8, x + 9):
            d = math.hypot(xx - x, (yy - (by - hh - 2)) * 1.1) / 8.0
            if d < 1 and bay(xx, yy) < (1 - d) * 0.9:
                tint(im, xx, yy, 'o2', 0.22 * (1 - d))


def big_leaf(im, x, y, L, ang, flip=False):
    """Jättelikt blad som välver sig över gränden."""
    lay = layer(im)
    th = math.radians(ang)
    dx, dy = math.cos(th), math.sin(th)
    nx, ny = -dy, dx
    for yy in range(int(y - L - 6), int(y + L + 6)):
        for xx in range(int(x - L - 6), int(x + L + 6)):
            u = (xx - x) * dx + (yy - y) * dy
            v = (xx - x) * nx + (yy - y) * ny
            if u < 0 or u > L:
                continue
            t = u / L
            half = L * 0.28 * math.sin(math.pi * min(1, t * 1.05)) ** 0.7 + 0.3
            if abs(v) > half:
                continue
            if abs(v) < 0.6:
                c = 'g2'
            elif v < 0:
                c = 'g4' if (int(u) + int(-v)) % 6 else 'g3'
            else:
                c = 'g5' if (int(u) + int(v)) % 6 else 'g4'
            if abs(v) > half - 1:
                c = 'g5' if v > 0 else 'g4'
            px(lay, xx, yy, c)
    # stjälk
    for k in range(8):
        px(lay, x - dx * k, y - dy * k + k * 0.3, 'g5')
    # droppar på bladet
    for k in (0.3, 0.55, 0.75):
        px(lay, x + dx * L * k + nx * -2, y + dy * L * k + ny * -2, 'w1')
    outline(lay, 'inkgreen')
    im.alpha_composite(lay)


def ivy(im, x, y, w, hh, rnd):
    lay = layer(im)
    for _ in range(int(w * hh / 5)):
        xx = x + rnd.randint(0, w - 1); yy = y + int(rnd.random() ** 0.6 * hh)
        px(lay, xx, yy, rnd.choice(['g3', 'g4', 'g4', 'g5', 'g2']))
    im.alpha_composite(lay)


def dovecote(im, x, by):
    lay = layer(im)
    vl(lay, x + 3, by - 12, by - 1, 'e4'); vl(lay, x + 4, by - 12, by - 1, 'e5')
    rect(lay, x, by - 19, 8, 7, 'e2')
    for j in range(4):
        hl(lay, x - 1 + j, x + 8 - j, by - 20 - j, 't3' if j % 2 else 't4')
    rect(lay, x + 1, by - 17, 2, 2, 'ink2'); rect(lay, x + 5, by - 17, 2, 2, 'ink2')
    hl(lay, x, x + 7, by - 15, 'e4')
    px(lay, x + 2, by - 21 - 1, 's1')  # duva på taket
    px(lay, x + 3, by - 22, 's2'); px(lay, x + 3, by - 23, 's1')
    outline(lay, 'inkwarm')
    im.alpha_composite(lay)


def attic_hatch(im, x, y, open_=False):
    lay = layer(im)
    rect(lay, x, y, 6, 5, 'e3' if not open_ else 'ink2')
    if open_:
        rect(lay, x - 3, y, 3, 5, 'e3'); px(lay, x + 2, y + 2, 'o2'); px(lay, x + 3, y + 2, 'o3')
    else:
        vl(lay, x + 2, y, y + 4, 'e4'); hl(lay, x, x + 5, y, 'e2'); px(lay, x + 4, y + 2, 's2')
    outline(lay, 'inkwarm')
    im.alpha_composite(lay)


def stairs(im, x0, y0, x1, y1):
    lay = layer(im)
    n = max(2, int(abs(y1 - y0) / 3))
    for k in range(n + 1):
        t = k / float(n)
        x = x0 + (x1 - x0) * t; y = y0 + (y1 - y0) * t
        hl(lay, x - 3, x + 3, y, 'e2'); hl(lay, x - 3, x + 3, y + 1, 'e4')
    line(lay, x0 - 4, y0 - 3, x1 - 4, y1 - 3, 'e4'); line(lay, x0 + 4, y0 - 3, x1 + 4, y1 - 3, 'e4')
    outline(lay, 'inkwarm')
    im.alpha_composite(lay)


def plaza(im, cx, cy):
    fountain(im, cx, cy)


def fountain(im, cx, cy, sq=True):
    lay = layer(im)
    # torget: kullersten i en oval
    for yy in range(cy - 22, cy + 22) if sq else []:
        for xx in range(cx - 54, cx + 55):
            d = ((xx - cx) / 54.0) ** 2 + ((yy - cy) / 21.0) ** 2
            if d < 1:
                c = 's3' if (xx // 3 + yy // 2) % 2 else 's4'
                if (xx + yy * 2) % 7 == 0:
                    c = 's2'
                px(lay, xx, yy, mix(c, 'n6', 0.3))
    im.alpha_composite(lay)
    lay = layer(im)
    ell(lay, cx, cy + 4, 20, 6, 's2')
    ell(lay, cx, cy + 3, 18, 4.6, 'w4')
    ell(lay, cx - 3, cy + 2, 12, 2.6, 'w3')
    for xx in range(cx - 20, cx + 21):
        if abs(xx - cx) < 19:
            px(lay, xx, cy + 9, 's4')
    rect(lay, cx - 2, cy - 10, 5, 13, 's2'); vl(lay, cx - 2, cy - 10, cy + 2, 's1'); vl(lay, cx + 2, cy - 10, cy + 2, 's4')
    ell(lay, cx, cy - 11, 6, 2, 's2'); ell(lay, cx, cy - 11.5, 5, 1.2, 'w3')
    # vattenstrålar
    for s_ in (-1, 1):
        for k in range(8):
            px(lay, cx + s_ * (2 + k), cy - 13 + int(0.25 * k * k) - 1, 'w2' if k % 2 else 'w1')
    vl(lay, cx, cy - 18, cy - 12, 'w1')
    px(lay, cx, cy - 19, 'white')
    outline(lay, 'ink')
    im.alpha_composite(lay)


def water_tower(im, x, by):
    """Ett litet vattentorn på ett platt tak: träcistern med kopparband på ben, kägeltak. x = vänsterkant, by = fot."""
    lay = new(im.width, im.height)
    for lx in (x + 1, x + 8):
        for y in range(by - 5, by):
            px(lay, lx, y, 'e4')
    hl(lay, x + 1, x + 8, by - 3, 'e5')
    for y in range(by - 13, by - 5):
        for xx in range(x, x + 10):
            t = (xx - x) / 9.0
            px(lay, xx, y, 'e2' if t < 0.3 else 'e3' if t < 0.75 else 'e4')
    for y in (by - 12, by - 8):
        hl(lay, x, x + 9, y, 'cu3')
    for k in range(4):
        hl(lay, x + k, x + 9 - k, by - 14 - k, 't3' if k < 2 else 't2')
    px(lay, x + 4, by - 18, 'cu2'); px(lay, x + 5, by - 18, 'cu3')
    outline(lay, 'inkwarm')
    im.alpha_composite(lay)


def snow_cap(im, inf, rh):
    """Snö på ett tak: överst i varje kolumn av taket, 1–2 bildpunkter, plus istappar under takfoten."""
    p = im.load()
    y0 = max(0, inf['top'] - rh - 3)
    for x in range(max(0, inf['x']), min(im.width, inf['x'] + inf['w'])):
        # takets kontur är mörk: snön ligger direkt under den (bakgrunden ovanför är redan målad)
        for y in range(y0, min(im.height, inf['top'] + 2)):
            r, g_, b_, _ = p[x, y]
            if r * 0.3 + g_ * 0.55 + b_ * 0.15 < 72:
                if y + 1 < im.height:
                    px(im, x, y + 1, 'n1')
                if y + 2 < im.height:
                    px(im, x, y + 2, 'n2' if (x + y) % 3 else 'n1')
                break
    for x in range(inf['x'] + 1, inf['x'] + inf['w'] - 1, 3):
        L_ = 1 + (x * 7) % 3
        for k in range(L_):
            px(im, x, inf['top'] + 1 + k, 'w1' if k == 0 else 'w2')


def steam_stack(im, x, by, hh=9):
    """En hög tegelskorsten med en ångplym som driver åt höger."""
    lay = new(im.width, im.height)
    for y in range(by - hh, by):
        px(lay, x, y, 't3'); px(lay, x + 1, y, 't4'); px(lay, x + 2, y, 't5')
    hl(lay, x - 1, x + 3, by - hh, 's3')
    outline(lay, 'inkwarm')
    im.alpha_composite(lay)
    for i, (dx, dy, r) in enumerate(((1, -2, 2), (3, -5, 3), (6, -8, 3), (10, -10, 4))):
        cx, cy = x + dx, by - hh + dy
        for yy in range(-r, r + 1):
            for xx in range(-r - 1, r + 2):
                if xx * xx * 0.7 + yy * yy <= r * r:
                    tint(im, cx + xx, cy + yy, 'n1' if yy < 1 else 'n2', 0.85 - i * 0.15)


def lightning_rod(im, x, by, hh=12):
    lay = layer(im)
    vl(lay, x, by - hh, by - 1, 's3')
    px(lay, x, by - hh - 1, 'y1'); px(lay, x, by - hh - 2, 'white')
    im.alpha_composite(lay)
    for yy in range(by - hh - 5, by - hh + 2):
        for xx in range(x - 3, x + 4):
            d = math.hypot(xx - x, yy - (by - hh - 1)) / 3.5
            if d < 1:
                tint(im, xx, yy, 'l1', 0.35 * (1 - d))


def sheen(im, amt=0.35, c='n2', period=23):
    """Blankt vått: diagonala ljusa strimmor på taken (bara där det är ljust nog)."""
    p = im.load()
    for y in range(60, H):
        for x in range(W):
            k = (x + y * 2) % period
            if k < 2 and p[x, y][3]:
                r, g, b, a = p[x, y]
                if (r + g + b) > 160:
                    tint(im, x, y, c, amt)


def rain_over(im, n, seed, c='n2'):
    rnd = random.Random(seed)
    for _ in range(n):
        x = rnd.randint(0, W + 30); y = rnd.randint(-10, H)
        L = rnd.choice([3, 4, 5])
        a = rnd.uniform(0.15, 0.35)
        for k in range(L):
            tint(im, x - (k // 4), y + k, c, a * (0.5 + 0.5 * k / L))


def build_map(kid):
    cfg = KV[kid]; th = THEMES[kid]
    im = new(W, H)
    sky_band(im, th, kid)
    rnd = random.Random(cfg['seed'])
    pts = path_points(cfg) if kid != 'storm' else path_points(cfg, 338, 40)
    nodes, L = nodes_on(pts, cfg['n'])
    hook = avoid = None
    if kid == 'k4':
        best = None
        for fy in range(150, 250, 4):
            for fx in range(100, 166, 4):
                dmin = min(math.hypot((fx - nx) * 0.6, fy - ny + 8) for nx, ny in nodes)
                if best is None or dmin > best[0]:
                    best = (dmin, fx, fy)
        FX, FY = best[1], best[2]
        done = []

        def hook(img, base0):
            if not done and base0 > FY + 26:
                plaza(img, FX, FY); done.append(1)

        def avoid(cx, base):
            return ((cx - FX) / 60.0) ** 2 + ((base - FY - 12) / 24.0) ** 2 < 1
    infos = city_rows(im, th, cfg['seed'], storm=(kid == 'storm'), hook=hook, avoid=avoid)
    gaps_fill(im, th['ground'])
    # temats tillbehör (före vägen)
    if kid == 'k1':
        for inf in infos:
            if inf['ri'] >= 3 and rnd.random() < 0.35:
                lamp(im, inf['x'] - 1, inf['base'], 12 + inf['ri'])
    elif kid == 'k2':
        for inf in infos:
            if inf['ri'] >= 2 and rnd.random() < 0.6:
                ivy(im, inf['x'], inf['top'], max(3, inf['w'] // 2), max(4, (inf['base'] - inf['top']) // 2), rnd)
        for (x, y, L_, a) in ((-6, 120, 46, -18), (272, 170, 44, 200), (-8, 250, 50, -12), (270, 300, 46, 192),
                              (20, 40, 34, 20), (250, 70, 36, 160)):
            big_leaf(im, x, y, L_, a)
    elif kid == 'k3':
        for inf in infos:
            if inf['roof'] in ('gable', 'hip') and inf['ri'] >= 2 and rnd.random() < 0.5:
                attic_hatch(im, inf['x'] + inf['w'] // 2 - 3, inf['top'] - max(5, inf['rh'] // 2), rnd.random() < 0.4)
        for (x, y) in ((22, 150), (232, 232), (30, 318), (226, 98)):
            dovecote(im, x, y)
    elif kid == 'k4':
        for inf in infos:
            for k in range(rnd.randint(1, 3)):
                xx = inf['x'] + rnd.randint(1, max(1, inf['w'] - 2))
                if inf['ri'] >= 1:
                    T.gutter_line(im, xx, xx, inf['top'], rnd, False, pipe_x=xx, pipe_to=inf['base'] - 1, thick=1)
    elif kid == 'k5':
        for inf in infos:
            if inf['roof'] == 'flat' and inf['ri'] >= 1 and inf['w'] >= 12 and rnd.random() < 0.6 and inf.get('ridge'):
                r = inf['ridge']
                water_tower(im, (r[0] + r[1]) // 2 - 5, r[2])
            elif inf['ri'] >= 1 and rnd.random() < 0.5:
                xx = inf['x'] + rnd.randint(1, max(1, inf['w'] - 2))
                T.gutter_line(im, xx, xx, inf['top'], rnd, False, pipe_x=xx, pipe_to=inf['base'] - 1, thick=1)
    elif kid == 'k6':
        for inf in infos:
            snow_cap(im, inf, inf.get('rh', 10))
    elif kid == 'k7':
        for inf in infos:
            if inf['ri'] >= 1 and inf['w'] >= 12 and rnd.random() < 0.45 and inf.get('ridge'):
                r = inf['ridge']
                steam_stack(im, r[0] + 2, r[2] + 1, 8 + inf['ri'])
    elif kid == 'storm':
        for inf in infos:
            if inf['roof'] != 'flat' and rnd.random() < 0.4:
                ry = inf.get('ridge')
                if ry:
                    lightning_rod(im, (ry[0] + ry[1]) // 2, ry[2], 8 + inf['ri'])
    if kid == 'k3':
        # trappor mellan taken längs vägens branta delar
        for i in range(0, len(nodes) - 1, 3):
            (ax, ay), (bx, by) = nodes[i], nodes[i + 1]
            if abs(ay - by) > 12:
                stairs(im, (ax + bx) // 2 - 6, max(ay, by) - 4, (ax + bx) // 2 + 6, min(ay, by) + 2)
    p = im.load()
    for y in range(56, H):
        for x in range(W):
            r, g, b, a = p[x, y]
            if a:
                m = mix((r, g, b, a), 'n4', 0.12)
                p[x, y] = (m[0], m[1], m[2], a)
    draw_path(im, pts, L, th['path'], nodes)
    rain_over(im, 220 if kid != 'storm' else 320, cfg['seed'], 'n2' if kid != 'storm' else 'l1')
    if kid == 'storm':
        # mörk, mystisk ton över allt + svagt lila sken uppe
        p = im.load()
        for y in range(H):
            for x in range(W):
                tint(im, x, y, '#1e1a14', 0.1)
    return opaque(im), nodes


def frame_thumb(src, cx, cy, locked=False):
    """72×44: utsnitt ur kartan, inramat i koppar."""
    im = new(72, 44)
    inner = src.crop((cx - 32, cy - 18, cx + 32, cy + 18)) if src is not None else None
    if inner is not None:
        im.alpha_composite(inner, (4, 4))
    # kopparram
    for y in range(44):
        for x in range(72):
            e = min(x, y, 71 - x, 43 - y)
            if e < 4:
                c = ['ink', 'cu2', 'cu3', 'cu5'][e]
                if e == 1 and (x > 71 - 4 or y > 43 - 4):
                    c = 'cu4'
                if e == 2 and (x < 4 or y < 4):
                    c = 'cu2'
                px(im, x, y, c)
    for (x, y) in ((2, 2), (69, 2), (2, 41), (69, 41)):
        px(im, x, y, 'cu1'); px(im, x + 1 if x < 30 else x - 1, y, 'cu4')
    px(im, 6, 1, 'white'); px(im, 7, 1, 'cu1')
    for (x, y) in ((0, 0), (71, 0), (0, 43), (71, 43)):
        px(im, x, y, CLEAR)
    return im


def kv_locked():
    im = new(72, 44)
    rnd = random.Random(3)
    for y in range(4, 40):
        for x in range(4, 68):
            t = (y - 4) / 36.0
            c = mix('n3', 'n5', t * 0.7 + (bay(x, y) - 0.5) * 0.15)
            if (x * 7 + y * 3) % 23 < 2:
                c = mix(c, 'n2', 0.4)
            px(im, x, y, c)
    # droppar och rännilar på immig ruta
    for _ in range(14):
        x = rnd.randint(6, 65); y = rnd.randint(6, 30)
        L = rnd.randint(2, 8)
        for k in range(L):
            px(im, x, y + k, 'n4' if k < L - 1 else 'n6')
        px(im, x, y + L, 'w1'); px(im, x - 1, y + L, 'n2')
    # hänglås
    lay = layer(im)
    grid(lay, 29, 10, [
        '...ssssss...', '..sS....Ss..', '..s......s..', '..s......s..', '.yyyyyyyyyy.',
        '.yYYYYYYYyy.', '.yYyyyyyyy4.', '.yyyy44yyy4.', '.yyy4..4yy4.', '.yyyy44yyy4.', '.yyyyy4yyy4.',
        '.yyyyy4yyy4.', '.y4444444444', '..44444444..'],
        {'s': 's3', 'S': 's1', 'y': 'y3', 'Y': 'y1', '4': 'y5'})
    outline(lay, 'ink')
    im.alpha_composite(lay)
    fr = frame_thumb(None, 0, 0)
    im.alpha_composite(fr)
    return im


# ---------------------------------------------------------------- noderna
def node_base(im, state, f=0):
    """20×18: litet takträdgårdstak. state: gray | bloom | lock."""
    lay = layer(im)
    # hustopp: lite vägg + takfot (sedd framifrån-ovan)
    wc = ['s3', 's4', 's5'] if state != 'bloom' else ['t3', 't4', 't5']
    rect(lay, 3, 12, 14, 5, wc[1]); vl(lay, 3, 12, 16, wc[0]); vl(lay, 16, 12, 16, wc[2])
    rect(lay, 6, 13, 3, 3, 'o2' if state == 'bloom' else 'n7'); rect(lay, 11, 13, 3, 3, 'o3' if state == 'bloom' else 'n7')
    # taket (platt med kant), ränna
    hl(lay, 1, 18, 11, 'cu2' if state == 'bloom' else 's3'); hl(lay, 1, 18, 12, 'cu4' if state == 'bloom' else 's4')
    px(lay, 2, 11, 'cu1' if state == 'bloom' else 's2')
    hl(lay, 2, 17, 10, 'e3' if state == 'bloom' else 'd2'); hl(lay, 2, 17, 9, 'e2' if state == 'bloom' else 'd1')
    if state == 'bloom':
        sw = [0, 1][f]
        # buskar och blommor
        ball(lay, 5, 6, 3, 2.6, ['g2', 'g3', 'g4', 'g5'])
        ball(lay, 14, 6, 3, 2.6, ['g2', 'g3', 'g4', 'g5'])
        ball(lay, 9.5, 5, 2.6, 3.2, ['g2', 'g3', 'g4', 'g5'])
        for (x, y, k) in ((4, 4, 'p'), (9, 2, 'y'), (14, 4, 'p'), (7, 7, 'y'), (12, 7, 'p'), (16, 7, 'y'), (3, 7, 'y')):
            xx = x + (sw if y < 5 else 0)
            c1, c2, c0 = ('p2', 'p3', 'p1') if k == 'p' else ('y2', 'y4', 'y1')
            for (dx, dy) in ((0, -1), (-1, 0), (1, 0), (0, 1)):
                px(lay, xx + dx, y + dy, c1)
            px(lay, xx, y, 'y3' if k == 'p' else 'e4')
            px(lay, xx - 1, y - 1, c0) if y < 5 else None
    else:
        # vissna, slokande krukor
        for (x,) in ((4,), (9,), (14,)):
            grid(lay, x - 1, 6, ['ttt', '.t.'], {'t': 's4' if state == 'lock' else 'd1'})
            vl(lay, x, 3, 5, 's4' if state == 'lock' else 'd2')
            px(lay, x + 1, 3, 's3'); px(lay, x + 2, 4, 's3')
        px(lay, 15, 5, 'd2')
    outline(lay, 'ink')
    im.alpha_composite(lay)
    if state == 'lock':
        lk = layer(im)
        grid(lk, 6, 1, ['..sss..', '.s...s.', '.s...s.', 'yyyyyyy', 'yYYyyy5', 'yyy5yy5', 'yyy5yy5', '5555555'],
             {'s': 's2', 'y': 'y3', 'Y': 'y1', '5': 'y5'})
        outline(lk, 'ink')
        im.alpha_composite(lk)
    return im


def node_next():
    out = []
    for f in range(4):
        im = new(26, 24)
        cx, cy = 12.5, 15.5
        g = [0.0, 0.5, 1.0, 0.5][f]
        rx, ry = 11.0 + g * 0.6, 7.0 + g * 0.4
        for y in range(24):
            for x in range(26):
                d = math.hypot((x - cx) / rx, (y - cy) / ry)
                e = abs(d - 1) * rx
                if e < 0.8:
                    im.putpixel((x, y), A('y2' if y < cy else 'y3', 255))
                elif e < 1.8:
                    im.putpixel((x, y), A('o2', int(120 + 80 * g)))
                elif e < 2.8 and d > 1:
                    im.putpixel((x, y), A('o3', int(40 + 40 * g)))
        # pil ovanför
        ay = 1 + [0, 1, 2, 1][f]
        grid(im, 10, ay, ['yyyyy', '.yYy.', '..y..'], {'y': 'y3', 'Y': 'y1'})
        for (x, y) in ((9, ay), (15, ay), (10, ay + 1), (14, ay + 1), (11, ay + 2), (13, ay + 2), (12, ay + 3)):
            im.putpixel((x, y), A('ink', 255))
        out.append(im)
    return strip(out)


def lightning():
    out = []
    rnd = random.Random(8)
    main = [(22, 0)]
    x = 22.0
    for y in range(8, 121, 8):
        x += rnd.uniform(-6, 6)
        x = max(8, min(32, x))
        main.append((x, y))
    branches = [(3, [(-7, 10), (-12, 22)]), (7, [(8, 9), (11, 20)]), (10, [(-6, 8)])]
    for f in range(3):
        im = new(40, 120)
        core = new(40, 120)
        pts = main[:]
        bright = [1.0, 0.75, 0.4][f]
        for a, b in zip(pts, pts[1:]):
            line(core, a[0], a[1], b[0], b[1], 'white', 2 if f == 0 else 1)
        if f < 2:
            for (i, segs) in branches:
                bx, by = main[i]
                for (dx, dy) in segs:
                    line(core, bx, by, bx + dx, by + dy, 'l1')
                    bx, by = bx + dx, by + dy
        # glöd
        cp = core.load()
        glowim = new(40, 120)
        for y in range(120):
            for x in range(40):
                best = 9
                for dy in range(-4, 5):
                    for dx in range(-4, 5):
                        xx, yy = x + dx, y + dy
                        if 0 <= xx < 40 and 0 <= yy < 120 and cp[xx, yy][3]:
                            best = min(best, math.hypot(dx, dy))
                if 0 < best < 4.5:
                    a = int((1 - best / 4.5) * 150 * bright)
                    glowim.putpixel((x, y), A('l2' if best > 2 else 'l1', a))
        im.alpha_composite(glowim)
        if f == 2:
            p = core.load()
            for y in range(120):
                for x in range(40):
                    if p[x, y][3]:
                        p[x, y] = A('l1', 170)
        im.alpha_composite(core)
        out.append(im)
    return strip(out)


def thumb_scene(kid):
    """En egen liten vinjett (64×36) per kvarter till miniatyren."""
    th = THEMES[kid]
    im = new(64, 36)
    dgrad(im, 0, 0, 64, 36, smooth_ramp(th['sky'], 6), sharp=0.3)
    rnd = random.Random(len(kid) * 13 + 5)
    if kid == 'storm':
        # blixt i bakgrunden
        x = 46.0
        for y in range(0, 22, 3):
            nx = x + rnd.uniform(-3, 3)
            line(im, x, y, nx, y + 3, 'white'); line(im, x + 1, y, nx + 1, y + 3, 'l1'); x = nx
            for dx in (-2, -1, 2, 3):
                tint(im, int(x) + dx, y + 1, 'l2', 0.45)
    # bakre rad (dis)
    x = -3
    while x < 66:
        w = rnd.randint(9, 13)
        T.house(im, x, 30 + rnd.randint(-2, 2), w, 12, rnd.choice(['gable', 'hip']), 6, rnd.choice(th['walls']),
                'plaster', rnd.choice(th['roofs']), rnd, detail=0, gut=False, lit=0.5, win=(1, 2), oc=None, hz=0.4,
                hzc=th['sky'][2])
        x += w
    roofk = {'k1': ['gable', 'gable', 'gable'], 'k2': ['hip', 'mansard', 'hip'], 'k3': ['gable', 'hip', 'gable'],
             'k4': ['hip', 'mansard', 'hip'], 'k5': ['flat', 'gable', 'flat'], 'k6': ['gable', 'hip', 'gable'], 'k7': ['flat', 'hip', 'flat'], 'storm': ['gable', 'hip', 'gable']}[kid]
    xs = [(-2, 20), (19, 24), (44, 22)]
    infos = []
    for i, (x, w) in enumerate(xs):
        rk = roofk[i % 3]
        rh = 9 if rk != 'gable' else 11
        inf = T.house(im, x, 40, w, 18, rk, rh, th['walls'][i % len(th['walls'])], 'plaster', th['roofs'][i % len(th['roofs'])],
                      rnd, detail=1, chim=(3, 8) if i == 1 else None, lit=0.6, win=(2, 3), sparse=0.1,
                      garden_state='bloom' if rk == 'mansard' else None)
        inf['rh'] = rh
        infos.append(inf)
    if kid == 'k1':
        lamp(im, 34, 36, 12)
    elif kid == 'k2':
        big_leaf(im, -4, 6, 34, 14)
        ivy(im, 19, 22, 10, 12, rnd)
    elif kid == 'k3':
        attic_hatch(im, 28, 13, True)
        dovecote(im, 54, 30)
    elif kid == 'k4':
        for yy in range(30, 36):
            for xx in range(64):
                px(im, xx, yy, mix('s3' if (xx // 3 + yy // 2) % 2 else 's4', 'n6', 0.3))
        fountain(im, 32, 26, sq=False)
        for xx in (8, 56):
            T.gutter_line(im, xx, xx, 18, rnd, False, pipe_x=xx, pipe_to=29, thick=1)
    elif kid == 'k5':
        water_tower(im, 3, infos[0]['ridge'][2] if infos[0].get('ridge') else 22)
        water_tower(im, 47, infos[2]['ridge'][2] if infos[2].get('ridge') else 22)
    elif kid == 'k6':
        for inf in infos:
            snow_cap(im, inf, inf['rh'])
    elif kid == 'k7':
        for i in (0, 2):
            r = infos[i].get('ridge')
            steam_stack(im, (r[0] + 3) if r else 6 + i * 22, (r[2] + 1) if r else 24, 8)
    elif kid == 'storm':
        for inf in infos:
            r = inf.get('ridge')
            if r:
                lightning_rod(im, (r[0] + r[1]) // 2, r[2], 7)
    rain_small = random.Random(9)
    for _ in range(26):
        x = rain_small.randint(0, 64); y = rain_small.randint(0, 34)
        for k in range(3):
            tint(im, x - k // 3, y + k, 'n2' if kid != 'storm' else 'l1', 0.3)
    return opaque(im)


def build(reg):
    kv = {}
    maps = {}
    for kid in KV:
        im, nodes = build_map(kid)
        reg.add('map_' + kid, im, 'map')
        maps[kid] = (im, nodes)
        kv[kid] = {'bg': 'map_' + kid, 'nodes': nodes}
        reg.add('kv_' + kid, frame_thumb(thumb_scene(kid), 32, 18), 'map')
    reg.add('kv_locked', kv_locked(), 'map')
    reg.add('node_gray', node_base(new(20, 18), 'gray'), 'map')
    reg.add('node_bloom', strip([node_base(new(20, 18), 'bloom', f) for f in range(2)]), 'map', 2, 2)
    reg.add('node_lock', node_base(new(20, 18), 'lock'), 'map')
    reg.add('node_next', node_next(), 'map', 4, 6, clean=False)
    reg.add('lightning', lightning(), 'map', 3, 12, clean=False)
    reg._maps = maps
    return {'kvarter': kv}


def previews(reg):
    I = reg.images
    maps = getattr(reg, '_maps', {})
    for kid, (im, nodes) in maps.items():
        z = im.copy()
        # lägg ut noderna som i spelet: klarade nere, nästa, grå, låsta
        for i, (x, y) in enumerate(nodes):
            n = 'node_bloom' if i < 5 else ('node_gray' if i < len(nodes) - 4 else 'node_lock')
            src = I[n].crop((0, 0, 20, 18))
            z.alpha_composite(src, (x - 10, y - 18))
            if i == 5:
                z.alpha_composite(I['node_next'].crop((0, 0, 26, 24)), (x - 13, y - 21))
        if kid == 'storm':
            z.alpha_composite(I['lightning'].crop((0, 0, 40, 120)), (190, 0))
        save_prev('a_map_' + kid, z, 2)
    thumbs = [I['kv_' + k] for k in KV] + [I['kv_locked']]
    preview('a_map_thumbs', thumbs, scale=4, cols=3, bg='#2b4257')
    nodes = [I['node_gray']] + frames_of(I['node_bloom'], 20) + [I['node_lock']] + frames_of(I['node_next'], 26)
    preview('a_map_nodes', nodes, scale=8, cols=8, bg='#3f5d78')
    preview('a_map_lightning', frames_of(I['lightning'], 40), scale=3, cols=3, bg='#22303f')
    gif('a_node_next', frames_of(I['node_next'], 26), 6, 140)
    gif('a_node_bloom', frames_of(I['node_bloom'], 20), 6, 400)
