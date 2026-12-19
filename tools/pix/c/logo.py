# -*- coding: utf-8 -*-
"""C4: logotyp (192×80, genomskinlig) och appikon (ritad i 64×64, uppskalad med närmaste granne till 1024×1024,
RGB utan alfa; 180×180 nedskalad mjukt från 1024 som iOS själv gör). Kör: python tools/pix/c/logo.py"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cutil import *  # noqa: F401,F403
from cutil import new, col, px, rect, paint, circle, erode, edge, shift, outline, mix, save, PREV, ASSETS, Image
from fontlib import parse, pen
import font_big_data


# ---------------------------------------------------------------- bokstäverna
SKEL = parse(font_big_data.DATA)


def letter_mask(ch, scale, pw):
    """Logobokstav: skelettet ur font_big skalas upp och görs tjockt med en pw×pw-penna."""
    dy, rows = SKEL[ch]
    big = []
    for r in rows:
        line = ''.join(c * scale for c in r)
        big += [line] * scale
    rows = pen(big, pw, pw)
    return {(x, y) for y, r in enumerate(rows) for x, c in enumerate(r) if c == '#'}, len(rows[0]), len(rows)


def word(text, scale, pw, gap):
    ms = []; x = 0; hh = 0
    for ch in text:
        m, w, h_ = letter_mask(ch, scale, pw)
        ms.append(shift(m, x, 0)); x += w + gap; hh = max(hh, h_)
    allm = set().union(*ms)
    return allm, x - gap, hh


def shade_word(im, m, ox, oy, hh, ramp, glint=None):
    """ramp: (glans, ljus, mitt, mörk, djup). Ljus uppifrån vänster, glanslinje en bit ner."""
    gl, li, mi, dk, dp = ramp
    for (x, y) in m:
        t = y / (hh - 1)
        c = li if t < 0.30 else (mi if t < 0.72 else dk)
        if y <= 1 and (x, y - 1) not in m:
            c = gl
        if (x, y - 1) not in m:
            c = gl if t < 0.5 else li
        elif (x - 1, y) not in m and t < 0.72:
            c = gl if t < 0.3 else li
        if (x, y + 1) not in m:
            c = dp
        elif (x + 1, y) not in m and t > 0.3:
            c = dk if c != dp else dp
        if glint is not None and y == glint and (x, y - 1) in m and (x, y + 1) in m:
            c = gl
        px(im, ox + x, oy + y, c)


def drop(im, x, y, big=False):
    rows = (['.a.', 'abc', 'bcd', '.d.'] if not big else ['..a..', '.abc.', 'abbcd', 'bccdd', '.cdd.'])
    leg = {'a': 'w1', 'b': 'w2', 'c': 'w3', 'd': 'w4'}
    d = new(len(rows[0]), len(rows))
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch != '.':
                px(d, i, j, leg[ch])
    d2 = new(d.width + 2, d.height + 2); d2.alpha_composite(d, (1, 1)); outline(d2, 'ink')
    im.alpha_composite(d2, (x - 1, y - 1))


def leaf(im, x, y, flip=False, size=1):
    rows = ['..JJ', '.JjJ', 'JjJl', 'Jll.'] if size == 1 else ['...JJJ', '.JJjjJ', 'JjjJJl', 'JJJll.', 'll....']
    if flip:
        rows = [r[::-1] for r in rows]
    leg = {'j': 'g2', 'J': 'g3', 'l': 'g4'}
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch != '.':
                px(im, x + i, y + j, leg[ch])


def flower(im, cx, cy):
    """Liten rosa blomma (7×7) med gul mitt."""
    rows = ['..MM...',
            '.MmMNN.',
            'MmMnnNN',
            'MMnYonN',
            '.MnooNN',
            '.NNnNN.',
            '..NN...']
    leg = {'m': 'p1', 'M': 'p2', 'n': 'p3', 'N': 'p4', 'Y': 'y2', 'o': 'y3'}
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch != '.':
                px(im, cx - 3 + i, cy - 3 + j, leg[ch])


def gutter_arc(im, x0, x1, y_top, y_end, thick=5):
    """Kopparränna som en båge: ovansidan följer en parabel från (x0, y_end) via toppen till (x1, y_end)."""
    cxa = (x0 + x1) / 2; half = (x1 - x0) / 2
    tops = {}
    for x in range(x0, x1 + 1):
        u = (x - cxa) / half
        tops[x] = round(y_top + (y_end - y_top) * u * u)
    m = set()
    for x, yt in tops.items():
        # gör bågen sammanhängande även där den är brant
        nb = [tops.get(x - 1, yt), tops.get(x + 1, yt)]
        lo = min([yt] + nb); hi_ = max([yt] + nb)
        for y in range(min(yt, lo + 0), max(yt, hi_) + thick):
            if yt <= y < yt + thick or (lo <= y <= hi_ and y < yt + thick):
                m.add((x, y))
    for (x, y) in m:
        d = y - tops[x]
        c = ('cu1', 'cu6', 'w3', 'w2', 'cu1', 'cu2', 'cu3', 'cu4')[max(0, min(7, d))]
        px(im, x, y, c)
    # kanterna: ränna sedd snett ovanifrån – ljus läpp överst, mörk insida, vatten, framkant
    for x in (x0, x1):
        for y in range(tops[x], tops[x] + thick):
            px(im, x, y, 'cu4')
    return m, tops


def make_logo():
    W, H = 192, 80
    im = new(W, H)
    # RAINGUTTER
    m, ww, hh = word('RAINGUTTER', 2, 3, 2)
    ox = (W - ww) // 2; oy = 19
    # skugga (2 px ner) i mörk marin
    sh = new(W, H)
    paint(sh, shift(m, ox, oy + 3), 'ink2')
    outline(sh, 'ink2')
    letters = new(W, H)
    shade_word(letters, m, ox, oy, hh, ('cu1', 'cu2', 'cu3', 'cu4', 'cu5'), glint=None)
    # glansband: en ljus rad en bit ner i varje bokstav
    for (x, y) in m:
        if y == 6 and (x, y - 1) in m and (x, y + 1) in m and (x - 1, y) in m:
            px(letters, ox + x, oy + y, 'cu1')
    # lite ärg i ett par skrymslen
    for (x, y) in m:
        if y == hh - 3 and (x * 7 + y) % 23 == 0:
            px(letters, ox + x, oy + y, 'v2')
    outline(letters, 'ink')
    # rännan som en båge över ordet
    arc = new(W, H)
    am, tops = gutter_arc(arc, 4, W - 5, 1, 22, 8)
    outline(arc, 'ink')
    # fästen som håller rännan (små järnkrokar uppåt)
    im.alpha_composite(sh)
    im.alpha_composite(arc)
    im.alpha_composite(letters)
    # droppar som faller från rännans ändar och undersida
    for (x, y, b) in ((5, 32, True), (6, 41, False), (W - 8, 31, True), (W - 8, 40, False), (W - 7, 47, False),
                      (36, 16, False), (150, 15, False), (96, 11, False)):
        drop(im, x, y, b)
    # GARDENS
    g, gw, gh = word('GARDENS', 1, 3, 2)
    gx = (W - gw) // 2; gy = 52
    gs = new(W, H)
    paint(gs, shift(g, gx, gy + 2), 'ink2')
    outline(gs, 'ink2')
    gl_ = new(W, H)
    shade_word(gl_, g, gx, gy, gh, ('g1', 'g2', 'g3', 'g4', 'g5'))
    outline(gl_, 'inkgreen')
    im.alpha_composite(gs)
    im.alpha_composite(gl_)
    # blad och blomma
    deco = new(W, H)
    leaf(deco, gx - 9, gy + 1, flip=False, size=2)
    leaf(deco, gx - 6, gy + 7, flip=True, size=1)
    # stjälk och blomma efter S
    sx = gx + gw + 4
    for y in range(gy + 4, gy + gh):
        px(deco, sx, y, 'g4')
    leaf(deco, sx + 1, gy + 7, flip=False, size=1)
    flower(deco, sx, gy + 1)
    outline(deco, 'inkgreen')
    im.alpha_composite(deco)
    return im


def make_logo_rain():
    """«Let It Rain» (namnbytet i 1.2, NAMNVAL.md): samma rännbåge och droppar, «LET IT» i vattenblått och «RAIN» stort
    i koppar, med blad och en blomma vid sidorna."""
    W, H = 192, 80
    im = new(W, H)
    arc = new(W, H)
    gutter_arc(arc, 4, W - 5, 1, 22, 8)
    outline(arc, 'ink')
    im.alpha_composite(arc)
    for (x, y, b) in ((5, 32, True), (6, 41, False), (W - 8, 31, True), (W - 8, 40, False), (W - 7, 47, False),
                      (36, 16, False), (150, 15, False), (96, 11, False)):
        drop(im, x, y, b)
    # LET IT
    l1, w1, h1 = word('LET', 1, 3, 2)
    l2, w2, h2 = word('IT', 1, 3, 2)
    sp = 8
    tx = (W - (w1 + sp + w2)) // 2; ty = 17
    m1 = shift(l1, tx, 0) | shift(l2, tx + w1 + sp, 0)
    s1 = new(W, H); paint(s1, shift(m1, 0, ty + 2), 'ink2'); outline(s1, 'ink2')
    t1 = new(W, H); shade_word(t1, m1, 0, ty, max(h1, h2), ('w1', 'w2', 'w3', 'w4', 'w5')); outline(t1, 'ink')
    im.alpha_composite(s1); im.alpha_composite(t1)
    # RAIN
    m, ww, hh = word('RAIN', 3, 3, 3)
    ox = (W - ww) // 2; oy = 36
    sh = new(W, H); paint(sh, shift(m, ox, oy + 3), 'ink2'); outline(sh, 'ink2')
    letters = new(W, H)
    shade_word(letters, m, ox, oy, hh, ('cu1', 'cu2', 'cu3', 'cu4', 'cu5'))
    for (x, y) in m:
        if y == 8 and (x, y - 1) in m and (x, y + 1) in m and (x - 1, y) in m:
            px(letters, ox + x, oy + y, 'cu1')
        if y == hh - 3 and (x * 7 + y) % 23 == 0:
            px(letters, ox + x, oy + y, 'v2')
    outline(letters, 'ink')
    im.alpha_composite(sh); im.alpha_composite(letters)
    # blad till vänster, blomma på stjälk till höger
    deco = new(W, H)
    leaf(deco, ox - 15, oy + hh - 13, flip=False, size=2)
    leaf(deco, ox - 10, oy + hh - 7, flip=True, size=1)
    sx = ox + ww + 8
    for y in range(oy + 10, oy + hh):
        px(deco, sx, y, 'g4')
    leaf(deco, sx + 1, oy + hh - 8, flip=False, size=1)
    flower(deco, sx, oy + 7)
    outline(deco, 'inkgreen')
    im.alpha_composite(deco)
    return im


# ---------------------------------------------------------------- appikonen
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


def app_icon():
    N = 64
    im = Image.new('RGBA', (N, N), col('n7'))
    # himmel: n8 överst -> n6 nedtill, ordnad dithering
    stops = ['n8', 'n7', 'n6', 'n6']
    for y in range(N):
        t = y / (N - 1) * (len(stops) - 1.0001)
        k = int(t); f = t - k
        for x in range(N):
            c = stops[k + 1] if f * 16 > BAYER[y % 4][x % 4] else stops[k]
            px(im, x, y, c)
    # regnstreck
    for (x, y) in ((50, 3), (58, 9), (40, 2), (12, 22), (6, 36), (60, 18), (46, 14), (30, 6), (2, 50), (10, 58)):
        for k in range(3):
            px(im, x - k, y + 2 * k, 'n5'); px(im, x - k, y + 2 * k + 1, 'n5')
    # hus till höger med varmt fönster
    rect(im, 46, 22, 18, 42, 'n8')
    for x in range(44, 64):
        px(im, x, 21, 'ink2')
    for k in range(6):
        rect(im, 44 + k, 21 - k, 20 - 2 * k if 20 - 2 * k > 0 else 1, 1, 'n8')
    # fönsterglöd
    for rr, t in ((9.5, 0.16), (7.5, 0.30)):
        for (x, y) in circle(55.5, 33.5, rr):
            if 0 <= x < N and 0 <= y < N:
                im.putpixel((x, y), mix('n8', 'o3', t))
    rect(im, 51, 28, 9, 11, 'inkwarm')
    rect(im, 52, 29, 7, 9, 'o2')
    rect(im, 52, 29, 7, 3, 'o1')
    rect(im, 55, 29, 1, 9, 'inkwarm'); rect(im, 52, 33, 7, 1, 'inkwarm')
    rect(im, 50, 39, 11, 2, 's3'); rect(im, 50, 40, 11, 1, 's4')
    # litet moln uppe till vänster
    cl = circle(8, 9, 5) | circle(15, 7, 6.2) | circle(22, 10, 4.5) | {(x, y) for x in range(4, 26) for y in range(10, 14)}
    cl = {(x, y) for (x, y) in cl if y < 15}
    for (x, y) in cl:
        px(im, x, y, 'n3')
    for (x, y) in cl:
        if (x, y - 1) not in cl or (x, y - 2) not in cl:
            px(im, x, y, 'n2')
        if (x, y + 1) not in cl:
            px(im, x, y, 'n4')
    for (x, y) in edge(cl, 't'):
        if x < 16:
            px(im, x, y, 'n1')
    # kontur runt molnet
    for (x, y) in cl:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + dx, y + dy) not in cl and 0 <= x + dx < N and 0 <= y + dy < N:
                px(im, x + dx, y + dy, 'ink')
    # kopparrännan: lutar ner åt höger från vänsterkanten, öppen ände vid x 30
    gx0, gx1 = -1, 30
    y0, y1 = 17, 25
    tops = {}
    for x in range(gx0, gx1 + 1):
        tops[x] = round(y0 + (y1 - y0) * (x - gx0) / (gx1 - gx0))
    prof = ['ink', 'cu1', 'cu2', 'cu5', 'w2', 'w3', 'cu2', 'cu3', 'cu3', 'cu4', 'cu5', 'ink']
    for x in range(gx0, gx1 + 1):
        for d, c in enumerate(prof):
            px(im, x, tops[x] + d, c)
    # mellanliggande trappsteg: fyll hål där rännan tar ett steg ner
    for x in range(gx0 + 1, gx1 + 1):
        if tops[x] > tops[x - 1]:
            px(im, x, tops[x], 'ink')
    # öppen ände (mynning)
    yt = tops[gx1]
    for d in range(1, len(prof) - 1):
        px(im, gx1 + 1, yt + d, 'ink')
    px(im, gx1, yt + 3, 'cu6'); px(im, gx1, yt + 4, 'w2'); px(im, gx1, yt + 5, 'w3')
    # järnkrokar
    for x in (6, 20):
        for y in range(0, tops[x]):
            if y > tops[x] - 6:
                px(im, x, y, 's4')
        px(im, x + 1, tops[x] - 5, 's3')
    # vattenstråle + droppar ner i krukan
    for y in range(yt + 4, yt + 9):
        px(im, gx1 + 2, y, 'w3'); px(im, gx1 + 3, y, 'w2' if y < yt + 6 else 'w3')
    def big_drop(x, y):
        rows = ['.kk.', 'kabk', 'kbck', 'kccd', '.kk.']
        leg = {'k': 'ink', 'a': 'w1', 'b': 'w2', 'c': 'w3', 'd': 'w4'}
        for j, r in enumerate(rows):
            for i, ch in enumerate(r):
                if ch != '.':
                    px(im, x + i, y + j, leg[ch])
    big_drop(30, 34); big_drop(32, 40); big_drop(27, 28 + 12)
    # krukan (terrakotta)
    pot_top, pot_bot = 45, 61
    rim = [(x, y) for x in range(15, 47) for y in range(pot_top, pot_top + 5)]
    body = set()
    for y in range(pot_top + 5, pot_bot + 1):
        inset = int((y - pot_top - 5) * 0.42)
        for x in range(17 + inset, 45 - inset):
            body.add((x, y))
    allp = set(rim) | body
    for (x, y) in allp:
        px(im, x, y, 't3')
    for (x, y) in body:
        rx = x - (17 + int((y - pot_top - 5) * 0.42))
        if rx <= 2:
            px(im, x, y, 't2')
        if (x + 1, y) not in body or (x + 2, y) not in body or (x + 3, y) not in body:
            px(im, x, y, 't4')
        if (x + 1, y) not in body:
            px(im, x, y, 't5')
    for (x, y) in rim:
        if y == pot_top:
            px(im, x, y, 't1')
        elif y == pot_top + 4:
            px(im, x, y, 't4')
        elif x >= 43:
            px(im, x, y, 't4')
        elif x <= 17:
            px(im, x, y, 't2')
    for x in range(18, 44):
        px(im, x, pot_top + 5, 't5')       # skugga under kanten
    # konturen runt krukan
    for (x, y) in allp:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + dx, y + dy) not in allp and 0 <= x + dx < N and 0 <= y + dy < N:
                px(im, x + dx, y + dy, 'inkwarm')
    # jord syns i krukans öppning (bakom kanten): mörk rand
    for x in range(16, 46):
        px(im, x, pot_top - 1, 'd3')
    for x in (15, 46):
        px(im, x, pot_top - 1, 'inkwarm')
    # ett litet ansikte på krukan (glatt)
    for (x, y) in ((25, 52), (26, 52), (35, 52), (36, 52)):
        px(im, x, y, 'inkwarm')
    for (x, y) in ((27, 55), (28, 56), (29, 56), (30, 56), (31, 56), (32, 56), (33, 55)):
        px(im, x, y, 'inkwarm')
    px(im, 23, 54, 't1'); px(im, 38, 54, 't2')
    # rosen: stjälk, blad och en stor blomma
    for y in range(31, pot_top - 1):
        px(im, 38, y, 'g5'); px(im, 39, y, 'g4')
    lf = ['....GGG.',
          '..GjjJG.',
          '.GjJJlG.',
          'GJJllGG.',
          'GllGG...',
          'GG......']
    lf2 = [r[::-1] for r in lf]
    legl = {'G': 'inkgreen', 'j': 'g2', 'J': 'g3', 'l': 'g4'}
    for j, r in enumerate(lf):
        for i, ch in enumerate(r):
            if ch != '.':
                px(im, 31 + i, 36 + j, legl[ch])
    for j, r in enumerate(lf2):
        for i, ch in enumerate(r):
            if ch != '.':
                px(im, 40 + i, 38 + j, legl[ch])
    rose_rows = ['......kkkkk......',
                 '....kkMMMMMkk....',
                 '...kMMmMMMnnNk...',
                 '..kMmMMNNNNMnNk..',
                 '.kMmMNNnnnnNMnNk.',
                 '.kMMNnnMMMnnNnNk.',
                 'kMmNnMMNNNMnNnnNk',
                 'kMMNnMNnmnNMNnnNk',
                 'kMMNnMNnMnNnNnNNk',
                 'kMnNnnMNNNnNnnNvk',
                 '.kMnNnnnnnnnNnNvk',
                 '.kMnnNNnnnNNnNvk.',
                 '..kNnnnNNNNnNvvk.',
                 '...kvNNnnnNNvvk..',
                 '....kkvvvvvvkk...',
                 '......kkkkkk.....']
    legr = {'k': 'ink', 'm': 'p1', 'M': 'p2', 'n': 'p3', 'N': 'p4', 'v': 'p5'}
    for j, r in enumerate(rose_rows):
        for i, ch in enumerate(r):
            if ch != '.':
                px(im, 31 + i, 17 + j, legr[ch])
    # ett par gröna foderblad under blomman
    for (x, y) in ((35, 32), (36, 33), (42, 32), (41, 33), (37, 33), (40, 33)):
        px(im, x, y, 'g4')
    # små stänk i krukan
    px(im, 29, 44, 'w1'); px(im, 33, 43, 'w2'); px(im, 27, 43, 'w2')
    return im.convert('RGB')


def build():
    lg = make_logo()
    save(lg, 'logo/logo.png')
    ic = app_icon()
    big = ic.resize((1024, 1024), Image.NEAREST)
    p = os.path.join(ASSETS, 'logo', 'icon_1024.png'); os.makedirs(os.path.dirname(p), exist_ok=True)
    big.save(p)
    big.resize((180, 180), Image.LANCZOS).save(os.path.join(ASSETS, 'logo', 'icon_180.png'))
    ic.save(os.path.join(PREV, 'c_icon_64.png'))
    lr = make_logo_rain()
    save(lr, 'logo/logo_rain.png')
    lr.resize((lr.width * 4, lr.height * 4), Image.NEAREST).save(os.path.join(PREV, 'c_logo_rain.png'))
    man = {'logo': {'file': 'logo/logo.png', 'w': lg.width, 'h': lg.height}, 'logo_rain': {'file': 'logo/logo_rain.png', 'w': lr.width, 'h': lr.height}}
    return lg, ic, man


def previews(lg, ic):
    # logotypen mot mörkblå regnhimmel och mot ljus bakgrund
    W, H = lg.width + 16, lg.height * 2 + 24
    bg = new(W, H)
    for y in range(H // 2):
        c = 'n7' if y < H // 4 else 'n6'
        for x in range(W):
            px(bg, x, y, c if (x + y) % 7 else 'n5')
    rect(bg, 0, H // 2, W, H // 2, 'n2')
    bg.alpha_composite(lg, (8, 6))
    bg.alpha_composite(lg, (8, H // 2 + 6))
    bg.resize((W * 4, H * 4), Image.NEAREST).convert('RGB').save(os.path.join(PREV, 'c_logo.png'))
    # appikonen i flera storlekar (som på hemskärmen) + stor
    big = Image.open(os.path.join(ASSETS, 'logo', 'icon_1024.png'))
    sheet_ = Image.new('RGB', (1024 // 2 + 260, 1024 // 2 + 20), (30, 30, 34))
    sheet_.paste(big.resize((512, 512), Image.NEAREST), (10, 10))
    x = 532
    y = 10
    for s in (180, 120, 60, 40):
        sm = big.resize((s, s), Image.LANCZOS)
        # rundade hörn som iOS
        mask = Image.new('L', (s, s), 0)
        from PIL import ImageDraw
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, s - 1, s - 1), radius=int(s * 0.22), fill=255)
        sheet_.paste(sm, (x, y), mask)
        y += s + 10
    sheet_.save(os.path.join(PREV, 'c_appicon.png'))


if __name__ == '__main__':
    lg, ic, m = build()
    previews(lg, ic)
    print('logo', lg.size)
