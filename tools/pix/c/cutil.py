# -*- coding: utf-8 -*-
"""Hjälpfunktioner för gränssnittsgrafiken (C) i Raingutter Gardens."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from common import *  # noqa: F401,F403
from common import P, C, CLEAR, new, px, col, rect, h, outline, save, PREV, ASSETS  # för linters

# hörnrundningar: antal pixlar som skärs bort per rad, uppifrån
ROUND = {0: [], 1: [1], 2: [2, 1], 3: [3, 1, 1], 4: [4, 2, 1, 1], 5: [5, 3, 2, 1, 1], 6: [6, 4, 3, 2, 1, 1]}


def rmask(x, y, w, hh, r=0):
    """Mängd pixlar i en rundad rektangel. r = int eller (tl, tr, br, bl)."""
    if isinstance(r, int):
        r = (r, r, r, r)
    tl, tr, br, bl = [ROUND[k] for k in r]
    m = set()
    for j in range(hh):
        l = 0; rr = 0
        if j < len(tl): l = max(l, tl[j])
        if j < len(tr): rr = max(rr, tr[j])
        jb = hh - 1 - j
        if jb < len(bl): l = max(l, bl[jb])
        if jb < len(br): rr = max(rr, br[jb])
        for i in range(l, w - rr):
            m.add((x + i, y + j))
    return m


def circle(cx, cy, r):
    """Fylld cirkel; cx, cy får vara halvtal (mitt mellan pixlar)."""
    m = set()
    for y in range(int(cy - r - 1), int(cy + r + 2)):
        for x in range(int(cx - r - 1), int(cx + r + 2)):
            if (x + 0.5 - cx) ** 2 + (y + 0.5 - cy) ** 2 <= r * r:
                m.add((x, y))
    return m


def erode(m, n=1):
    for _ in range(n):
        m = {(x, y) for (x, y) in m if (x + 1, y) in m and (x - 1, y) in m and (x, y + 1) in m and (x, y - 1) in m}
    return m


def ring(m):
    """Ytterkanten (1 px) av en mask."""
    return m - erode(m)


def edge(m, side):
    dx, dy = {'t': (0, -1), 'b': (0, 1), 'l': (-1, 0), 'r': (1, 0)}[side]
    return {(x, y) for (x, y) in m if (x + dx, y + dy) not in m}


def shift(m, dx, dy):
    return {(x + dx, y + dy) for (x, y) in m}


def paint(im, m, c):
    c = col(c)
    for (x, y) in m:
        if 0 <= x < im.width and 0 <= y < im.height:
            im.putpixel((x, y), c)


def alpha(c, a):
    c = col(c)
    return (c[0], c[1], c[2], a)


def mix(c1, c2, t=0.5):
    a, b = col(c1), col(c2)
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3)) + (255,)


def nine(src, sl, w, hh, tile=False):
    """Dra ut en 9-slice till w×hh precis som spelet gör (ui.js nine). tile=True kaklar kanter och mitt."""
    out = new(w, hh)
    sw, sh = src.size
    sx = min(sl, (sw - 1) // 2, w >> 1); sy = min(sl, (sh - 1) // 2, hh >> 1)
    xs = [(0, sx, 0, sx), (sx, sw - sx, sx, w - sx), (sw - sx, sw, w - sx, w)]
    ys = [(0, sy, 0, sy), (sy, sh - sy, sy, hh - sy), (sh - sy, sh, hh - sy, hh)]
    for (sy0, sy1, dy0, dy1) in ys:
        for (sx0, sx1, dx0, dx1) in xs:
            if dx1 <= dx0 or dy1 <= dy0:
                continue
            part = src.crop((sx0, sy0, sx1, sy1))
            if tile:
                for yy in range(dy0, dy1, part.height):
                    for xx in range(dx0, dx1, part.width):
                        p = part.crop((0, 0, min(part.width, dx1 - xx), min(part.height, dy1 - yy)))
                        out.alpha_composite(p, (xx, yy))
            else:
                out.alpha_composite(part.resize((dx1 - dx0, dy1 - dy0), Image.NEAREST), (dx0, dy0))
    return out


def stretch_ok(src, sl):
    """Kontrollera att kanter och mitt tål att dras ut (samma pixlar längs utdragsriktningen)."""
    sw, sh = src.size; p = src.load(); bad = []
    for y in range(sh):
        if len({p[x, y] for x in range(sl, sw - sl)}) > 1:
            bad.append('rad %d' % y)
    for x in range(sw):
        if len({p[x, y] for y in range(sl, sh - sl)}) > 1:
            bad.append('kol %d' % x)
    return bad


def sheet(name, items, scale=4, cols=8, bgs=('#dce8ee', '#2b4257', '#5b7f99'), pad=3):
    """Översiktsbild med samma bilder på flera bakgrunder (block under varandra)."""
    os.makedirs(PREV, exist_ok=True)
    cw = max(i.width for i in items) + pad; ch = max(i.height for i in items) + pad
    n = min(cols, len(items)); rows = (len(items) + cols - 1) // cols
    bw = cw * n + pad; bh = ch * rows + pad
    out = Image.new('RGBA', (bw, bh * len(bgs)))
    for b, bg in enumerate(bgs):
        blk = Image.new('RGBA', (bw, bh), h(bg))
        for k, im in enumerate(items):
            blk.alpha_composite(im, (pad + (k % cols) * cw, pad + (k // cols) * ch))
        out.paste(blk, (0, b * bh))
    out = out.resize((out.width * scale, out.height * scale), Image.NEAREST)
    p = os.path.join(PREV, name + '.png')
    out.convert('RGB').save(p)
    return p


def check_alpha(im, name, allow_semi=False):
    """Alfa ska vara 0 eller 255 (utom där specen säger halvgenomskinligt)."""
    if allow_semi:
        return
    bad = sum(1 for p in im.getdata() if p[3] not in (0, 255))
    if bad:
        print('VARNING: %s har %d halvgenomskinliga pixlar' % (name, bad))


from PIL import Image  # noqa: E402
