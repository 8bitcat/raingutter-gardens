# -*- coding: utf-8 -*-
"""Hjälpfunktioner för grafiker B (figurerna) i Raingutter Gardens. Bygger på common.py (som inte ändras)."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from common import *  # noqa
from PIL import Image

# Enstaka mellantoner (tillåtna enligt specen) – bara för B.
EXTRA = {
    'ol1': '#a9a565', 'ol2': '#7f7f4c', 'ol3': '#5a5b3b',      # olivgrönt: plantan på väg att piggna till
    'dry1': '#b8a58a', 'dry2': '#8f7a62', 'dry3': '#66574a',   # vissen grå-brun
    'soil0': '#a58566',                                        # torr dammig jord
}
for _k, _v in EXTRA.items():
    C[_k] = h(_v)


def L(w, hh):
    return new(w, hh)


def ell(im, cx, cy, rx, ry, c, clip=None):
    c = col(c)
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            if clip and not (clip[0] <= x <= clip[2] and clip[1] <= y <= clip[3]):
                continue
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                px(im, x, y, c)


def inell(x, y, cx, cy, rx, ry):
    return ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0


def ball(im, cx, cy, rx, ry, hi, mid, lo, hl=True):
    """Skuggad ellips: mid som bas, lo längs nedre högra kanten, hi som blänk uppe till vänster."""
    ell(im, cx, cy, rx, ry, mid)
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            if not inell(x, y, cx, cy, rx, ry):
                continue
            if not inell(x + 1, y + 1, cx, cy, rx, ry) and (x - cx) + (y - cy) > 0:
                px(im, x, y, lo)
            elif hl and not inell(x - 1, y - 1, cx, cy, rx, ry) and (x - cx) + (y - cy) < -0.25 * (rx + ry):
                px(im, x, y, hi)


def line(im, x0, y0, x1, y1, c):
    x0, y0, x1, y1 = int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1; sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        px(im, x0, y0, c)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy; x0 += sx
        if e2 <= dx:
            err += dx; y0 += sy


def bez(p0, p1, p2, n=40):
    out = []
    for i in range(n + 1):
        t = i / n
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
        out.append((x, y, t))
    return out


def bezpt(p0, p1, p2, t):
    return ((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
            (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1])


def curve(im, p0, p1, p2, c, c2=None):
    """1 px böjd linje (c2 = skuggpixel till höger)."""
    seen = set()
    for x, y, t in bez(p0, p1, p2, 80):
        xi, yi = int(round(x)), int(round(y))
        if (xi, yi) in seen:
            continue
        seen.add((xi, yi))
        px(im, xi, yi, c)
        if c2:
            px(im, xi + 1, yi, c2)


def leaf(im, p0, p1, p2, wmax, hi, lo, mid=None, taper=0.8):
    """Spetsigt blad längs en bezier: bredast en bit från basen, spets i p2. Övre halvan hi, undre lo."""
    pts_ = bez(p0, p1, p2, 50)
    for x, y, t in pts_:
        r = wmax * (math.sin(math.pi * min(1.0, t * 0.85 + 0.12)) ** taper)
        if t > 0.93:
            r = 0.3
        for yy in range(int(y - r - 1), int(y + r + 2)):
            for xx in range(int(x - r - 1), int(x + r + 2)):
                if (xx - x) ** 2 + (yy - y) ** 2 <= r * r + 0.15:
                    px(im, xx, yy, lo)
    for x, y, t in pts_:
        r = wmax * (math.sin(math.pi * min(1.0, t * 0.85 + 0.12)) ** taper)
        if t > 0.9:
            continue
        for yy in range(int(y - r - 1), int(y + r + 2)):
            for xx in range(int(x - r - 1), int(x + r + 2)):
                if (xx - x) ** 2 + (yy - y) ** 2 <= r * r + 0.15 and (yy - y) + (xx - x) * 0.5 < -0.2:
                    px(im, xx, yy, hi)
    if mid:
        for x, y, t in pts_:
            if 0.15 < t < 0.75:
                px(im, int(round(x)), int(round(y)), mid)


def blit(dst, src, x, y):
    """Klistra in med klippning (x, y får vara negativa)."""
    sx0 = max(0, -x); sy0 = max(0, -y)
    sx1 = min(src.width, dst.width - x); sy1 = min(src.height, dst.height - y)
    if sx1 <= sx0 or sy1 <= sy0:
        return
    dst.alpha_composite(src.crop((sx0, sy0, sx1, sy1)), (x + sx0, y + sy0))


def shift(im, dx, dy):
    out = new(im.width, im.height)
    blit(out, im, dx, dy)
    return out


def pts(im, lst, c):
    for x, y in lst:
        px(im, x, y, c)


def lay(dst, layer, ink=None):
    """Lägg ett lager (med egen kontur om ink anges) ovanpå dst."""
    if ink:
        outline(layer, ink)
    dst.alpha_composite(layer)
    return dst


def recolor(im, mapping):
    """Byt färger (namn -> namn)."""
    m = {col(a): col(b) for a, b in mapping.items()}
    out = im.copy(); d = out.load()
    for y in range(out.height):
        for x in range(out.width):
            p = d[x, y]
            if p in m:
                d[x, y] = m[p]
    return out


def gridim(rows, legend, w=None, hh=None):
    w = w or max(len(r) for r in rows); hh = hh or len(rows)
    im = new(w, hh)
    grid(im, 0, 0, rows, legend)
    return im


def flipx(im):
    return im.transpose(Image.FLIP_LEFT_RIGHT)


def opaque_bbox(im):
    return im.getchannel('A').getbbox()


# ------------------------------------------------------------------ granskning
def strip_preview(name, frames, scale=6, bg=('#5b7f99', '#3f5d78'), perrow=None):
    """Remsbild: alla rutor intill varandra på omväxlande regnblå bakgrund."""
    os.makedirs(PREV, exist_ok=True)
    w, hh = frames[0].size
    n = len(frames)
    perrow = perrow or n
    rows = (n + perrow - 1) // perrow
    sheet = Image.new('RGBA', (w * perrow, hh * rows), h('#22303f'))
    for i, f in enumerate(frames):
        cxp, cyp = (i % perrow) * w, (i // perrow) * hh
        b = bg[(i % perrow + i // perrow) % len(bg)]
        sheet.paste(Image.new('RGBA', (w, hh), h(b)), (cxp, cyp))
        sheet.alpha_composite(f, (cxp, cyp))
    sheet = sheet.resize((sheet.width * scale, sheet.height * scale), Image.NEAREST)
    p = os.path.join(PREV, name + '.png')
    sheet.convert('RGB').save(p)
    return p


def gif(name, frames, scale=6, fps=6, bg='#5b7f99'):
    os.makedirs(PREV, exist_ok=True)
    out = []
    for f in frames:
        b = Image.new('RGBA', f.size, h(bg))
        b.alpha_composite(f)
        out.append(b.resize((f.width * scale, f.height * scale), Image.NEAREST).convert('P', palette=Image.ADAPTIVE))
    p = os.path.join(PREV, name + '.gif')
    out[0].save(p, save_all=True, append_images=out[1:], duration=int(1000 / fps), loop=0, disposal=2)
    return p


def check_alpha(im, name=''):
    bad = sum(1 for p in im.getdata() if p[3] not in (0, 255))
    if bad:
        print('VARNING: %s har %d halvgenomskinliga pixlar' % (name, bad))
    return bad
