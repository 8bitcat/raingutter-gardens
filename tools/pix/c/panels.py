# -*- coding: utf-8 -*-
"""C2: paneler, knappar och småbitar i Drizzlewicks formspråk: emaljskyltar, regnrockstyg, kopparplåt,
immigt glas, anteckningsblock. Kör: python tools/pix/c/panels.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cutil import *  # noqa: F401,F403
from cutil import (new, col, px, rect, paint, rmask, circle, erode, ring, edge, shift, alpha, mix, nine, stretch_ok,
                   sheet, save, PREV, Image, outline, check_alpha)


# ---------------------------------------------------------------- hjälp
def rounded_panel(w, hh, r, layers):
    """layers = [(inset, färg), ...] utifrån och in: varje lager är en rundad rektangel."""
    im = new(w, hh)
    for ins, c in layers:
        rr = max(0, r - ins) if isinstance(r, int) else tuple(max(0, k - ins) for k in r)
        paint(im, rmask(ins, ins, w - 2 * ins, hh - 2 * ins, rr), c)
    return im


def screw(im, x, y):
    """Liten skruv 3×3 (plus-formad, skåra i mitten) med övre vänstra hörnet i (x, y)."""
    px(im, x + 1, y, 's2'); px(im, x, y + 1, 's2'); px(im, x + 1, y + 1, 's5'); px(im, x + 2, y + 1, 's4')
    px(im, x + 1, y + 2, 's4')


def rivet(im, x, y, lo='cu5'):
    """Kopparnit 2×2 med glans uppe till vänster och skugga under."""
    px(im, x, y, 'cu1'); px(im, x + 1, y, 'cu2'); px(im, x, y + 1, 'cu2'); px(im, x + 1, y + 1, 'cu4')
    px(im, x + 1, y + 2, lo); px(im, x, y + 2, lo)


def snap(im, cx, cy):
    """Tryckknapp i metall (5×5) på regnrockstyget."""
    m = circle(cx, cy, 2.5)
    paint(im, m, 's3')
    paint(im, edge(m, 't') | edge(m, 'l'), 's1')
    paint(im, edge(m, 'b') | edge(m, 'r'), 's4')
    px(im, int(cx) - 1 + 1, int(cy) - 1 + 1, 's2')
    px(im, int(cx) - 1, int(cy) - 1, 's1')
    # liten skugga på tyget nedanför
    for (x, y) in edge(m, 'b'):
        if im.getpixel((x, y + 1))[3]:
            px(im, x, y + 1, 'y4')


# ---------------------------------------------------------------- paneler
def panel_paper():
    """Pergament (Drömgården-stilen): 1 px mörkbrun kant, ljus överkant, mörk underkant, små hörnprydnader (32×32 / 10)."""
    w = hh = 32
    im = rounded_panel(w, hh, 3, [(0, 'ink'), (1, '#9c7a48'), (2, '#fff4dc')])
    for x in range(3, w - 3):
        px(im, x, 2, '#fffaf0')            # ljus överkant
        px(im, x, hh - 3, '#e0c890')       # mörk underkant
        px(im, x, hh - 2, '#c8a468')
    for y in range(3, hh - 3):
        px(im, 2, y, '#fffaf0'); px(im, w - 3, y, '#f2e0b8')
    # hörnprydnader: små vinklar i guldbrunt 4 px in
    for (x, y, sx, sy) in ((5, 5, 1, 1), (w - 6, 5, -1, 1), (5, hh - 7, 1, -1), (w - 6, hh - 7, -1, -1)):
        px(im, x, y, '#c8a468'); px(im, x + sx, y, '#c8a468'); px(im, x, y + sy, '#c8a468')
        px(im, x + sx, y + sy, '#e0c890')
    return im


def panel_seed():
    """Gult regnrockstyg med söm runt kanten och tryckknappar i hörnen (32×32 / 10, kaklas)."""
    w = hh = 32
    im = rounded_panel(w, hh, 4, [(0, 'ink'), (1, 'y4'), (2, 'y2'), (3, 'y3')])
    # fåll: mörk rad längst ut nedtill/höger
    for x in range(3, w - 3):
        px(im, x, hh - 2, 'y5')
    for y in range(3, hh - 3):
        px(im, w - 2, y, 'y5')
    for x in range(3, w - 3):
        px(im, x, 1, 'y2')
    for y in range(3, hh - 3):
        px(im, 1, y, 'y2')
    # tygstruktur: glest diagonalt mönster med perioden 4 (går jämnt upp i 12 px kakel)
    for y in range(5, hh - 5):
        for x in range(5, w - 5):
            if (x + y) % 4 == 0 and (x - y) % 8 == 0:
                px(im, x, y, 'y2')
            elif (x + y) % 4 == 2 and (x - y) % 8 == 4:
                px(im, x, y, 'y4')
    # söm: streck 2 på / 2 av, 3 px in från kanten
    sm = 'y5'
    for x in range(6, w - 6):
        if x % 4 in (2, 3):
            px(im, x, 3, sm); px(im, x, hh - 4, sm)
    for y in range(6, hh - 6):
        if y % 4 in (2, 3):
            px(im, 3, y, sm); px(im, w - 4, y, sm)
    # tryckknappar
    for (cx, cy) in ((5.5, 5.5), (w - 5.5, 5.5), (5.5, hh - 5.5), (w - 5.5, hh - 5.5)):
        snap(im, cx, cy)
    return im


def panel_wood():
    """Kopparplåt med nitar – rubrikskyltar (32×32 / 8)."""
    w = hh = 32
    im = rounded_panel(w, hh, 3, [(0, 'inkwarm'), (1, 'cu3')])
    for x in range(2, w - 2):
        px(im, x, 1, 'cu1'); px(im, x, 2, 'cu2')
        px(im, x, hh - 2, 'cu5'); px(im, x, hh - 3, 'cu4'); px(im, x, hh - 4, 'cu4')
    for y in range(3, hh - 4):
        px(im, 1, y, 'cu2'); px(im, w - 2, y, 'cu4')
    # vikt kant (pressad list) 3 px in
    for x in range(4, w - 4):
        px(im, x, 3, 'cu4')
        px(im, x, hh - 6, 'cu2')
    for y in range(4, hh - 6):
        px(im, 3, y, 'cu4'); px(im, w - 4, y, 'cu2')
    for x in range(4, w - 4):              # ljusare överdel, borstad plåt
        for y in range(4, 8):
            px(im, x, y, mix('cu3', 'cu2', 0.45))
    # lite ärg i hörnen
    for (x, y) in ((2, hh - 5), (3, hh - 5), (2, hh - 6), (w - 3, 3), (w - 3, 4), (w - 4, 2)):
        px(im, x, y, 'v3')
    px(im, 2, hh - 4, 'v2'); px(im, w - 3, 2, 'v2')
    # nitar
    for (x, y) in ((5, 5), (w - 7, 5), (5, hh - 8), (w - 7, hh - 8)):
        rivet(im, x, y)
    return im


def panel_glass():
    """Immigt glas i smal järnram med några droppar; halvgenomskinlig mitt (32×32 / 8)."""
    w = hh = 32
    im = rounded_panel(w, hh, 3, [(0, 'ink'), (1, 's4')])
    paint(im, rmask(1, 1, w - 2, 1, 0), 's3')
    paint(im, {(1, y) for y in range(2, hh - 2)}, 's3')
    paint(im, rmask(1, hh - 2, w - 2, 1, 0), 's5')
    paint(im, {(w - 2, y) for y in range(2, hh - 2)}, 's5')
    # glaset
    inner = rmask(2, 2, w - 4, hh - 4, 1)
    for (x, y) in inner:
        im.putpixel((x, y), alpha('n2', 150))
    # immig kant (tätare imma mot ramen)
    for (x, y) in edge(inner, 't') | edge(inner, 'l') | edge(inner, 'b') | edge(inner, 'r'):
        im.putpixel((x, y), alpha('n1', 200))
    # glansstreck uppe till vänster
    for k in range(4):
        im.putpixel((4 + k, 5 - k if k < 3 else 2), alpha('#fffaf0', 220))
    im.putpixel((4, 6), alpha('#fffaf0', 220))
    # droppar (opaka) i hörnen
    for (x, y) in ((w - 6, 4), (4, hh - 7), (w - 5, hh - 6)):
        px(im, x, y, 'w1'); px(im, x, y + 1, 'w3'); px(im, x + 1, y + 1, 'w4')
    px(im, w - 7, 6, 'w2')
    return im


def panel_dark():
    """Marinblå emaljskylt med ljus kantlinje (24×24 / 8)."""
    w = hh = 24
    im = rounded_panel(w, hh, 3, [(0, 'ink'), (1, 'e4')])
    for x in range(2, w - 2):
        px(im, x, 1, 'e3'); px(im, x, hh - 2, 'e5')
    for y in range(2, hh - 2):
        px(im, 1, y, 'e3'); px(im, w - 2, y, 'e5')
    # ljus kantlinje 3 px in
    paint(im, ring(rmask(3, 3, w - 6, hh - 6, 2)), '#c8a468')
    paint(im, {(x, 3) for x in range(5, w - 5)}, '#e0c890')
    return im


def panel_note():
    """Sida ur Wrens anteckningsblock: rutat papper, perforerad överkant, en vattenfläck (32×32 / 10, kaklas)."""
    w = hh = 32
    im = rounded_panel(w, hh, 2, [(0, 'ink'), (1, '#fff4dc')])
    grid_c = mix('#fff4dc', '#e0c890', 0.45)
    # rutor med perioden 4
    for y in range(5, hh - 2):
        for x in range(2, w - 2):
            if x % 4 == 1 or y % 4 == 1:
                px(im, x, y, grid_c)
    # överkant: blockets perforering
    for x in range(1, w - 1):
        px(im, x, 1, '#f2e0b8'); px(im, x, 2, '#f2e0b8'); px(im, x, 3, '#fff4dc'); px(im, x, 4, '#e0c890')
    for x in range(2, w - 2):
        if x % 4 == 3:
            px(im, x, 2, '#9c7a48')
    # skugga nedtill/höger (papperets tjocklek)
    for x in range(2, w - 1):
        px(im, x, hh - 2, '#f2e0b8')
    for y in range(5, hh - 2):
        px(im, w - 2, y, '#f2e0b8')
    # vattenfläck i nedre högra hörnet (ring av torkat vatten)
    st = circle(w - 5.5, hh - 5.5, 3.5)       # helt inom hörnet (kaklas inte)
    for (x, y) in st:
        c = im.getpixel((x, y))
        if c[3]:
            im.putpixel((x, y), mix(c, 'w2', 0.18))
    for (x, y) in ring(st):
        if (x, y) in ring(st) and im.getpixel((x, y))[3]:
            im.putpixel((x, y), mix('#fff4dc', 'w3', 0.35))
    # röd marginallinje till vänster
    for y in range(5, hh - 2):
        px(im, 6, y, mix('#fff4dc', 'r2', 0.55))
    return im


def bubble():
    """Pratbubbla: dimvit, mörk kontur (24×24 / 8)."""
    w = hh = 24
    im = rounded_panel(w, hh, 5, [(0, 'ink'), (1, '#fff4dc')])
    for x in range(3, w - 3):
        px(im, x, hh - 2, '#f2e0b8')
    for y in range(4, hh - 4):
        px(im, w - 2, y, '#f2e0b8')
    px(im, 3, 3, '#fffaf0'); px(im, 4, 2, '#fffaf0'); px(im, 2, 4, '#fffaf0')
    return im


def bubble_tail():
    """Pekspets 8×6: översta raden läggs på bubblans underkant (ersätter konturen)."""
    im = new(8, 6)
    rows = ['k22222k.',
            'k2222k..',
            'k122k...',
            'k12k....',
            'k1k.....',
            'kk......']
    leg = {'k': 'ink', '1': '#fff4dc', '2': '#f2e0b8'}
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch != '.':
                px(im, i, j, leg[ch])
    return im


# ---------------------------------------------------------------- knappar
BTN = {   # (glans, yta, nedre yta, sida, sida mörk, kontur)
    'yellow': ('y1', 'y3', 'y4', 'y5', 'y6', 'ink'),
    'blue': ('e1', 'e2', 'e3', 'e4', 'e5', 'ink'),   # trä (Drömgårdens band och skyltar)
    'green': ('g2', 'g3', 'g4', 'g5', 'g6', 'ink'),
    'terra': ('r2', 'r3', 'r4', 'r5', 'inkwarm', 'ink'),
    'cream': ('#fff4dc', '#f2e0b8', '#e0c890', '#c8a468', '#9c7a48', 'ink'),
}


def button(kind, down=False):
    """Knapp 24×22 / 8: rundad, ljus överkant, mörkare tjocklek nedtill (4 px; 2 px nedtryckt)."""
    hi, face, low, side, side2, ink = BTN[kind]
    w, hh = 24, 22
    im = new(w, hh)
    t = 2 if down else 0           # nedtryckt: ytan flyttas 2 px ner
    th = 2 if down else 4          # synlig tjocklek
    # hela kroppen (kontur) och sidan
    body = rmask(0, t, w, hh - t, 4)
    paint(im, body, ink)
    paint(im, rmask(1, t + 1, w - 2, hh - t - 2, 3), side)
    for x in range(3, w - 3):
        px(im, x, hh - 2, side2)
    # ytan
    fh = hh - t - th - 2           # ytans höjd inkl. dess nedre kontur
    paint(im, rmask(0, t, w, fh + 1, 4), ink)
    face_m = rmask(1, t + 1, w - 2, fh - 1, 3)
    paint(im, face_m, face)
    # övre halvan lite ljusare (plåten välver sig), utan övertoning
    for (x, y) in face_m:
        if y <= t + 5:
            px(im, x, y, mix(face, hi, 0.34))
    # nedre ytan (en rad skugga) och glans
    for x in range(2, w - 2):
        px(im, x, t + fh - 1, low)
    for (x, y) in edge(face_m, 't'):
        px(im, x, y, hi)
    for y in range(t + 3, t + fh - 2):
        px(im, 1, y, hi)
        px(im, w - 2, y, low)
    # liten glansprick i övre vänstra hörnet
    px(im, 3, t + 2, hi); px(im, 4, t + 2, hi)
    if kind == 'cream':
        px(im, 3, t + 2, '#fffaf0')
    # konturen mellan yta och sida
    for x in range(1, w - 1):
        if im.getpixel((x, t + fh))[3]:
            px(im, x, t + fh, ink)
    return im


def btn_round(down=False):
    """Rund knapp 24×24: dimvit emalj med kopparkant. Ikonen ritas i (4, 3) (+2 nedtryckt)."""
    w = hh = 24
    im = new(w, hh)
    cy = 11.0 + (2 if down else 0)
    face = circle(12, cy, 10.2)
    side = set() if down else shift(face, 0, 2)
    allm = face | side
    paint(im, allm, 'cu5')
    outline(im, 'ink')
    paint(im, face, 'cu3')
    # kopparkant: ljusare uppe till vänster, mörkare nere till höger
    rim = face - erode(face, 2)
    for (x, y) in rim:
        d = (x - 12) + (y - cy)
        px(im, x, y, 'cu2' if d < -4 else ('cu4' if d > 5 else 'cu3'))
    for (x, y) in edge(face, 't') | edge(face, 'l'):
        if (x - 12) + (y - cy) < -2:
            px(im, x, y, 'cu1')
    inner = erode(face, 2)
    paint(im, inner, '#fff4dc')
    for (x, y) in inner:
        if (x - 12) + (y - cy) > 6:
            px(im, x, y, '#f2e0b8')
    for (x, y) in edge(inner, 't') | edge(inner, 'l'):
        px(im, x, y, '#e0c890')     # liten skugga under kanten
    if not down:
        for (x, y) in side - face:
            if (x, y - 1) in face:
                px(im, x, y, 'cu4')
    return im


def badge():
    """Liten rund bricka 12×12 för antal (ljus emalj med kopparkant – siffran ritas mörk)."""
    im = new(12, 12)
    m = circle(6, 6, 5.5)
    paint(im, m, 'cu3')
    for (x, y) in m:
        if (x - 6) + (y - 6) < -3:
            px(im, x, y, 'cu2')
        elif (x - 6) + (y - 6) > 4:
            px(im, x, y, 'cu4')
    inner = erode(m, 1)
    paint(im, inner, '#fff4dc')
    for (x, y) in inner:
        if (x - 6) + (y - 6) > 3:
            px(im, x, y, '#f2e0b8')
    im2 = new(12, 12)
    im2.alpha_composite(im)
    # kontur
    m_out = circle(6, 6, 6.2) - m
    paint(im2, m_out, 'ink')
    return im2


def dot():
    """Röd prick 7×7 («något väntar»)."""
    rows = ['..kkk..',
            '.kpPrk.',
            'kpPrrRk',
            'kPrrrRk',
            'krrrRRk',
            '.kRRqk.',
            '..kkk..']
    leg = {'k': 'ink', 'p': 'r1', 'P': 'r2', 'r': 'r3', 'R': 'r4', 'q': 'r5'}
    im = new(7, 7)
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch != '.':
                px(im, i, j, leg[ch])
    return im


def bar_bg():
    """Mätarens glasrör 12×8 / 3."""
    rows = ['.kkkkkkkkkk.',
            'k1111111111k',
            'k2222222222k',
            'k3333333333k',
            'k3333333333k',
            'k4444444444k',
            'k1111111111k',
            '.kkkkkkkkkk.']
    leg = {'k': 'ink', '1': '#fff4dc', '2': '#f2e0b8', '3': '#e0c890', '4': '#c8a468'}
    im = new(12, 8)
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch != '.':
                px(im, i, j, leg[ch])
    return im


def bar_fill():
    """Mätarens fyllning: blått vatten 12×8 / 3 (ritas 1 px in i röret; rad 0 och 7 är tomma)."""
    rows = ['............',
            'aaaaaaaaaaab',
            'bbbbbbbbbbbc',
            'cccccccccccb',
            'cccccccccccb',
            'dddddddddddc',
            'eeeeeeeeeeed',
            '............']
    leg = {'a': 'w1', 'b': 'w2', 'c': 'w3', 'd': 'w4', 'e': 'w5'}
    im = new(12, 8)
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch != '.':
                px(im, i, j, leg[ch])
    return im


# ---------------------------------------------------------------- dagens gåva
def envelope(im, x, y, w, hh, paper='#f2e0b8', paper_hi='#fff4dc', fold='#c8a468', seal='r3', stamp=True, gold=False):
    m = rmask(x, y, w, hh, 1)
    paint(im, m, 'ink')
    inner = rmask(x + 1, y + 1, w - 2, hh - 2, 0)
    paint(im, inner, paper)
    for i in range(x + 1, x + w - 1):
        px(im, i, y + 1, paper_hi)
    # fliken: ett V från övre hörnen till mitten
    mid = x + w // 2
    for i in range(x + 1, x + w - 1):
        d = abs(i - (mid - 0.5))
        yy = y + 1 + int((w / 2 - 1 - d) * (hh * 0.55) / (w / 2))
        px(im, i, yy, fold)
    # nedre vikar
    for i in range(x + 1, x + w - 1):
        d = abs(i - (mid - 0.5))
        yy = y + hh - 2 - int((w / 2 - 1 - d) * 0.45)
        if yy > y + hh * 0.55:
            px(im, i, yy, mix(paper, fold, 0.5))
    # sigill
    sc = mid - 0.5
    sy = y + 1 + (hh * 0.55) - 0.5
    sm = circle(sc + 0.5, sy, 2.2)
    paint(im, sm, seal)
    for (a, b) in edge(sm, 't') | edge(sm, 'l'):
        px(im, a, b, {'r3': 'r2', 'y3': 'y1'}.get(seal, 'r2'))
    for (a, b) in edge(sm, 'b') | edge(sm, 'r'):
        px(im, a, b, {'r3': 'r4', 'y3': 'y5'}.get(seal, 'r4'))
    if stamp:
        # frimärke uppe till höger med en regndroppe
        sx, sy2 = x + w - 7, y + 2
        rect(im, sx, sy2, 5, 6, '#fff4dc')
        for i in range(5):
            if i % 2 == 0:
                px(im, sx + i, sy2 - 0, '#e0c890'); px(im, sx + i, sy2 + 5, '#e0c890')
        px(im, sx + 2, sy2 + 1, 'w3'); px(im, sx + 1, sy2 + 2, 'w3'); px(im, sx + 2, sy2 + 2, 'w2')
        px(im, sx + 3, sy2 + 2, 'w4'); px(im, sx + 1, sy2 + 3, 'w4'); px(im, sx + 2, sy2 + 3, 'w4'); px(im, sx + 3, sy2 + 3, 'w5')
        if gold:
            px(im, sx + 2, sy2 + 1, 'y3'); px(im, sx + 1, sy2 + 2, 'y3'); px(im, sx + 2, sy2 + 2, 'y1')
            px(im, sx + 3, sy2 + 2, 'y4'); px(im, sx + 1, sy2 + 3, 'y4'); px(im, sx + 2, sy2 + 3, 'y4'); px(im, sx + 3, sy2 + 3, 'y5')


def card(kind):
    """Dagens gåva 30×40: emaljkort med ett litet kuvert (frimärke med regndroppe). Nedre delen är tom för
    dagens text. kind: normal | today (lyser, gul kant) | taken (blekt med bock) | big (dag 7, guldkant)."""
    w, hh = 30, 40
    if kind == 'today':
        im = rounded_panel(w, hh, 4, [(0, 'ink'), (1, 'y3'), (2, 'y2'), (3, 'y1'), (4, '#fff4dc')])
        for x in range(4, w - 4):
            px(im, x, hh - 2, 'y4')
        for y in range(4, hh - 4):
            px(im, w - 2, y, 'y4')
    elif kind == 'big':
        im = rounded_panel(w, hh, 4, [(0, 'ink'), (1, 'y4'), (2, 'y2'), (3, 'y4'), (4, 'y1')])
        for x in range(4, w - 4):
            px(im, x, 1, 'y1'); px(im, x, hh - 2, 'y5')
        for y in range(4, hh - 4):
            px(im, 1, y, 'y2'); px(im, w - 2, y, 'y5')
    else:
        im = rounded_panel(w, hh, 4, [(0, 'ink'), (1, 'e3'), (2, 'e4'), (3, '#fff4dc')])
        for x in range(3, w - 3):
            px(im, x, 1, '#9c7a48'); px(im, x, hh - 2, 'e5')
        for y in range(3, hh - 3):
            px(im, 1, y, '#9c7a48'); px(im, w - 2, y, 'e5')
        for x in range(4, w - 4):
            px(im, x, 3, '#f2e0b8')
    if kind == 'big':
        envelope(im, 5, 6, 20, 15, paper='y2', paper_hi='y1', fold='y4', seal='r3', stamp=True, gold=True)
        # små stjärnglitter
        for (x, y) in ((4, 24), (25, 5), (24, 23)):
            px(im, x, y, '#fffaf0'); px(im, x - 1, y, 'y2'); px(im, x + 1, y, 'y2'); px(im, x, y - 1, 'y2'); px(im, x, y + 1, 'y2')
    else:
        envelope(im, 5, 6, 20, 15)
    # linje för texten
    lc = {'normal': '#f2e0b8', 'today': 'y2', 'taken': '#f2e0b8', 'big': 'y2'}[kind]
    for x in range(6, w - 6):
        px(im, x, 25, lc)
    if kind == 'taken':
        # blekt: blanda allt mot dimma
        p = im.load()
        for y in range(hh):
            for x in range(w):
                c = p[x, y]
                if c[3]:
                    p[x, y] = mix(c, '#f2e0b8', 0.5)
        # bock över kuvertet
        chk = ['..........kk',
               '.........kgk',
               '........kggk',
               '.k.....kggk.',
               'kgk...kggk..',
               'kggk.kggk...',
               '.kggkggk....',
               '..kgggk.....',
               '...kgk......',
               '....k.......']
        leg = {'k': 'inkgreen', 'g': 'g3'}
        for j, r in enumerate(chk):
            for i, ch in enumerate(r):
                if ch != '.':
                    px(im, 9 + i, 9 + j, leg[ch])
        px(im, 19, 10, 'g2'); px(im, 18, 11, 'g2'); px(im, 10, 13, 'g2')
    return im


def ribbon():
    """Banderoll 48×18 / 16 i stövelrött, med vikta ändar (för «Taket räddat!»)."""
    w, hh = 48, 18
    im = new(w, hh)
    # ändarna (bakom): från x 0–9 och 38–47, rad 5–16, med V-skåra
    for side in (0, 1):
        for j in range(5, 17):
            for i in range(0, 10):
                notch = abs(j - 11) <= (3 - i) if i < 4 else False
                if notch:
                    continue
                x = i if side == 0 else w - 1 - i
                px(im, x, j, 'r4' if j < 15 else 'r5')
    outline(im, 'ink')
    # vikarna (mörk triangel där bandet viker sig bakåt)
    for side in (0, 1):
        for j in range(12, 16):
            for i in range(6, 6 + (j - 11)):
                x = i if side == 0 else w - 1 - i
                px(im, x, j, 'r5')
    # själva bandet: rad 1–13, x 6–41
    band = rmask(6, 0, w - 12, 14, 1)
    paint(im, band, 'ink')
    inner = rmask(7, 1, w - 14, 12, 0)
    paint(im, inner, 'r3')
    for x in range(7, w - 7):
        px(im, x, 1, 'r1'); px(im, x, 2, 'r2'); px(im, x, 11, 'r4'); px(im, x, 12, 'r4')
        px(im, x, 3, 'r3')
    # söm längs kanterna (som på en stövel)
    for x in range(8, w - 8):
        px(im, x, 4, 'r2'); px(im, x, 10, 'r4')
    for side in (0, 1):
        x = 7 if side == 0 else w - 8
        for y in range(2, 12):
            px(im, x, y, 'r2' if side == 0 else 'r4')
    return im


def tab(sel):
    """Flik 24×18 / 8: rundad överkant, öppen nederkant. Vald flik är ljus emalj med blå kant och smälter
    ihop med panelen under; ovald är mattare och ligger bakom."""
    w, hh = 24, 18
    im = new(w, hh)
    if sel:
        paint(im, rmask(0, 0, w, hh, (4, 4, 0, 0)), 'ink')
        paint(im, rmask(1, 1, w - 2, hh - 1, (3, 3, 0, 0)), 'e3')
        paint(im, rmask(2, 2, w - 4, hh - 2, (2, 2, 0, 0)), 'e4')
        paint(im, rmask(3, 3, w - 6, hh - 3, (1, 1, 0, 0)), '#fff4dc')
        for x in range(4, w - 4):
            px(im, x, 1, '#9c7a48'); px(im, x, 3, '#f2e0b8')
        for y in range(3, hh):
            px(im, 1, y, '#9c7a48'); px(im, w - 2, y, 'e5')
    else:
        paint(im, rmask(0, 2, w, hh - 2, (4, 4, 0, 0)), 'ink')
        paint(im, rmask(1, 3, w - 2, hh - 4, (3, 3, 0, 0)), '#e0c890')
        for x in range(4, w - 4):
            px(im, x, 3, '#f2e0b8')
        for y in range(5, hh - 1):
            px(im, 1, y, '#f2e0b8'); px(im, w - 2, y, '#c8a468')
        for x in range(1, w - 1):
            px(im, x, hh - 2, '#c8a468')
    return im


def slot(kind):
    """Fack i växthusets valrad 30×36: kopparinramad trälåda med en mörk ficka för fröpåsen (16×16 i (7, 6))
    och en liten etikettplats nedtill. kind: normal | sel (vald, gul kant)."""
    w, hh = 30, 36
    if kind == 'sel':
        im = rounded_panel(w, hh, 4, [(0, 'ink'), (1, 'y2'), (2, 'y3'), (3, 'cu3')])
        for x in range(3, w - 3):
            px(im, x, 1, 'y1'); px(im, x, hh - 2, 'y4')
    else:
        im = rounded_panel(w, hh, 4, [(0, 'inkwarm'), (1, 'cu3')])
        for x in range(3, w - 3):
            px(im, x, 1, 'cu1'); px(im, x, hh - 2, 'cu5')
        for y in range(3, hh - 3):
            px(im, 1, y, 'cu2'); px(im, w - 2, y, 'cu4')
    # trälådan
    wood = rmask(3, 3, w - 6, hh - 6, 2)
    paint(im, wood, 'e3')
    for (x, y) in wood:
        if (y - 3) % 6 == 5:
            px(im, x, y, 'e4')          # brädfogar
        elif (y - 3) % 6 == 0:
            px(im, x, y, 'e2')
    for (x, y) in edge(wood, 't'):
        px(im, x, y, 'e1')
    # fickan (där fröpåsens ikon ligger)
    pocket = rmask(6, 5, 18, 18, 2)
    paint(im, pocket, 'e6')
    paint(im, erode(pocket, 1), 'e5')
    for (x, y) in edge(erode(pocket, 1), 't'):
        px(im, x, y, 'e6')
    for (x, y) in edge(pocket, 'b'):
        px(im, x, y + 1, 'e2')
    # etikett: liten mässingsplåt
    # etikett: liten mässingsplåt där spelet skriver antalet (font_small, versalhöjd 5 ryms på rad 26–30)
    lab = rmask(6, 24, 18, 8, 1)
    paint(im, lab, 'cu5')
    paint(im, rmask(7, 25, 16, 6, 1), 'cu2')
    for x in range(8, 22):
        px(im, x, 25, 'cu1')
    for (x, y) in ((4, 4), (w - 6, 4), (4, hh - 6), (w - 6, hh - 6)):
        rivet(im, x, y, lo='e4' if kind != 'sel' else 'e4')
    return im


# ---------------------------------------------------------------- bygg
SEMI = {'panel_glass'}


def build():
    """-> ([(namn, bild)], manifestdel)"""
    out = []
    man = {}

    def add(name, im, **meta):
        save(im, 'ui/%s.png' % name)
        d = {'file': 'ui/%s.png' % name, 'w': im.width, 'h': im.height}
        d.update(meta)
        man[name] = d
        out.append((name, im))
        check_alpha(im, name, name in SEMI)

    add('panel_paper', panel_paper(), slice=10)
    add('panel_seed', panel_seed(), slice=10, tile=True)
    add('panel_wood', panel_wood(), slice=8)
    add('panel_glass', panel_glass(), slice=8)
    add('panel_dark', panel_dark(), slice=8)
    add('panel_note', panel_note(), slice=10, tile=True)
    add('bubble', bubble(), slice=8)
    add('bubble_tail', bubble_tail())
    for k in ('yellow', 'blue', 'green', 'terra', 'cream'):
        add('btn_' + k, button(k), slice=8)
        add('btn_%s_down' % k, button(k, True), slice=8)
    add('btn_round', btn_round())
    add('btn_round_down', btn_round(True))
    add('badge', badge())
    add('dot', dot())
    add('bar_bg', bar_bg(), slice=3)
    add('bar_fill', bar_fill(), slice=3)
    for k, n in (('normal', 'card'), ('today', 'card_today'), ('taken', 'card_taken'), ('big', 'card_big')):
        add(n, card(k))
    add('ribbon', ribbon(), slice=16)
    add('tab', tab(False), slice=8)
    add('tab_sel', tab(True), slice=8)
    add('slot', slot('normal'))
    add('slot_sel', slot('sel'))
    for name, im in out:
        sl = man[name].get('slice')
        if sl and not man[name].get('tile'):
            bad = stretch_ok(im, sl)
            if bad:
                print('VARNING: %s tål inte att dras ut: %s' % (name, ', '.join(bad[:8])))
    return out, man


def previews(out, man):
    d = dict(out)
    sheet('c_ui_alla', [im for _, im in out], scale=4, cols=9, bgs=('#dce8ee', '#2b4257'))
    # 9-slice utdragna i två storlekar, som spelet gör
    items = []
    for name, im in out:
        sl = man[name].get('slice')
        if not sl:
            continue
        tl = bool(man[name].get('tile'))
        for (w, hh) in ((96, 44), (50, 22)):
            if name.startswith('bar'):
                w, hh = (80, 8) if w == 96 else (30, 8)
            elif name == 'ribbon':
                hh = 18
            elif name.startswith('tab'):
                hh = 18
            elif name.startswith('btn'):
                hh = 22 if hh == 22 else 30
            items.append(nine(im, sl, w, hh, tl))
    sheet('c_ui_9slice', items, scale=3, cols=4, bgs=('#dce8ee', '#2b4257'))


if __name__ == '__main__':
    o, m = build()
    previews(o, m)
    print(len(o), 'bilder')
