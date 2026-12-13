# -*- coding: utf-8 -*-
"""Gemensamma hjälpmedel för pixelgrafiken i Raingutter Gardens (alla tre grafiker importerar den här).
ÄNDRA INTE filen (den delas) – lägg egna hjälpfunktioner i din egen mapp (tools/pix/a|b|c).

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
    # konturer (aldrig ren svart)
    'ink': '#22303f', 'ink2': '#161f2a', 'inkwarm': '#4a2b23', 'inkgreen': '#1f3a2d',
    # regnblått / skiffer / dimma (himmel, vatten, glas, skuggor)
    'n1': '#f4f9fb', 'n2': '#dce8ee', 'n3': '#b4cad6', 'n4': '#8aa9bd', 'n5': '#5b7f99', 'n6': '#3f5d78', 'n7': '#2b4257', 'n8': '#22303f',
    # vatten (droppar, glans)
    'w1': '#e8f8ff', 'w2': '#a8dcf5', 'w3': '#62b4e6', 'w4': '#3a86c8', 'w5': '#2a5f9e',
    # regnrock / guld
    'y1': '#fff3b8', 'y2': '#f9dc7a', 'y3': '#f2c14e', 'y4': '#d99a2b', 'y5': '#a86f1c', 'y6': '#6e4512',
    # stövlar / rött
    'r1': '#f6a39c', 'r2': '#ee7b72', 'r3': '#d9534f', 'r4': '#a83a3c', 'r5': '#6e2a2f',
    # koppar (rännor, stuprör) och ärg
    'cu1': '#fbd7ae', 'cu2': '#efa877', 'cu3': '#d07a45', 'cu4': '#a3542f', 'cu5': '#6e3522', 'cu6': '#45231a',
    'v1': '#b9ead6', 'v2': '#7cc6ab', 'v3': '#4f9886', 'v4': '#336b60',
    # grönt (blad, plantor)
    'g1': '#e4f0b4', 'g2': '#b5d97a', 'g3': '#8cbf5f', 'g4': '#5f9a56', 'g5': '#3f7449', 'g6': '#2a4f38',
    # blom: rosa och gult när taket räddas, lavendel
    'p1': '#ffe1ea', 'p2': '#f9b3c8', 'p3': '#ea7fa3', 'p4': '#c25580', 'p5': '#8a3a62',
    'l1': '#e2d6f6', 'l2': '#b9a1e3', 'l3': '#8a6cc4', 'l4': '#5e4791',
    # tegel och takpannor
    't1': '#f2b39a', 't2': '#e08a6c', 't3': '#c0614a', 't4': '#934335', 't5': '#682d27', 't6': '#45201d',
    # trä (luckor, lådor, skyltar)
    'e1': '#e3c296', 'e2': '#c49a6c', 'e3': '#9c7148', 'e4': '#734f31', 'e5': '#4d3320', 'e6': '#33221a',
    # sten, skorstenar, plåt
    's1': '#e3e1da', 's2': '#bdb9b0', 's3': '#938f87', 's4': '#6c6964', 's5': '#4a4845',
    # hud och hår (Wren)
    'k1': '#ffe0c4', 'k2': '#f3be98', 'k3': '#d69a78', 'k4': '#a96d55', 'h1': '#c9773e', 'h2': '#9c5530', 'h3': '#6b3722',
    # fönsterljus (varmt) och jord
    'o1': '#fff1c2', 'o2': '#ffd27a', 'o3': '#f2a64a', 'd1': '#8a6243', 'd2': '#6b4a32', 'd3': '#4b3324',
    'white': '#ffffff',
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
    """Lägg en 1 px kontur runt allt som inte är genomskinligt (ritar bara på genomskinliga pixlar)."""
    c = col(c)
    src = im.copy(); w, hh = im.size; a = src.load(); out = im.load()
    nb = [(1, 0), (-1, 0), (0, 1), (0, -1)] + ([(1, 1), (-1, 1), (1, -1), (-1, -1)] if diagonal else [])
    for y in range(hh):
        for x in range(w):
            if a[x, y][3] != 0:
                continue
            for dx, dy in nb:
                xx, yy = x + dx, y + dy
                if 0 <= xx < w and 0 <= yy < hh and a[xx, yy][3] != 0:
                    out[x, y] = c
                    break
    return im


def strip(frames):
    """Sätt ihop lika stora bildrutor till en vågrät remsa."""
    w, hh = frames[0].size
    out = new(w * len(frames), hh)
    for i, f in enumerate(frames):
        out.alpha_composite(f, (i * w, 0))
    return out


def save(im, rel):
    """Spara under assets/<rel> (skapar mappen)."""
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
