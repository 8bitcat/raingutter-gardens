# -*- coding: utf-8 -*-
"""A1 – taket: pusselbitarna (16×16-rutor) och små effekter.

Geometrin (spelets fysik räknar på den, rutnät 2×2 px):
  gutter  ruta 0: rännans botten (0,4)→(15,10), linjen y = 7 + s·(x − 7.5), s = 0.4 / 0.2 / 0 / −0.2 / −0.4
          vattnet rinner på raden y(x); bakkant y(x)−1, framkant (blank vulst) y(x)+1, buk y(x)+2..+3.
  leaf_r  ruta 3: ovansidan (0,4)→(15,8); ruta 0 hopfällt x 0–4.
  hatch   stängd: y 12–15 hela bredden; öppen: x 0–3, y 12–31 (gångjärnet x 0–3/y 12–15 + luckan y 16–31).
  spout   tratt x 0–15/y 0–5 (väggar x 0–1, 14–15, öppning x 2–13), rör x 4–11, utlopp höger y 10–14 / vänster.
  slope_r fast under diagonalen y ≥ x (kontur på diagonalen), slope_l y ≥ 15 − x.
"""
from lib import *

LX, LY = -0.6, -0.8


def yline(s, x, cy=7.0):
    return int(math.floor(cy + s * (x - 7.5) + 0.5))


# ---------------------------------------------------------------- rännan
def gutter_frame(s, cap=None, pip=None, fixed=False, rivet=True):
    """cap/pip = 'l' | 'r' | None (ändlock och pip). s = lutning (positiv = ner åt höger)."""
    im = new(16, 16)
    lay = new(16, 16)
    if not fixed:
        rim, inner, lip_hi, lip, belly, belly2, under = 'cu3', 'cu5', 'cu1', 'cu2', 'cu3', 'cu4', 'cu5'
    else:
        rim, inner, lip_hi, lip, belly, belly2, under = 'cu4', 'cu6', 'cu3', 'cu3', 'cu4', 'cu5', 'cu6'
    ys = [yline(s, x) for x in range(16)]
    # fästen (fasta rännan) bakom rännan, upp ur bild
    if fixed:
        for bx in (3, 12):
            yc = ys[bx]
            for y in range(0, yc - 1):
                px(lay, bx, y, 's4' if y % 5 else 's3')
                px(lay, bx + 1, y, 's5')
    for x in range(16):
        yc = ys[x]
        u = x / 15.0
        px(lay, x, yc - 1, rim if u > 0.3 else ('cu2' if not fixed else 'cu3'))
        px(lay, x, yc, inner)
        px(lay, x, yc + 1, lip_hi if u < 0.62 else lip)
        if not fixed:
            px(lay, x, yc + 2, 'cu2' if u < 0.5 else 'cu3')
            px(lay, x, yc + 3, 'cu3' if u < 0.3 else ('cu4' if u < 0.85 else 'cu5'))
        else:
            px(lay, x, yc + 2, belly)
            px(lay, x, yc + 3, belly2 if u < 0.6 else under)
    if not fixed:
        px(lay, 3, ys[3] + 1, 'white'); px(lay, 4, ys[4] + 1, 'white')     # solblänket på läppen
        px(lay, 12, ys[12] + 2, 'v3')                                     # en fläck ärg
    else:
        px(lay, 5, ys[5] + 3, 'v4'); px(lay, 10, ys[10] + 3, 'v3'); px(lay, 9, ys[9] + 3, 'v4')
        for bx in (3, 12):                     # järnbyglarna
            yc = ys[bx]
            for y in range(yc + 1, yc + 4):
                px(lay, bx, y, 's2' if y == yc + 1 else 's3')
                px(lay, bx + 1, y, 's5')
    # ändlock (övre änden)
    if cap:
        x0 = 0 if cap == 'l' else 14
        yc = ys[0] if cap == 'l' else ys[15]
        for y in range(yc - 2, yc + 4):
            px(lay, x0, y, ('cu2' if not fixed else 'cu3') if cap == 'l' else ('cu4' if not fixed else 'cu5'))
            px(lay, x0 + 1, y, ('cu3' if not fixed else 'cu4') if cap == 'l' else ('cu3' if not fixed else 'cu4'))
        px(lay, x0 if cap == 'l' else x0 + 1, yc - 2, 'cu1' if not fixed else 'cu2')
    # öppen ände med pip (nedre änden)
    if pip:
        x = 15 if pip == 'r' else 0
        xi = 14 if pip == 'r' else 1
        yc = ys[x]
        px(lay, x, yc - 1, 'cu2' if not fixed else 'cu3')
        px(lay, x, yc, 'ink2')
        px(lay, x, yc + 1, 'cu2' if not fixed else 'cu3')
        px(lay, x, yc + 2, 'cu3' if not fixed else 'cu4')
        px(lay, x, yc + 3, 'cu4' if not fixed else 'cu5')
        px(lay, x, yc + 4, 'cu3' if not fixed else 'cu4')   # pipen böjer ner
        px(lay, xi, yc + 4, 'cu4' if not fixed else 'cu5')
    elif not cap or True:
        pass
    # öppna ändar utan pip (mellanlägen): visa profilen
    if not pip and not cap:
        for x in (0, 15):
            yc = ys[x]
            px(lay, x, yc, 'cu6' if not fixed else 'ink2')
    elif not pip:
        x = 15 if cap == 'l' else 0
        px(lay, x, ys[x], 'cu6')
    elif not cap:
        x = 0 if pip == 'r' else 15
        px(lay, x, ys[x], 'cu6')
    # nit/axel i mitten (8,8)
    if rivet:
        px(lay, 7, 8, 'y1'); px(lay, 8, 8, 'y3'); px(lay, 7, 9, 'y3'); px(lay, 8, 9, 'y5')
        px(lay, 6, 8, 'ink'); px(lay, 9, 8, 'ink'); px(lay, 6, 9, 'ink'); px(lay, 9, 9, 'ink')
        px(lay, 7, 10, 'ink'); px(lay, 8, 10, 'ink')
    outline(lay, 'ink')
    im.alpha_composite(lay)
    return im


def gutters():
    fr = [gutter_frame(0.4, 'l', 'r'), gutter_frame(0.2, 'l', 'r'), gutter_frame(0.0),
          gutter_frame(-0.2, 'r', 'l'), gutter_frame(-0.4, 'r', 'l')]
    fx = [gutter_frame(0.4, 'l', 'r', fixed=True, rivet=False), gutter_frame(-0.4, 'r', 'l', fixed=True, rivet=False)]
    return strip(fr), strip(fx)


# ---------------------------------------------------------------- bladet
def leaf_frame(k, mirror=False):
    """k = 0 hopfällt … 3 utfällt. Ritas för leaf_r; mirror ger leaf_l (ljuset kvar uppifrån vänster)."""
    lay = new(16, 16)
    stem = new(16, 16)

    def P(img, x, y, c):
        px(img, (15 - x) if mirror else x, y, c)

    # stjälken i kanten (x 0–1), lite slingrig
    for y in range(16):
        wob = 1 if y in (9, 10, 11) else 0
        if not mirror:
            P(stem, 0 + wob, y, 'g3'); P(stem, 1 + wob, y, 'g5')
        else:
            P(stem, 0 + wob, y, 'g5'); P(stem, 1 + wob, y, 'g3')
    P(stem, 0, 5, 'g4'); P(stem, 1, 5, 'g4')
    outline(stem, 'inkgreen')
    # parametrar per ruta: (ursprung, vinkel°, längd, tjocklek, stil)
    params = [((4.6, 3.0), 90, 12, 3.0, 'roll'), ((2.0, 4.0), 64, 12.5, 3.2, 'roll'),
              ((0.8, 4.0), 36, 14.5, 3.0, 'half'), ((0.0, 4.0), math.degrees(math.atan2(4, 15)), 15.6, 3.0, 'open')]
    (ox, oy), ang, L, T, style = params[k]
    th = math.radians(ang)
    dx, dy = math.cos(th), math.sin(th)
    nx, ny = -dy, dx
    lit_plus = (nx * (-1 if mirror else 1)) * LX + ny * LY > 0
    for y in range(16):
        for x in range(16):
            # geometri i leaf_r-koordinater
            u = (x - ox) * dx + (y - oy) * dy
            v = (x - ox) * nx + (y - oy) * ny
            if u < -0.5 or u > L:
                continue
            t = u / L
            if style == 'open':
                tt = T * (1.0 if t < 0.62 else max(0.0, 1 - (t - 0.62) / 0.4)) + 0.3
                tooth = 1 if (int(u) % 3 == 1 and t < 0.92) else 0
                if v < -0.01 or v >= tt + tooth:
                    continue
                r = int(v)
                if r <= 0:
                    c = 'g3' if t > 0.15 else 'g4'
                elif r == 1:
                    c = 'g1'
                elif r == 2:
                    c = 'g2'
                else:
                    c = 'g4'
                if v >= tt:
                    c = 'g5'
            else:
                taper = math.sin(math.pi * min(1.0, max(0.0, t * 0.92 + 0.08))) ** 0.6
                tt = T * taper + (0.4 if style == 'half' else 0.2)
                if v < -tt / 2 - 0.01 or v >= tt / 2:
                    continue
                sN = (v + tt / 2) / max(0.5, tt)     # 0 .. 1 tvärs bladet
                lt = (1 - sN) if lit_plus else sN
                ramp = ['g2', 'g3', 'g4', 'g5'] if style == 'roll' else ['g1', 'g2', 'g3', 'g4']
                c = ramp[max(0, min(3, int(lt * 3.6)))]
                if style == 'roll' and (int(u * 1.0 + sN * 3) % 4 == 0):
                    c = 'g5' if c != 'g5' else 'g6'
                if style == 'half' and abs(v) < 0.5 and t < 0.85:
                    c = 'g1'
            P(lay, x, y, c)
    # vattenblänk
    if k == 3:
        for (x, yy) in ((3, 0), (9, 0), (10, 0)):
            y = int(math.floor(4 + 4 * x / 15.0 + 0.5)) + yy
            P(lay, x, y, 'w1' if x != 10 else 'w2')
        P(lay, 6, int(4 + 4 * 6 / 15.0 + 0.5), 'g1')
    elif k == 2:
        P(lay, 5, 7, 'w1')
    elif k == 0:
        P(lay, 3, 5, 'w1')
    outline(lay, 'inkgreen')
    out = new(16, 16)
    out.alpha_composite(stem)
    out.alpha_composite(lay)
    return out


# ---------------------------------------------------------------- luckan
def hatch_tex():
    """16×4 planka sedd från sidan (u, v): v 0 = ovansida."""
    t = {}
    for u in range(16):
        for v in range(4):
            c = ['e1', 'e2', 'e3', 'e4'][v]
            if v in (1, 2) and u % 8 == 3:
                c = 'e4'
            if u in (5, 11):
                c = 's3' if v else 's1'
            if u in (6, 12):
                c = 's5'
            if u == 15:
                c = 'e4' if v < 3 else 'e5'
            t[(u, v)] = c
    t[(5, 1)] = 's2'; t[(11, 1)] = 's2'
    t[(14, 1)] = 'e5'; t[(14, 2)] = 's4'     # handtagsring
    return t


def hatch_frame(k):
    ang = math.radians([0, 32, 62, 90][k])
    lay = new(16, 32)
    tex = hatch_tex()
    p, q = 0.0, 16.0
    ca, sa = math.cos(ang), math.sin(ang)
    n0 = (sa, -ca)                     # normal på ovansidan (v = 0)
    lit_top = n0[0] * LX + n0[1] * LY > 0
    for Y in range(32):
        for X in range(16):
            ex, ey = X + 0.5 - p, Y + 0.5 - q
            du = ex * ca + ey * sa
            dv = -ex * sa + ey * ca
            if 0 <= du < 16 and -4 <= dv < 0:
                u = int(du); v = int(dv + 4)
                c = tex[(u, v)]
                # ljus på den sida som vetter uppåt-vänster
                if not lit_top and v == 0 and c.startswith('e'):
                    c = 'e3'
                if not lit_top and v == 3 and c.startswith('e'):
                    c = 'e2'
                px(lay, X, Y, c)
    # gångjärnet (fast) x 0–3, y 12–15
    hinge = new(16, 32)
    grid(hinge, 0, 12, ['sss.', 'sSds', 'sdds', '.ss.'], {'s': 's4', 'S': 's2', 'd': 's5'})
    if k == 0:
        # beslaget längs ovansidan
        hl(lay, 0, 4, 12, 's3'); px(lay, 4, 13, 's4')
    outline(lay, 'inkwarm')
    out = new(16, 32)
    out.alpha_composite(lay)
    if k > 0:
        outline(hinge, 'ink')
        out.alpha_composite(hinge)
        # trästump under gångjärnet (karmen)
    else:
        lay2 = new(16, 32)
        grid(lay2, 0, 13, ['sS', 'dd'], {'s': 's4', 'S': 's2', 'd': 's5'})
        out.alpha_composite(lay2)
    return out


# ---------------------------------------------------------------- stupröret
def spout_frame(k):
    lay = new(16, 16)
    G = ['v1', 'v2', 'v3', 'v4']

    def cylc(x, x0, x1):
        t = (x - x0) / max(1.0, x1 - x0)
        v = abs(t - 0.25) * 1.6
        return G[max(0, min(3, int(v * 3.2)))]
    # tratten: väggar x 0–1 / 14–15, öppning x 2–13 (insidan syns mörk)
    for y in range(0, 6):
        for x in range(16):
            if x <= 1:
                c = 'v2' if x == 0 else 'v3'
            elif x >= 14:
                c = 'v3' if x == 14 else 'v4'
            else:
                c = ['cu3', 'v4', mix('v4', 'ink', 0.5), 'ink', 'ink2', 'ink2'][y]
                if y == 5 and 5 <= x <= 10:
                    c = 'w5' if x in (6, 7, 8) else 'ink'
            px(lay, x, y, c)
    hl(lay, 0, 15, 0, 'cu2'); px(lay, 0, 0, 'cu1'); px(lay, 1, 0, 'cu1'); px(lay, 15, 0, 'cu3'); px(lay, 14, 0, 'cu3')
    hl(lay, 2, 13, 1, 'v4')
    px(lay, 0, 2, 'v1'); px(lay, 0, 3, 'v1')
    # konen smalnar mot röret
    for y, (a, b) in ((6, (1, 14)), (7, (2, 13)), (8, (3, 12))):
        for x in range(a, b + 1):
            px(lay, x, y, cylc(x, a, b))
    hl(lay, 1, 14, 6, 'v2'); px(lay, 1, 6, 'v1'); px(lay, 13, 6, 'v3'); px(lay, 14, 6, 'v4')
    # kopparband vid fogen
    for x in range(4, 12):
        px(lay, x, 9, 'cu2' if x < 6 else ('cu3' if x < 10 else 'cu4'))
    # röret ner
    for y in range(10, 12):
        for x in range(4, 12):
            px(lay, x, y, cylc(x, 4, 11))
    # kröken
    if k in (0, 3):
        right = k == 0
        def P(x, y, c):
            px(lay, x if right else 15 - x, y, c)
        for y in range(10, 15):
            for x in range(4, 16):
                # rundat nedre hörn
                if y >= 13 and x < 4 + (y - 12):
                    continue
                if x < 8 and y < 10:
                    continue
                # tjocklek lodrätt: ljust överst
                r = y - 10
                c = ['v2', 'v2', 'v3', 'v3', 'v4'][r]
                if x < 12 and y < 12 and x < 12:
                    c = cylc(x if right else 15 - x, 4, 11) if y < 12 else c
                P(x, y, c)
        # topp av armen (ljus)
        for x in range(9, 15):
            P(x, 10, 'v1' if x < 12 else 'v2')
        # utloppet: kopparring med mörk öppning
        for y in range(10, 15):
            P(15, y, 'cu3'); P(14, y, 'cu2')
        for y in range(11, 14):
            P(15, y, 'ink2')
        P(14, 10, 'cu1')
        # skarven
        for y in range(10, 15):
            P(9, y, 'v4' if y > 10 else 'v3')
    else:
        right = k == 1
        cx = 11 if right else 4
        # armen pekar snett mot betraktaren: kort stump + rund mynning framifrån
        for y in range(10, 15):
            for x in range(4, 12):
                px(lay, x, y, cylc(x, 4, 11))
        ell(lay, cx, 12.2, 2.6, 2.6, 'cu3')
        ell(lay, cx - 0.4, 11.8, 2.2, 2.2, 'cu2')
        ell(lay, cx + 0.2, 12.4, 1.4, 1.4, 'ink2')
        px(lay, cx - 2, 11, 'cu1')
    # blänk på tratten
    px(lay, 1, 7, 'w1')
    outline(lay, 'ink')
    return lay


# ---------------------------------------------------------------- tegel och sten
def brick_tile(var='a', cap=False):
    """Murat tegel: fyra rader stenar (8×3) med ljus överkant, mörk fog och varierad ton. Kaklas i alla led."""
    im = new(16, 16)
    B = [('#f0845c', '#d9604c', '#b84648'), ('#e5744f', '#cc5449', '#a83e46'), ('#f8a070', '#e5744f', '#c04f47'), ('#cc5a50', '#b0444a', '#8c3446')]
    FOG = '#7a2f44'
    val = {'a': (0, 1, 2, 0, 1, 3, 0, 1), 'b': (1, 0, 0, 3, 2, 1, 1, 0), 'c': (2, 1, 1, 0, 0, 2, 3, 1)}[var]
    for y in range(16):
        r, ry = y // 4, y % 4
        off = 4 if r % 2 else 0
        for x in range(16):
            bx = (x + off) % 8
            hi, mid, lo = B[val[r * 2 + ((x + off) // 8) % 2]]
            if ry == 3 or bx == 7:
                c = FOG
            elif ry == 0:
                c = hi if bx < 6 else mid
            elif bx == 0:
                c = hi if ry == 1 else mid
            elif ry == 2 or bx == 6:
                c = lo
            else:
                c = mid
            px(im, x, y, c)
    if var == 'b' and not cap:
        grid(im, 8, 8, ['..gg..', '.gGGg.', 'gGhGGk', '.kGkk.', '..k...'], {'g': 'g3', 'G': 'g4', 'h': 'g2', 'k': 'g5'})
        px(im, 11, 8, 'p2'); px(im, 11, 9, 'y3')
    if var == 'c' and not cap:
        for (x, y) in ((5, 4), (4, 5), (5, 6), (12, 12), (11, 13)):
            px(im, x, y, FOG)
    if cap:
        for x in range(16):
            px(im, x, 0, '#fffbea' if x % 8 < 5 else '#f0e6d6')
            px(im, x, 1, '#e4dccb' if x % 8 != 7 else '#a99ba0')
            px(im, x, 2, '#beb2a6' if x % 8 != 7 else '#7d6f86')
            px(im, x, 3, '#6b4a5c')
        grid(im, 9, 0, ['.gg.g.', 'gGGgGg', '.k.kG.', '....k.'], {'g': 'g2', 'G': 'g4', 'k': 'g5'})
        px(im, 1, 1, 'g3'); px(im, 0, 1, 'g4'); px(im, 0, 2, 'g5')
    return im


def ledge_tile():
    """Stenhylla på två snidade konsoler."""
    lay = new(16, 16)
    for x in range(16):
        px(lay, x, 0, '#fffbea' if x < 11 else '#f0e6d6')
        px(lay, x, 1, '#e4dccb' if x < 14 else '#cbbfb4')
        px(lay, x, 2, '#beb2a6'); px(lay, x, 3, '#948894')
    for cx in (3, 12):
        grid(lay, cx - 2, 4, ['Sssd', 'Ssd.', '.sd.'], {'S': '#e4dccb', 's': '#beb2a6', 'd': '#7d6f86'})
    outline(lay, 'ink')
    return lay


PANNA = ['#ffc09a', '#f8946c', '#e5704f', '#c4504a', '#93354a', '#6c2742']


def slope_tile(left=False):
    """Lutande tegeltak: vattnet rinner på diagonalen. Pannrader med ljus nederkant."""
    lay = new(16, 16)
    for y in range(16):
        for x in range(16):
            xx = 15 - x if left else x
            d = y - xx
            if d < 0:
                continue
            r = y % 4
            k = (xx + (y // 4) * 2) % 4
            if d == 0:
                c = selout(col(PANNA[1]), not left)
            elif d == 1:
                c = PANNA[0] if left is False or y % 4 < 2 else PANNA[1]
            elif d == 2:
                c = PANNA[1]
            elif r == 3:
                c = PANNA[4]
            elif k == 3:
                c = PANNA[4] if r else PANNA[3]
            elif r == 0:
                c = PANNA[1] if k == 0 else PANNA[2]
            else:
                c = PANNA[2] if k < 2 else PANNA[3]
            px(lay, x, y, c)
    return lay


def roof_tile(var='a'):
    """Takets rutor: nockrad y 0–3, sedan två rader välvda pannor (8 breda) med rund nederkant."""
    im = new(16, 16)
    R = PANNA
    for x in range(16):
        k = x % 8
        px(im, x, 0, '#ffe0bc' if 0 < k < 6 else R[0])
        px(im, x, 1, R[1] if k < 5 else R[2])
        px(im, x, 2, R[2] if k < 6 else R[3])
        px(im, x, 3, R[5])
        if k == 7:
            px(im, x, 0, R[2]); px(im, x, 1, R[3]); px(im, x, 2, R[4])
    KANT = [1, 0, 0, 0, 0, 0, 1, 9]                 # rundningen nedtill per kolumn
    for row, y0 in ((0, 4), (1, 10)):
        off = 0 if row == 0 else 4
        for j in range(6):
            for x in range(16):
                k = (x + off) % 8
                n = 5 - KANT[k]
                if k == 7 or j > n:
                    c = R[5] if j >= 4 or k != 7 else R[4]
                elif j == n:
                    c = R[4] if k > 3 else R[3]
                elif j == 0:
                    c = R[4] if k > 0 else R[3]     # raden ovanför skuggar
                elif k == 0:
                    c = R[1]
                elif k in (1, 2):
                    c = R[0] if (k == 1 and 1 < j < 4) else R[1]
                elif k < 5:
                    c = R[2]
                else:
                    c = R[3]
                px(im, x, y0 + j, c)
    if var == 'b':
        grid(im, 9, 6, ['.gGg.', 'gGhGk', '.kGk.'], {'g': 'g3', 'G': 'g4', 'h': 'g2', 'k': 'g5'})
        px(im, 11, 6, 'y2'); px(im, 2, 12, 'w2'); px(im, 3, 12, 'w1'); px(im, 2, 13, 'w3')
    return im


def roof_edge(side='l'):
    im = roof_tile('a')
    L = side == 'l'

    def P(x, y, c):
        px(im, x if L else 15 - x, y, c)

    def E(x, y):
        px(im, x if L else 15 - x, y, CLEAR)
    # gaveländen: takpannorna slutar med en rak vindskiva (x 3–4), rundat hörn vid åsen
    for y in range(16):
        for x in range(0, 3):
            E(x, y)
    E(3, 0); E(3, 1) if False else None
    for y in range(0, 16):
        P(2, y, 'inkwarm')
        P(3, y, ('e2' if y % 5 else 'e1') if L else 'e4')
        P(4, y, 'e3' if L else 'e3')
    E(2, 0); P(3, 0, 'inkwarm'); P(4, 0, 's2' if L else 's3')
    # liten hängränna vid takfoten som sticker ut och droppar
    for x in range(0, 7):
        P(x, 11, 'ink')
        P(x, 12, 'cu2' if x < 3 else 'cu3')
        P(x, 13, 'cu4' if x < 5 else 'cu5')
        P(x, 14, 'ink')
    P(0, 12, 'cu3'); P(0, 13, 'cu5'); P(1, 12, 'cu1'); P(2, 12, 'white')
    for y in range(11, 15):
        pass
    P(1, 15, 'w2')
    for y in (15,):
        P(0, y, CLEAR); P(2, y, CLEAR)
    return im


# ---------------------------------------------------------------- ringar och effekter
def ring_frames(kind):
    out = []
    for f in range(4):
        im = new(20, 20)
        cx = cy = 9.5
        if kind == 'hint':
            r = 7.6 + [0, 0.6, 1.0, 0.6][f]
            glow = [150, 190, 230, 190][f]
            for y in range(20):
                for x in range(20):
                    d = math.hypot(x - cx, y - cy)
                    e = abs(d - r)
                    if e < 0.75:
                        im.putpixel((x, y), A('y3' if y > cy + 2 else 'y1', 255))
                    elif e < 1.6:
                        im.putpixel((x, y), A('y3', glow))
                    elif d < r - 1.4:
                        a = int(40 + 30 * (d / r))
                        im.putpixel((x, y), A('y1', int(a * glow / 230)))
                    elif e < 2.4 and d > r:
                        im.putpixel((x, y), A('o3', glow // 3))
        else:
            r = [3.0, 5.2, 7.2, 8.8][f]
            a = [255, 230, 160, 90][f]
            w = [1.3, 1.1, 0.9, 0.8][f]
            for y in range(20):
                for x in range(20):
                    d = math.hypot(x - cx, y - cy)
                    if abs(d - r) < w:
                        im.putpixel((x, y), A('white', a))
                    elif abs(d - r) < w + 0.9 and f < 3:
                        im.putpixel((x, y), A('n2', a // 3))
        out.append(im)
    return strip(out)


def tap_mark():
    fr = []
    for f in range(2):
        im = new(6, 6)
        # kopparnit nere till vänster
        grid(im, 0, 2, ['.ii.', 'icCi', 'iCDi', '.ii.'], {'i': 'ink', 'c': 'cu1' if f else 'cu2', 'C': 'cu3', 'D': 'cu4'})
        if f:
            px(im, 1, 3, 'white')
        # böjd pil uppe till höger
        a = 'y1' if f else 'n1'
        for (x, y) in ((3, 0), (4, 0), (5, 1), (5, 2)):
            px(im, x, y, a)
        px(im, 4, 2, a); px(im, 5, 3, a)
        fr.append(im)
    return strip(fr)


def splash():
    fr = []
    shapes = [
        ['..........', '..........', '..........', '....ww....', '...wWWw...', '..wnnnnw..'],
        ['..........', '..w....w..', '...w..w...', '..wW..Ww..', '.w.nnnn.w.', '..........'],
        ['.w......w.', '..........', '...w..w...', '.w......w.', '..n....n..', '..........'],
        ['..........', 'w........w', '..........', '..W....W..', '..........', '..........'],
    ]
    for rows in shapes:
        im = new(10, 6)
        grid(im, 0, 0, rows, {'w': 'w2', 'W': 'w1', 'n': 'w3'})
        fr.append(im)
    return strip(fr)


def spill():
    fr = []
    shapes = [
        ['...ww...', '..wWWw..', '..wWwn..', '..wwnn..', '...nn...', '........', '........', '........'],
        ['........', '...w....', '..wWw...', '..wWn...', '..wwn...', '...n....', '........', '........'],
        ['........', '........', '...w....', '...W....', '..wwn...', '...n....', '...n....', '........'],
        ['........', '........', '........', '...w....', '........', '...W....', '........', '...n....'],
    ]
    for rows in shapes:
        im = new(8, 8)
        grid(im, 0, 0, rows, {'w': 'w2', 'W': 'w1', 'n': 'w3'})
        fr.append(im)
    return strip(fr)


# ---------------------------------------------------------------- pumpen och utloppet (Pumphuset, rapporten s1)
def pump_frame(k):
    """k = 0 av (vattnet faller igenom) … 3 på (tratt med pumphus under). Kopparstolpar på sidorna."""
    lay = new(16, 16)
    # stolparna
    for y in range(16):
        px(lay, 0, y, 'cu2'); px(lay, 1, y, 'cu3'); px(lay, 14, y, 'cu3'); px(lay, 15, y, 'cu4')
    for y in (0, 6, 15):
        hl(lay, 0, 1, y, 'cu1'); hl(lay, 14, 15, y, 'cu3')
    # nitar
    for y in (3, 11):
        px(lay, 0, y, 'cu1'); px(lay, 15, y, 'cu5')
    hgt = [0, 4, 8, 10][k]
    if k == 3:
        # trattens mörka insida
        hl(lay, 2, 13, 0, 'cu2')
        for y in range(1, 6):
            hl(lay, 2, 13, y, ['cu4', mix('cu5', 'ink', 0.4), 'ink', 'ink2', 'ink2'][y - 1])
        for x in (6, 7, 8):
            px(lay, x, 5, 'w5')
    # pumphuset (glider upp underifrån när pumpen slås på)
    if hgt:
        y0 = 16 - hgt
        for y in range(y0, 16):
            for x in range(2, 14):
                t = (x - 2) / 11.0
                c = 'cu2' if t < 0.25 else 'cu3' if t < 0.7 else 'cu4'
                if y == y0:
                    c = 'cu1' if t < 0.6 else 'cu2'
                px(lay, x, y, c)
        if hgt >= 8:
            # rött ratt-hjul och en lampa
            cy = y0 + 4
            for (dx, dy) in ((0, -2), (-2, 0), (2, 0), (0, 2), (-1, -1), (1, -1), (-1, 1), (1, 1)):
                px(lay, 7 + dx, cy + dy, 'r3' if dy < 1 else 'r4')
            px(lay, 7, cy, 'r5')
            hl(lay, 10, 11, y0 + 2, 'g2' if k == 3 else 's4'); px(lay, 10, y0 + 1, 'g1' if k == 3 else 's3')
        hl(lay, 2, 13, 15, 'cu5')
    else:
        # avslagen: ett galler mellan stolparna visar att vattnet går rakt igenom
        for x in range(3, 13, 3):
            px(lay, x, 15, 'cu4'); px(lay, x, 14, 'cu3')
    outline(lay, 'inkwarm')
    return lay


def outlet_tile():
    """Pumpens utlopp: ett kopparmunstycke överst i rutan med öppningen nedåt (röret kommer från sidan)."""
    lay = new(16, 16)
    for y in range(0, 8):
        a, b = (4, 11) if y < 6 else (5, 10)
        for x in range(a, b + 1):
            t = (x - a) / max(1.0, b - a)
            px(lay, x, y, 'cu1' if t < 0.2 else 'cu2' if t < 0.55 else 'cu3' if t < 0.85 else 'cu4')
    hl(lay, 3, 12, 2, 'cu3'); hl(lay, 3, 12, 3, 'cu4')     # band
    hl(lay, 6, 9, 7, 'ink2'); px(lay, 7, 7, 'w5')           # öppningen
    outline(lay, 'inkwarm')
    return lay


# ---------------------------------------------------------------- Frostkvarteret och Ångbacken (rapporten s5)
def heater_frame(k):
    """Kaminen: en låg gjutjärnsspis i rutans nedre halva. k = 0 släckt … 3 tänd (luckan glöder, rök ur röret)."""
    lay = new(16, 16)
    # rökröret
    for y in range(3, 8):
        hl(lay, 10, 11, y, 's3' if y > 3 else 's2'); px(lay, 12, y, 's4')
    hl(lay, 9, 12, 3, 's2')
    # kroppen
    for y in range(8, 15):
        for x in range(2, 14):
            t = (x - 2) / 11.0
            px(lay, x, y, 's3' if t < 0.2 else 's4' if t < 0.75 else 's5')
    hl(lay, 1, 14, 8, 's2'); hl(lay, 1, 14, 9, 's3'); px(lay, 1, 8, 's1')
    # benen
    px(lay, 3, 15, 's5'); px(lay, 12, 15, 's5')
    # luckan
    glow = [None, ('r5', 'r4', 't4'), ('r4', 'o3', 'r3'), ('o3', 'o1', 'o2')][k]
    for y in range(10, 14):
        for x in range(5, 11):
            if glow is None:
                c = 'ink2' if y > 10 else 'ink'
            else:
                c = glow[0] if y == 13 else glow[1] if (x in (7, 8) and y >= 11) else glow[2]
            px(lay, x, y, c)
    hl(lay, 5, 10, 10, 's2' if glow is None else glow[0])
    if k == 3:
        px(lay, 6, 12, 'y1'); px(lay, 9, 11, 'y2')
    outline(lay, 'inkwarm')
    return lay


def ice_frame(k):
    """Isblocket: k = 0 fruset (fyller rutan) … 3 smält (bara en pöl och några skärvor kvar)."""
    lay = new(16, 16)
    top = [0, 5, 10, 16][k]
    for y in range(top, 16):
        for x in range(16):
            t = (x + (y - top) * 0.6) / 22.0
            c = '#f4ffff' if t < 0.14 else '#cdf4fa' if t < 0.44 else '#9fdcf0' if t < 0.74 else '#74bce2'
            if 0.30 < t < 0.36 or 0.52 < t < 0.55:
                c = '#eefcff'
            px(lay, x, y, c)
    if k < 3:
        hl(lay, 0, 15, top, 'n1')
        # sprickor och glans
        if top < 12:
            for i, (x, y) in enumerate(((4, top + 3), (5, top + 4), (6, top + 4), (7, top + 5), (11, top + 2), (11, top + 3), (12, top + 4))):
                if y < 16:
                    px(lay, x, y, 'n5' if i % 2 else 'n4')
            px(lay, 2, top + 1, 'n1'); px(lay, 3, top + 1, 'n1'); px(lay, 2, top + 2, 'n1')
        if k:
            # smältvatten som droppar från kanten
            for x in (3, 9, 13):
                if top - 1 >= 0:
                    px(lay, x, top - 1, 'w3')
    else:
        # pölen och skärvor i hörnen
        hl(lay, 2, 13, 15, 'w3'); hl(lay, 4, 11, 14, 'w2')
        for (x, y) in ((0, 13), (0, 14), (1, 14), (15, 13), (15, 14), (14, 14)):
            px(lay, x, y, 'n3')
    outline(lay, 'n6')
    return lay


def kettle_frame(k):
    """Ångpannan: tratt överst, en rund kopparpanna under och en ångventil på ena axeln.
    k = 0 ventilen åt höger … 3 åt vänster (1–2: på väg över toppen)."""
    lay = new(16, 16)
    # tratten (järn), insidan mörk
    for y in range(0, 6):
        for x in range(16):
            if x <= 1:
                c = 's2' if x == 0 else 's3'
            elif x >= 14:
                c = 's4' if x == 14 else 's5'
            else:
                c = ['s3', 's5', mix('s5', 'ink', 0.5), 'ink', 'ink2', 'ink2'][y]
            px(lay, x, y, c)
    hl(lay, 0, 15, 0, 's2'); px(lay, 0, 0, 's1'); px(lay, 1, 0, 's1')
    # pannan
    for y in range(6, 15):
        w = [12, 14, 14, 14, 14, 14, 14, 12, 10][y - 6]
        a = 8 - w // 2
        for x in range(a, a + w):
            t = (x - a) / max(1.0, w - 1)
            c = 'cu1' if t < 0.15 else 'cu2' if t < 0.45 else 'cu3' if t < 0.8 else 'cu4'
            px(lay, x, y, c)
    # nitband och en mätare snett åt sidan
    hl(lay, 2, 13, 9, 'cu4')
    for x in (2, 5, 8, 11):
        px(lay, x, 9, 'cu5')
    side = {0: 1, 1: 1, 2: -1, 3: -1}[k]
    def V(x, y, c):
        px(lay, x if side > 0 else 15 - x, y, c)
    gx = 4 if side > 0 else 10
    px(lay, gx, 11, 'n1'); px(lay, gx + 1, 11, 'n1'); px(lay, gx, 12, 'n2'); px(lay, gx + 1, 12, 'r4')
    # elden under
    hl(lay, 5, 10, 15, 'r3'); px(lay, 7, 15, 'o2'); px(lay, 8, 15, 'y2')
    # ångventilen: ett grovt rör från pannans axel, snett uppåt (k 0/3) eller rakt upp (k 1/2)
    if k in (0, 3):
        for (x, y) in ((12, 7), (13, 6), (14, 5), (15, 4)):
            V(x, y, 's2'); V(x, y + 1, 's3'); V(x - 1, y + 1, 's4')
        V(15, 3, 's1'); V(14, 3, 's2'); V(15, 2, 's2')
    else:
        for y in range(2, 8):
            V(12, y, 's2'); V(13, y, 's3'); V(14, y, 's4')
        V(12, 1, 's1'); V(13, 1, 's1'); V(14, 1, 's2')
    outline(lay, 'inkwarm')
    return lay


def planka():
    """Träplankor 32×16 som kaklas: två brädor med ådring och spikar."""
    im = new(32, 16)
    B = ['#a5683c', '#8f5633', '#7a4530', '#552a26']
    for y in range(16):
        r, off = y // 8, y % 8
        for x in range(32):
            c = B[0] if off == 0 else B[3] if off == 7 else B[2] if off == 6 else B[1]
            if (x + r * 16) % 32 == 0 and off < 7:
                c = B[3]
            elif (x + r * 16) % 32 == 1 and 0 < off < 6:
                c = B[0]
            elif off in (2, 4) and (x * 5 + y * 11) % 32 < 13 and (x + r * 16) % 32 > 3:
                c = B[2] if off == 4 else '#9a5f38'
            px(im, x, y, c)
        if off == 3:
            for x in (3 + (16 if r else 0), 29 - (16 if r else 0)):
                px(im, x % 32, y, '#fab469'); px(im, x % 32, y + 1, '#552a26')
    return im


# ---------------------------------------------------------------- bygg
def build(reg):
    g, gf = gutters()
    reg.add('gutter', g, 'board', 5, 20)
    reg.add('gutter_fixed', gf, 'board', 2, 1)
    reg.add('leaf_r', strip([leaf_frame(k) for k in range(4)]), 'board', 4, 16)
    reg.add('leaf_l', strip([leaf_frame(k, True) for k in range(4)]), 'board', 4, 16)
    reg.add('hatch', strip([hatch_frame(k) for k in range(4)]), 'board', 4, 16)
    reg.add('spout', strip([spout_frame(k) for k in range(4)]), 'board', 4, 12)
    reg.add('pump', strip([pump_frame(k) for k in range(4)]), 'board', 4, 12)
    reg.add('pump_out', outlet_tile(), 'board')
    reg.add('heater', strip([heater_frame(k) for k in range(4)]), 'board', 4, 12)
    reg.add('ice', strip([ice_frame(k) for k in range(4)]), 'board', 4, 12)
    reg.add('kettle', strip([kettle_frame(k) for k in range(4)]), 'board', 4, 12)
    reg.add('brick_a', brick_tile('a'), 'board')
    reg.add('brick_b', brick_tile('b'), 'board')
    reg.add('brick_c', brick_tile('c'), 'board')
    reg.add('brick_cap', brick_tile('a', cap=True), 'board')
    reg.add('ledge', ledge_tile(), 'board')
    reg.add('planka', planka(), 'board')
    reg.add('slope_r', slope_tile(False), 'board')
    reg.add('slope_l', slope_tile(True), 'board')
    reg.add('roof_a', roof_tile('a'), 'board')
    reg.add('roof_b', roof_tile('b'), 'board')
    reg.add('roof_edge_l', roof_edge('l'), 'board')
    reg.add('roof_edge_r', roof_edge('r'), 'board')
    reg.add('hint_ring', ring_frames('hint'), 'board', 4, 6, clean=False)
    reg.add('tap_ring', ring_frames('tap'), 'board', 4, 12, clean=False)
    reg.add('tap_mark', tap_mark(), 'board', 2, 2)
    reg.add('splash', splash(), 'board', 4, 14)
    reg.add('spill', spill(), 'board', 4, 10)


def geometry_overlay(im, name, k):
    """Rita spelets geometri (rött) ovanpå en förstorad ruta för granskning."""
    S = 8
    b = big(im, S, '#5b7f99').convert('RGB')
    d = ImageDraw.Draw(b)
    red = (255, 40, 40)
    if name == 'gutter':
        s = [0.4, 0.2, 0.0, -0.2, -0.4][k]
        d.line([(0, (7 - s * 7.5) * S + S / 2), (16 * S, (7 + s * 7.5) * S + S / 2)], fill=red, width=1)
    if name == 'leaf_r' and k == 3:
        d.line([(0, 4 * S), (16 * S, 8.27 * S)], fill=red)
    if name == 'leaf_l' and k == 3:
        d.line([(16 * S, 4 * S), (0, 8.27 * S)], fill=red)
    if name in ('leaf_r', 'leaf_l') and k == 0:
        x0 = 0 if name == 'leaf_r' else 11
        d.rectangle([x0 * S, 0, (x0 + 5) * S - 1, 16 * S - 1], outline=red)
    if name == 'hatch':
        if k == 0:
            d.rectangle([0, 12 * S, 16 * S - 1, 16 * S - 1], outline=red)
        if k == 3:
            d.rectangle([0, 12 * S, 4 * S - 1, 32 * S - 1], outline=red)
    if name == 'spout':
        d.rectangle([2 * S, 0, 14 * S - 1, 6 * S - 1], outline=red)
        d.rectangle([4 * S, 6 * S, 12 * S - 1, 10 * S - 1], outline=(255, 160, 40))
        if k == 0:
            d.rectangle([15 * S, 10 * S, 16 * S - 1, 15 * S - 1], outline=red)
        if k == 3:
            d.rectangle([0, 10 * S, S - 1, 15 * S - 1], outline=red)
    if name == 'slope_r':
        d.line([(0, 0), (16 * S, 16 * S)], fill=red)
    if name == 'slope_l':
        d.line([(16 * S, 0), (0, 16 * S)], fill=red)
    return b


def previews(reg):
    I = reg.images
    tiles = []
    for n in ('gutter', 'gutter_fixed', 'leaf_r', 'leaf_l', 'spout'):
        tiles += frames_of(I[n], 16)
    preview('a_board_pieces', tiles, scale=6, cols=5)
    preview('a_board_hatch', frames_of(I['hatch'], 16), scale=6, cols=4)
    static = [I[n] for n in ('brick_a', 'brick_b', 'brick_c', 'brick_cap', 'ledge', 'slope_r', 'slope_l',
                              'roof_a', 'roof_b', 'roof_edge_l', 'roof_edge_r')]
    preview('a_board_tiles', static, scale=6, cols=6)
    fx = frames_of(I['hint_ring'], 20) + frames_of(I['tap_ring'], 20)
    preview('a_board_rings', fx, scale=6, cols=8, bg='#3f5d78')
    small = frames_of(I['tap_mark'], 6) + frames_of(I['splash'], 10) + frames_of(I['spill'], 8)
    preview('a_board_fx', small, scale=8, cols=10, bg='#3f5d78')
    # geometrikontroll
    sheets = []
    for n, fw, cnt in (('gutter', 16, 5), ('leaf_r', 16, 4), ('leaf_l', 16, 4), ('hatch', 16, 4), ('spout', 16, 4),
                       ('slope_r', 16, 1), ('slope_l', 16, 1)):
        for k, f in enumerate(frames_of(I[n], fw)[:cnt]):
            sheets.append(geometry_overlay(f, n, k))
    W = sum(s.width + 6 for s in sheets[:5])
    rows = [sheets[i:i + 5] for i in range(0, len(sheets), 5)]
    H = sum(max(s.height for s in r) + 6 for r in rows)
    sheet = Image.new('RGB', (max(sum(s.width + 6 for s in r) for r in rows), H), (40, 50, 60))
    y = 0
    for r in rows:
        x = 0
        for s in r:
            sheet.paste(s, (x, y)); x += s.width + 6
        y += max(s.height for s in r) + 6
    sheet.save(os.path.join(PREV, 'a_board_geometry.png'))
    # en provbana: allt ihop mot himlen
    demo = board_demo(reg)
    save_prev('a_board_demo', demo, 3)
    for n, fw in (('gutter', 16), ('leaf_r', 16), ('hatch', 16), ('spout', 16), ('hint_ring', 20), ('tap_ring', 20)):
        fr = frames_of(I[n], fw)
        seq = fr + fr[-2:0:-1] if n not in ('hint_ring', 'tap_ring') else fr
        gif('a_' + n, seq, scale=6, ms=120)


def board_demo(reg):
    """Liten provscen 11×13 rutor (176×208) + takrad, för att se bitarna ihop."""
    import bg as BG
    I = reg.images
    W, H = 176, 240
    im = new(W, H)
    sky = BG.sky_strip(H)
    for x in range(0, W, 8):
        im.alpha_composite(sky.crop((0, 300 - H, 8, 300)), (x, 0))
    far = BG.city_far(); near = BG.city_near()
    for x in range(0, W, 128):
        im.alpha_composite(far, (x, H - 16 - 90 - 30))
        im.alpha_composite(near, (x, H - 16 - 120 + 8))

    def put(n, c, r, f=0, fw=16):
        src = I[n]
        if src.width > fw:
            src = src.crop((f * fw, 0, f * fw + fw, src.height))
        im.alpha_composite(src, (c * 16, r * 16))
    for r in range(4, 13):
        put('brick_a' if r % 3 else 'brick_b', 0, r)
    put('brick_cap', 0, 3)
    put('brick_c', 0, 8)
    put('gutter', 1, 3, 0); put('gutter', 2, 3, 0)
    put('gutter_fixed', 3, 4, 0)
    put('leaf_r', 5, 5, 3); put('leaf_l', 8, 5, 3)
    put('leaf_r', 5, 8, 0)
    put('hatch', 6, 6, 0); put('hatch', 7, 6, 3)
    put('spout', 9, 7, 0); put('spout', 2, 9, 3)
    put('ledge', 3, 10); put('ledge', 4, 10)
    put('slope_r', 9, 3); put('slope_l', 10, 2)
    put('gutter', 4, 7, 2); put('gutter', 6, 9, 4)
    for c in range(11):
        n = 'roof_edge_l' if c == 0 else ('roof_edge_r' if c == 10 else ('roof_b' if c % 4 == 2 else 'roof_a'))
        put(n, c, 13)
    put('hint_ring', 0, 0, 2, 20)
    im.alpha_composite(I['hint_ring'].crop((40, 0, 60, 20)), (14, 46))
    im.alpha_composite(I['tap_mark'].crop((0, 0, 6, 6)), (60, 72))
    return opaque(im)
