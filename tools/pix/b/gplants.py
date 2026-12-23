# -*- coding: utf-8 -*-
"""B4: växthusets sju plantor, 24x32, fotpunkt nederkant mitten (x 12, y 31, står i lådans jord).
5 rutor: 0 grodd · 1 liten · 2 växer · 3 mogen · 4 mogen med blänk. Plus fröpåsar icon_g_<id> 16x16."""
import math
from lib import *
import plants as PL

W, H = 24, 32
BX = 11.5           # stjälkens mitt
BY = 30.6           # där stjälken går ner i jorden

G = ('g2', 'g3', 'g5', 'g3', 'g5')       # blad ljus, blad, nerv/mörk, stjälk, stjälkskugga
SILVER = ('v1', 'v2', 'v4', 'v3', 'v4')
DARK = ('g4', 'g5', 'g6', 'g5', 'g6')    # julrosens mörkgröna, läderartade blad


def mound(im):
    """Liten jordtuva vid foten så att plantan står i jorden."""
    pts(im, [(10, 30), (11, 30), (12, 30), (13, 30)], 'd2')
    pts(im, [(9, 31), (10, 31), (11, 31), (12, 31), (13, 31), (14, 31)], 'd3')
    pts(im, [(11, 30)], 'd1')


def stem(im, top, sway=0.0, w=2, pal=G, base=(BX, BY), bend=0.0):
    p0 = base
    p1 = (base[0] + bend, (base[1] + top) / 2)
    p2 = (base[0] + sway, top)
    PL.thick_curve(im, p0, p1, p2, pal[3], pal[4], w)
    return p0, p1, p2


def leaves(im, path, spec, pal=G, v=1.0):
    for t, side, ln, wd in spec:
        at = bezpt(*path, t)
        PL.leaf_at(im, at, side, ln, v, pal, width=wd)


def sprout(kind):
    g = new(W, H)
    pal = SILVER if kind == 'lavender' else DARK if kind == 'christmasrose' else G
    PL.thick_curve(g, (BX, BY), (BX, 28), (BX, 26), pal[3], pal[4], 1)
    big = 1.5 if kind in ('pumpkin', 'moonflower') else 1.2
    leaf(g, (11.5, 26.5), (9.5, 24.5), (7.5, 25.5), big, pal[0], pal[1], mid=pal[2])
    leaf(g, (12.0, 26.5), (14.0, 24.5), (16.0, 25.5), big, pal[0], pal[1], mid=pal[2])
    return g


def finish(g, hd=None, hink='ink', extra=None, back=None):
    out = new(W, H)
    if back is not None:
        lay(out, back, 'inkwarm')
    lay(out, g, 'inkgreen')
    if hd is not None:
        lay(out, hd, hink)
    if extra is not None:
        out.alpha_composite(extra)
    m = new(W, H); mound(m); out.alpha_composite(m)
    return out


def sparkle(im, spots):
    for (x, y, big) in spots:
        px(im, x, y, 'white')
        arm = ('y1', 'y2') if big else ('y1',)
        for k, c in enumerate(arm):
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                xx, yy = x + dx * (k + 1), y + dy * (k + 1)
                if 0 <= xx < W and 0 <= yy < H and im.getpixel((xx, yy))[3] == 0:
                    px(im, xx, yy, c)


# ------------------------------------------------------------------ sorterna
def sunflower(stage):
    if stage == 0:
        return finish(sprout('sunflower'))
    g = new(W, H); hd = new(W, H)
    top = {1: 21, 2: 13, 3: 11}[stage]
    path = stem(g, top, w=2, bend=0.6)
    if stage == 1:
        leaves(g, path, [(0.45, -1, 4.5, 1.6), (0.7, 1, 4.0, 1.5)])
        return finish(g)
    leaves(g, path, [(0.25, 1, 7.0, 2.3), (0.45, -1, 6.5, 2.2), (0.68, 1, 5.0, 1.8)])
    if stage == 2:
        ball(hd, BX + 0.5, top - 1.5, 2.4, 2.2, 'g2', 'g3', 'g5')
        pts(hd, [(11, top - 4), (13, top - 4), (12, top - 4)], 'y3')
        return finish(g, hd, 'inkgreen')
    cx, cy = BX + 0.5, top - 2.5
    r, R = 3.5, 7.0
    for yy in range(H):
        for xx in range(W):
            dx, dy = xx + 0.5 - (cx + 0.5), yy + 0.5 - (cy + 0.5)
            d = math.hypot(dx, dy); ang = math.atan2(dy, dx)
            if d <= r:
                # fröhuvud: rutmönster av frön
                c = 'e5' if (xx + yy) % 2 else 'e4'
                if (xx * 2 + yy) % 5 == 0:
                    c = 'e3'
                if dx + dy < -r * 0.7:
                    c = 'e3'
                px(hd, xx, yy, c)
            else:
                PL.kronblad(hd, xx, yy, d, ang, dx, dy, r, R + 0.6, 6)
    return finish(g, hd, 'inkwarm')


def tomato(stage):
    if stage == 0:
        return finish(sprout('tomato'))
    g = new(W, H); hd = new(W, H); stake = new(W, H)
    top = {1: 22, 2: 12, 3: 7}[stage]
    if stage >= 2:
        for y in range(top - 3, 31):
            px(stake, 16, y, 'e1' if y % 6 else 'e3'); px(stake, 17, y, 'e3')
    path = stem(g, top, w=1, sway=-0.5, bend=4.0 if stage >= 2 else 1.0)
    if stage == 1:
        leaves(g, path, [(0.35, -1, 4.0, 1.4), (0.6, 1, 3.6, 1.3), (0.9, -1, 2.6, 1.1)])
        return finish(g)
    leaves(g, path, [(0.18, -1, 5.5, 1.7), (0.35, 1, 4.5, 1.5), (0.52, -1, 5.0, 1.6), (0.7, 1, 4.0, 1.4), (0.88, -1, 3.6, 1.3)])
    # sidoskott
    PL.thick_curve(g, bezpt(*path, 0.45), (6, 17), (5, 14), 'g3', 'g5', 1)
    PL.leaf_at(g, (5, 14), -1, 3.0, 1.0, G, width=1.2)
    for t in (0.3, 0.6):
        x, y = bezpt(*path, t)
        line(g, int(x) + 1, int(y), 15, int(y), 'e2')
    if stage == 2:
        for (x, y) in ((8, 13), (14, 19), (6, 17)):
            pts(hd, [(x, y - 1), (x - 1, y), (x + 1, y), (x, y + 1)], 'y2')
            px(hd, x, y, 'y4')
        ball(hd, 13.5, 22.5, 1.2, 1.2, 'g1', 'g2', 'g4')
        return finish(g, hd, 'inkgreen', back=stake)
    for (x, y, r) in ((14.0, 19.5, 2.2), (7.5, 15.5, 2.0), (10.0, 24.0, 2.3), (5.5, 21.0, 1.8), (13.0, 11.5, 1.8)):
        ball(hd, x, y, r, r, 'r1', 'r3', 'r4')
        px(hd, int(round(x - r * 0.45)), int(round(y - r * 0.45)), 'w1')
        px(hd, int(round(x)), int(round(y - r)), 'g4')
    return finish(g, hd, 'r5', back=stake)


ROSE_S = ['.12.', '1423', '2243', '.34.']


def rose(stage):
    if stage == 0:
        return finish(sprout('rose'))
    g = new(W, H); hd = new(W, H)
    if stage == 1:
        path = stem(g, 22, w=1)
        leaves(g, path, [(0.4, -1, 4.0, 1.4), (0.75, 1, 3.6, 1.3)])
        return finish(g)
    tops = [(11.5, 8, 0.0), (6.5, 14, -1.5), (17.0, 13, 1.5)] if stage == 3 else [(11.5, 11, 0.0), (7.5, 17, -1.0), (15.5, 16, 1.0)]
    for i, (tx, ty, b) in enumerate(tops):
        p0 = (BX + (i - 1) * 0.3, BY)
        p2 = (tx, ty)
        p1 = ((p0[0] + p2[0]) / 2 + b, (p0[1] + p2[1]) / 2)
        PL.thick_curve(g, p0, p1, p2, 'g3', 'g5', 1)
        for t, side in ((0.4, -1 if i != 2 else 1), (0.65, 1 if i != 1 else -1)):
            at = bezpt(p0, p1, p2, t)
            PL.leaf_at(g, at, side, 3.6, 1.0, G, width=1.3)
        if stage == 2:
            grid(hd, int(tx) - 2, ty - 3, PL.ROSE_BUD, PL.ROSE_LEG)
        else:
            if i == 0:
                grid(hd, int(round(tx - 4)), ty - 5, PL.ROSE_BIG, PL.ROSE_LEG)
            else:
                grid(hd, int(round(tx - 2)), ty - 3, ROSE_S, PL.ROSE_LEG)
    return finish(g, hd, 'p5')


def lavender(stage):
    if stage == 0:
        return finish(sprout('lavender'))
    g = new(W, H); hd = new(W, H)
    tuft = ['..a....b...b..', '.a..a.b..b..b.', 'a..aab...bbb..b', '..aAABBBb......']
    if stage == 1:
        grid(g, 5, 27, tuft, {'a': 'v2', 'b': 'v3', 'A': 'v3', 'B': 'v4'})
        PL.thick_curve(g, (11.5, 30), (11.5, 26), (11.0, 22), 'v3', 'v4', 1)
        PL.thick_curve(g, (12.5, 30), (13, 26), (14.5, 23), 'v3', 'v4', 1)
        return finish(g)
    tops = [(4.5, 12), (9.5, 7), (14.0, 6), (18.5, 11)]
    if stage == 2:
        tops = [(x, y + 5) for x, y in tops]
    for i, (tx, ty) in enumerate(tops):
        p0 = (BX + (i - 1.5) * 0.5, 30.0)
        curve(g, p0, ((p0[0] + tx) / 2 + (i - 1.5) * 0.3, (p0[1] + ty) / 2 + 2), (tx, ty), 'g4')
        ln = 7 if stage == 3 else 4
        PL.lav_spike(hd, (tx, ty - ln + 1), ln, 'open' if stage == 3 else 'bud')
    grid(g, 5, 25, tuft, {'a': 'v2', 'b': 'v3', 'A': 'v3', 'B': 'v4'})
    return finish(g, hd, 'l4' if stage == 3 else 'inkgreen')


def _pleaf(im, cx, cy, r):
    """Stort runt pumpblad (hjärtformat) sett snett ovanifrån."""
    ball(im, cx, cy, r, r * 0.8, 'g2', 'g3', 'g5')
    px(im, int(round(cx)), int(round(cy - r * 0.8)), 'g5')
    for k in range(int(r)):
        px(im, int(round(cx - k * 0.6)), int(round(cy + k * 0.3)), 'g4')


def pumpkin(stage):
    if stage == 0:
        return finish(sprout('pumpkin'))
    g = new(W, H); hd = new(W, H)
    if stage == 1:
        PL.thick_curve(g, (BX, BY), (12, 26), (13, 23), 'g3', 'g5', 1)
        _pleaf(g, 9.0, 24.0, 3.0); _pleaf(g, 15.0, 22.0, 2.8)
        return finish(g)
    # rankan och stora blad
    PL.thick_curve(g, (BX, BY), (6, 24), (4, 19), 'g3', 'g5', 1)
    PL.thick_curve(g, (BX, BY), (17, 24), (20, 20), 'g3', 'g5', 1)
    _pleaf(g, 6.0, 17.0, 4.2); _pleaf(g, 18.5, 17.5, 4.0); _pleaf(g, 12.0, 14.0, 4.4)
    curve(g, (3, 21), (1, 18), (2, 15), 'g4')   # klänge
    if stage == 2:
        # gul blomma och en liten grön kart
        for (x, y) in ((12, 9),):
            pts(hd, [(x - 1, y), (x, y - 1), (x + 1, y), (x, y + 1), (x - 2, y - 1), (x + 2, y - 1)], 'y2')
            px(hd, x, y, 'y4')
        ball(hd, 10.5, 25.5, 2.4, 2.0, 'g1', 'g2', 'g4')
        return finish(g, hd, 'inkgreen')
    # pumpan
    cx, cy, rx, ry = 11.5, 24.0, 7.2, 5.6
    for yy in range(H):
        for xx in range(W):
            dx, dy = (xx + 0.5 - cx) / rx, (yy + 0.5 - cy) / ry
            if dx * dx + dy * dy > 1:
                continue
            # räfflor
            rib = abs(math.sin((xx + 0.5 - cx) / rx * math.pi * 1.5))
            s = dx * 0.6 + dy * 0.8
            c = 'o2' if s < -0.55 else 'o3' if s < 0.25 else 'cu3'
            if rib < 0.18 and abs(dx) < 0.9:
                c = 'cu3' if s < 0.2 else 'cu4'
            if dx * dx + dy * dy > 0.82 and s > 0.1:
                c = 'cu4'
            px(hd, xx, yy, c)
    pts(hd, [(8, 20), (9, 20), (8, 21)], 'o1')
    # stjälken
    st = new(W, H)
    pts(st, [(11, 17), (12, 17), (12, 16), (13, 16), (11, 18), (12, 18)], 'g4')
    px(st, 11, 17, 'g3')
    out = finish(g, hd, 'cu6')
    lay(out, st, 'inkgreen')
    m = new(W, H); mound(m)
    return out


def _trumpet(im, cx, cy, r=2.6, glow=True):
    """Månblomma framifrån: vit tratt med en stjärna i mitten."""
    rows = ['..ww.w..', '.wwwnww.', 'wwwnwwwn', 'wnnyynwn', 'wwwyywnn', '.wwnwwn.', '.wnwwwn.', '..nn.n..'] if r > 3.4 else \
        ['.ww.w.', 'wwnwwn', 'wnyynn', 'wwyywn', '.wnwn.', '..n.n.']
    grid(im, int(round(cx - len(rows) / 2)), int(round(cy - len(rows) / 2)), rows, {'w': 'white', 'n': '#c2d8ee', 'y': 'y3'})
    return
    for yy in range(int(cy - r - 2), int(cy + r + 3)):
        for xx in range(int(cx - r - 2), int(cx + r + 3)):
            d = math.hypot(xx + 0.5 - cx, yy + 0.5 - cy)
            ang = math.atan2(yy + 0.5 - cy, xx + 0.5 - cx)
            if d <= r + 0.5 * math.cos(ang * 5):
                c = 'white' if (xx + 0.5 - cx) + (yy + 0.5 - cy) < 0 else 'n1'
                if d > r - 0.7:
                    c = 'n2' if xx + 0.5 - cx + yy + 0.5 - cy < 1 else 'n3'
                if abs(math.cos(ang * 2.5)) < 0.3 and d > 1:
                    c = 'n3'
                if d < 1.1:
                    c = 'w1'
                px(im, xx, yy, c)
    pts(im, [(int(cx), int(cy))], 'y1')


def moonflower(stage):
    if stage == 0:
        return finish(sprout('moonflower'))
    g = new(W, H); hd = new(W, H)
    top = {1: 21, 2: 10, 3: 6}[stage]
    path = stem(g, top, w=1, sway=1.0, bend=-4.0 if stage > 1 else -1.0)
    if stage == 1:
        leaves(g, path, [(0.4, 1, 4.0, 1.6), (0.75, -1, 3.6, 1.5)])
        return finish(g)
    leaves(g, path, [(0.2, 1, 5.0, 1.9), (0.42, -1, 5.0, 1.9), (0.62, 1, 4.4, 1.7), (0.85, -1, 3.6, 1.5)])
    # en ranka åt sidan
    PL.thick_curve(g, bezpt(*path, 0.5), (19, 16), (18, 12), 'g3', 'g5', 1)
    if stage == 2:
        for (x, y) in ((int(path[2][0]), top - 2), (18, 10)):
            pts(hd, [(x, y), (x, y - 1), (x + 1, y - 2), (x, y + 1)], 'n1')
            px(hd, x + 1, y - 1, 'n2')
        return finish(g, hd, 'n5')
    _trumpet(hd, path[2][0] + 0.5, top - 1.5, 3.8)
    _trumpet(hd, 18.5, 10.5, 3.0)
    out = new(W, H)
    lay(out, g, 'inkgreen')
    halo = hd.copy()
    outline(halo, 'w3')
    lay(halo, new(W, H))
    # svagt blått sken: en glest prickad ring utanför konturen
    ring = halo.copy()
    outline(ring, 'w1')
    rp = ring.load(); hp = halo.load()
    for y in range(H):
        for x in range(W):
            if rp[x, y][3] and not hp[x, y][3] and (x + y) % 2 == 0 and out.getpixel((x, y))[3] == 0:
                out.putpixel((x, y), col('w2'))
    out.alpha_composite(halo)
    m = new(W, H); mound(m); out.alpha_composite(m)
    return out


def _lily(im, cx, cy, r=3.0):
    """Regnlilja: sexuddig blå blomma med ljus mitt."""
    for yy in range(int(cy - r - 2), int(cy + r + 3)):
        for xx in range(int(cx - r - 2), int(cx + r + 3)):
            dx, dy = xx + 0.5 - cx, yy + 0.5 - cy
            d = math.hypot(dx, dy); ang = math.atan2(dy, dx)
            if d <= r * (0.55 + 0.45 * abs(math.cos(ang * 3))):
                s = dx + dy
                c = 'w2' if s < -1 else 'w3' if s < 1.5 else 'w4'
                if d < 1.0:
                    c = 'y2'
                px(im, xx, yy, c)


def rainlily(stage):
    if stage == 0:
        return finish(sprout('rainlily'))
    g = new(W, H); hd = new(W, H)
    # smala gräslika blad
    n = {1: 3, 2: 5, 3: 5}[stage]
    hgt = {1: 7, 2: 11, 3: 12}[stage]
    for i in range(n):
        dx = (i - (n - 1) / 2) * 2.2
        p0 = (BX + dx * 0.25, 30.5)
        p2 = (BX + dx * 1.6, 30.5 - hgt + abs(dx) * 0.8)
        curve(g, p0, (BX + dx * 0.5, 30.5 - hgt * 0.5), p2, 'g3' if i % 2 else 'g4')
    if stage == 1:
        return finish(g)
    tops = [(9.5, 7), (15.5, 10)]
    for (tx, ty) in tops:
        curve(g, (BX, 29.5), (tx, 20), (tx, ty + 2), 'g4')
    if stage == 2:
        for (tx, ty) in tops:
            pts(hd, [(int(tx), ty), (int(tx), ty + 1), (int(tx) + 1, ty + 1)], 'w3')
            px(hd, int(tx), ty - 1, 'w2')
        return finish(g, hd, 'w5')
    _lily(hd, 9.5, 6.5, 3.6)
    _lily(hd, 16.0, 10.0, 2.8)
    out = finish(g, hd, 'w5')
    # droppen (ger tips): hänger över blomman
    d = new(W, H)
    grid(d, 17, 1, ['.a.', 'abc', 'bcc', '.c.'], {'a': 'w1', 'b': 'w2', 'c': 'w3'})
    px(d, 17, 2, 'white')
    lay(out, d, 'w5')
    return out


# ------------------------------------------------------------------ julrosen (Helleborus niger, julhändelsen)
CR_W = ('#fff9ec', '#f0e4cc', '#d8c8ac')     # gräddvitt: ljus, bas, skugga (vitt-rampen)
SNOW = ('#fff9ec', '#e2f2f2', '#a9dce6')     # snö: ljus, skugga (blåaktig), djup skugga


def hellebore(im, cx, cy, r, a0=-0.31):
    """Julros framifrån: fem breda gräddvita kronblad, grön mitt och en ring av gula ståndare."""
    for yy in range(int(cy - r - 2), int(cy + r + 3)):
        for xx in range(int(cx - r - 2), int(cx + r + 3)):
            dx, dy = xx + 0.5 - cx, yy + 0.5 - cy
            d = math.hypot(dx, dy); ang = math.atan2(dy, dx)
            lobe = math.cos(5 * (ang - a0))
            if d > r * (0.88 + 0.12 * lobe):
                continue
            s = (dx + dy) / max(d, 0.01)
            c = CR_W[0] if s < -0.2 else CR_W[1] if s < 0.6 else CR_W[2]
            if lobe < -0.9 and d > r * 0.6 and s > -0.2:   # fogen mellan två kronblad (bara på skuggsidan)
                c = CR_W[2]
            if d < r * 0.42:
                c = 'y2' if (xx + yy) % 2 == 0 else 'y3'
            if d < r * 0.2 + 0.25:
                c = 'g2'
            px(im, xx, yy, c)


def hellebore_bud(im, x, y):
    """Sluten, lätt nickande knopp (x, y = knoppens topp)."""
    grid(im, x - 1, y, ['.ab.', 'abbc', 'abcc', '.cc.', '.gG.'],
         {'a': CR_W[0], 'b': CR_W[1], 'c': CR_W[2], 'g': 'g4', 'G': 'g5'})


def palm_leaf(im, hub, n, length, spread=(-165, -15), pal=DARK, droop=1.2):
    """Handflikigt blad: n smala småblad som strålar ut från hub (julrosens blad), toppen lite nedböjd."""
    a, b = spread
    for k in range(n):
        ang = math.radians(a + (b - a) * k / max(1, n - 1))
        dx, dy = math.cos(ang), math.sin(ang)
        tip = (hub[0] + dx * length, hub[1] + dy * length + droop * abs(dx))
        mid = (hub[0] + dx * length * 0.55, hub[1] + dy * length * 0.55 - 0.6)
        leaf(im, hub, mid, tip, 1.25, pal[0], pal[1], mid=pal[2], taper=0.9)


def snow_cap(im, x0, x1, skip=()):
    """Snö på det översta i varje kolumn (x0..x1): 1–2 px gräddvit snö ovanpå bladen."""
    a = im.load()
    for x in range(max(0, x0), min(im.width, x1 + 1)):
        if x in skip:
            continue
        for y in range(im.height):
            if a[x, y][3]:
                px(im, x, y, SNOW[0])
                if (x * 3) % 5 < 2:
                    px(im, x, y - 1, SNOW[0])
                break


def christmasrose(stage):
    if stage == 0:
        return finish(sprout('christmasrose'))
    g = new(W, H); hd = new(W, H)
    if stage == 1:
        PL.thick_curve(g, (BX, BY), (10, 28), (8.5, 26), DARK[3], DARK[4], 1)
        PL.thick_curve(g, (BX + 0.5, BY), (14, 28), (15.0, 25), DARK[3], DARK[4], 1)
        palm_leaf(g, (8.5, 26), 3, 3.6, (-170, -60))
        palm_leaf(g, (15.0, 25), 3, 3.6, (-120, -10))
        return finish(g)
    # bladskaften och de handflikiga bladen (bakom blommorna)
    hubs = [(6.5, 22.0, 4, 4.6, (-175, -40)), (17.5, 21.0, 4, 4.6, (-140, -5)), (12.0, 19.0, 5, 4.2, (-160, -20))]
    for (hx, hy, n, ln, sp) in hubs:
        PL.thick_curve(g, (BX, BY), ((BX + hx) / 2, (BY + hy) / 2 + 2), (hx, hy), DARK[3], DARK[4], 1)
    for (hx, hy, n, ln, sp) in hubs:
        palm_leaf(g, (hx, hy), n, ln, sp)
    # blomstänglarna (ljusare, rödaktiga nertill som hos julrosen)
    heads = [(10.0, 13.0, 5.0), (17.5, 17.0, 3.8)]
    st = new(W, H)
    for (fx, fy, r) in heads:
        curve(st, (BX, 29.5), ((BX + fx) / 2 + 0.5, 22), (fx, fy + r - 1), 'g4')
    curve(st, (BX, 29.5), (6.0, 22), (5.0, 17), 'g4')
    out = new(W, H)
    m = new(W, H); mound(m)
    if stage == 2:
        for (x, y) in ((9, 10), (16, 13), (4, 14)):
            hellebore_bud(hd, x, y)
        lay(out, g, 'inkgreen'); lay(out, st, 'inkgreen'); lay(out, hd, 'inkwarm')
        out.alpha_composite(m)
        return out
    snow_cap(g, 0, W - 1)
    hellebore(hd, *heads[0])
    hellebore(hd, *heads[1], a0=0.1)
    hellebore_bud(hd, 3, 15)
    lay(out, g, 'inkgreen'); lay(out, st, 'inkgreen'); lay(out, hd, 'inkwarm')
    # lite snö på jordtuvan och en snödriva på var sida
    pts(m, [(10, 30), (13, 30)], SNOW[0])
    drift = new(W, H)
    pts(drift, [(6, 30), (5, 31), (6, 31), (7, 31), (8, 31)], SNOW[0])
    pts(drift, [(17, 30), (16, 31), (17, 31), (18, 31)], SNOW[0])
    pts(drift, [(8, 31), (18, 31)], SNOW[1])
    out.alpha_composite(m)
    lay(out, drift, 'n5')
    return out


# ------------------------------------------------------------------ tulpanen (Vårskurarna, rapporten s2)
TUL_OPEN = ['2.3.4', '21234', '22334', '.234.']
TUL_BUD = ['.3.', '234', 'gGG']
TUL_LEG = {
    'r': {'1': 'r1', '2': 'r2', '3': 'r3', '4': 'r4', 'g': 'g3', 'G': 'g5'},
    'y': {'1': 'y1', '2': 'y2', '3': 'y3', '4': 'y4', 'g': 'g3', 'G': 'g5'},
    'p': {'1': 'p1', '2': 'p2', '3': 'p3', '4': 'p4', 'g': 'g3', 'G': 'g5'},
}


def tulip(stage):
    if stage == 0:
        return finish(sprout('tulip'))
    g = new(W, H); hd = new(W, H)
    if stage == 1:
        path = stem(g, 21, w=1)
        leaves(g, path, [(0.12, -1, 6.0, 1.9), (0.2, 1, 5.5, 1.9)])
        return finish(g)
    tops = [(11.5, 8, 0.0, 'r'), (6.5, 14, -1.2, 'y'), (17.0, 13, 1.2, 'p')] if stage == 3 else [(11.5, 11, 0.0, 'r'), (7.5, 17, -0.8, 'y'), (15.5, 16, 0.8, 'p')]
    for i, (tx, ty, b, col) in enumerate(tops):
        p0 = (BX + (i - 1) * 0.4, BY)
        p2 = (tx, ty)
        p1 = ((p0[0] + p2[0]) / 2 + b, (p0[1] + p2[1]) / 2)
        PL.thick_curve(g, p0, p1, p2, 'g3', 'g5', 1)
        if stage == 2:
            grid(hd, int(round(tx - 1.5)), ty - 2, TUL_BUD, TUL_LEG[col])
        else:
            grid(hd, int(round(tx - 2.5)), ty - 3, TUL_OPEN, TUL_LEG[col])
    # breda tulpanblad nere vid jorden
    PL.leaf_at(g, (BX - 0.5, 28.5), -1, 6.5, 1.0, G, width=2.0)
    PL.leaf_at(g, (BX + 0.5, 28.0), 1, 6.0, 1.0, G, width=2.0)
    return finish(g, hd, 'inkwarm')


def _mini_tulip():
    s = new(8, 8)
    grid(s, 1, 1, TUL_OPEN, TUL_LEG['r'])
    px(s, 3, 5, 'g4'); px(s, 3, 6, 'g4'); px(s, 2, 6, 'g3'); px(s, 4, 7, 'g3')
    o = new(8, 8); lay(o, s, 'inkwarm')
    return o


KINDS = [('sunflower', sunflower), ('tomato', tomato), ('rose', rose), ('lavender', lavender),
         ('pumpkin', pumpkin), ('moonflower', moonflower), ('rainlily', rainlily), ('christmasrose', christmasrose), ('tulip', tulip)]

SHINE = {
    'sunflower': [(4, 2, 1), (20, 9, 0), (2, 14, 0)],
    'tomato': [(3, 10, 1), (20, 15, 0), (19, 4, 0)],
    'rose': [(3, 6, 1), (21, 9, 0), (18, 2, 0)],
    'lavender': [(2, 3, 1), (22, 5, 0), (21, 16, 0)],
    'pumpkin': [(3, 13, 1), (21, 12, 0), (4, 22, 0)],
    'moonflower': [(3, 3, 1), (21, 3, 0), (2, 16, 0)],
    'rainlily': [(3, 2, 1), (21, 6, 0), (2, 15, 0)],
    'christmasrose': [(3, 5, 1), (21, 8, 0), (19, 2, 0)],
    'tulip': [(3, 4, 1), (21, 7, 0), (2, 15, 0)],
}


def frames(kind):
    fn = dict(KINDS)[kind]
    fr = [fn(s) for s in range(4)]
    f4 = fr[3].copy()
    sparkle(f4, SHINE[kind])
    fr.append(f4)
    return fr


# ------------------------------------------------------------------ fröpåsar 16x16
BAG_COL = {'sunflower': ('y2', 'y3', 'y4'), 'tomato': ('r2', 'r3', 'r4'), 'rose': ('p2', 'p3', 'p4'),
           'lavender': ('l2', 'l3', 'l4'), 'pumpkin': ('o2', 'o3', 'cu3'), 'moonflower': ('n2', 'n3', 'n5'),
           'rainlily': ('w2', 'w3', 'w4'), 'christmasrose': ('g4', 'g5', 'g6'), 'tulip': ('r2', 'r3', 'r4')}


def seedbag(kind):
    im = new(16, 16)
    bag = new(16, 16)
    # påsen: papper med vikt, tandad överkant
    for y in range(2, 15):
        for x in range(2, 14):
            c = 'e1' if x < 12 else 'e2'
            if x == 2:
                c = 'o1'
            px(bag, x, y, c)
    for x in range(2, 14):
        if x % 2 == 0:
            px(bag, x, 1, 'e1')
    for x in range(2, 14):
        px(bag, x, 4, 'e2')
    a, b, c = BAG_COL[kind]
    # färgat band nertill
    for y in (12, 13, 14):
        for x in range(2, 14):
            px(bag, x, y, a if y == 12 else b if x < 12 else c)
    lay(im, bag, 'inkwarm')
    # bilden: plantans ikon förminskad (mogna rutan, beskuren kring blomman)
    pic = {
        'sunflower': lambda: _mini_sun(), 'tomato': lambda: _mini_ball('r1', 'r3', 'r4', 'r5'),
        'rose': lambda: _mini_grid(PL.ROSE_OPEN, 'p5'), 'lavender': lambda: _mini_lav(),
        'pumpkin': lambda: _mini_ball('o2', 'o3', 'cu3', 'cu6', rib=True),
        'moonflower': lambda: _mini_trumpet(), 'rainlily': lambda: _mini_lily(),
        'christmasrose': lambda: _mini_hellebore(), 'tulip': lambda: _mini_tulip(),
    }[kind]()
    blit(im, pic, 4, 4)
    return im


def _mini_sun():
    s = new(8, 8)
    for yy in range(8):
        for xx in range(8):
            d = math.hypot(xx + 0.5 - 4, yy + 0.5 - 4)
            if d <= 1.6:
                px(s, xx, yy, 'e4' if (xx + yy) % 2 else 'e5')
            elif d <= 3.4:
                px(s, xx, yy, 'y2' if xx + yy < 7 else 'y3')
    o = new(8, 8); lay(o, s, None)
    return o


def _mini_ball(hi, mid, lo, ink, rib=False):
    s = new(8, 8)
    ball(s, 4, 4.5, 2.8, 2.5, hi, mid, lo)
    if rib:
        for y in range(3, 7):
            px(s, 4, y, lo)
    px(s, 4, 1, 'g4'); px(s, 3, 1, 'g3')
    o = new(8, 8); lay(o, s, ink)
    return o


def _mini_grid(g, ink):
    s = new(8, 8)
    grid(s, 0, 1, g, PL.ROSE_LEG)
    o = new(8, 8); lay(o, s, None)
    return o


def _mini_lav():
    s = new(8, 8)
    for x in (2, 4, 6):
        for y in range(1, 6):
            px(s, x, y, ('l2', 'l3', 'l4')[(y + x) % 3])
        px(s, x, 6, 'g4'); px(s, x, 7, 'g4')
    return s


def _mini_trumpet():
    s = new(8, 8)
    _trumpet(s, 4, 4, 2.6)
    o = new(8, 8); lay(o, s, 'n5')
    return o


def _mini_lily():
    s = new(8, 8)
    _lily(s, 4, 4.5, 3.0)
    px(s, 6, 0, 'w2'); px(s, 6, 1, 'w3')
    return s


def _mini_hellebore():
    s = new(8, 8)
    hellebore(s, 4, 4, 3.5)
    o = new(8, 8); lay(o, s, 'inkwarm')
    return o


def build(put):
    allf = []
    for kind, _ in KINDS:
        fr = frames(kind)
        assert len(fr) == 5 and all(f.size == (24, 32) for f in fr)
        put('gplant_' + kind, 'gplants/gplant_%s.png' % kind, fr, fps=2,
            anims={'grow': [0, 4, 1], 'ripe': [3, 2, 2]})
        allf += fr
        put('icon_g_' + kind, 'gplants/icon_g_%s.png' % kind, seedbag(kind))
    strip_preview('b_gplants', allf, scale=5, perrow=10)
    preview('b_gplant_icons', [seedbag(k) for k, _ in KINDS], scale=8, cols=len(KINDS), bg='#734f31')
    # mogna i en växthuslåda (provbild)
    row = new(24 * len(KINDS), 40, h('#3f5d78'))
    for i, (k, _) in enumerate(KINDS):
        rect(row, i * 24 + 2, 34, 20, 6, 'e3'); rect(row, i * 24 + 2, 33, 20, 1, 'd3')
        blit(row, frames(k)[3], i * 24, 3)
    row.resize((row.width * 4, row.height * 4), Image.NEAREST).convert('RGB').save(os.path.join(PREV, 'b_gplants_mogna.png'))
