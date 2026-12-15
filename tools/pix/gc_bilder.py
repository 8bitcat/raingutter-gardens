# -*- coding: utf-8 -*-
"""Game Center-medaljerna: app/store/gamecenter/<id>.png, 1024×1024 RGB utan alfakanal, ingen text.

Varje medalj ritas i 64×64 bildpunkter och förstoras ×16 med NEAREST (Drömgården-stilen: heltalsskala, platta ytor,
ljus uppifrån vänster, sel-out-kontur, varmt). Regnblå bakgrund med några regnstreck, en rund ram och i mitten en
liten scen (himmel och Drizzlewicks tak) med motivet. Ramen följer svårigheten (poängen i js/prestationer.js):
  brons (≤ 20 p) koppar, slät · silver (30–50 p) med fyra nitar · guld (≥ 60 p) med åtta nitar, bågad kant och gnistor.
Sist ett kontaktark app/store/gamecenter/_ark.png med alla 22 för granskning.

    python tools/pix/gc_bilder.py
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ritverk import *  # noqa
from PIL import Image, ImageDraw, ImageFont

S = 64
SCALE = 16
CX = CY = 32.0
R_OUT = 30.6          # ramens ytterkant
R_IN = 24.6           # den inre scenens kant
OUT = os.path.join(ROOT, 'app', 'store', 'gamecenter')

TIERS = {
    'brons': dict(ramp=('cu1', 'cu2', 'cu3', 'cu4', 'cu5'), rivets=0, scallop=False, sparks=False),
    'silver': dict(ramp=('white', 's1', 's2', 's3', 's4'), rivets=4, scallop=False, sparks=False),
    'guld': dict(ramp=('y1', 'y2', 'y3', 'y4', 'y5'), rivets=8, scallop=True, sparks=True),
}
BG = ('n5', 'n4')     # bakgrund, regnstreck


# ------------------------------------------------------------------ scenen i mitten
THEMES = {
    'dag': dict(sky='n2', town='n3', win=None, dots=None),
    'natt': dict(sky='n6', town='n7', win='o2', dots='y1'),
    'storm': dict(sky='n5', town='n6', win='o3', dots=None),
    'sno': dict(sky='n2', town='n3', win=None, dots=None, snow=True),
}


def in_disk(x, y, r=R_IN):
    return (x + 0.5 - CX) ** 2 + (y + 0.5 - CY) ** 2 <= r * r


def scene(im, theme):
    th = THEMES[theme]
    rnd = random.Random(7)
    for y in range(S):
        for x in range(S):
            if in_disk(x, y):
                px(im, x, y, th['sky'])
    # Drizzlewicks tak längs horisonten (platt silhuett, gavlar och skorstenar)
    x = 4
    while x < S - 4:
        w = rnd.randint(6, 10)
        top = 43 + rnd.randint(-3, 2)
        gable = rnd.random() < 0.6
        for xx in range(x, x + w):
            t = top
            if gable:
                t = top - min(xx - x, x + w - 1 - xx) // 2 + 1
            for yy in range(t, S):
                if in_disk(xx, yy):
                    px(im, xx, yy, th['town'])
            if th['win'] and (xx - x) % 3 == 1 and rnd.random() < 0.5 and in_disk(xx, top + 3):
                px(im, xx, top + 3, th['win'])
        if rnd.random() < 0.5:
            cx = x + rnd.randint(1, w - 2)
            for yy in range(top - 4, top):
                if in_disk(cx, yy):
                    px(im, cx, yy, th['town'])
        x += w
    if th['dots']:
        for (sx, sy) in ((14, 16), (22, 11), (45, 14), (50, 22), (18, 28), (40, 9), (11, 33)):
            if in_disk(sx, sy):
                px(im, sx, sy, th['dots'])
    if th.get('snow'):
        for y in range(48, S):          # snötäckt mark
            for x in range(S):
                if in_disk(x, y) and y >= 49 + int(1.5 * math.sin(x * 0.35)):
                    px(im, x, y, 'white' if y < 51 + int(1.5 * math.sin(x * 0.35)) else '#f0e4cc')
        for (sx, sy, b) in ((15, 15, 1), (47, 12, 1), (12, 30, 0), (52, 30, 0), (24, 10, 0), (40, 24, 0), (20, 38, 0),
                            (49, 40, 1)):
            if in_disk(sx, sy):
                flake(im, sx, sy, bool(b), 'white', 'n3')


def ring(tier):
    """Ramen som eget lager (konturen läggs på sedan)."""
    T_ = TIERS[tier]
    hi, li, base, sh, dk = T_['ramp']
    lay_ = new(S, S)
    lx, ly = -0.6, -0.8
    for y in range(S):
        for x in range(S):
            dx, dy = x + 0.5 - CX, y + 0.5 - CY
            d = math.hypot(dx, dy)
            r_out = R_OUT
            if T_['scallop']:
                a = math.atan2(dy, dx)
                r_out = R_OUT - 0.9 + 0.9 * abs(math.cos(a * 8))
            if d > r_out or d < R_IN:
                continue
            v = (dx * lx + dy * ly) / max(d, 0.01)
            t = (d - R_IN) / (R_OUT - R_IN)
            if t < 0.2:                       # inre fasen vetter inåt: ljuset omvänt
                c = dk if v > 0.2 else sh if v > -0.4 else li
            elif t > 0.78:                    # yttre fasen
                c = hi if v > 0.45 else li if v > -0.1 else sh if v > -0.6 else dk
            else:                             # plana bandet
                c = li if v > 0.5 else base if v > -0.55 else sh
            px(lay_, x, y, c)
    # nitar
    n = T_['rivets']
    for k in range(n):
        a = math.radians(-135 + k * 360.0 / n) if n == 4 else math.radians(-112.5 + k * 45)
        rx = CX + (R_IN + R_OUT) / 2 * math.cos(a)
        ry = CY + (R_IN + R_OUT) / 2 * math.sin(a)
        ix, iy = int(rx - 0.5), int(ry - 0.5)
        px(lay_, ix, iy, hi); px(lay_, ix + 1, iy, li); px(lay_, ix, iy + 1, li); px(lay_, ix + 1, iy + 1, dk)
    if tier == 'brons':                       # lite ärg på kopparn
        for (x, y) in ((12, 47), (13, 47), (50, 46), (44, 55), (9, 37)):
            if lay_.getpixel((x, y))[3]:
                px(lay_, x, y, 'v3')
    return lay_


def medal(tier, theme, motif):
    im = Image.new('RGBA', (S, S), col(BG[0]))
    # regnstreck i bakgrunden
    rnd = random.Random(3)
    for _ in range(16):
        x, y = rnd.randint(0, S - 1), rnd.randint(0, S - 1)
        for k in range(3):
            apx(im, x - k * 0.5, y + k, BG[1])
    disk = new(S, S)
    scene(disk, theme)
    r = ring(tier)
    body = new(S, S)
    body.alpha_composite(disk)
    body.alpha_composite(r)
    outline(body)
    im.alpha_composite(body)
    motif(im)
    if TIERS[tier]['sparks']:
        for (x, y, b) in ((5, 6, 1), (58, 8, 0), (57, 56, 1), (6, 57, 0)):
            sparkle(im, x, y, bool(b))
    return im.convert('RGB')


# ------------------------------------------------------------------ motiven (ritar direkt i medaljen)
def put_sprite(im, spr, cx, foot, shadow=True, srx=None):
    """Spelets sprite med fot (cx, foot) och markskugga."""
    if shadow:
        ground_shadow(im, cx, foot - 0.5, srx or spr.width * 0.42, 1.8)
    paste(im, spr, int(round(cx - spr.width / 2)), foot - spr.height)


def pot(kind, frame=7):
    return sprite('plant_' + kind, frame)


def m_tak1(im):
    put_sprite(im, pot('sunflower'), 32, 53)
    for (x, y) in ((20, 20), (45, 25)):
        sparkle(im, x, y, True)
    sparkle(im, 42, 14, False)


def m_tak10(im):
    put_sprite(im, pot('rose'), 32, 50)
    put_sprite(im, pot('tomato'), 19, 54)
    put_sprite(im, pot('sunflower'), 45, 54)


def thick_gutter(lay_, x0, x1, y, pipe_x=None, pipe_to=None):
    """Tjock kopparränna sedd framifrån (4 rader) med fästen, och ett stuprör ner."""
    for x in range(x0, x1 + 1):
        u = (x - x0) / max(1.0, x1 - x0)
        px(lay_, x, y, 'cu3')
        px(lay_, x, y + 1, 'cu1' if u < 0.4 else 'cu2')
        px(lay_, x, y + 2, 'cu2' if u < 0.3 else 'cu3')
        px(lay_, x, y + 3, 'cu4')
    for bx in range(x0 + 4, x1, 9):                       # fästen
        px(lay_, bx, y + 1, 's2'); px(lay_, bx, y + 2, 's3'); px(lay_, bx, y + 3, 's4')
    vl(lay_, x0, y, y + 3, 'cu2'); vl(lay_, x1, y, y + 3, 'cu5')
    px(lay_, x0 + 2, y + 1, 'white')
    if pipe_x is not None:
        for yy in range(y + 4, pipe_to + 1):
            px(lay_, pipe_x, yy, 'cu2'); px(lay_, pipe_x + 1, yy, 'cu3'); px(lay_, pipe_x + 2, yy, 'cu4')
            if (yy - y) % 5 == 0:
                hl(lay_, pipe_x - 1, pipe_x + 3, yy, 'cu4')
                px(lay_, pipe_x - 1, yy, 'cu3')
        hl(lay_, pipe_x - 1, pipe_x + 3, pipe_to, 'cu3')


def m_tak30(im):
    ground_shadow(im, 32, 52.5, 20, 1.8)
    lay_ = new(S, S)
    T.house(lay_, 17, 53, 30, 14, roof='hip', rh=13, wallpal='cream', tex='plaster', roofpal='tile',
            rnd=random.Random(4), detail=2, chim=(22, 6), gut=False, lit=0.7, win=(3, 4), oc=None, door=True,
            glow=False)
    thick_gutter(lay_, 13, 51, 38, pipe_x=46, pipe_to=52)
    commit(im, lay_)
    d = new(S, S)
    for (x, y) in ((24, 15), (38, 18), (17, 23)):
        drop(d, x, y)
    commit(im, d)


def m_tak60(im):
    """Hela staden: tak på tak uppför kullen, som på startbilden."""
    lay_ = new(S, S)
    specs = [  # x, bas, bredd, vägghöjd, tak, takhöjd, vägg, takfärg
        (21, 37, 10, 9, 'gable', 8, 'ochre', 'tile'),
        (33, 37, 11, 11, 'hip', 7, 'blue', 'slate'),
        (9, 47, 11, 9, 'hip', 7, 'green', 'copper'),
        (23, 47, 9, 9, 'gable', 8, 'rose', 'tile'),
        (35, 47, 10, 8, 'hip', 7, 'cream', 'dark'),
        (47, 47, 9, 9, 'gable', 7, 'stone', 'slate'),
        (14, 57, 14, 8, 'hip', 7, 'brick', 'tile'),
        (32, 57, 15, 8, 'gable', 8, 'wood', 'slate'),
    ]
    for i, (x, base, w, wh, roof, rh, wp, rp) in enumerate(specs):
        L = new(S, S)
        T.house(L, x, base, w, wh, roof=roof, rh=rh, wallpal=wp, tex='brick' if wp == 'brick' else 'plaster',
                roofpal=rp, rnd=random.Random(20 + i), detail=1, gut=True, lit=0.55, win=(2, 2), oc='ink',
                chim=(w - 4, 5) if i % 3 == 0 else None, glow=False)
        lay_.alpha_composite(L)
    # klipp husen mot den inre scenen så att staden «sitter» i medaljen
    lp = lay_.load()
    for y in range(S):
        for x in range(S):
            if lp[x, y][3] and not in_disk(x, y, R_IN - 0.2):
                lp[x, y] = (0, 0, 0, 0)
    im.alpha_composite(lay_)


def m_k1(im):
    """Kopparbacken: en stor kopparränna snett över medaljen, vatten rinner ut i pipen."""
    lay_ = new(S, S)
    x0, x1 = 9, 52
    def yc(x):
        return int(round(24 + 0.32 * (x - x0)))
    for x in range(x0, x1 + 1):
        u = (x - x0) / float(x1 - x0)
        y = yc(x)
        px(lay_, x, y - 2, 'cu3')                     # bakre kanten
        px(lay_, x, y - 1, 'cu5')
        px(lay_, x, y, 'w3' if x % 5 else 'w2')       # vattnet i rännan
        px(lay_, x, y + 1, 'cu1' if u < 0.45 else 'cu2')   # vulsten fram
        px(lay_, x, y + 2, 'cu2' if u < 0.3 else 'cu3')
        px(lay_, x, y + 3, 'cu3' if u < 0.7 else 'cu4')
        px(lay_, x, y + 4, 'cu3' if u < 0.5 else 'cu4')
        px(lay_, x, y + 5, 'cu4' if x % 6 else 'cu5')
    for (x, dy) in ((14, 1), (15, 1)):
        px(lay_, x, yc(x) + dy, 'white')
    for (x, c) in ((20, 'v3'), (21, 'v2'), (36, 'v3'), (44, 'v3')):
        px(lay_, x, yc(x) + 4, c)
    # ändlocket uppe till vänster
    for y in range(yc(x0) - 3, yc(x0) + 6):
        px(lay_, x0 - 1, y, 'cu2'); px(lay_, x0 - 2, y, 'cu3')
    px(lay_, x0 - 2, yc(x0) - 3, 'cu1')
    # nit i mitten
    mx = 30; my = yc(mx) + 2
    grid(lay_, mx - 1, my, ['ab', 'cd'], {'a': 's1', 'b': 's2', 'c': 's3', 'd': 's4'})
    # fästen (järnkrokar upp ur bild)
    for bx in (18, 41):
        for y in range(yc(bx) - 9, yc(bx) - 2):
            px(lay_, bx, y, 's3'); px(lay_, bx + 1, y, 's4')
        px(lay_, bx, yc(bx) + 2, 's2'); px(lay_, bx + 1, yc(bx) + 2, 's3')
    commit(im, lay_)
    # vattnet faller ur pipen
    w_ = new(S, S)
    ex = x1 + 1; ey = yc(x1)
    for k in range(9):
        px(w_, ex + (1 if k > 1 else 0), ey + k, 'w2' if k % 3 else 'w1')
        px(w_, ex + 1 + (1 if k > 1 else 0), ey + k, 'w3')
    drop(w_, ex, ey + 11)
    drop(w_, ex - 1, ey + 17, small=True)
    commit(im, w_)


def m_k2(im):
    """Bladgränd: ett stort blad med vattenpärlor, en droppe faller från spetsen."""
    lay_ = new(S, S)
    p0 = (13.0, 45.0); p1 = (53.0, 22.0)
    L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    ux, uy = (p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L
    nx, ny = uy, -ux                                   # normalen pekar uppåt vänster
    Wd = 10.0
    for y in range(S):
        for x in range(S):
            ex, ey = x + 0.5 - p0[0], y + 0.5 - p0[1]
            u = ex * ux + ey * uy
            v = ex * nx + ey * ny
            if u < 0 or u > L:
                continue
            t = u / L
            hw = Wd * (math.sin(math.pi * min(1.0, t * 0.92 + 0.08)) ** 0.75)
            hw += 0.6 * (1 if int(u) % 4 == 0 and t > 0.15 else 0)      # lätt sågad kant
            if abs(v) > hw:
                continue
            side = v > 0                                   # övre (ljusa) halvan
            rel = abs(v) / max(hw, 0.01)
            if abs(v) < 0.7:
                c = 'g1' if t < 0.9 else 'g2'
            elif side:
                c = 'g2' if rel > 0.25 else 'g1'
                if rel > 0.82:
                    c = 'g3'
            else:
                c = 'g3' if rel < 0.6 else 'g4'
                if rel > 0.85:
                    c = 'g5'
            # sidonerver
            q = (u - abs(v) * 0.9) % 7
            if abs(v) > 1.2 and q < 0.9 and t < 0.92:
                c = 'g3' if side else 'g4'
            px(lay_, x, y, c)
    # skaftet
    for k in range(10):
        px(lay_, int(13 - k * 0.6), 45 + k, 'g4'); px(lay_, int(14 - k * 0.6), 45 + k, 'g5')
    commit(im, lay_)
    d = new(S, S)
    for (x, y) in ((25, 31), (37, 27), (31, 37)):
        grid(d, x, y, ['ab', 'bc'], {'a': 'white', 'b': 'w2', 'c': 'w3'})
    drop(d, 53, 26)
    drop(d, 54, 33, small=True)
    commit(im, d)


def m_k3(im):
    """Luckhusen: en trälucka med järnbeslag under en liten takfot."""
    ground_shadow(im, 32, 51.5, 17, 1.6)
    lay_ = new(S, S)
    x0, y0, w, hh = 17, 21, 30, 30
    # stenkarm
    for y in range(y0 - 2, y0 + hh):
        for x in range(x0 - 2, x0 + w + 2):
            k = 1
            if x < x0 or x >= x0 + w or y < y0:
                k = 0 if (x < x0 + 2 and y < y0 + hh - 4) or y < y0 else 2
                px(lay_, x, y, ('s1', 's2', 's3')[k])
    # plankorna (lodräta), ljust till vänster
    for y in range(y0, y0 + hh - 1):
        for x in range(x0, x0 + w):
            i = (x - x0) % 6
            c = 'e2' if i == 0 else ('e4' if i == 5 else 'e3')
            if (x - x0) < 6 and i not in (5,):
                c = 'e1' if i == 0 else 'e2'
            if (x * 7 + y * 3) % 23 == 0 and i not in (0, 5):
                c = 'e4'                                   # kvist
            px(lay_, x, y, c)
    # tvärslåar och diagonal (Z)
    for yy in (y0 + 4, y0 + hh - 7):
        hl(lay_, x0, x0 + w - 1, yy, 'e2'); hl(lay_, x0, x0 + w - 1, yy + 1, 'e3'); hl(lay_, x0, x0 + w - 1, yy + 2, 'e4')
    for k in range(hh - 13):
        x = x0 + 2 + int(k * (w - 5) / float(hh - 14))
        y = y0 + hh - 8 - k
        px(lay_, x, y, 'e2'); px(lay_, x + 1, y, 'e3'); px(lay_, x + 2, y, 'e4')
    # gångjärn (järnband till vänster)
    for yy in (y0 + 4, y0 + hh - 7):
        for x in range(x0 - 1, x0 + 13):
            px(lay_, x, yy + 1, 's3' if x < x0 + 11 else 's4')
            px(lay_, x, yy, 's2')
        px(lay_, x0 + 12, yy, 's3')
        for x in (x0 + 3, x0 + 8):
            px(lay_, x, yy, 's1')
        px(lay_, x0 - 2, yy, 's4'); px(lay_, x0 - 2, yy + 1, 's5')
    # ringhandtag
    hx, hy = x0 + w - 6, y0 + hh // 2
    grid(lay_, hx - 2, hy - 1, ['.aa.', 'a..b', 'a..b', '.bb.'], {'a': 's2', 'b': 's4'})
    px(lay_, hx - 1, hy - 2, 's3'); px(lay_, hx, hy - 2, 's4')
    # liten takfot ovanför
    for y in range(y0 - 7, y0 - 2):
        j = y - (y0 - 7)
        for x in range(x0 - 5 - j, x0 + w + 5 + j):
            c = 't2' if (x + j * 2) % 4 else 't3'
            if j == 0:
                c = 't1'
            if j == 4:
                c = 't4'
            px(lay_, x, y, c)
    commit(im, lay_)


def m_k4(im):
    """Stuprörstorget: ett ärgat stuprör som snurrar (pilar runt) och häller vatten."""
    lay_ = new(S, S)
    G = ['v1', 'v2', 'v3', 'v4']
    def cyl(x, a, b):
        t = (x - a) / max(1.0, b - a)
        v = abs(t - 0.28) * 1.6
        return G[max(0, min(3, int(v * 3.2)))]
    # tratten
    top = 14
    for y in range(top, top + 8):
        j = y - top
        a = 18 + j; b = 45 - j
        for x in range(a, b + 1):
            px(lay_, x, y, cyl(x, a, b))
    hl(lay_, 18, 45, top, 'cu2'); hl(lay_, 18, 45, top + 1, 'cu3')
    hl(lay_, 21, 42, top + 1, 'ink2')
    hl(lay_, 23, 40, top + 2, 'v4')
    px(lay_, 18, top, 'cu1'); px(lay_, 19, top, 'cu1')
    # röret
    for y in range(top + 8, 42):
        for x in range(26, 38):
            px(lay_, x, y, cyl(x, 26, 37))
        if y in (28, 29):
            hl(lay_, 25, 38, y, 'cu3' if y == 28 else 'cu4')
            px(lay_, 25, y, 'cu2')
    # kröken åt höger och utloppet
    for y in range(42, 50):
        for x in range(26, 47):
            if y >= 46 and x < 26 + (y - 45) * 2:
                continue
            r_ = y - 42
            c = ['v1', 'v2', 'v2', 'v3', 'v3', 'v3', 'v4', 'v4'][r_]
            if x < 38 and y < 44:
                c = cyl(x, 26, 37)
            px(lay_, x, y, c)
    for y in range(42, 50):
        px(lay_, 47, y, 'cu3'); px(lay_, 46, y, 'cu2')
    for y in range(44, 48):
        px(lay_, 47, y, 'ink2')
    commit(im, lay_)
    # vatten ur utloppet
    w_ = new(S, S)
    for k in range(6):
        px(w_, 48 + k // 2, 45 + k, 'w2'); px(w_, 49 + k // 2, 45 + k, 'w3')
    drop(w_, 51, 52, small=True)
    commit(im, w_)
    # rotationspilar: två bågar runt röret
    ar = new(S, S)
    cx, cy, rx, ry = 32, 30, 19, 6
    for t in range(0, 360, 2):
        a = math.radians(t)
        if 200 < t < 340 or 20 < t < 160:
            x = cx + rx * math.cos(a); y = cy + ry * math.sin(a)
            c = 'white' if math.sin(a) > 0 else 'y2'
            apx(ar, x, y, c); apx(ar, x, y + 1, 'y3' if math.sin(a) > 0 else 'y4')
    # pilspetsar
    grid(ar, 12, 31, ['.a.', 'aaa', 'a.a'], {'a': 'y2'})
    grid(ar, 49, 26, ['a.a', 'aaa', '.a.'], {'a': 'y2'})
    commit(im, ar)


def m_storm(im):
    """Stormkvarteret: åskmoln med blixt och regn."""
    rain = new(S, S)
    for (x, y) in ((16, 38), (22, 44), (40, 40), (46, 35), (28, 47), (50, 43), (12, 30)):
        for k in range(4):
            apx(rain, x - k * 0.5, y + k, 'w2' if k else 'w1')
    im.alpha_composite(rain)
    lay_ = new(S, S)
    cloud(lay_, 8, 8, 48, 21, ramp=('n2', 'n3', 'n4', 'n5'), seed=5)
    commit(im, lay_)
    b = new(S, S)
    poly(b, [(33, 27), (27, 40), (32, 40), (27, 54), (40, 36), (34, 36), (38, 27)], 'y2')
    # ljus kant till vänster, skugga till höger
    bp = b.load()
    for y in range(S):
        for x in range(S):
            if bp[x, y][3]:
                if not bp[x - 1, y][3]:
                    bp[x, y] = col('y1')
                elif x + 1 < S and not bp[x + 1, y][3]:
                    bp[x, y] = col('y3')
    commit(im, b)


def can_body(lay_, x0, y0, w, hh, ramp=('y1', 'y2', 'y3', 'y4', 'y5')):
    for x in range(x0, x0 + w):
        u = (x - x0) / float(w - 1)
        k = 0 if u < 0.12 else 1 if u < 0.4 else 2 if u < 0.8 else 3
        for y in range(y0, y0 + hh):
            c = ramp[k]
            if y == y0 + hh - 1:
                c = ramp[min(4, k + 1)]
            px(lay_, x, y, c)
    for y in (y0 + 3, y0 + hh - 4):          # band
        for x in range(x0, x0 + w):
            u = (x - x0) / float(w - 1)
            px(lay_, x, y, ramp[2] if u < 0.5 else ramp[3])


def m_guld(im):
    """Guldkannan, full med vatten."""
    ground_shadow(im, 30, 49.5, 14, 1.8)
    lay_ = new(S, S)
    G = ('y1', 'y2', 'y3', 'y4', 'y5')
    # pipen (bakom kroppen): från nedre högra hörnet upp till sprinklern
    for k in range(18):
        x = 38 + k; y = 44 - int(k * 1.05)
        px(lay_, x, y, 'y2'); px(lay_, x, y + 1, 'y3'); px(lay_, x, y + 2, 'y4')
    for y in range(20, 29):                 # sprinklern (stril)
        j = y - 20
        px(lay_, 55, y, 'y3' if j not in (0,) else 'y2'); px(lay_, 56, y, 'y4'); px(lay_, 54, y, 'y2')
    # handtaget (båge baktill överst)
    for t in range(0, 181, 3):
        a = math.radians(t)
        x = 28 + 9 * math.cos(a); y = 28 - 9 * math.sin(a)
        apx(lay_, x, y, 'y3'); apx(lay_, x, y + 1, 'y4')
        if t > 100:
            apx(lay_, x, y - 1, 'y2')
    can_body(lay_, 17, 28, 22, 21, G)
    # öppningen med vatten ända upp
    ell(lay_, 28, 28, 10, 2.2, 'y4')
    ell(lay_, 28, 28, 9, 1.6, 'w3')
    hl(lay_, 22, 31, 28, 'w2')
    px(lay_, 21, 28, 'w1'); px(lay_, 25, 27, 'white')
    px(lay_, 19, 32, 'white'); px(lay_, 19, 33, 'y1')
    commit(im, lay_)
    d = new(S, S)
    for (x, y) in ((57, 16), (52, 14), (59, 22)):
        drop(d, x - 1, y - 2, small=True)
    commit(im, d)
    sparkle(im, 13, 22, True)
    sparkle(im, 44, 50, False)


def m_stj100(im):
    lay_ = new(S, S)
    star(lay_, 32, 33, 20, 9)
    commit(im, lay_)
    for (x, y, b) in ((13, 18, 1), (51, 46, 1), (48, 12, 0), (15, 47, 0)):
        sparkle(im, x, y, bool(b))


def m_stj180(im):
    lay_ = new(S, S)
    crown(lay_, 17, 33, 30, 17)
    commit(im, lay_)
    s = new(S, S)
    star(s, 18, 21, 7, 3.2)
    star(s, 32, 15, 8, 3.6)
    star(s, 46, 21, 7, 3.2)
    commit(im, s)
    sparkle(im, 10, 34, False); sparkle(im, 54, 34, False)


def calendar(lay_, x0, y0, w, hh, mark=None, digit=None):
    """Kalenderblad: rött huvud med två ringar, rutor för dagarna (eller en stor siffra)."""
    for y in range(y0, y0 + hh):
        for x in range(x0, x0 + w):
            u = (x - x0) / float(w - 1)
            c = '#fff4dc' if u < 0.75 else '#f2e0b8'
            if x == x0:
                c = 'white'
            if y == y0 + hh - 1:
                c = '#e0c890'
            px(lay_, x, y, c)
    for y in range(y0, y0 + 6):
        for x in range(x0, x0 + w):
            px(lay_, x, y, 'r2' if y == y0 else ('r3' if x < x0 + w - 3 else 'r4'))
    for rx in (x0 + 5, x0 + w - 6):
        vl(lay_, rx, y0 - 3, y0 + 1, 's2'); vl(lay_, rx + 1, y0 - 3, y0 + 1, 's4')
        px(lay_, rx, y0 - 3, 's1')
    if digit == '7':
        grid(lay_, x0 + w // 2 - 4, y0 + 9, ['aaaaaaa', 'aaaaaaa', '.....aa', '....aa.', '...aa..', '...aa..',
                                            '..aa...', '..aa...', '..aa...'], {'a': 'r4'})
        return
    for j in range(3):
        for i in range(4):
            x = x0 + 3 + i * ((w - 6) // 4); y = y0 + 9 + j * 5
            rect(lay_, x, y, 3, 3, '#e0c890')
            if mark == (i, j):
                rect(lay_, x - 1, y - 1, 5, 5, 'w3'); rect(lay_, x, y, 3, 3, 'w2'); px(lay_, x, y, 'white')


def m_dagens1(im):
    ground_shadow(im, 34, 52.5, 13, 1.5)
    lay_ = new(S, S)
    calendar(lay_, 22, 28, 25, 25, mark=(2, 1))
    commit(im, lay_)
    c = new(S, S)
    cloud(c, 8, 10, 26, 12, seed=2)
    commit(im, c)
    d = new(S, S)
    for (x, y) in ((14, 25), (21, 29), (28, 24)):
        drop(d, x, y)
    commit(im, d)


def m_dagens7(im):
    ground_shadow(im, 32, 53.5, 14, 1.5)
    lay_ = new(S, S)
    calendar(lay_, 19, 28, 27, 26, digit='7')
    commit(im, lay_)
    c = new(S, S)
    cloud(c, 14, 8, 36, 13, seed=4)
    commit(im, c)
    d = new(S, S)
    for (x, y) in ((17, 24), (50, 26)):
        drop(d, x, y)
    commit(im, d)


def m_dagens30(im):
    # solen bakom molnet
    sun = new(S, S)
    ball(sun, 42, 21, 9, 9, ['y1', 'y2', 'y3', 'y3'])
    for k in range(8):
        a = math.radians(-90 + k * 45)
        for rr in (11, 12, 13):
            apx(sun, 42 + rr * math.cos(a), 21 + rr * math.sin(a), 'y2' if rr < 13 else 'y1')
    commit(im, sun)
    c = new(S, S)
    inside = cloud(c, 10, 17, 42, 19, ramp=('white', 'n1', 'n2', 'n3'), seed=8)
    # guldkanten: översta och vänstra kanten i guld
    for (x, y) in inside:
        if (x, y - 1) not in inside or (x - 1, y) not in inside or (x + 1, y) not in inside:
            px(c, x, y, 'y2' if (x, y - 1) not in inside else 'y3')
        elif (x, y + 1) not in inside:
            px(c, x, y, 'y4')
    commit(im, c)
    d = new(S, S)
    for (x, y) in ((17, 40), (26, 45), (36, 41), (45, 46)):
        drop(d, x, y)
    commit(im, d)


def m_svit7(im):
    ground_shadow(im, 32, 52.5, 9, 1.4)
    lay_ = new(S, S)
    flame(lay_, 32, 52, 20, 32)
    commit(im, lay_)


def m_svit30(im):
    ground_shadow(im, 32, 54.5, 13, 1.6)
    lay_ = new(S, S)
    flame(lay_, 32, 54, 28, 42, ramps=(('y3', 'y4'), ('y2', 'y3'), ('y1', 'y2'), ('white', 'y1')), lean=3.0)
    commit(im, lay_)
    for (x, y, b) in ((14, 22, 1), (50, 30, 1), (47, 14, 0), (17, 40, 0)):
        sparkle(im, x, y, bool(b))


def harvest(lay_, cx, top, big=False):
    """Skörden i korgen (ritas före korgens kant)."""
    if big:
        pumpkin(lay_, cx - 9, top - 2, 6, 5)
        tomato(lay_, cx + 9, top - 2, 4)
        sunhead(lay_, cx + 1, top - 8, 7)
        tomato(lay_, cx - 2, top - 1, 4)
        tomato(lay_, cx + 4, top + 1, 3.5)
        for k, x in enumerate((cx - 15, cx - 13)):
            for y in range(top - 14 + k * 2, top - 2):
                px(lay_, x, y, 'l3' if y < top - 8 else 'g4')
    else:
        tomato(lay_, cx - 6, top - 1, 4)
        pumpkin(lay_, cx + 5, top - 2, 5.5, 4.5)
        sunhead(lay_, cx - 1, top - 6, 5)


def m_skord1(im):
    ground_shadow(im, 32, 52.5, 16, 1.7)
    lay_ = new(S, S)
    harvest(lay_, 32, 37)
    t = basket(lay_, 32, 53, 30, 15, handle=False)
    commit(im, lay_)
    hnd = new(S, S)
    for t_ in range(0, 181, 2):          # handtaget framför skörden
        a = math.radians(t_)
        apx(hnd, 32 + 13 * math.cos(a), 38 - 20 * math.sin(a), 'e3')
        apx(hnd, 32 + 13 * math.cos(a), 38 - 20 * math.sin(a) + 1, 'e4')
    out = new(S, S)
    commit(out, hnd)
    im.alpha_composite(out)


def m_skord100(im):
    ground_shadow(im, 32, 54.5, 19, 1.8)
    lay_ = new(S, S)
    harvest(lay_, 32, 37, big=True)
    basket(lay_, 32, 55, 36, 17, ramp=('y1', 'y2', 'y3', 'y4', 'y5'), handle=False)
    commit(im, lay_)
    for (x, y, b) in ((12, 22, 1), (52, 18, 1), (55, 40, 0)):
        sparkle(im, x, y, bool(b))


def m_sorter(im):
    ground_shadow(im, 32, 50.5, 20, 1.8)
    lay_ = new(S, S)
    TI.greenhouse(lay_, 32, 51, 1.0)
    im.alpha_composite(lay_)
    for (x, y) in ((12, 22), (52, 26)):
        sparkle(im, x, y, False)


def heart(lay_, x, y):
    grid(lay_, x, y, ['.ab.bc.', 'abbbccd', 'bbbbccd', '.bbccd.', '..ccd..', '...d...'],
         {'a': 'r1', 'b': 'r2', 'c': 'r3', 'd': 'r4'})


def m_van(im):
    put_sprite(im, pot('rose', 8), 23, 54)
    put_sprite(im, pot('sunflower', 9), 41, 54)
    h_ = new(S, S)
    heart(h_, 29, 13)
    commit(im, h_)


def m_julros(im):
    lay_ = new(S, S)
    # bladen: tre handflikiga blad bakom blomman, snö på
    for (hx, hy, n, ln, sp) in ((18, 44, 5, 12, (-185, -60)), (46, 43, 5, 12, (-120, 5)), (32, 47, 5, 10, (-150, -30))):
        PL.thick_curve(lay_, (32, 52), ((32 + hx) / 2, 50), (hx, hy), 'g5', 'g6', 2)
        palm_leaf_big(lay_, (hx, hy), n, ln, sp)
    snow_cap(lay_, 0, S - 1, depth=2)
    commit(im, lay_)
    st = new(S, S)
    PL.thick_curve(st, (32, 52), (30, 44), (31, 36), 'g4', 'g5', 2)
    commit(im, st)
    f = new(S, S)
    hellebore_big(f, 31.5, 28.5, 14.5)
    commit(im, f)


MEDALS = [  # id, ram, scen, motiv
    ('tak1', 'brons', 'dag', m_tak1), ('tak10', 'brons', 'dag', m_tak10), ('tak30', 'silver', 'dag', m_tak30),
    ('tak60', 'guld', 'dag', m_tak60), ('k1', 'silver', 'dag', m_k1), ('k2', 'silver', 'dag', m_k2),
    ('k3', 'silver', 'dag', m_k3), ('k4', 'guld', 'dag', m_k4), ('storm', 'guld', 'storm', m_storm),
    ('guld', 'brons', 'dag', m_guld), ('stj100', 'silver', 'natt', m_stj100), ('stj180', 'guld', 'natt', m_stj180),
    ('dagens1', 'brons', 'dag', m_dagens1), ('dagens7', 'silver', 'dag', m_dagens7),
    ('dagens30', 'guld', 'dag', m_dagens30), ('svit7', 'silver', 'natt', m_svit7), ('svit30', 'guld', 'natt', m_svit30),
    ('skord1', 'brons', 'dag', m_skord1), ('sorter', 'guld', 'dag', m_sorter), ('skord100', 'silver', 'dag', m_skord100),
    ('van', 'brons', 'dag', m_van), ('julros', 'silver', 'sno', m_julros),
]


def main(only=None):
    os.makedirs(OUT, exist_ok=True)
    small = []
    for mid, tier, theme, fn in MEDALS:
        if only and mid not in only:
            continue
        im = medal(tier, theme, fn)
        assert im.size == (S, S) and im.mode == 'RGB'
        big = im.resize((S * SCALE, S * SCALE), Image.NEAREST)
        big.save(os.path.join(OUT, mid + '.png'), optimize=True)
        small.append((mid, tier, im))
    # kontaktark: 6 per rad, ×4 (256 px), med id under
    cols = 6; cw = S * 4; pad = 16; lab = 18
    rows = (len(small) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * (cw + pad) + pad, rows * (cw + pad + lab) + pad), col('#2a1c1e')[:3])
    d = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype('arial.ttf', 14)
    except Exception:
        font = ImageFont.load_default()
    for i, (mid, tier, im) in enumerate(small):
        x = pad + (i % cols) * (cw + pad); y = pad + (i // cols) * (cw + pad + lab)
        sheet.paste(im.resize((cw, cw), Image.NEAREST), (x, y))
        d.text((x, y + cw + 2), '%s  (%s)' % (mid, tier), fill=(255, 248, 236), font=font)
    sheet.save(os.path.join(OUT, '_ark.png'))
    print('klart:', len(small), 'medaljer i', OUT)


if __name__ == '__main__':
    main(set(sys.argv[1:]) or None)
