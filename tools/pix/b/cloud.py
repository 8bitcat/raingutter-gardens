# -*- coding: utf-8 -*-
"""B2: regnmolnet (delar som kaklas), molnets ansikte, den gyllene vattenkannan och dess glitter."""
import math
from lib import *

CW, CH = 16, 20


# ------------------------------------------------------------------ molnet
def _mid_top(x, puff):
    u = (((x % 16) + 0.5) - 8) / 8.0
    r = 5.6 if puff else 5.0
    return (7.0 + (0 if not puff else -0.6)) - r * math.sqrt(max(0.0, 1 - u * u))


def _bottom(x, puff):
    return 17.0 + (0.6 if puff else 0)


def inside(piece, x, y, puff):
    """Molnets form i styckets egna koordinater (x får gå utanför 0..15: där fortsätter mitten)."""
    yc = y + 0.5
    if piece == 'l' and x < 8:
        cx, cy, rx, ry = 8.5, 11.4, 8.6 + (0.4 if puff else 0), 9.0 + (0.6 if puff else 0)
        if ((x + 0.5 - cx) / rx) ** 2 + ((yc - cy) / ry) ** 2 > 1:
            return False
        return yc >= _mid_top(x, puff) - 0.01 or x < 8 and yc > cy - ry and yc <= _bottom(x, puff) + 0.6
    if piece == 'r' and x > 7:
        cx, cy, rx, ry = 7.5, 11.4, 8.6 + (0.4 if puff else 0), 9.0 + (0.6 if puff else 0)
        if ((x + 0.5 - cx) / rx) ** 2 + ((yc - cy) / ry) ** 2 > 1:
            return False
        return yc <= _bottom(x, puff) + 0.6
    if x < 0 and piece == 'l':
        return False
    if x > 15 and piece == 'r':
        return False
    return _mid_top(x, puff) <= yc <= _bottom(x, puff) + 0.6


def cloud_piece(piece, puff):
    im = new(CW, CH)
    for y in range(CH):
        for x in range(CW):
            if not inside(piece, x, y, puff):
                continue
            ins = lambda dx, dy: inside(piece, x + dx, y + dy, puff)
            bot = not ins(0, 2)
            if not ins(-1, -1) or not ins(0, -1):
                c = '#fffaf0' if not ins(-1, -1) and not ins(0, -1) else '#fff8ec'
            elif not ins(-1, -2) or not ins(0, -2) or not ins(-2, -1):
                c = '#fff8ec'
            else:
                c = '#f0ece4'
            if not ins(0, 1):
                c = '#8cb0c0'
            elif bot:
                c = '#c4d4dc'
            elif not ins(0, 3) and c == '#f0ece4':
                c = '#c4d4dc' if (x + y) % 2 == 0 else '#f0ece4'
            elif not ins(0, 4) and c == '#f0ece4' and (x % 4 == 0 and y % 2 == 0):
                c = '#c4d4dc'
            # högerkantens skugga
            if c == '#f0ece4' and (not ins(1, 0) or not ins(2, 0)) and piece == 'r':
                c = '#c4d4dc'
            px(im, x, y, c)
    # kontur bara mot genomskinligt (inte mot grannstycket)
    src = im.copy(); a = src.load(); o = im.load()
    for y in range(CH):
        for x in range(CW):
            if a[x, y][3]:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                xx, yy = x + dx, y + dy
                if 0 <= xx < CW and 0 <= yy < CH:
                    on = a[xx, yy][3] != 0
                else:
                    on = inside(piece, xx, yy, puff)
                if on:
                    o[x, y] = col('ink')
                    break
    return im


# ------------------------------------------------------------------ ansiktet
def cloud_face(mood):
    im = new(16, 12)
    E = 'ink2'
    if mood == 'sleepy':
        pts(im, [(3, 4), (4, 5), (5, 5), (6, 4)], E)
        pts(im, [(9, 4), (10, 5), (11, 5), (12, 4)], E)
        pts(im, [(7, 8), (8, 8), (7, 9), (8, 9)], E)
        pts(im, [(2, 6), (13, 6)], 'p2')
    elif mood == 'puff':
        # kinderna fulla av luft, ögonen hårt ihopknipna, munnen blåser
        for cx in (3, 12):
            pts(im, [(cx - 1, 9), (cx, 9), (cx + 1, 9), (cx - 2, 8), (cx + 2, 8)], 'n4')
            pts(im, [(cx - 1, 6), (cx, 6)], 'n1')
            pts(im, [(cx - 1, 8), (cx, 8), (cx + 1, 8)], 'p2')
        pts(im, [(4, 3), (5, 4), (4, 5)], E)       # >
        pts(im, [(11, 3), (10, 4), (11, 5)], E)    # <
        pts(im, [(7, 7), (8, 7), (6, 8), (9, 8), (7, 9), (8, 9)], E)   # rund mun som blåser
        pts(im, [(7, 8), (8, 8)], 'n6')
    elif mood == 'happy':
        for x in (4, 11):
            pts(im, [(x - 1, 5), (x, 4), (x + 1, 5)], E)
        pts(im, [(6, 7), (7, 7), (8, 7), (9, 7), (6, 8), (9, 8), (7, 9), (8, 9)], E)
        pts(im, [(7, 8), (8, 8)], 'r3')
        pts(im, [(2, 7), (3, 7), (12, 7), (13, 7)], 'p2')
    elif mood == 'sad':
        pts(im, [(4, 5), (4, 6), (11, 5), (11, 6)], E)
        pts(im, [(3, 4), (4, 3), (12, 4), (11, 3)], 'n6')
        pts(im, [(6, 9), (7, 8), (8, 8), (9, 9)], E)
        px(im, 12, 7, 'w2'); px(im, 12, 8, 'w3'); px(im, 12, 9, 'w3')
    return im


# ------------------------------------------------------------------ kannan
def can(level):
    """Den gyllene vattenkannan. level 0 tom, 1-3 fylls, 4 full och glänsande.
    Öppningen: x 1-14, y 6-7 (kanten x 1 och 14, insidan x 2-13)."""
    im = new(16, 16)
    K = 'inkwarm'
    for x in range(1, 15):
        px(im, x, 5, K)
    for y in (6, 7):
        px(im, 0, y, K); px(im, 15, y, K)
        px(im, 1, y, 'y2' if y == 6 else 'y1'); px(im, 14, y, 'y4')
        for x in range(2, 14):
            px(im, x, y, 'y6' if y == 6 else 'y5')
    lip = ['y1'] * 4 + ['y2'] * 7 + ['y3', 'y3', 'y4']
    px(im, 0, 8, K); px(im, 15, 8, K)
    for i, c in enumerate(lip):
        px(im, 1 + i, 8, c)
    for y in range(9, 15):
        px(im, 1, y, K); px(im, 12, y, K)
        for x in range(2, 12):
            if y == 9:
                c = 'y3' if x == 2 else 'y4'
            elif y == 14:
                c = 'y4' if x < 11 else 'y5'
            else:
                c = 'y2' if x == 2 else 'y1' if (x == 3 and y <= 11) else 'y3'
                if x == 10:
                    c = 'y4'
                if x == 11:
                    c = 'y5'
            px(im, x, y, c)
    for x in range(2, 12):
        px(im, x, 15, K)
    px(im, 13, 9, K); px(im, 13, 8, 'y4'); px(im, 14, 8, 'y5')
    # bärhandtag i en båge över öppningen (vattnet faller igenom)
    for x in range(2, 14):
        u = (x - 7.5) / 5.5
        y = int(round(1.6 + 3.4 * u * u))
        if y <= 4:
            px(im, x, y, 'y3' if x > 4 else 'y2')
            px(im, x, y - 1, K)
            if (x < 5 or x > 10):
                px(im, x, y + 1, K) if y + 1 < 5 else None
    # tre stjärnor i en båge
    for (sx, sy) in ((4, 11), (7, 10), (10, 11)):
        pts(im, [(sx - 1, sy), (sx + 1, sy), (sx, sy - 1), (sx, sy + 1)], 'y1' if level < 4 else 'o1')
        px(im, sx, sy, 'white' if level == 4 else 'y1')
        px(im, sx + 1, sy + 1, 'y4')
    # pipen: ett rör snett upp åt höger
    for (x, y, c) in ((12, 13, 'y4'), (12, 12, 'y3'), (13, 12, 'y4'), (13, 11, 'y2'), (14, 11, 'y4'), (14, 10, 'y2'),
                      (15, 10, 'y3'), (15, 9, 'y1'), (15, 11, 'y4')):
        px(im, x, y, c)
    pts(im, [(12, 11), (13, 10), (14, 9), (15, 8), (13, 13), (14, 12), (15, 12), (12, 14)], K)
    if level >= 1:
        y0, x0, x1 = {1: (7, 5, 10), 2: (7, 2, 13), 3: (6, 4, 13), 4: (6, 2, 13)}[level]
        for y in range(y0, 8):
            for x in range(x0 if y == y0 else 2, (x1 if y == y0 else 13) + 1):
                if level == 1 and y == 7 and not (5 <= x <= 10):
                    continue
                px(im, x, y, 'w3' if y == 7 else 'w2')
        if level >= 2:
            px(im, 13, 7, 'w4')
        if level >= 3:
            pts(im, [(5, 6), (6, 6)], 'w1')
        if level == 4:
            pts(im, [(10, 6), (3, 7)], 'w1')
            pts(im, [(2, 10), (3, 10), (2, 11)], 'white')
    return im


def can_shine(k):
    """Halvgenomskinligt glitter runt den fulla kannan, 4 rutor."""
    im = new(16, 16)
    spots = [((2, 3), (13, 2), (8, 1)), ((1, 6), (14, 4), (6, 2)), ((3, 2), (12, 1), (9, 3)), ((0, 4), (15, 6), (5, 1))][k]
    for i, (x, y) in enumerate(spots):
        big = (i + k) % 2 == 0
        px(im, x, y, (255, 255, 255, 255))
        glow = (255, 241, 194, 150)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            px(im, x + dx, y + dy, glow if not big else (249, 220, 122, 220))
        if big:
            for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2)):
                px(im, x + dx, y + dy, (255, 243, 184, 110))
    # svagt varmt sken längs kannans kant
    for x in range(1, 15):
        if (x + k) % 3 == 0:
            px(im, x, 4, (255, 243, 184, 90))
    return im


def build(put):
    pieces = {}
    for p in 'lmr':
        fr = [cloud_piece(p, 0), cloud_piece(p, 1)]
        pieces[p] = fr
        put('cloud_' + p, 'plants/cloud_%s.png' % p, fr, fps=4)
    faces = [cloud_face(m) for m in ('sleepy', 'puff', 'happy', 'sad')]
    put('cloud_face', 'plants/cloud_face.png', faces, fps=4,
        anims={'sleepy': [0, 1, 1], 'rain': [1, 1, 1], 'happy': [2, 1, 1], 'sad': [3, 1, 1]})
    cans = [can(i) for i in range(5)]
    put('can', 'plants/can.png', cans, fps=6, anims={'empty': [0, 1, 1], 'fill': [1, 3, 1], 'full': [4, 1, 1]})
    sh = [can_shine(k) for k in range(4)]
    put('can_shine', 'plants/can_shine.png', sh, fps=8, alpha_ok=True)
    # provbild: moln med 2, 3 och 5 delar, med ansikten, i båda rutorna
    rows = []
    for puff in (0, 1):
        for n, fi in ((2, 0), (3, 1), (5, 2)):
            w = 16 * n
            im = new(16 * 5, 20)
            parts = ['l'] + ['m'] * (n - 2) + ['r']
            for i, p in enumerate(parts):
                blit(im, pieces[p][puff], i * 16, 0)
            fx = (w - 16) // 2
            blit(im, faces[(fi + puff * 2) % 4], fx, 5)
            rows.append(im)
    strip_preview('b_cloud', rows, scale=5, perrow=3)
    gif('b_cloud_puff', [rows[1], rows[4]], scale=5, fps=3)
    shine = []
    for k in range(4):
        b = new(16, 16); b.alpha_composite(cans[4]); b.alpha_composite(sh[k]); shine.append(b)
    strip_preview('b_can', cans + shine + faces, scale=8, perrow=9)
    gif('b_can_shine', shine, scale=8, fps=8)
