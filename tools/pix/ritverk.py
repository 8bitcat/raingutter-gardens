# -*- coding: utf-8 -*-
"""Gemensamt för Game Center-medaljerna (gc_bilder.py) och händelsebilderna (event_bilder.py).

Laddar grafiker A:s byggsats (town, title) och grafiker B:s (plants, gplants) under egna namn – båda mapparna har en
egen lib.py – och har några motiv som båda skripten ritar: moln, droppar, snöflingor, stjärnor, lågor, korgar.
Allt i Drömgården-stilen: platta ytor, ljus uppifrån vänster, sel-out-kontur (common.outline), varmt.
"""
import sys, os, math, random, importlib
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from common import *  # noqa
from PIL import Image, ImageDraw


def _load(sub, names):
    saved = sys.modules.pop('lib', None)
    sys.path.insert(0, os.path.join(HERE, sub))
    try:
        mods = [importlib.import_module(n) for n in names]
        libmod = sys.modules.pop('lib')
    finally:
        sys.path.pop(0)
        if saved is not None:
            sys.modules['lib'] = saved
    return [libmod] + mods


AL, T, TI = _load('a', ['town', 'title'])      # A: lib (hl, vl, line, ell, ball, mix, tint …), husen, startbilden
BL, PL, GP = _load('b', ['plants', 'gplants'])  # B: lib, krukorna, växthusets plantor (julrosen)

hl, vl, line, ell, ball, mix, tint, poly = AL.hl, AL.vl, AL.line, AL.ell, AL.ball, AL.mix, AL.tint, AL.poly
apx = AL.px            # px som tål flyttal
SHADOW = (30, 26, 20)  # markskuggans ton (Drömgården: rgba(30,26,20,.26)), blandas in platt


def sprite(name, frame=0):
    """En bildruta ur spelets egna sprites (assets/manifest-b.json)."""
    import json
    man = json.load(open(os.path.join(ASSETS, 'manifest-b.json'), encoding='utf-8'))['sprites'][name]
    im = Image.open(os.path.join(ASSETS, man['file'])).convert('RGBA')
    w = man['w']
    return im.crop((frame * w, 0, frame * w + w, man['h']))


def layer(w, hh):
    return new(w, hh)


def commit(dst, lay_, outline_it=True):
    if outline_it:
        outline(lay_)
    dst.alpha_composite(lay_)
    return dst


def paste(dst, src, x, y):
    AL.paste(dst, src, x, y)


def ground_shadow(im, cx, cy, rx, ry, amt=0.26):
    """Platt markskugga: pixlarna under blandas mot SHADOW (helt ogenomskinlig bild)."""
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            if ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 <= 1.0:
                tint(im, x, y, SHADOW + (255,), amt)


# ------------------------------------------------------------------ droppar, snö, gnistor
def drop(lay_, x, y, small=False):
    if small:
        grid(lay_, x, y, ['a', 'b', 'c'], {'a': 'w1', 'b': 'w2', 'c': 'w3'})
        return
    grid(lay_, x, y, ['.a.', 'abc', 'bcd', '.d.'], {'a': 'w1', 'b': 'w2', 'c': 'w3', 'd': 'w4'})
    px(lay_, x, y + 1, 'white')


def flake(im, x, y, big=False, c='white', c2='n2'):
    """Snöflinga: ett plustecken (big) eller en ensam punkt. Ritas utan kontur (direkt i bilden)."""
    if big:
        for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            apx(im, x + dx, y + dy, c if (dx, dy) == (0, 0) else c2)
    else:
        apx(im, x, y, c)


def sparkle(im, x, y, big=True):
    """Gnista (fyrudd) i gult/gräddvitt, ritas direkt i bilden."""
    apx(im, x, y, 'white')
    arms = ('y1', 'y2') if big else ('y1',)
    for k, c in enumerate(arms):
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            apx(im, x + dx * (k + 1), y + dy * (k + 1), c)


# ------------------------------------------------------------------ moln
def cloud(lay_, x0, y0, w, hh, ramp=('white', 'n2', 'n3', 'n4'), seed=1, bumps=None):
    """Pixelmoln: bulor ovanpå en platt botten. ramp = (ljus kant, kropp, skugga, undersida)."""
    rnd = random.Random(seed)
    bot = y0 + hh
    r_end = hh * 0.3
    if bumps is None:
        n = max(3, int(round(w / (hh * 0.8))))
        bumps = []
        for i in range(n):
            u = i / float(n - 1)
            r = hh * (0.3 + 0.2 * math.sin(math.pi * u) ** 0.8) * (rnd.uniform(0.8, 1.0) if 0 < i < n - 1 else 1.0)
            bumps.append((x0 + r_end + u * (w - 2 * r_end), bot - r - (hh - 2 * r) * 0.5 * math.sin(math.pi * u), r))
    inside = set()
    for (cx, cy, r) in bumps:
        for y in range(int(cy - r) - 1, int(bot) + 1):
            for x in range(int(cx - r) - 1, int(cx + r) + 2):
                if (x + 0.5 - cx) ** 2 + (y + 0.5 - cy) ** 2 <= r * r and y < bot:
                    inside.add((x, y))
    for y in range(int(bot - r_end), int(bot)):
        for x in range(int(x0 + r_end), int(x0 + w - r_end)):
            inside.add((x, y))
    hi, body, sh, under = [col(c) for c in ramp]
    # var bulas nedre högra kant syns som en skuggbåge där den ligger framför nästa bula
    seam = set()
    for i, (cx, cy, r) in enumerate(bumps):
        for (x, y) in inside:
            d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
            if r - 1.0 <= d <= r and (x + 0.5 - cx) > r * 0.25 and (y + 0.5 - cy) < r * 0.2 and \
                    y < bot - r_end - 1 and any(j != i and math.hypot(x + 0.5 - bx, y + 0.5 - by) < br - 0.5
                                                for j, (bx, by, br) in enumerate(bumps)):
                seam.add((x, y))
    for (x, y) in inside:
        c = body
        if (x, y) in seam:
            c = sh
        if (x - 1, y - 1) not in inside or (x, y - 2) not in inside:
            c = hi
        if (x, y + 1) not in inside:
            c = under
        elif (x, y + 2) not in inside or (x + 2, y) not in inside:
            c = sh
        px(lay_, x, y, c)
    return inside


# ------------------------------------------------------------------ stjärna, krona
def star(lay_, cx, cy, R, r, ramp=('y1', 'y2', 'y3', 'y4'), rot=-math.pi / 2):
    """Femuddig stjärna med fasetter: ljus på de sidor som vetter uppåt vänster."""
    pts = []
    for k in range(10):
        a = rot + k * math.pi / 5
        rr = R if k % 2 == 0 else r
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    mask = Image.new('L', lay_.size, 0)
    ImageDraw.Draw(mask).polygon(pts, fill=255)
    la = math.atan2(-0.8, -0.6)
    m = mask.load()
    for y in range(lay_.height):
        for x in range(lay_.width):
            if not m[x, y]:
                continue
            a = math.atan2(y + 0.5 - cy, x + 0.5 - cx)
            k = round((a - rot) / (2 * math.pi / 5))
            ao = rot + k * 2 * math.pi / 5
            d = (a - ao + math.pi) % (2 * math.pi) - math.pi
            nrm = ao + (math.radians(54) if d > 0 else -math.radians(54))
            v = math.cos(nrm - la)
            c = ramp[0] if v > 0.55 else ramp[1] if v > -0.1 else ramp[2] if v > -0.7 else ramp[3]
            px(lay_, x, y, c)


def crown(lay_, x0, y0, w, hh, gems=('r3', 'w3', 'v2')):
    """Guldkrona: band nertill och fem uddar med kulor."""
    G = ['y1', 'y2', 'y3', 'y4', 'y5']
    band = 5
    for x in range(x0, x0 + w):
        u = (x - x0) / max(1.0, w - 1)
        k = 1 if u < 0.15 else 2 if u < 0.7 else 3
        if x == x0:
            k = 0
        for y in range(y0 + hh - band, y0 + hh):
            c = G[k]
            if y == y0 + hh - band:
                c = G[max(0, k - 1)]
            if y == y0 + hh - 1:
                c = G[min(4, k + 1)]
            px(lay_, x, y, c)
        # uddarna: sågtand med fem toppar
        ph = (u * 4) % 1.0
        tip = abs(ph - 0.5) * 2         # 1 vid dal, 0 vid topp
        top = y0 + 4 + int(round(tip * (hh - band - 4)))
        if u in (0.0, 1.0):
            top = y0 + 4
        for y in range(top, y0 + hh - band):
            px(lay_, x, y, G[k] if y > top else G[max(0, k - 1)])
    for i in range(5):
        cx = x0 + i * (w - 1) / 4.0
        ball(lay_, cx + 0.5, y0 + 2.5, 2.0, 2.0, ['y1', 'y2', 'y3', 'y4'])
    # ädelstenar i bandet
    for i, g in enumerate(gems):
        gx = x0 + (i + 1) * w // (len(gems) + 1)
        gy = y0 + hh - band + 1
        ramp = {'r3': ['r1', 'r2', 'r3', 'r4'], 'w3': ['w1', 'w2', 'w3', 'w4'], 'v2': ['v1', 'v2', 'v3', 'v4']}[g]
        ball(lay_, gx, gy + 1.5, 1.8, 1.6, ramp)


# ------------------------------------------------------------------ låga
def flame(lay_, cx, by, w, hh, ramps=(('r3', 'r4'), ('o3', 'cu3'), ('o2', 'y3'), ('y1', 'white')), lean=2.0):
    """Låga med tungor: fyra lager (yttre → kärna), ljusast till vänster i varje lager."""
    def shape(scale, dy):
        out = set()
        H_ = hh * scale; W_ = w * scale
        top = by - H_ - dy
        R = W_ / 2.0
        ccy = by - dy - R
        for y in range(int(top), int(by - dy) + 1):
            t = (y + 0.5 - top) / max(1.0, H_)        # 0 topp → 1 botten
            if y + 0.5 >= ccy:
                hw = math.sqrt(max(0.0, R * R - (y + 0.5 - ccy) ** 2))
            else:
                tt = max(0.0, (y + 0.5 - top) / max(1.0, ccy - top))
                hw = R * (tt ** 1.25) * (1 + 0.18 * math.sin(tt * 9.0 + scale * 3))
            xc = cx + lean * (1 - t) ** 2
            for x in range(int(xc - hw) - 1, int(xc + hw) + 2):
                if abs(x + 0.5 - xc) <= hw:
                    out.add((x, y))
        return out
    layers = [shape(1.0, 0), shape(0.74, 1), shape(0.5, 2), shape(0.28, 2)]
    for s, (a, b) in zip(layers, ramps):
        xs = [p[0] for p in s] or [0]
        mid = (min(xs) + max(xs)) / 2.0
        for (x, y) in s:
            px(lay_, x, y, a if x <= mid else b)


# ------------------------------------------------------------------ korg och skörd
def basket(lay_, cx, by, w, hh, ramp=('e1', 'e2', 'e3', 'e4', 'e5'), handle=True):
    """Flätad korg (fot by). Returnerar raden där innehållet ska ligga (korgens kant)."""
    x0 = cx - w // 2
    top = by - hh
    if handle:
        for t in range(0, 101):
            a = math.pi * t / 100.0
            x = cx + math.cos(a) * (w / 2.0 - 2)
            y = top - math.sin(a) * hh * 0.9
            apx(lay_, x, y, ramp[2]); apx(lay_, x, y + 1, ramp[3])
            if t < 45:
                apx(lay_, x, y - 1, ramp[1])
    for y in range(top, by):
        j = y - top
        inset = int(j * 0.18)
        for x in range(x0 + inset, x0 + w - inset):
            u = (x - x0) / float(w)
            k = 1 if u < 0.3 else 2 if u < 0.75 else 3
            if ((x // 3) + (j // 2)) % 2 == 0:
                k = min(4, k + 1)
            if j % 2 == 1 and x % 3 == 0:
                k = min(4, k + 1)
            px(lay_, x, y, ramp[k])
    for x in range(x0 - 1, x0 + w + 1):          # kanten
        u = (x - x0) / float(w)
        px(lay_, x, top, ramp[0] if u < 0.55 else ramp[1])
        px(lay_, x, top + 1, ramp[1] if u < 0.55 else ramp[2])
    hl(lay_, x0 + int(hh * 0.18), x0 + w - 1 - int(hh * 0.18), by - 1, ramp[4])
    return top


def tomato(lay_, cx, cy, r):
    ball(lay_, cx, cy, r, r * 0.92, ['r1', 'r2', 'r3', 'r4'])
    apx(lay_, cx - r * 0.45, cy - r * 0.45, 'white')
    grid(lay_, int(cx) - 1, int(cy - r) - 1, ['g.g', '.G.'], {'g': 'g3', 'G': 'g4'})


def pumpkin(lay_, cx, cy, rx, ry):
    ball(lay_, cx, cy, rx, ry, ['o2', 'o3', 'cu3', 'cu4'])
    for dx in (-rx * 0.45, rx * 0.4):
        for y in range(int(cy - ry * 0.6), int(cy + ry * 0.7)):
            tint(lay_, int(cx + dx), y, 'cu4', 0.5)
    apx(lay_, cx - rx * 0.55, cy - ry * 0.4, 'o1')
    grid(lay_, int(cx) - 1, int(cy - ry) - 2, ['.gG', 'gG.'], {'g': 'g4', 'G': 'g5'})


def sunhead(lay_, cx, cy, r):
    for y in range(int(cy - r) - 1, int(cy + r) + 2):
        for x in range(int(cx - r) - 1, int(cx + r) + 2):
            dx, dy = x + 0.5 - cx, y + 0.5 - cy
            d = math.hypot(dx, dy); a = math.atan2(dy, dx)
            if d <= r * 0.42:
                px(lay_, x, y, 'e4' if (x + y) % 2 else 'e5')
            elif d <= r * (0.88 + 0.12 * math.cos(a * 10)):
                s = (dx + dy) / max(d, 0.01)
                px(lay_, x, y, 'y1' if s < -0.6 else 'y2' if s < 0.2 else 'y3' if s < 0.7 else 'y4')


# ------------------------------------------------------------------ julrosen i stort
def hellebore_big(lay_, cx, cy, r, a0=-0.31):
    """Stor julros (för medaljen och händelsebilden): fem breda kronblad med fogar, gula ståndare, grön mitt."""
    W_ = ('#fff8ec', '#f0e4cc', '#d8c8ac')
    for yy in range(int(cy - r - 2), int(cy + r + 3)):
        for xx in range(int(cx - r - 2), int(cx + r + 3)):
            dx, dy = xx + 0.5 - cx, yy + 0.5 - cy
            d = math.hypot(dx, dy); ang = math.atan2(dy, dx)
            lobe = math.cos(5 * (ang - a0))
            if d > r * (0.86 + 0.14 * lobe):
                continue
            s = (dx + dy) / max(d, 0.01)
            c = W_[0] if s < -0.25 else W_[1] if s < 0.6 else W_[2]
            # varje kronblad är lite skålat: kanten mot nästa blad och roten ligger i skugga
            if lobe < -0.82 and d > r * 0.3:
                c = W_[2] if s > -0.6 else W_[1]
            if d < r * 0.4 and c == W_[0]:
                c = W_[1]
            if d > r * 0.8 and s > 0.4 and lobe > 0.3:
                c = '#ffe4ec'                         # en rosa ton i kanten, som hos äldre julrosor
            px(lay_, xx, yy, c)
    # ståndarna: en ring av gula prickar, mitten grön
    n = 14
    for k in range(n):
        a = k * 2 * math.pi / n
        for rr, c in ((r * 0.34, 'y3'), (r * 0.44, 'y2')):
            apx(lay_, cx + rr * math.cos(a), cy + rr * math.sin(a), c)
    ball(lay_, cx, cy, r * 0.22 + 0.4, r * 0.22 + 0.4, ['g1', 'g2', 'g3', 'g4'])


def palm_leaf_big(lay_, hub, n, length, spread, width=2.4, pal=('g4', 'g5', 'g6')):
    """Julrosens handflikiga blad i stort."""
    a, b = spread
    for k in range(n):
        ang = math.radians(a + (b - a) * k / max(1, n - 1))
        dx, dy = math.cos(ang), math.sin(ang)
        tip = (hub[0] + dx * length, hub[1] + dy * length + 1.5 * abs(dx))
        mid = (hub[0] + dx * length * 0.55, hub[1] + dy * length * 0.55 - 1.0)
        BL.leaf(lay_, hub, mid, tip, width, pal[0], pal[1], mid=pal[2], taper=0.9)


def snow_cap(im, x0, x1, depth=2, seed=3):
    """Snö ovanpå det översta i varje kolumn x0..x1 (på ett genomskinligt lager)."""
    rnd = random.Random(seed)
    a = im.load()
    for x in range(max(0, x0), min(im.width, x1 + 1)):
        for y in range(im.height):
            if a[x, y][3]:
                dd = depth + (1 if rnd.random() < 0.35 else 0)
                for k in range(dd):
                    if 0 <= y - k + 1 < im.height and (k == 0 or True):
                        px(im, x, y - k + 1, 'white' if k < dd - 1 else 'n2')
                break


# ------------------------------------------------------------------ Wren med halsduk
def wren_scarf(frame=0, flip=False):
    """Wren (spelets egen sprite, 24×32) med en röd stickad halsduk."""
    w = sprite('wren', frame)
    im = new(24, 32)
    im.alpha_composite(w)
    sc = new(24, 32)
    # halsduken ligger över regnrockens krage (rad 14–15) och en snibb med gräddvita ränder hänger ner framtill
    for x in range(7, 17):
        px(sc, x, 14, 'r2' if x < 11 else 'r3')
        px(sc, x, 15, 'r3' if x < 14 else 'r4')
    px(sc, 16, 14, 'r4')
    grid(sc, 9, 16, ['ab', 'ab', 'cc', 'ab', 'cc', 'a.'], {'a': 'r3', 'b': 'r4', 'c': '#f0e4cc'})
    raw = sc.copy()
    outline(sc)
    # konturen bara där halsduken sticker ut utanför Wren (inte över ansiktet eller rocken)
    sp, rp, wp = sc.load(), raw.load(), w.load()
    for y in range(32):
        for x in range(24):
            if sp[x, y][3] and not rp[x, y][3] and wp[x, y][3]:
                sp[x, y] = (0, 0, 0, 0)
    im.alpha_composite(sc)
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    return im
