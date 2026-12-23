# -*- coding: utf-8 -*-
"""Egna hjälpfunktioner för miljögrafiken (grafiker A, Raingutter Gardens)."""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from common import *  # noqa
from PIL import Image, ImageDraw

BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]

CU = ['cu1', 'cu2', 'cu3', 'cu4', 'cu5', 'cu6']
TILE = ['t1', 't2', 't3', 't4', 't5', 't6']
WOOD = ['e1', 'e2', 'e3', 'e4', 'e5', 'e6']
LEAF = ['g1', 'g2', 'g3', 'g4', 'g5', 'g6']
STONE = ['s1', 's2', 's3', 's4', 's5']
NAVY = ['n1', 'n2', 'n3', 'n4', 'n5', 'n6', 'n7', 'n8']
VERD = ['v1', 'v2', 'v3', 'v4']


def px(im, x, y, c):
    """Som common.px men tål flyttal."""
    x = int(math.floor(x)); y = int(math.floor(y))
    if 0 <= x < im.width and 0 <= y < im.height:
        im.putpixel((x, y), col(c))


def bay(x, y):
    return (BAYER[y & 3][x & 3] + 0.5) / 16.0


def mix(a, b, t, alpha=255):
    a = col(a); b = col(b)
    t = max(0.0, min(1.0, t))
    return (int(round(a[0] + (b[0] - a[0]) * t)), int(round(a[1] + (b[1] - a[1]) * t)),
            int(round(a[2] + (b[2] - a[2]) * t)), alpha)


def A(c, a):
    c = col(c)
    return (c[0], c[1], c[2], int(a))


def bl(im, x, y, c, a=None):
    """Lägg en (halv)genomskinlig pixel ovanpå det som finns («over»)."""
    x = int(x); y = int(y)
    if not (0 <= x < im.width and 0 <= y < im.height):
        return
    c = col(c)
    a = c[3] if a is None else a
    if a <= 0:
        return
    d = im.getpixel((x, y))
    if d[3] == 0 or a >= 255:
        im.putpixel((x, y), (c[0], c[1], c[2], int(a))); return
    sa = a / 255.0; da = d[3] / 255.0
    oa = sa + da * (1 - sa)
    r = (c[0] * sa + d[0] * da * (1 - sa)) / oa
    g = (c[1] * sa + d[1] * da * (1 - sa)) / oa
    b = (c[2] * sa + d[2] * da * (1 - sa)) / oa
    im.putpixel((x, y), (int(round(r)), int(round(g)), int(round(b)), int(round(oa * 255))))


def tint(im, x, y, c, t):
    """Blanda pixeln mot färgen c med andel t (bara på synliga pixlar)."""
    if not (0 <= x < im.width and 0 <= y < im.height):
        return
    d = im.getpixel((x, y))
    if d[3] == 0:
        return
    m = mix(d, c, t)
    im.putpixel((x, y), (m[0], m[1], m[2], d[3]))


def get(im, x, y):
    if 0 <= x < im.width and 0 <= y < im.height:
        return im.getpixel((x, y))
    return CLEAR


def hl(im, x0, x1, y, c):
    c = col(c)
    if x1 < x0:
        x0, x1 = x1, x0
    for x in range(int(x0), int(x1) + 1):
        px(im, x, int(y), c)


def vl(im, x, y0, y1, c):
    c = col(c)
    if y1 < y0:
        y0, y1 = y1, y0
    for y in range(int(y0), int(y1) + 1):
        px(im, int(x), y, c)


def line(im, x0, y0, x1, y1, c, w=1):
    c = col(c)
    x0 = int(round(x0)); y0 = int(round(y0)); x1 = int(round(x1)); y1 = int(round(y1))
    dx = abs(x1 - x0); dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1; sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        for i in range(w):
            px(im, x0 + i, y0, c)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy; x0 += sx
        if e2 <= dx:
            err += dx; y0 += sy


def bez(pts, steps=24):
    (x0, y0), (x1, y1), (x2, y2) = pts
    out = []
    for i in range(steps + 1):
        t = i / steps
        out.append(((1 - t) ** 2 * x0 + 2 * (1 - t) * t * x1 + t * t * x2,
                    (1 - t) ** 2 * y0 + 2 * (1 - t) * t * y1 + t * t * y2))
    return out


def ell(im, cx, cy, rx, ry, c):
    c = col(c)
    if rx <= 0 or ry <= 0:
        return
    for y in range(int(math.floor(cy - ry)), int(math.ceil(cy + ry)) + 1):
        for x in range(int(math.floor(cx - rx)), int(math.ceil(cx + rx)) + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                px(im, x, y, c)


def ball(im, cx, cy, rx, ry, ramp, dith=0.0, lx=-0.55, ly=-0.7, bias=0.0):
    n = len(ramp)
    cols = [col(c) for c in ramp]
    for y in range(int(math.floor(cy - ry)), int(math.ceil(cy + ry)) + 1):
        for x in range(int(math.floor(cx - rx)), int(math.ceil(cx + rx)) + 1):
            nx = (x - cx) / rx; ny = (y - cy) / ry
            d = nx * nx + ny * ny
            if d > 1.0:
                continue
            v = nx * lx + ny * ly
            v += (1 - d) * 0.25
            t = (0.95 - v) / 1.9 + bias
            t = t * n + (bay(x, y) - 0.5) * dith
            i = max(0, min(n - 1, int(t)))
            px(im, x, y, cols[i])


def poly(im, pts, c):
    d = ImageDraw.Draw(im)
    d.polygon([(int(round(x)), int(round(y))) for x, y in pts], fill=col(c))


def rrect(im, x, y, w, hh, c, r=1):
    rect(im, x, y, w, hh, c)
    cut = [(0, 0)] if r == 1 else [(0, 0), (1, 0), (0, 1)]
    for dx, dy in cut:
        for (ax, ay) in ((x + dx, y + dy), (x + w - 1 - dx, y + dy), (x + dx, y + hh - 1 - dy), (x + w - 1 - dx, y + hh - 1 - dy)):
            if 0 <= ax < im.width and 0 <= ay < im.height:
                im.putpixel((ax, ay), CLEAR)


def layer(im):
    return new(im.width, im.height)


def commit(im, lay, oc='ink', diagonal=False):
    if oc:
        outline(lay, oc, diagonal)
    im.alpha_composite(lay)
    return im


def paste(dst, src, x, y):
    x = int(x); y = int(y)
    sx0 = max(0, -x); sy0 = max(0, -y)
    sx1 = min(src.width, dst.width - x); sy1 = min(src.height, dst.height - y)
    if sx1 <= sx0 or sy1 <= sy0:
        return
    dst.alpha_composite(src.crop((sx0, sy0, sx1, sy1)), (x + sx0, y + sy0))


def foot(dst, src, x, y, frame=0, fw=None):
    if fw:
        src = src.crop((frame * fw, 0, frame * fw + fw, src.height))
    paste(dst, src, x - src.width // 2, y - src.height)


def flipx(im):
    return im.transpose(Image.FLIP_LEFT_RIGHT)


def dgrad(im, x0, y0, w, hh, ramp, stops=None, sharp=0.0):
    """Lodrät gradient med ordnad dithering mellan tonerna i ramp (sharp 0..0.45 = smalare ditherzoner)."""
    n = len(ramp)
    cols = [col(c) for c in ramp]
    for j in range(hh):
        f = j / max(1, hh - 1)
        if stops:
            t = 0
            for k in range(n - 1):
                if f >= stops[k + 1]:
                    t = k + 1
                elif f >= stops[k]:
                    t = k + (f - stops[k]) / (stops[k + 1] - stops[k])
        else:
            t = f * (n - 1)
        for i in range(w):
            k = int(t); fr = t - k
            if sharp:
                fr = max(0.0, min(1.0, (fr - sharp) / (1 - 2 * sharp)))
            if k >= n - 1:
                c = cols[n - 1]
            else:
                c = cols[k + 1] if fr > bay(x0 + i, y0 + j) else cols[k]
            px(im, x0 + i, y0 + j, c)


def alpha_clean(im):
    p = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = p[x, y]
            p[x, y] = (r, g, b, 255) if a >= 128 else (0, 0, 0, 0)
    return im


def opaque(im):
    """Gör allt helt ogenomskinligt (för helbilder)."""
    p = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = p[x, y]
            p[x, y] = (r, g, b, 255)
    return im


def gif(name, frames, scale=5, ms=150, bg='#3f5d78'):
    os.makedirs(PREV, exist_ok=True)
    out = []
    for f in frames:
        b = Image.new('RGBA', f.size, h(bg)); b.alpha_composite(f)
        out.append(b.resize((f.width * scale, f.height * scale), Image.NEAREST).convert('RGB').convert('P', palette=Image.ADAPTIVE))
    out[0].save(os.path.join(PREV, name + '.gif'), save_all=True, append_images=out[1:], duration=ms, loop=0, disposal=2)


def frames_of(im, fw):
    return [im.crop((i * fw, 0, i * fw + fw, im.height)) for i in range(im.width // fw)]


def big(im, scale=4, bg=None):
    if bg:
        b = Image.new('RGBA', im.size, h(bg)); b.alpha_composite(im); im = b
    return im.resize((im.width * scale, im.height * scale), Image.NEAREST)


def save_prev(name, im, scale=3, bg=None):
    os.makedirs(PREV, exist_ok=True)
    p = os.path.join(PREV, name + '.png')
    big(im, scale, bg).convert('RGB').save(p)
    return p


class Reg:
    """Samlar sprites till manifestet."""
    def __init__(self):
        self.sprites = {}
        self.images = {}

    def add(self, name, im, folder, frames=1, fps=None, anims=None, slice=None, clean=True):
        if clean:
            alpha_clean(im)
        fw = im.width // frames
        rel = save(im, '%s/%s.png' % (folder, name))
        e = {'file': rel, 'w': fw, 'h': im.height}
        if frames > 1:
            e['frames'] = frames
            e['fps'] = fps or 8
        if anims:
            e['anims'] = anims
        if slice:
            e['slice'] = slice
        self.sprites[name] = e
        self.images[name] = im
        return im


SKY = ['#6fb6e4', '#86c6ea', '#a0d6ee', '#bce4ee', '#d8efe6', '#f6f0d4', '#ffe6bc']     # klarblått till persika


def himmel(im, x0, y0, w, hh, ramp=None, band=9):
    """Himmel i rena band. Bara två rader mellan banden är prickade, så att den ligger lugn bakom spelet."""
    R = smooth_ramp(ramp or SKY, band)
    for j in range(hh):
        t = j / max(1.0, hh - 1.0) * band
        k = min(band - 1, int(t)); fr = (t - k) * hh / band      # rader in i bandet
        for i in range(w):
            c = R[k]
            if k and fr < 3:
                pk = (x0 + i + (y0 + j) * 2) % 4
                if (fr < 1 and pk != 0) or (1 <= fr < 2 and pk % 2) or (fr >= 2 and pk == 3):
                    c = R[k - 1]
            px(im, x0 + i, y0 + j, c)


def stackmoln(im, x0, by, w, hh, seed=0, tone=('#fffdf2', '#fdf2e0', '#dfe6ee', '#bcd3e6'), t=1.0, wrap=0):
    """Stackmoln med platt botten: runda bollar, vit solsida uppe till vänster och blålila undersida."""
    rnd = random.Random(seed * 17 + w)
    n = max(3, int(round(w / (hh * 0.95))))
    B = []
    for i in range(n):
        u = (i + 0.5) / n
        r = max(w / n * 0.72, hh * (0.34 + 0.5 * math.sin(math.pi * u)) * rnd.uniform(0.85, 1.12))
        r = min(r, hh * 0.9)
        B.append((x0 + u * w, by - r * 0.5 - (hh * 0.25 if 0.2 < u < 0.8 else 0), r))
    for y in range(int(by - hh * 2.2), int(by) + 1):
        for x in range(int(x0 - hh), int(x0 + w + hh)):
            traff = [(((x - cx) ** 2 + (y - cy) ** 2) / (r * r), cx, cy, r) for cx, cy, r in B if (x - cx) ** 2 + (y - cy) ** 2 <= r * r]
            fyll = any(abs(x - cx) < r * 0.9 and y > cy for cx, cy, r in B)
            if not traff and not fyll:
                continue
            k = 1
            if traff:
                _, cx, cy, r = min(traff)
                v = ((x - cx) * 0.55 + (y - cy)) / r
                k = 0 if v < -0.1 else 1
            f = (by - y) / float(hh)
            if y >= by - 1:
                k = 3
            elif f < 0.34 + 0.07 * math.sin(x * 0.45 + seed):
                k = 2
            X = x % wrap if wrap else x
            if 0 <= X < im.width and 0 <= y < im.height:
                if t >= 1 or not im.getpixel((X, y))[3]:
                    px(im, X, y, tone[k])
                else:
                    tint(im, X, y, tone[k], t)


def ramp_pick(ramp, t, x=0, y=0, dith=0.0):
    n = len(ramp)
    k = t * (n - 1) + (bay(x, y) - 0.5) * dith
    return ramp[max(0, min(n - 1, int(round(k))))]


def smooth_ramp(keys, n):
    out = []
    m = len(keys) - 1
    for i in range(n):
        t = i / float(n - 1) * m
        k = min(m - 1, int(t))
        out.append(mix(keys[k], keys[k + 1], t - k))
    return out
