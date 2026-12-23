# -*- coding: utf-8 -*-
"""Gemensamma hjälpmedel för pixelgrafiken i Raingutter Gardens (alla tre grafiker importerar den här).
Ändras bara när hela stilen byts (Drömgården-stilen 2026-12-15) – lägg egna hjälpfunktioner i din egen mapp (tools/pix/a|b|c).

    import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
    from common import *
"""
import os, json
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
ASSETS = os.path.join(ROOT, 'assets')
PREV = os.path.join(ASSETS, '_preview')


def h(s, a=255):
    s = s.lstrip('#')
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), a)


# ---------- paletten (håll dig till den; enstaka mellantoner får läggas till) ----------
# Konceptets fem färger: #22303f (skiffer/natt), #5b7f99 (regnblått), #dce8ee (dimma), #f2c14e (regnrock), #d9534f (stövlar)
P = {
    # Drömgården-stilen (grafikstilar/dromgarden): varma ramper, kontur #33192a, gräddvitt, gult-grönt.
    # Nycklarna är desamma som förut så att all ritkod fungerar; värdena är Drömgårdens ramper.
    'ink': '#33192a', 'ink2': '#24101f', 'inkwarm': '#552a26', 'inkgreen': '#1f3a2e',
    # himmel, dimma, glas (skiffer + vatten, ljust och varmt överst)
    'n1': '#fff9ec', 'n2': '#e2f2f2', 'n3': '#a9dce6', 'n4': '#84b6cc', 'n5': '#5f8fb2', 'n6': '#466c98', 'n7': '#354a78', 'n8': '#2b2a50',
    # vatten
    'w1': '#eafcf8', 'w2': '#a4eef2', 'w3': '#5ccdee', 'w4': '#349cdf', 'w5': '#2c6cc0',
    # gul (regnrock, guld)
    'y1': '#fffbd0', 'y2': '#fff096', 'y3': '#fdd24a', 'y4': '#e89f34', 'y5': '#b86a2c', 'y6': '#784636',
    # röd
    'r1': '#ffc0a6', 'r2': '#ff9c80', 'r3': '#f0604e', 'r4': '#c83a48', 'r5': '#8e2448',
    # koppar (rännor, stuprör) och ärg
    'cu1': '#ffe4ae', 'cu2': '#fab469', 'cu3': '#e57f3e', 'cu4': '#b55232', 'cu5': '#7f3434', 'cu6': '#552334',
    'v1': '#cdf6d4', 'v2': '#86dab2', 'v3': '#4aae94', 'v4': '#337a7a',
    # grönt (gräs-rampen, drar åt gult)
    'g1': '#e6f690', 'g2': '#b2e05a', 'g3': '#82c548', 'g4': '#54a544', 'g5': '#358243', 'g6': '#24633f',
    # rosa och lila
    'p1': '#ffe4ec', 'p2': '#ffbcd0', 'p3': '#fa82a8', 'p4': '#d44c86', 'p5': '#93306c',
    'l1': '#e6c2fa', 'l2': '#c896ee', 'l3': '#a56fdc', 'l4': '#7446b2',
    # tegel (tak-rampen)
    't1': '#ffb48c', 't2': '#f3805e', 't3': '#d9574a', 't4': '#b03c44', 't5': '#802a40', 't6': '#561f36',
    # trä
    'e1': '#f3c884', 'e2': '#d99e58', 'e3': '#b3743f', 'e4': '#885032', 'e5': '#603430', 'e6': '#43222c',
    # sten
    's1': '#e4dccb', 's2': '#beb2a6', 's3': '#948894', 's4': '#6b6078', 's5': '#483e5a',
    # hud och hår
    'k1': '#ffe6c6', 'k2': '#fac49a', 'k3': '#e29a70', 'k4': '#b0703c', 'h1': '#e58a3e', 'h2': '#b3572f', 'h3': '#7a3432',
    # fönsterljus och jord
    'o1': '#fff6cc', 'o2': '#ffdc82', 'o3': '#fca94a', 'd1': '#9a643e', 'd2': '#784636', 'd3': '#552a26',
    'white': '#fff9ec',
}
C = {k: h(v) for k, v in P.items()}
CLEAR = (0, 0, 0, 0)


def new(w, hh, fill=CLEAR):
    return Image.new('RGBA', (w, hh), fill)


def px(im, x, y, c):
    """Sätt en pixel (c = färgnamn ur P, hexsträng eller tuple). Utanför bilden = ingenting."""
    if 0 <= x < im.width and 0 <= y < im.height:
        im.putpixel((x, y), col(c))


def col(c):
    if isinstance(c, tuple):
        return c
    if c in C:
        return C[c]
    return h(c)


def rect(im, x, y, w, hh, c):
    c = col(c)
    for yy in range(max(0, y), min(im.height, y + hh)):
        for xx in range(max(0, x), min(im.width, x + w)):
            im.putpixel((xx, yy), c)


def grid(im, x, y, rows, legend):
    """Rita ett teckenrutnät: rows = lista av strängar, legend = {tecken: färg}; '.' och ' ' = genomskinligt."""
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch in '. ':
                continue
            px(im, x + i, y + j, legend[ch])


def outline(im, c='ink', diagonal=False):
    """Sel-out-kontur (Drömgården-stilen): 1 px runt allt som inte är genomskinligt, i en mörkare ton av färgen
    innanför (grannen × 0,42, blandad 40 % mot #33192a). Aldrig svart. c används bara när grannen saknar färg."""
    K = (0x2a, 0x1c, 0x1e)
    src = im.copy(); w, hh = im.size; a = src.load(); out = im.load()
    nb = [(1, 0), (-1, 0), (0, 1), (0, -1)] + ([(1, 1), (-1, 1), (1, -1), (-1, -1)] if diagonal else [])
    bb = src.getchannel('A').getbbox()      # bara runt det som är ritat (snabbt även i stora lager)
    if not bb:
        return im
    for y in range(max(0, bb[1] - 1), min(hh, bb[3] + 1)):
        for x in range(max(0, bb[0] - 1), min(w, bb[2] + 1)):
            if a[x, y][3] != 0:
                continue
            for dx, dy in nb:
                xx, yy = x + dx, y + dy
                if 0 <= xx < w and 0 <= yy < hh and a[xx, yy][3] != 0:
                    r, g, b, al = a[xx, yy]
                    # solsidan (föremålet ligger nedanför eller till höger): ljusare, mättad kontur
                    out[x, y] = selout((r, g, b), (dx, dy) in ((0, 1), (1, 0)) and not (0 <= x - dx < w and 0 <= y - dy < hh and a[x - dx, y - dy][3]))
                    break
    return im


def selout(c, sol=False):
    """Konturtonen för färgen c: mörk plommon i skuggan, en varmare och ljusare ton på solsidan (omritningen 23 dec 2026)."""
    K = (0x33, 0x19, 0x2a)
    f, m = (0.60, 0.80) if sol else (0.42, 0.62)
    return tuple(int(round(v * f * m + k * (1 - m))) for v, k in zip(c[:3], K)) + (255,)


def strip(frames):
    """Sätt ihop lika stora bildrutor till en vågrät remsa."""
    w, hh = frames[0].size
    out = new(w * len(frames), hh)
    for i, f in enumerate(frames):
        out.alpha_composite(f, (i * w, 0))
    return out


def selout_pass(im):
    """Handritade konturer (färgen ink/ink2 i ytterkanten) får sel-out-tonen av färgen innanför."""
    if im.mode != 'RGBA':
        return im
    inks = {C['ink'][:3], C['ink2'][:3]}
    w, hh = im.size; src = im.copy().load(); out = im.load()
    for y in range(hh):
        for x in range(w):
            p = src[x, y]
            if p[3] == 0 or p[:3] not in inks:
                continue
            edge = False; inner = None; sol = False
            for dx, dy in ((0, 1), (1, 0), (-1, 0), (0, -1)):
                xx, yy = x + dx, y + dy
                if not (0 <= xx < w and 0 <= yy < hh) or src[xx, yy][3] == 0:
                    edge = True
                elif src[xx, yy][3] >= 128 and src[xx, yy][:3] not in inks and inner is None:
                    inner = src[xx, yy]; sol = (dx, dy) in ((0, 1), (1, 0))
            if edge and inner is not None:
                out[x, y] = selout(inner, sol)[:3] + (p[3],)
    return im


def save(im, rel):
    """Spara under assets/<rel> (skapar mappen). Konturerna görs om till sel-out."""
    selout_pass(im)
    p = os.path.join(ASSETS, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    im.save(p)
    return rel.replace('\\', '/')


def preview(name, images, scale=4, cols=8, bg='#5b7f99', pad=4):
    """Översiktsbild assets/_preview/<name>.png: bilderna i ett rutnät, förstorade (titta på den med Read!)."""
    os.makedirs(PREV, exist_ok=True)
    cw = max(i.width for i in images) + pad; ch = max(i.height for i in images) + pad
    rows = (len(images) + cols - 1) // cols
    sheet = Image.new('RGBA', (cw * min(cols, len(images)) + pad, ch * rows + pad), h(bg))
    for n, im in enumerate(images):
        sheet.alpha_composite(im, (pad + (n % cols) * cw, pad + (n // cols) * ch))
    sheet = sheet.resize((sheet.width * scale, sheet.height * scale), Image.NEAREST)
    p = os.path.join(PREV, name + '.png')
    sheet.convert('RGB').save(p)
    return p


def write_manifest(letter, data):
    """assets/manifest-<letter>.json (a = miljö, b = figurer, c = gränssnitt)."""
    p = os.path.join(ASSETS, 'manifest-%s.json' % letter)
    with open(p, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    return p
