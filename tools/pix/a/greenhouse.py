# -*- coding: utf-8 -*-
"""A4 – Wrens växthus sett inifrån: bottenvåningen, övervåningen (köpet), den ofärdiga våningen, odlingslådan."""
from lib import *
import town as T

W = 264
FLOOR1 = [[72, 148], [132, 148], [192, 148], [62, 194], [132, 194], [202, 194]]
FLOOR2 = [[52, 110], [84, 110], [116, 110], [148, 110], [180, 110], [212, 110]]


def outside(w, hh, seed, horizon):
    """Utsikten genom glaset: skymningshimmel, stadens tak och fönsterljus, lite dis."""
    im = new(w, hh)
    ramp = smooth_ramp(['#6fb6e4', '#a0cce4', '#bce4ee', '#e6f2f2', '#fff4dc'], 9)
    dgrad(im, 0, 0, w, horizon + 10, ramp, sharp=0.3)
    rect(im, 0, horizon + 10, w, hh - horizon - 10, '#bce4ee')
    rnd = random.Random(seed)
    for (off, sc, hz) in ((0, 0.5, 0.45), (14, 0.65, 0.3), (30, 0.8, 0.15), (46, 0.95, 0.06)):
        x = rnd.randint(-10, 0)
        while x < w + 6:
            ww = int(rnd.randint(16, 26) * sc)
            T.house(im, x, horizon + off + 20 + rnd.randint(-2, 2), ww, int(rnd.randint(18, 26) * sc),
                    rnd.choice(['hip', 'gable', 'flat', 'gable']), max(5, int(10 * sc)), rnd.choice(['brick', 'cream', 'blue', 'green', 'ochre']),
                    'plaster', rnd.choice(['tile', 'slate', 'copper', 'tile']), rnd, detail=0, lit=0.5, win=(1, 2),
                    oc='ink', hz=hz * 0.8, hzc='n2', garden_state=rnd.choice([None, 'bloom', 'gray']),
                    chim=(2, 6) if rnd.random() < 0.4 else None, sparse=0.2)
            x += ww + rnd.randint(0, 3)
    return im


def glass_wall(im, x0, y0, w, hh, seed, horizon, cols=6, rows=3, frame='n2', frame_d='n4'):
    """Glasvägg med spröjs och regnrännilar; utsikten bakom tonas lite mot glasets färg."""
    view = outside(w, hh, seed, horizon)
    # glaset: lätt kall ton och reflex
    p = view.load()
    for y in range(hh):
        for x in range(w):
            r, g, b, a = p[x, y]
            m = mix((r, g, b, 255), '#d8f0f2', 0.26)
            q = (x + y) % 88
            if q < 9 or 13 < q < 17:           # breda glansband i glaset
                m = mix(m, '#fffaf0', 0.22)
            p[x, y] = m
    # regnrännilar på glaset
    rnd = random.Random(seed + 1)
    for _ in range(int(w / 5)):
        x = rnd.randint(0, w - 1); y = rnd.randint(0, hh - 10)
        L = rnd.randint(6, 30)
        for k in range(L):
            xx = x + int(1.2 * math.sin((y + k) * 0.25 + x))
            tint(view, xx, y + k, 'n2', 0.35)
        tint(view, x, y + L, 'w1', 0.7)
        tint(view, x + 1, y + L, 'n3', 0.4)
    for _ in range(int(w * hh / 120)):
        x = rnd.randint(0, w - 1); y = rnd.randint(0, hh - 1)
        tint(view, x, y, 'n2', 0.45)
    im.alpha_composite(view, (x0, y0))
    # spröjs (vitmålat järn)
    cw = w / float(cols)
    for i in range(cols + 1):
        x = int(x0 + i * cw)
        vl(im, x - 1, y0, y0 + hh - 1, '#fffdf4'); vl(im, x, y0, y0 + hh - 1, '#f0ece4'); vl(im, x + 1, y0, y0 + hh - 1, '#c4d0dc')
        vl(im, x + 2, y0, y0 + hh - 1, 'n5')
    rh = hh / float(rows)
    for j in range(1, rows):
        y = int(y0 + j * rh)
        hl(im, x0, x0 + w - 1, y - 1, '#fffdf4'); hl(im, x0, x0 + w - 1, y, '#f0ece4'); hl(im, x0, x0 + w - 1, y + 1, '#c4d0dc')
        hl(im, x0, x0 + w - 1, y + 2, 'n5')
        for i in range(cols + 1):
            x = int(x0 + i * cw)
            px(im, x, y, 'n1'); px(im, x + 1, y + 1, 'n3')


def floor_planks(im, y0, y1, dark=0.0, warm=None, missing=()):
    """Trägolv i perspektiv (vågräta plankor, bredare nedåt): ljus överkant, lugn yta, mörk fog."""
    y, k, hh = y0, 0, 3
    T3 = ('#d9a062', '#c68a50', '#bb7f48', '#8f5836')
    while y < y1:
        seg = 26 + k * 7
        off = (k * 17) % seg
        for j in range(hh):
            yy = y + j
            if yy >= y1:
                break
            for x in range(W):
                u = (x + off) % seg
                n = (x + off) // seg
                bas = T3[1] if (n + k) % 3 else T3[2]
                c = T3[0] if j == 0 else T3[3] if j == hh - 1 else bas
                if u == 0 and j < hh - 1:
                    c = T3[3]
                elif hh > 5 and j in (hh // 3, 2 * hh // 3) and 6 < u < seg - 8 and (u // 9 + n + j) % 3 == 0:
                    c = T3[2] if bas == T3[1] else '#a96f40'
                elif hh > 5 and j == 2 and u in (3, seg - 3):
                    c = '#7a4a34'
                if k in missing and 40 < x < 110:
                    c = 'ink2' if j < hh - 1 else 'e6'
                px(im, x, yy, c)
        y += hh; k += 1; hh = min(12, hh + 1)
    for yy in range(y0, y1):                 # skugga mot väggarna i två steg
        for xx in range(W):
            d = abs(xx - W / 2.0) / (W / 2.0)
            if d > 0.94 or yy < y0 + 2:
                tint(im, xx, yy, '#3a1c38', 0.24)
            elif d > 0.86:
                tint(im, xx, yy, '#3a1c38', 0.12)
            if dark:
                tint(im, xx, yy, '#3a1c38', dark * 0.5)
    if warm:                                 # solfläckar från glaset
        for (cx, cw) in ((70, 30), (150, 34), (222, 26)):
            for yy in range(y0 + 6, min(y1, y0 + 62)):
                sk = (yy - y0) * 0.5
                for xx in range(int(cx - sk - cw / 2), int(cx - sk + cw / 2)):
                    if 0 <= xx < W and (xx + int(sk)) % 16 > 1:
                        tint(im, xx, yy, '#fff0b8', 0.2)


def lamp_glow(im, cx, cy, r, amt=0.3, c='o2'):
    for yy in range(int(cy - r), int(cy + r)):
        for xx in range(int(cx - r * 1.4), int(cx + r * 1.4)):
            d = math.hypot((xx - cx) / 1.4, yy - cy) / r
            if d < 1:
                tint(im, xx, yy, c, amt * (1 - d) ** 1.6)


def hanging_lamp(im, cx, y_top, y_lamp, lit=True):
    lay = layer(im)
    vl(lay, cx, y_top, y_lamp - 1, 'ink2')
    grid(lay, cx - 5, y_lamp, ['...cCc....', '..cCCcc...', '.cCCCCcc..', 'cccccccccc', '.oOOOOOo..'][:5],
         {'c': 'cu3', 'C': 'cu2', 'o': 'o2' if lit else 's4', 'O': 'o1' if lit else 's3'})
    px(lay, cx - 3, y_lamp + 1, 'cu1')
    outline(lay, 'ink')
    im.alpha_composite(lay)
    if lit:
        lamp_glow(im, cx, y_lamp + 5, 46, 0.32)
        lamp_glow(im, cx, y_lamp + 5, 14, 0.4, 'o1')


def shelf(im, x, y, w):
    lay = layer(im)
    hl(lay, x, x + w - 1, y, 'e2'); hl(lay, x, x + w - 1, y + 1, 'e4')
    for bx in (x + 2, x + w - 4):
        grid(lay, bx, y + 2, ['ee', '.e'], {'e': 'e5'})
    rnd = random.Random(x)
    xx = x + 1
    while xx < x + w - 5:
        k = rnd.random()
        if k < 0.45:
            # kruka med planta
            grid(lay, xx, y - 4, ['tTtt', '.tt.', '.tt.'], {'t': 't3', 'T': 't2'})
            for j in range(rnd.randint(2, 4)):
                px(lay, xx + 1 + (j % 2), y - 5 - j, 'g3' if j % 2 else 'g4')
            px(lay, xx + 2, y - 8, rnd.choice(['p2', 'y2', 'r2', 'g2']))
            xx += 6
        elif k < 0.7:
            # liten vattenkanna
            grid(lay, xx, y - 5, ['.ss...', 'sSSs.s', 'sSss.s', 'ssssss', 'ssss..'], {'s': 'v3', 'S': 'v2'})
            xx += 8
        else:
            # fröburkar
            for i in range(3):
                rect(lay, xx + i * 3, y - 4, 2, 4, rnd.choice(['y3', 'n4', 'r3', 'e2']))
                px(lay, xx + i * 3, y - 4, 's1')
            xx += 10
    outline(lay, 'ink')
    im.alpha_composite(lay)


def stove(im, x, by):
    """Liten gjutjärnskamin med glöd och rökrör upp."""
    lay = layer(im)
    rect(lay, x + 6, 0, 4, by - 30, 'ink')
    vl(lay, x + 7, 0, by - 31, 's5'); vl(lay, x + 6, 0, by - 31, 's4')
    for yy in range(8, by - 30, 14):
        hl(lay, x + 5, x + 10, yy, 's4')
    grid(lay, x, by - 30, [
        '..aaaaaaaaaa....',
        '.abbbbbbbbbba...',
        'abbbbbbbbbbbba..',
        'acccccccccccca..',
        'accaaaaaaaacca..',
        'acaffffffffaca..',
        'acafyyyyyyfaca..',
        'acafyOOOOyfaca..',
        'acafyOooOyfaca..',
        'acafyyyyyyfaca..',
        'acaffffffffaca..',
        'accaaaaaaaacca..',
        'acccccccccccca..',
        'abbbbbbbbbbbba..',
        '.acccccccccca...',
        '.a.a......a.a...',
        '.a.a......a.a...'], {'a': 'ink', 'b': 's4', 'c': 's5', 'f': 'r4', 'y': 'o3', 'O': 'o1', 'o': 'o2'})
    for yy in range(by - 30 + 17, by):
        pass
    px(lay, x + 3, by - 28, 's3')
    # vattenkanna bredvid
    grid(lay, x - 14, by - 9, ['...yy.....', '..yYYy...y', '.yYyyyy.y.', '.yyyyyyyy.', '.yyyyyy...', '.y5555y...', '..5555....'],
         {'y': 'cu3', 'Y': 'cu1', '5': 'cu4'})
    outline(lay, 'ink')
    im.alpha_composite(lay)
    # glöd från luckan
    lamp_glow(im, x + 7, by - 20, 24, 0.28, 'o3')


def sack(im, x, by):
    lay = layer(im)
    grid(lay, x, by - 12, ['...ee...', '..eEEe..', '.eEEEEe.', 'eEEEEeee', 'eEEeeeee', 'eEEeeeee', 'eEeeeeee',
                           'eEeeeeee', 'eEeeee5e', 'eeeee55e', '.ee555e.', '..eeee..'],
         {'e': 'e2', 'E': 'e1', '5': 'e3'})
    px(lay, x + 3, by - 7, 'g3'); px(lay, x + 4, by - 6, 'g4')
    outline(lay, 'inkwarm')
    im.alpha_composite(lay)


def iron_column(im, x, y0, y1):
    lay = layer(im)
    for y in range(y0, y1):
        px(lay, x, y, 'n3'); px(lay, x + 1, y, 'n2'); px(lay, x + 2, y, 'n4'); px(lay, x + 3, y, 'n5')
    for y in range(y0 + 10, y1, 24):
        hl(lay, x - 1, x + 4, y, 'n3')
    outline(lay, 'ink')
    im.alpha_composite(lay)


def gh_room():
    H = 210
    im = new(W, H, col('n7'))
    # glasväggen (baksidan) y 0–118
    glass_wall(im, 0, 0, W, 118, 5, 56, cols=6, rows=3)
    # takbjälke överst
    for x in range(W):
        px(im, x, 0, 'ink'); px(im, x, 1, 'n2'); px(im, x, 2, 'n4'); px(im, x, 3, 'ink')
    # bröstning av trä y 118–132
    for y in range(118, 132):
        for x in range(W):
            c = '#6fb98f' if x % 11 not in (0, 1) else '#4f9a7c' if x % 11 == 0 else '#8fd0a6'
            if y == 118:
                c = '#fffdf4'
            elif y == 119:
                c = '#e4dccb'
            elif y == 120:
                c = '#3f8570'
            elif y == 131:
                c = '#2f5f58'
            px(im, x, y, c)
    hl(im, 0, W - 1, 117, 'ink')
    floor_planks(im, 132, H, 0.12, warm=(132, 150, 120))
    # murgröna uppför spröjsen
    vin = layer(im)
    rv = random.Random(12)
    for (vx, vt) in ((44, 60), (88, 86), (176, 78), (220, 50)):
        for y in range(118, vt, -1):
            x = vx + int(round(1.6 * math.sin(y * 0.35 + vx)))
            px(vin, x, y, 'g5')
            if y % 3 == 0:
                sd = 1 if (y // 3) % 2 else -1
                px(vin, x + sd, y, 'g3'); px(vin, x + 2 * sd, y, 'g4'); px(vin, x + sd, y - 1, 'g2')
            if rv.random() < 0.09:
                px(vin, x - 1, y, 'p2'); px(vin, x, y, 'p1')
    outline(vin, 'inkgreen'); im.alpha_composite(vin)
    # sidokolonner
    iron_column(im, 2, 4, 132)
    iron_column(im, W - 6, 4, 132)
    # hylla till vänster (utanför lådornas plats), kamin till höger
    shelf(im, 6, 74, 34)
    shelf(im, 6, 100, 30)
    stove(im, 232, 140)
    sack(im, 12, 132)
    # små saker på golvet vid sidorna
    lay = layer(im)
    grid(lay, 8, 196, ['..gg..', '.gGGg.', 'gGgGgg', '.tTtt.', '.tttt.', '..tt..'], {'g': 'g4', 'G': 'g3', 't': 't3', 'T': 't2'})
    grid(lay, 244, 198, ['.vvvv.', 'vVvvvv', 'vvvvvv', '.vvvv.'], {'v': 'v3', 'V': 'v1'})
    outline(lay, 'ink')
    im.alpha_composite(lay)
    # hängande krukor från takbjälken
    lay = layer(im)
    for (cx, L) in ((44, 20), (220, 16), (96, 10), (170, 12)):
        line(lay, cx, 4, cx - 3, 4 + L, 's4'); line(lay, cx, 4, cx + 3, 4 + L, 's4')
        ball(lay, cx, 3 + L, 5, 2.6, ['g2', 'g3', 'g4', 'g5'])
        grid(lay, cx - 4, 4 + L, ['TTTTTTTTT', '.ttttt55.', '..ttt55..', '...555...'], {'T': 't2', 't': 't3', '5': 't5'})
        for (dx, n) in ((-4, 9 + L // 3), (4, 6 + L // 4), (-1, 4)):
            for k in range(n):
                xx = cx + dx + (1 if (k // 3) % 2 else 0); yy = 4 + L + 2 + k
                px(lay, xx, yy, 'g4' if k % 3 else 'g3')
                if k % 3 == 1:
                    px(lay, xx + (1 if dx > 0 else -1), yy, 'g3')
        px(lay, cx - 3, 1 + L, 'p2'); px(lay, cx + 2, L, 'p1'); px(lay, cx + 4, 2 + L, 'y2')
    outline(lay, 'ink')
    im.alpha_composite(lay)
    # lampan
    hanging_lamp(im, 132, 4, 26)
    # mjuka skuggor där lådorna står
    for (x, y) in FLOOR1:
        for yy in range(y - 2, y + 3):
            for xx in range(x - 18, x + 19):
                d = ((xx - x) / 18.0) ** 2 + ((yy - y) / 3.0) ** 2
                if d < 1:
                    tint(im, xx, yy, '#3a1c38', 0.26 * (1 - d))
    return opaque(im)


def gallery_base(locked):
    H = 130
    im = new(W, H, col('n7'))
    # snedtak av glas (takfönster) y 0–46, regnig himmel
    sky = new(W, 48)
    dgrad(sky, 0, 0, W, 48, smooth_ramp(['#6fb6e4', '#a0cce4', '#bce4ee'], 6), sharp=0.3)
    rnd = random.Random(7)
    for _ in range(90):
        x = rnd.randint(0, W); y = rnd.randint(0, 46)
        for k in range(4):
            tint(sky, x - k // 3, y + k, 'n3', 0.4)
    for _ in range(70):
        tint(sky, rnd.randint(0, W - 1), rnd.randint(0, 47), 'n2', 0.5)
    im.alpha_composite(sky, (0, 0))
    for x in range(0, W + 1, 22):
        # takspröjs (snett, perspektiv)
        line(im, x, 0, x + (x - W / 2.0) * 0.12, 46, 'n2')
        line(im, x + 1, 0, x + 1 + (x - W / 2.0) * 0.12, 46, 'n4')
    hl(im, 0, W - 1, 15, 'n3'); hl(im, 0, W - 1, 16, 'n5')
    hl(im, 0, W - 1, 31, 'n3'); hl(im, 0, W - 1, 32, 'n5')
    # takfot / balk
    for x in range(W):
        px(im, x, 46, 'ink'); px(im, x, 47, 'n3'); px(im, x, 48, 'n5'); px(im, x, 49, 'ink')
        if x % 16 == 4:
            px(im, x, 48, 'n2')
    # bakre glasvägg y 50–102 med utsikt
    glass_wall(im, 0, 50, W, 54, 9, 8, cols=8, rows=1)
    hl(im, 0, W - 1, 103, 'ink')
    # galleriets golv y 104–112 + järnbalk y 112–121
    floor_planks(im, 104, 112, 0.1 if not locked else 0.3, missing=(1,) if locked else ())
    for x in range(W):
        px(im, x, 112, 'ink'); px(im, x, 113, 's3'); px(im, x, 114, 's4')
        px(im, x, 115, 's4'); px(im, x, 116, 's5'); px(im, x, 117, 'ink')
        if x % 12 == 6:
            px(im, x, 114, 's2'); px(im, x, 115, 's5')
    # järnräckets spetsfris under balken
    for x in range(0, W, 6):
        grid(im, x, 118, ['iSi.', '.i..', '.i..', '.v..'] if not locked else ['....'], {'i': 'ink', 'S': 's3', 'v': 'ink'})
    for x in range(W):
        if 118 <= 130:
            pass
    # nedanför: mörkt (bottenvåningens tak)
    for y in range(118, H):
        for x in range(W):
            if get(im, x, y) == col('n7'):
                px(im, x, y, col('#86c6ea'))
    for x in range(0, W, 6):
        if not locked:
            grid(im, x, 118, ['.S..', '.i..', 'iii.'], {'i': 's5', 'S': 's3'})
    # räcken vid sidorna (trappan upp)
    lay = layer(im)
    for side in (0, 1):
        xa = 4 if side == 0 else W - 26
        hl(lay, xa, xa + 22, 88, 's3'); hl(lay, xa, xa + 22, 89, 's5')
        for xx in range(xa, xa + 23, 4):
            vl(lay, xx, 90, 103, 's4')
            px(lay, xx, 96, 's2')
    if not locked:
        outline(lay, 'ink')
        im.alpha_composite(lay)
    return im


def gh_floor2():
    im = gallery_base(False)
    for cx in (66, 132, 198):
        hanging_lamp(im, cx, 50, 60)
    # klätterväxt längs spröjsen
    rnd = random.Random(4)

    lay = layer(im)
    for x0 in (22, 242):
        for y in range(52, 102):
            if rnd.random() < 0.7:
                px(lay, x0 + int(2 * math.sin(y * 0.4)), y, rnd.choice(['g3', 'g4', 'g4', 'g2']))
            if rnd.random() < 0.12:
                px(lay, x0 + int(2 * math.sin(y * 0.4)) + 1, y, rnd.choice(['p2', 'y2']))
    im.alpha_composite(lay)
    for (x, y) in FLOOR2:
        for yy in range(y - 2, y + 2):
            for xx in range(x - 16, x + 17):
                d = ((xx - x) / 16.0) ** 2 + ((yy - y) / 2.5) ** 2
                if d < 1:
                    tint(im, xx, yy, '#3a1c38', 0.26 * (1 - d))
    return opaque(im)


def gh_floor2_locked():
    im = gallery_base(True)
    # dämpat, inget lampljus; dammskynken, stege, hink, lösa brädor
    p = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = p[x, y]
            m = mix((r, g, b, 255), 'n4', 0.12)
            p[x, y] = m
    lay = layer(im)
    # dammskynken över två högar
    for (cx, w, hh) in ((70, 34, 18), (176, 40, 22)):
        for y in range(104 - hh, 104):
            t = (y - (104 - hh)) / float(hh)
            half = w / 2.0 * (0.45 + 0.55 * math.sin(min(1, t * 1.2) * math.pi / 2))
            for x in range(int(cx - half), int(cx + half) + 1):
                u = (x - cx) / max(1.0, half)
                c = 's2' if u < -0.35 else ('s3' if u < 0.3 else 's4')
                # veck
                fold = math.sin((x - cx) * 0.55 + t * 2.0)
                if fold > 0.82 and t > 0.25:
                    c = 's4' if c != 's4' else 's5'
                if y == 103:
                    c = 's4'
                px(lay, x, y, c)
        px(lay, cx - 3, 104 - hh, 's1')
    # stege lutad mot glaset
    for k in range(0, 50):
        x = 228 - k * 0.18; y = 103 - k
        px(lay, x, y, 'e3'); px(lay, x + 9, y, 'e4')
        if k % 7 == 3:
            hl(lay, x, x + 9, y, 'e2')
    # hink
    grid(lay, 118, 94, ['.ssssss.', 's......s', 'sSSSSSSs', '.sSsssss', '.sSssss.', '.sssss5.', '..s555..', '..5555..'],
         {'s': 's3', 'S': 's1', '5': 's4'})
    # lösa brädor i en hög
    for k in range(3):
        hl(lay, 20 + k * 2, 52 + k, 101 - k * 2, 'e2'); hl(lay, 20 + k * 2, 52 + k, 102 - k * 2, 'e4')
    outline(lay, 'ink')
    im.alpha_composite(lay)
    # en ensam lampa utan ljus
    hanging_lamp(im, 132, 50, 60, lit=False)
    # svagt kallt ljus från takfönstret
    lamp_glow(im, 132, 20, 70, 0.12, 'n3')
    return opaque(im)


def plot():
    im = new(32, 18)
    lay = layer(im)
    # jorden överst
    for y in range(1, 5):
        for x in range(1, 31):
            c = 'd3' if y > 1 else 'd2'
            if (x * 5 + y * 3) % 7 == 0:
                c = 'd2'
            if (x * 3 + y) % 11 == 0:
                c = 'd1'
            px(lay, x, y, c)
    px(lay, 6, 2, 'w3'); px(lay, 21, 3, 'w4')
    # lådans kant och plankor
    for x in range(0, 32):
        px(lay, x, 0, 'e2' if x < 20 else 'e3')
    for y in range(5, 17):
        for x in range(0, 32):
            r = (y - 5) % 4
            c = ['e2', 'e3', 'e3', 'e5'][r]
            if x < 2:
                c = 'e2' if r < 3 else 'e4'
            elif x > 29:
                c = 'e4' if r < 3 else 'e5'
            px(lay, x, y, c)
    for y in range(0, 17):
        px(lay, 0, y, 'e1' if y < 15 else 'e3'); px(lay, 1, y, 'e2'); px(lay, 30, y, 'e4'); px(lay, 31, y, 'e5')
    px(lay, 0, 0, 'e1')
    # spikar och litet kopparbeslag
    for x in (1, 30):
        px(lay, x, 7, 's2'); px(lay, x, 13, 's2')
    rect(lay, 14, 9, 4, 3, 'cu3'); px(lay, 14, 9, 'cu1'); px(lay, 17, 11, 'cu4')
    for y in range(17, 18):
        hl(lay, 1, 30, y, 'e6')
    lay = lay.crop((0, 0, 32, 18))
    # kontur innanför rutan (rutan är exakt 32×18)
    out = new(32, 18)
    out.alpha_composite(lay)
    p = out.load()
    for x in range(32):
        p[x, 17] = col('inkwarm')
    return out


def plot_fx():
    out = []
    for f in range(2):
        im = new(32, 18)
        a1 = [110, 220][f]; a2 = [50, 110][f]
        for y in range(18):
            for x in range(32):
                e = min(x, y, 31 - x, 17 - y)
                if e == 0:
                    im.putpixel((x, y), A('y1', a1))
                elif e == 1:
                    im.putpixel((x, y), A('y2', a2))
                elif e == 2 and y < 6:
                    im.putpixel((x, y), A('o1', a2 // 2))
        # gnistor i hörnen
        for (x, y) in ((0, 0), (31, 0), (0, 17), (31, 17)):
            im.putpixel((x, y), A('white', a1))
        out.append(im)
    return strip(out)


def build(reg):
    reg.add('gh_room', gh_room(), 'greenhouse')
    reg.add('gh_floor2', gh_floor2(), 'greenhouse')
    reg.add('gh_floor2_locked', gh_floor2_locked(), 'greenhouse')
    reg.add('plot', plot(), 'greenhouse')
    reg.add('plot_empty_fx', plot_fx(), 'greenhouse', 2, 2, clean=False)
    return {'greenhouse': {'floor1': FLOOR1, 'floor2': FLOOR2}}


def previews(reg):
    I = reg.images
    pl = I['plot']; fx = I['plot_empty_fx'].crop((0, 0, 32, 18))
    for name, pts in (('gh_room', FLOOR1), ('gh_floor2', FLOOR2), ('gh_floor2_locked', [])):
        z = I[name].copy()
        for i, (x, y) in enumerate(pts):
            z.alpha_composite(pl, (x - 16, y - 18))
            if i % 3 == 2:
                z.alpha_composite(fx, (x - 16, y - 18))
        save_prev('a_' + name, z, 3)
    preview('a_gh_parts', [I['plot']] + frames_of(I['plot_empty_fx'], 32), scale=8, cols=3, bg='#4d3320')
    gif('a_plot_empty_fx', [Image.alpha_composite(I['plot'].copy(), f) for f in frames_of(I['plot_empty_fx'], 32)], 6, 400)
