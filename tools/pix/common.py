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
    # Drömgården-stilen (grafikstilar/dromgarden): varma ramper, kontur #2a1c1e, gräddvitt, gult-grönt.
    # Nycklarna är desamma som förut så att all ritkod fungerar; värdena är Drömgårdens ramper.
    'ink': '#2a1c1e', 'ink2': '#1e1416', 'inkwarm': '#52301e', 'inkgreen': '#2c3a20',
    # himmel, dimma, glas (skiffer + vatten, ljust och varmt överst)
    'n1': '#fff8ec', 'n2': '#dcecf0', 'n3': '#a8d4e0', 'n4': '#8cb0c0', 'n5': '#6a8ea4', 'n6': '#4e6e86', 'n7': '#364e68', 'n8': '#2a2a3c',
    # vatten
    'w1': '#e4f8fc', 'w2': '#a8e4f0', 'w3': '#6cc4e4', 'w4': '#3e9ad0', 'w5': '#2a70b0',
    # gul (regnrock, guld)
    'y1': '#fff8c8', 'y2': '#fff0a0', 'y3': '#f6d050', 'y4': '#d8a030', 'y5': '#a87020', 'y6': '#74482c',
    # röd
    'r1': '#ffb8a4', 'r2': '#ff9a84', 'r3': '#e8604c', 'r4': '#c23e3a', 'r5': '#8c2636',
    # koppar (rännor, stuprör) och ärg
    'cu1': '#ffd8a8', 'cu2': '#f0a868', 'cu3': '#d87a40', 'cu4': '#a4542e', 'cu5': '#74362a', 'cu6': '#52261e',
    'v1': '#c4ecd0', 'v2': '#86ccaa', 'v3': '#56a088', 'v4': '#3a7060',
    # grönt (gräs-rampen, drar åt gult)
    'g1': '#d8ee8c', 'g2': '#a8d65a', 'g3': '#86c04a', 'g4': '#67a63e', 'g5': '#4c8a36', 'g6': '#386c2e',
    # rosa och lila
    'p1': '#ffe4ec', 'p2': '#ffb8cc', 'p3': '#f080a4', 'p4': '#c8507c', 'p5': '#8c3460',
    'l1': '#e0b8f0', 'l2': '#c494e0', 'l3': '#a874d0', 'l4': '#7a4ca8',
    # tegel (tak-rampen)
    't1': '#f4a080', 't2': '#e8705a', 't3': '#c8503e', 't4': '#a03a32', 't5': '#762a2a', 't6': '#521e20',
    # trä
    'e1': '#e8b878', 'e2': '#c98e52', 'e3': '#a46a3a', 'e4': '#7c4a2a', 'e5': '#56321e', 'e6': '#3c2418',
    # sten
    's1': '#d8d0c0', 's2': '#b0a898', 's3': '#8a8278', 's4': '#645e58', 's5': '#443e3c',
    # hud och hår
    'k1': '#ffe0c0', 'k2': '#f4c098', 'k3': '#d8986e', 'k4': '#b0703c', 'h1': '#d8843c', 'h2': '#a8582c', 'h3': '#74382a',
    # fönsterljus och jord
    'o1': '#fff4c8', 'o2': '#ffd880', 'o3': '#f6a848', 'd1': '#96643c', 'd2': '#74482c', 'd3': '#52301e',
    'white': '#fff8ec',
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
    innanför (grannen × 0,42, blandad 40 % mot #2a1c1e). Aldrig svart. c används bara när grannen saknar färg."""
    K = (0x2a, 0x1c, 0x1e)
    src = im.copy(); w, hh = im.size; a = src.load(); out = im.load()
    nb = [(1, 0), (-1, 0), (0, 1), (0, -1)] + ([(1, 1), (-1, 1), (1, -1), (-1, -1)] if diagonal else [])
    for y in range(hh):
        for x in range(w):
            if a[x, y][3] != 0:
                continue
            for dx, dy in nb:
                xx, yy = x + dx, y + dy
                if 0 <= xx < w and 0 <= yy < hh and a[xx, yy][3] != 0:
                    r, g, b, al = a[xx, yy]
                    out[x, y] = selout((r, g, b))
                    break
    return im


def selout(c):
    """Sel-out-tonen för färgen c: c × 0,42 blandad 40 % mot #2a1c1e."""
    K = (0x2a, 0x1c, 0x1e)
    return tuple(int(round(v * 0.42 * 0.6 + k * 0.4)) for v, k in zip(c[:3], K)) + (255,)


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
            edge = False; inner = None
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                xx, yy = x + dx, y + dy
                if not (0 <= xx < w and 0 <= yy < hh) or src[xx, yy][3] == 0:
                    edge = True
                elif src[xx, yy][3] >= 128 and src[xx, yy][:3] not in inks and inner is None:
                    inner = src[xx, yy]
            if edge and inner is not None:
                out[x, y] = selout(inner)[:3] + (p[3],)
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
