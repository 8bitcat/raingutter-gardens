# -*- coding: utf-8 -*-
"""B3: Wren, ung takrörmokare i gul regnrock med huva, röda stövlar, rödbrunt hår, fräknar och en
kopparskiftnyckel i bältet. Rutor 24x32 (fotpunkt nederkant mitten, x 12, y 31) + porträtt 40x40.

Figuren byggs av delar (ben, rock, armar, huvud) så att animationerna håller ihop.
"""
import math
from lib import *

FW, FH = 24, 32


# ------------------------------------------------------------------ huvudet
HOOD = dict(cx=11.0, cy=7.6, rx=7.0, ry=6.6)
FACE = dict(cx=13.0, cy=9.7, rx=4.25, ry=4.2)


def _in(x, y, d, grow=0.0):
    return ((x + 0.5 - d['cx']) / (d['rx'] + grow)) ** 2 + ((y + 0.5 - d['cy']) / (d['ry'] + grow)) ** 2 <= 1.0


def head(mood='smile', blink=False, look=0, wet=0):
    """Huva + ansikte i en egen 24x32-bild (på idle-läget)."""
    hood = new(FW, FH)
    for y in range(FH):
        for x in range(FW):
            if not _in(x, y, HOOD):
                continue
            if _in(x, y, FACE):
                continue
            rim = _in(x, y, FACE, 1.35)
            # ljus uppifrån vänster
            nx = (x + 0.5 - HOOD['cx']) / HOOD['rx']; ny = (y + 0.5 - HOOD['cy']) / HOOD['ry']
            s = nx * 0.7 + ny * 0.7
            if rim:
                c = 'y2' if (y + 0.5) < FACE['cy'] - 1 or x < FACE['cx'] - 2 else 'y3'
                if (y + 0.5) > FACE['cy'] + 2.2:
                    c = 'y3'
            else:
                c = 'y1' if s < -0.62 else 'y2' if s < -0.25 else 'y3' if s < 0.45 else 'y4'
                if not _in(x + 1, y + 1, HOOD) and s > 0.2:
                    c = 'y5'
            px(hood, x, y, c)
    # söm längs huvans ovansida
    for (x, y) in ((8, 3), (7, 4), (6, 5), (6, 6)):
        px(hood, x, y, 'y4')
    face = new(FW, FH)
    for y in range(FH):
        for x in range(FW):
            if _in(x, y, FACE):
                c = 'k1'
                if not _in(x + 1, y, FACE) or not _in(x, y + 1, FACE):
                    c = 'k2'
                px(face, x, y, c)
    # skugga från huvan och luggen
    hair = {
        (9, 6): 'h2', (10, 6): 'h1', (11, 6): 'h1', (12, 6): 'h1', (13, 6): 'h1', (14, 6): 'h2', (15, 6): 'h1', (16, 6): 'h2',
        (9, 7): 'h2', (10, 7): 'h1', (11, 7): 'h2', (12, 7): 'k2', (13, 7): 'h2', (14, 7): 'h1', (15, 7): 'k2', (16, 7): 'h2',
        (10, 8): 'h2', (14, 8): 'h2', (9, 8): 'h3',
        # testar som sticker ut under huvan
        (8, 8): 'h1', (8, 9): 'h2', (7, 9): 'h1', (8, 10): 'h2', (17, 6): 'h1', (17, 7): 'h2', (18, 6): 'h2',
        (12, 5): 'h1', (13, 5): 'h2',
    }
    for (x, y), c in hair.items():
        px(face, x, y, c)
    # ögon, kinder, fräknar, mun
    ex = (12 + look, 15 + look)
    E = 'ink2'
    if blink or mood == 'joy':
        if mood == 'joy':
            for x in ex:
                pts(face, [(x - 1, 10), (x, 9), (x + 1, 10)], E)
        else:
            for x in ex:
                pts(face, [(x, 10), (x + 1, 10)], 'inkwarm')
    elif mood == 'wow':
        for x in ex:
            pts(face, [(x, 8), (x, 9), (x, 10)], E)
    else:
        for x in ex:
            pts(face, [(x, 9), (x, 10)], E)
    pts(face, [(11, 11), (16, 11)], 'r1')
    pts(face, [(10, 11), (17, 10)], 'k3')            # fräknar
    if mood in ('smile',):
        pts(face, [(13, 12), (14, 12)], 'inkwarm')
    elif mood in ('joy', 'open'):
        pts(face, [(13, 11), (14, 11), (15, 11), (13, 12), (15, 12)], 'inkwarm')
        px(face, 14, 12, 'r3')
    elif mood == 'wow':
        pts(face, [(14, 11), (14, 12)], 'inkwarm')
    elif mood == 'set':      # bestämd min när han vrider
        pts(face, [(13, 12), (14, 12), (15, 12)], 'inkwarm')
    out = new(FW, FH)
    out.alpha_composite(hood)
    out.alpha_composite(face)
    outline(out, 'ink')      # en sluten kontur runt huva + ansikte
    return out


# ------------------------------------------------------------------ kroppen
def coat(wrench=True):
    im = new(FW, FH)
    cx = 11.8
    for y in range(14, 25):
        hw = 4.4 + (y - 14) * 0.27
        x0, x1 = int(round(cx - hw)), int(round(cx + hw))
        for x in range(x0, x1 + 1):
            i, j = x - x0, x1 - x
            c = 'y3'
            if i == 0:
                c = 'y2'
            elif i == 1 and y < 21:
                c = 'y1' if y < 18 else 'y2'
            if j == 0:
                c = 'y5' if y > 15 else 'y4'
            elif j <= 2:
                c = 'y4'
            if y == 24:
                c = 'y4' if i > 0 else 'y3'
                if j == 0:
                    c = 'y5'
            px(im, x, y, c)
    # knäppningen (lite till höger, figuren tittar åt höger)
    for y in range(15, 25):
        px(im, 14, y, 'y4')
    for y in (16, 23):
        px(im, 15, y, 'y5')
    # krage
    pts(im, [(9, 14), (10, 15), (11, 15), (12, 15), (13, 15), (14, 14)], 'y2')
    # bälte (mörkt) med kopparspänne
    for x in range(0, FW):
        if im.getpixel((x, 20))[3]:
            px(im, x, 20, 'y5')
    pts(im, [(13, 20), (14, 20)], 'cu2'); px(im, 13, 20, 'cu1')
    out = new(FW, FH)
    lay(out, im, 'ink')
    if wrench:
        w = new(FW, FH)
        # skiftnyckeln instucken i bältet på vänster höft: käften uppe, skaftet ner
        grid(w, 6, 17, ['a.a', 'aba', '.b.', '.a.', '.b.', '.a.', '.c.'], {'a': 'cu2', 'b': 'cu3', 'c': 'cu4'})
        px(w, 6, 17, 'cu1')
        lay(out, w, 'cu6')
    return out


# ------------------------------------------------------------------ ben och stövlar
BOOT = [
    'abbc.',
    'abbc.',
    'abbbc',
    'ddddd',
]
BOOT_LEG = {'a': 'r2', 'b': 'r3', 'c': 'r4', 'd': 'r5'}
# rocken (y1–y5 byts) och stövlarna (a–d) för garderobens tre rockar
ROCKAR = [('rod', ('r1', 'r2', 'r3', 'r4', 'r5'), ('w3', 'w4', 'w5', 'n7')),
          ('bla', ('w1', 'w2', 'w3', 'w4', 'w5'), ('y2', 'y3', 'y4', 'y5')),
          ('gron', ('g1', 'g2', 'g3', 'g4', 'g5'), ('e2', 'e3', 'e4', 'e5'))]


def legs(fa=(0, 0), fb=(0, 0), hips=(10, 14), ytop=24):
    """fa/fb = (dx, lyft) för bakre/främre foten. Byxor (marinblå) + röda stövlar."""
    back = new(FW, FH); front = new(FW, FH)
    for lay_, (dx, lift), hx, dark in ((back, fa, hips[0], True), (front, fb, hips[1], False)):
        fx = hx + dx
        by = 27 - lift
        # byxben
        for y in range(ytop, by):
            t = (y - ytop) / max(1, by - ytop)
            xx = int(round(hx + (fx - hx) * t)) - 1
            px(lay_, xx, y, 'n6' if not dark else 'n7')
            px(lay_, xx + 1, y, 'n7' if not dark else 'n8')
        g = BOOT
        leg = dict(BOOT_LEG)
        if dark:
            leg.update({'a': BOOT_LEG['b'], 'b': BOOT_LEG['c'], 'c': BOOT_LEG['c']})   # bakre foten en ton mörkare
        grid(lay_, fx - 2, by, g, leg)
        px(lay_, fx - 2, by, 'r1' if not dark else 'r2')
    out = new(FW, FH)
    lay(out, back, 'ink')
    lay(out, front, 'ink')
    return out


# ------------------------------------------------------------------ armar
def arm(sh, hand, near=True, fist=False):
    """Ärm från axeln sh till handen hand (rockärm 2-3 px + hand)."""
    im = new(FW, FH)
    x0, y0 = sh; x1, y1 = hand
    n = int(max(abs(x1 - x0), abs(y1 - y0)) * 3) + 1
    for i in range(n + 1):
        t = i / n
        x = x0 + (x1 - x0) * t; y = y0 + (y1 - y0) * t
        if t > 0.86:
            continue
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if dx * dx + dy * dy > 1:
                    continue
                xx, yy = int(round(x + dx * 0.6)), int(round(y + dy * 0.6))
                c = 'y2' if dx < 0 or dy < 0 else ('y3' if near else 'y4')
                if not near:
                    c = 'y3' if dx < 0 or dy < 0 else 'y4'
                if im.getpixel((min(FW - 1, max(0, xx)), min(FH - 1, max(0, yy))))[3] == 0 or c != 'y2':
                    px(im, xx, yy, c)
    # mudd
    xc, yc = x0 + (x1 - x0) * 0.8, y0 + (y1 - y0) * 0.8
    px(im, int(round(xc)), int(round(yc)), 'y4')
    # hand
    hx, hy = int(round(x1)), int(round(y1))
    pts(im, [(hx, hy), (hx - 1, hy), (hx, hy - 1), (hx - 1, hy - 1)], 'k2')
    px(im, hx - 1, hy - 1, 'k1')
    return im


def wrench_img(hand, ang, jaw_open=True):
    """Skiftnyckel som hålls i handen, vinkel ang (grader, 0 = åt höger, -90 = uppåt)."""
    im = new(FW, FH)
    a = math.radians(ang)
    dx, dy = math.cos(a), math.sin(a)
    hx, hy = hand
    for k in range(-1, 6):
        x, y = hx + dx * k, hy + dy * k
        px(im, int(round(x)), int(round(y)), 'cu1' if k == 2 else 'cu2')
    # käften: ett U vid spetsen
    ex, ey = hx + dx * 6.5, hy + dy * 6.5
    nx, ny = -dy, dx
    for s in (-1, 1):
        for k in (0, 1):
            px(im, int(round(ex + nx * s * 1.2 + dx * k)), int(round(ey + ny * s * 1.2 + dy * k)), 'cu2' if s < 0 else 'cu3')
    px(im, int(round(ex)), int(round(ey)), 'cu3')
    px(im, int(round(hx + dx * 2)), int(round(hy + dy * 2)), 'cu1')
    return im


# ------------------------------------------------------------------ sätt ihop
SH_B = (8.5, 16.5)    # bakre axeln (vänster i bild)
SH_F = (15.8, 16.8)   # främre axeln


def compose(dy=0, mood='smile', blink=False, look=0, legs_=None, hand_b=(7, 21), hand_f=(17, 21),
            wrench_belt=True, extra_back=None, extra_front=None, head_dy=0, squash=0, back_front=False):
    out = new(FW, FH)
    body = new(FW, FH)
    if not back_front:
        body.alpha_composite(arm(SH_B, hand_b, near=False))
        outline(body, 'ink')
    tmp = new(FW, FH)
    if extra_back:
        tmp.alpha_composite(extra_back)
    tmp.alpha_composite(body)
    body = tmp
    c = coat(wrench_belt)
    if squash:
        c = shift(c, 0, squash)
    body.alpha_composite(c)
    if back_front:
        lay(body, arm(SH_B, hand_b, near=False), 'ink')
    hd = head(mood, blink, look)
    body.alpha_composite(shift(hd, 0, head_dy + squash))
    fa = arm(SH_F, hand_f, near=True)
    if extra_front:
        body.alpha_composite(extra_front)
    lay(body, fa, 'ink')
    out.alpha_composite(shift(body, 0, dy))
    lg = legs_ if legs_ is not None else legs()
    res = new(FW, FH)
    res.alpha_composite(lg)
    res.alpha_composite(out)
    return res


def drop(im, x, y, big=False):
    px(im, x, y, 'w2')
    if big:
        px(im, x, y + 1, 'w3')
        px(im, x, y - 1, 'w1')


def anim_idle():
    fr = []
    for k in range(4):
        sq = (0, 1, 1, 0)[k]
        f = compose(mood='smile', blink=(k == 3), head_dy=0, squash=sq)
        # regnet droppar från huvans framkant
        if k == 0:
            px(f, 18, 12, 'w2')
        elif k == 1:
            drop(f, 18, 13 + sq, True)
        elif k == 2:
            drop(f, 19, 17, True)
        elif k == 3:
            px(f, 19, 22, 'w2'); px(f, 18, 12, 'w1')
        fr.append(f)
    return fr


def anim_walk():
    fr = []
    for i in range(6):
        th = 2 * math.pi * i / 6
        xa = round(2.6 * math.cos(th)); xb = -xa
        la = 1 if math.sin(th) < -0.1 else 0
        lb = 1 if math.sin(th) > 0.1 else 0
        bob = -1 if abs(xa) < 2 else 0
        lg = legs((xa, la), (xb, lb), ytop=24 + bob)
        # armarna svänger mot benen
        hb = (7 + round(-xa * 0.8), 21 + bob)
        hf = (17 + round(-xb * 0.8), 21 + bob)
        f = compose(dy=bob, mood='smile', legs_=lg, hand_b=hb, hand_f=hf)
        fr.append(f)
    return fr


def anim_turn():
    fr = []
    for k, ang in enumerate((-60, -15, 30, 75)):
        hand = (18, 18)
        lean = 0
        w = wrench_img((hand[0], hand[1] - 1), ang)
        wl = new(FW, FH); lay(wl, w, 'cu6')
        f = compose(mood='set', look=1, hand_b=(16, 19), hand_f=hand, wrench_belt=False, extra_front=wl,
                    squash=(0, 1, 0, 1)[k])
        fr.append(f)
    return fr


def anim_cheer():
    fr = []
    cfg = [  # (dy, händer, ben-lyft)
        (1, ((6, 17), (18, 17)), 0),
        (-2, ((3, 8), (20, 8)), 1),
        (-3, ((3, 7), (20, 7)), 1),
        (-1, ((4, 11), (19, 11)), 0),
    ]
    for k, (dy, (hb, hf), lift) in enumerate(cfg):
        lg = legs((0, lift), (0, lift), ytop=24 + min(0, dy))
        if dy < 0:
            lg = shift(legs((0, 0), (0, 0)), 0, dy)
        f = compose(dy=max(0, dy) if dy > 0 else dy, mood='joy' if k else 'open', legs_=lg,
                    hand_b=hb, hand_f=hf, squash=1 if dy > 0 else 0, back_front=dy < 0)
        fr.append(f)
    return fr


def big_leaf(k):
    """Stort blad som paraply ovanför huvudet: en böjd lins med spetsar som hänger ner, stjälk till handen."""
    im = new(FW, FH)
    yb = (0, 1, 0, 0)[k]
    for x in range(0, 24):
        u = (x + 0.5 - 12.0) / 12.0
        top = 1.0 + 4.6 * u * u + yb
        th = 3.4 * (1 - u * u) + 0.6
        y0, y1 = int(math.floor(top)), int(math.floor(top + th))
        for y in range(y0, y1 + 1):
            c = 'g3'
            if y == y0:
                c = 'g2' if x < 15 else 'g3'
            elif y == y1:
                c = 'g5'
            elif y == y1 - 1 and x % 3 == 0:
                c = 'g4'
            px(im, x, y, c)
    # mittnerven längs bladet
    for x in range(2, 22):
        u = (x + 0.5 - 12.0) / 12.0
        px(im, x, int(math.floor(1.0 + 4.6 * u * u + yb + 1.4 * (1 - u * u))) + 0, 'g4' if x % 2 else 'g5')
    # vattenblänk
    pts(im, [(5, 2 + yb), (6, 2 + yb), (9, 1 + yb)], 'g1')
    st = new(FW, FH)
    for y in range(5 + yb, 17):
        px(st, 17, y, 'g4'); px(st, 18, y, 'g5')
    out = new(FW, FH)
    lay(out, st, 'inkgreen')
    lay(out, im, 'inkgreen')
    return out


def anim_umbrella():
    fr = []
    for k in range(4):
        lf = big_leaf(k)
        hy = 16 + (0, 1, 0, 0)[k]
        f = compose(mood='smile', look=-1 if k == 3 else 0, hand_f=(19, hy), head_dy=0, blink=(k == 2))
        f.alpha_composite(lf)
        # handen runt stjälken
        pts(f, [(17, hy), (18, hy), (17, hy - 1), (18, hy - 1)], 'k2'); px(f, 17, hy - 1, 'k1')
        pts(f, [(16, hy), (16, hy - 1), (19, hy), (19, hy - 1), (17, hy + 1), (18, hy + 1)], 'inkwarm')
        # droppar som studsar av bladkanten
        sp = [((0, 8), (23, 8)), ((0, 10), (23, 11)), ((1, 13), (22, 14)), ((0, 16), (23, 17))][k]
        for (x, y) in sp:
            px(f, x, y, 'w2')
        fr.append(f)
    return fr


# ------------------------------------------------------------------ porträtt 40x40
PHOOD = dict(cx=19.0, cy=19.0, rx=17.0, ry=16.5)
PFACE = dict(cx=22.0, cy=22.5, rx=10.5, ry=10.0)


def portrait(mood):
    im = new(40, 40)
    # axlar/rock längst ner
    rock = new(40, 40)
    for y in range(31, 40):
        hw = 13 + (y - 31) * 0.9
        for x in range(int(20 - hw), int(20 + hw) + 1):
            s = (x - 20) / hw
            c = 'y2' if s < -0.55 else 'y3' if s < 0.45 else 'y4'
            px(rock, x, y, c)
    for y in range(33, 40):
        px(rock, 26, y, 'y4')
    for y in (35, 38):
        pts(rock, [(25, y), (27, y), (26, y)], 'e4')
    hood = new(40, 40)
    for y in range(40):
        for x in range(40):
            if not _in(x, y, PHOOD) or _in(x, y, PFACE):
                continue
            nx = (x + 0.5 - PHOOD['cx']) / PHOOD['rx']; ny = (y + 0.5 - PHOOD['cy']) / PHOOD['ry']
            s = nx * 0.7 + ny * 0.7
            if _in(x, y, PFACE, 2.2):
                c = 'y2' if (y + 0.5) < PFACE['cy'] - 3 or x < PFACE['cx'] - 5 else 'y3'
                if _in(x, y, PFACE, 1.0) and (y + 0.5) < PFACE['cy'] - 5:
                    c = 'y4'   # huvan skuggar pannan
            else:
                c = 'y1' if s < -0.66 else 'y2' if s < -0.3 else 'y3' if s < 0.4 else 'y4'
                if not _in(x + 1, y + 1, PHOOD) and s > 0.2:
                    c = 'y5'
            px(hood, x, y, c)
    # stickning längs kanten runt ansiktet
    for t in range(0, 360, 14):
        a = math.radians(t)
        x = int(round(PFACE['cx'] + math.cos(a) * (PFACE['rx'] + 1.6)))
        y = int(round(PFACE['cy'] + math.sin(a) * (PFACE['ry'] + 1.6)))
        if hood.getpixel((x, y))[3] and y < 33:
            px(hood, x, y, 'y4')
    # mittsöm över huvan
    for y in range(3, 11):
        px(hood, int(round(19 + (y - 3) * 0.3)), y, 'y4')
    face = new(40, 40)
    for y in range(40):
        for x in range(40):
            if _in(x, y, PFACE):
                c = 'k1'
                if not _in(x + 1, y + 1, PFACE) or not _in(x + 2, y, PFACE):
                    c = 'k2'
                px(face, x, y, c)
    # hår: lugg och testar
    for x in range(12, 34):
        base = 14 + int(2.2 * abs(math.sin(x * 1.3))) + (1 if x % 3 == 0 else 0)
        for y in range(10, base + 1):
            if _in(x, y, PFACE):
                c = 'h1' if (x + y) % 5 else 'h2'
                if y == base:
                    c = 'h2'
                if y <= 13 and x < 22:
                    c = 'h1'
                px(face, x, y, c)
    for (x, y, c) in ((12, 17, 'h1'), (11, 18, 'h1'), (12, 18, 'h2'), (11, 19, 'h2'), (12, 19, 'h1'), (12, 20, 'h2'),
                      (11, 21, 'h2'), (32, 14, 'h1'), (33, 15, 'h2'), (33, 13, 'h1'), (34, 14, 'h2'), (24, 11, 'h1'),
                      (25, 11, 'h2'), (24, 10, 'h2')):
        px(face, x, y, c)
    # skugga under luggen
    for x in range(14, 33):
        for y in range(10, 22):
            p = face.getpixel((x, y))
            if p[3] and p == col('k1') and face.getpixel((x, y - 1))[:3] in (col('h1')[:3], col('h2')[:3]):
                px(face, x, y, 'k2')
                break
    E = 'ink2'
    lx, rx_, ey = 19, 27, 21
    if mood in ('neutral', 'think', 'wow'):
        look = 1 if mood == 'think' else 0
        up = -1 if mood == 'think' else 0
        tall = 4 if mood == 'wow' else 3
        for x in (lx + look, rx_ + look):
            for k in range(tall):
                px(face, x, ey + up + k - (1 if mood == 'wow' else 0), E)
                px(face, x + 1, ey + up + k - (1 if mood == 'wow' else 0), E)
            px(face, x, ey + up - (1 if mood == 'wow' else 0), 'n1')
        if mood == 'wow':
            pts(face, [(lx - 1, 16), (lx, 16), (lx + 1, 15), (rx_, 15), (rx_ + 1, 16), (rx_ + 2, 16)], 'h2')
        if mood == 'think':
            pts(face, [(lx - 1, 18), (lx, 18), (lx + 1, 18), (rx_, 17), (rx_ + 1, 17), (rx_ + 2, 18)], 'h2')
    elif mood == 'happy':
        for x in (lx, rx_):
            pts(face, [(x - 1, ey + 2), (x, ey + 1), (x + 1, ey + 1), (x + 2, ey + 2)], E)
    # kinder och fräknar
    for (x, y) in ((16, 26), (17, 26), (31, 26), (30, 26)):
        px(face, x, y, 'r1')
    for (x, y) in ((17, 24), (19, 25), (15, 25), (29, 24), (31, 24), (30, 25)):
        px(face, x, y, 'k3')
    for (x, y) in ((16, 27), (17, 27), (30, 27), (31, 27)):
        px(face, x, y, '#ffd3b6')
    pts(face, [(23, 25), (24, 25)], 'k3')        # näsan
    # munnen
    M = 'inkwarm'
    if mood == 'neutral':
        pts(face, [(22, 28), (23, 29), (24, 29), (25, 29), (26, 28)], M)
    elif mood == 'happy':
        pts(face, [(21, 27), (22, 27), (23, 27), (24, 27), (25, 27), (26, 27), (27, 27),
                   (21, 28), (27, 28), (22, 29), (26, 29), (23, 30), (24, 30), (25, 30)], M)
        pts(face, [(22, 28), (23, 28), (24, 28), (25, 28), (26, 28)], 'white')
        pts(face, [(23, 29), (24, 29), (25, 29)], 'r3')
    elif mood == 'think':
        pts(face, [(24, 29), (25, 29), (26, 29), (27, 28)], M)
    elif mood == 'wow':
        pts(face, [(23, 27), (24, 27), (22, 28), (25, 28), (22, 29), (25, 29), (23, 30), (24, 30)], M)
        pts(face, [(23, 28), (24, 28), (23, 29), (24, 29)], 'r4')
    out = new(40, 40)
    lay(out, rock, 'ink')
    lay(out, hood, 'ink')
    out.alpha_composite(face)
    # dragsnören med röda stoppknappar
    cords = new(40, 40)
    for (x0, x1) in ((14, 13), (30, 31)):
        for y in range(32, 37):
            px(cords, x0 + (x1 - x0) * (y - 32) // 4, y, 'n2')
        pts(cords, [(x1, 37), (x1, 38), (x1 + 1, 37), (x1 + 1, 38)], 'r3')
        px(cords, x1, 37, 'r2')
    lay(out, cords, 'ink')
    # en regndroppe som glider på huvan
    pts(out, [(8, 12), (8, 13), (9, 13)], 'w2'); px(out, 8, 12, 'w1'); px(out, 9, 14, 'w3')
    if mood == 'think':   # ett finger mot hakan
        hnd = new(40, 40)
        ball(hnd, 30.5, 33.5, 2.6, 2.4, 'k1', 'k2', 'k3')
        pts(hnd, [(30, 31), (30, 30), (31, 30)], 'k2')
        sl = new(40, 40)
        for y in range(36, 40):
            for x in range(28, 35):
                px(sl, x, y, 'y3' if x < 33 else 'y4')
        lay(out, sl, 'ink')
        lay(out, hnd, 'inkwarm')
    return out


def build(put):
    A = [('idle', anim_idle(), 4), ('walk', anim_walk(), 10), ('turn', anim_turn(), 8),
         ('cheer', anim_cheer(), 8), ('umbrella', anim_umbrella(), 4)]
    allf = []; anims = {}
    for name, fr, fps in A:
        assert len(fr) == {'idle': 4, 'walk': 6, 'turn': 4, 'cheer': 4, 'umbrella': 4}[name]
        anims[name] = [len(allf), len(fr), fps]
        allf += fr
        gif('b_wren_' + name, fr, scale=8, fps=fps)
    put('wren', 'chars/wren.png', allf, fps=8, anims=anims)
    strip_preview('b_wren', allf, scale=6, perrow=11)
    for m in ('neutral', 'happy', 'think', 'wow'):
        put('wren_face_' + m, 'chars/wren_face_%s.png' % m, portrait(m))
    preview('b_wren_faces', [portrait(m) for m in ('neutral', 'happy', 'think', 'wow')], scale=6, cols=4)
    # Wrens garderob (köpet «coats», rapporten p6): samma ritning med andra ramper för rocken och stövlarna
    import common
    gul = {k: common.C[k] for k in ('y1', 'y2', 'y3', 'y4', 'y5')}
    boot0 = dict(BOOT_LEG)
    prev = []
    for v, ramp, boot in ROCKAR:
        for k, c in zip(('y1', 'y2', 'y3', 'y4', 'y5'), ramp):
            common.C[k] = common.C[c]
        BOOT_LEG.clear(); BOOT_LEG.update({k: gul.get(c, common.C[c]) for k, c in zip('abcd', boot)})   # färgerna före bytet
        try:
            fr = []
            for name, f, fps in [('idle', anim_idle(), 4), ('walk', anim_walk(), 10), ('turn', anim_turn(), 8),
                                 ('cheer', anim_cheer(), 8), ('umbrella', anim_umbrella(), 4)]:
                fr += f
            put('wren_' + v, 'chars/wren_%s.png' % v, fr, fps=8, anims=anims)
            for m in ('neutral', 'happy', 'think', 'wow'):
                put('wren_face_%s_%s' % (m, v), 'chars/wren_face_%s_%s.png' % (m, v), portrait(m))
            prev += [fr[0], fr[4 + 2], portrait('happy')]
            if v == 'rod':   # butikens ikon för garderoben: Wren i röd huva
                put('icon_coats', 'ui/icon_coats.png', fr[0].crop((4, 1, 20, 17)))
        finally:
            common.C.update(gul); BOOT_LEG.clear(); BOOT_LEG.update(boot0)
    preview('b_wren_rockar', prev, scale=6, cols=3)
    # läsbarhet i verklig storlek (x1, x3) mot himmel och tak
    sheet = new(24 * 6 + 10, 40, h('#3f5d78'))
    for i, f in enumerate([allf[0], allf[4], allf[6], allf[11], allf[15], allf[18]]):
        blit(sheet, f, 2 + i * 24, 4)
    sheet.resize((sheet.width * 3, sheet.height * 3), Image.NEAREST).convert('RGB').save(os.path.join(PREV, 'b_wren_x3.png'))
