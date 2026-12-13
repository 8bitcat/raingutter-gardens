# -*- coding: utf-8 -*-
"""B5: djur (duva, groda, snigel) och partiklar (kronblad, glitter, blomring, frö, stjärna, regnbåge, ringar)."""
import math
from lib import *


# ------------------------------------------------------------------ duvan 16x16 x 6
PIG_BODY = [
    '...aaaabbb......',
    'dcaaabbbbbbbb...',
    '.dcdcdcbbbbbc...',
    '...ccbbbbbbc....',
    '.....cccccc.....',
]
PIG_FLUFF = [
    '..a.a.a.b.......',
    '.aaaaabbbb......',
    'dcaaaabbbbbbbb..',
    'ddcdcdcbbbbbbc..',
    '..cccbbbbbbbc...',
    '....cccccccc....',
]
PIG_HEAD = ['aab..', 'aEb..', 'bbbwn', '.bb..']
PIG_HEAD_L = ['..baa', '..bEa', 'nwbbb', '..bb.']
PIG_LEG = {'a': 's1', 'b': 's2', 'c': 's3', 'd': 's4', 'E': 'ink2', 'w': 's1', 'n': 'n6', 'v': 'v2', 'l': 'l2'}


def pigeon(pose):
    """pose: stand, stand2, peck1, peck2, shake1, shake2. Står på y 15, tittar åt höger."""
    fill = new(16, 16)
    puff = pose.startswith('shake')
    if puff:
        grid(fill, 0, 7, PIG_FLUFF, PIG_LEG)
    else:
        grid(fill, 0, 8, PIG_BODY, PIG_LEG)
    hx, hy = {'stand': (10, 3), 'stand2': (11, 3), 'peck1': (11, 7), 'peck2': (12, 10),
              'shake1': (10, 2), 'shake2': (9, 2)}[pose]
    # halsen: skimrande grönlila
    nx0, ny0 = 10, 9
    for k in range(6):
        t = k / 5
        x = nx0 + (hx + 1 - nx0) * t; y = ny0 + (hy + 3 - ny0) * t
        for dx in (-1, 0, 1):
            px(fill, int(round(x + dx)), int(round(y)), ('v2', 'l2', 'v2')[dx + 1] if k % 2 else ('l2', 'v2', 'l2')[dx + 1])
    head = PIG_HEAD_L if pose == 'shake2' else PIG_HEAD
    g = [r for r in head]
    if pose in ('stand2', 'shake1'):
        g = [r.replace('E', 'c') for r in g]
    grid(fill, hx - 1, hy, g, {**PIG_LEG, 'v': 'v2', 'l': 'l2'})
    out = new(16, 16)
    lay(out, fill, 'ink')
    # benen
    if pose.startswith('peck'):
        pts(out, [(6, 14), (6, 15), (5, 15), (9, 14), (9, 15), (10, 15)], 'r3')
    else:
        pts(out, [(6, 14), (6, 15), (7, 15), (9, 14), (9, 15), (10, 15)], 'r3')
    if puff:   # vattenstänk
        spl = [(1, 3), (14, 1), (0, 6), (15, 6), (5, 2)] if pose == 'shake1' else [(2, 2), (14, 3), (0, 5), (15, 9), (12, 0)]
        for (x, y) in spl:
            if out.getpixel((x, y))[3] == 0:
                px(out, x, y, 'w2')
        for (x, y) in spl[:2]:
            if y + 1 < 16 and out.getpixel((x, y + 1))[3] == 0:
                px(out, x, y + 1, 'w3')
    return out


# ------------------------------------------------------------------ grodan 12x12 x 4
def frog(pose):
    im = new(12, 12)
    b = new(12, 12)
    if pose in ('sit', 'blink'):
        dy, sq = 0, 0
    elif pose == 'crouch':
        dy, sq = 1, 1
    else:
        dy, sq = -3, -1
    # kroppen
    ball(b, 5.5, 8.0 + dy + sq * 0.5, 4.3, 2.8 - sq * 0.4, 'g2', 'g3', 'g5')
    # ögonkulor
    for ex in (3.0, 8.0):
        ball(b, ex, 5.2 + dy + sq, 1.7, 1.6, 'g2', 'g3', 'g4')
    # mage
    for x in range(4, 8):
        px(b, x, int(round(9.5 + dy + sq * 0.5)), 'g1')
    # benen
    if pose == 'jump':
        pts(b, [(1, 10 + dy), (1, 11 + dy), (0, 12 + dy), (10, 10 + dy), (10, 11 + dy), (11, 12 + dy)], 'g4')
        pts(b, [(2, 11), (9, 11)], 'g5')
    else:
        pts(b, [(1, 10 + dy), (0, 10 + dy), (10, 10 + dy), (11, 10 + dy), (2, 10 + dy), (9, 10 + dy)], 'g4')
    out = new(12, 12)
    lay(out, b, 'inkgreen')
    for ex in (3, 8):
        if pose == 'blink':
            pts(out, [(ex - 1, 5 + dy + sq), (ex, 5 + dy + sq)], 'inkgreen')
        else:
            px(out, ex, 5 + dy + sq, 'ink2'); px(out, ex - 1, 4 + dy + sq, 'white')
    # mun och kinder
    pts(out, [(4, 7 + dy + sq), (5, 8 + dy + sq), (6, 8 + dy + sq), (7, 7 + dy + sq)], 'inkgreen')
    pts(out, [(2, 7 + dy + sq), (9, 7 + dy + sq)], 'p2')
    if pose == 'jump':
        pts(out, [(5, 11), (6, 11)], 'w2')
    return out


# ------------------------------------------------------------------ snigeln 16x12 x 4
def snail(k):
    stretch = (0, 1, 2, 1)[k]
    im = new(16, 12)
    body = new(16, 12)
    # foten: lång och låg
    x0, x1 = 1, 12 + stretch
    for x in range(x0, x1 + 1):
        px(body, x, 10, 'dry1'); px(body, x, 9, 'k2' if x > 7 else 'dry1')
    pts(body, [(x1, 8), (x1 - 1, 8), (x1, 7), (x1 + 1, 8), (x1 + 1, 9)], 'k2')
    px(body, x1 + 1, 7, 'k1')
    out = new(16, 12)
    lay(out, body, 'inkwarm')
    # ögonstjälkar
    wob = (0, 1, 0, -1)[k]
    st = new(16, 12)
    for (bx, h_) in ((x1, 4), (x1 + 1, 4)):
        tx = bx + 1 + (wob if bx == x1 + 1 else 0)
        line(st, bx, 7, tx, 7 - h_ + 1, 'k3')
        px(st, tx, 7 - h_, 'ink2')
    out.alpha_composite(st)
    # snäckan
    sh = new(16, 12)
    sx = 6 + (stretch // 2)
    ball(sh, sx, 5.8, 4.2, 3.9, 'cu1', 'cu2', 'cu4')
    for t in range(26):
        a = t * 0.42
        r = 3.4 - t * 0.12
        if r < 0.4:
            break
        px(sh, int(round(sx + math.cos(a) * r)), int(round(5.8 + math.sin(a) * r * 0.95)), 'cu4' if t % 2 else 'e4')
    px(sh, sx - 2, 3, 'cu1'); px(sh, sx - 1, 2, 'white')
    lay(out, sh, 'cu6')
    # slemspår som blänker
    for x in range(0, x0 + 1):
        px(out, x, 11, 'w2')
    if k % 2 == 0:
        px(out, 0, 11, 'w1')
    return out


# ------------------------------------------------------------------ kronblad 6x6 x 4
def petal(k, pal):
    a, b, c = pal
    forms = [
        ['..ab..', '.aabb.', '.abbc.', '..bc..', '...c..', '......'],
        ['......', '.aab..', 'aabbc.', '.bbcc.', '...c..', '......'],
        ['......', '......', 'aabbcc', '.abbc.', '......', '......'],
        ['......', '..bba.', '.cbbaa', '.ccbb.', '..c...', '......'],
    ]
    return gridim(forms[k], {'a': a, 'b': b, 'c': c}, 6, 6)


# ------------------------------------------------------------------ glitter 9x9 x 4
def sparkle(k):
    im = new(9, 9)
    r = (1, 3, 4, 2)[k]
    c = 4
    for i in range(-r, r + 1):
        cc = 'white' if abs(i) <= max(0, r - 3) or abs(i) == 0 else ('y1' if abs(i) < r else 'y2')
        px(im, c + i, c, cc); px(im, c, c + i, cc)
    if r >= 3:
        for dx, dy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
            px(im, c + dx, c + dy, 'y1')
    if k == 2:
        px(im, c, c, 'white')
    return im


# ------------------------------------------------------------------ blomring 32x32 x 6
def bloom_ring(k):
    im = new(32, 32)
    c = 15.5
    R = (4.0, 7.0, 9.5, 11.5, 13.0, 14.0)[k]
    thick = (2.2, 1.8, 1.5, 1.2, 0.9, 0.7)[k]
    for y in range(32):
        for x in range(32):
            d = math.hypot(x + 0.5 - c - 0.5, y + 0.5 - c - 0.5)
            if abs(d - R) <= thick / 2 + 0.25:
                if k >= 4 and (x + y) % 2:
                    continue
                px(im, x, y, 'y1' if k < 2 else ('white' if (x * 3 + y) % 4 else 'y2'))
    # blad och kronblad som flyger utåt längs ringen
    n = 8
    for i in range(n):
        a = i * 2 * math.pi / n + k * 0.12
        rr = R + 1.5
        x, y = c + 0.5 + math.cos(a) * rr, c + 0.5 + math.sin(a) * rr
        kind = i % 3
        col_ = (('g2', 'g4'), ('p2', 'p3'), ('y2', 'y3'))[kind]
        if k >= 5 and i % 2:
            continue
        if k < 1:
            continue
        sz = 1 if k in (1, 5) else 2
        px(im, int(x), int(y), col_[0])
        if sz > 1:
            px(im, int(x) + 1, int(y), col_[1]); px(im, int(x), int(y) + 1, col_[1])
    # glimt i mitten i början
    if k <= 1:
        for i in range(-2 + k, 3 - k):
            px(im, 16 + i, 16, 'white'); px(im, 16, 16 + i, 'white')
    return im


# ------------------------------------------------------------------ frö 8x8 x 4
SEEDS = [
    ['........', '....d...', '...dsd..', '..hdsd..', '..hdsdd.', '..hdsdd.', '...dsd..', '........'],
    ['........', '.....dd.', '....dsd.', '...dsdd.', '..hsdd..', '..hdd...', '........', '........'],
    ['........', '........', '..hhdd..', '.hssssd.', '..dddd..', '........', '........', '........'],
    ['........', '..hd....', '..hsd...', '...dsd..', '....dsd.', '.....dd.', '........', '........'],
]


def seed(k):
    """Solrosfrö (randigt) som snurrar ett kvarts varv per ruta."""
    s = gridim(SEEDS[k], {'d': 'e5', 's': 'e2', 'h': 'e4'}, 8, 8)
    out = new(8, 8)
    lay(out, s, 'inkwarm')
    return out


# ------------------------------------------------------------------ stjärna 14x14 x 4
def star(k):
    im = new(14, 14)
    cx, cy = 6.5, 6.8
    rot = -math.pi / 2 + k * (2 * math.pi / 5) / 4
    Ro, Ri = 6.2, 2.7
    poly = []
    for i in range(10):
        r = Ro if i % 2 == 0 else Ri
        a = rot + i * math.pi / 5
        poly.append((cx + math.cos(a) * r, cy + math.sin(a) * r))

    def inside(x, y):
        n = len(poly); ins = False
        for i in range(n):
            x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % n]
            if (y1 > y) != (y2 > y):
                xi = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
                if x < xi:
                    ins = not ins
        return ins
    s = new(14, 14)
    for y in range(14):
        for x in range(14):
            if inside(x + 0.5, y + 0.5):
                dx, dy = x + 0.5 - cx, y + 0.5 - cy
                c = 'y2' if dx + dy < -1.2 else 'y3' if dx + dy < 2.2 else 'y4'
                if abs(dx) < 1 and abs(dy) < 1:
                    c = 'y1'
                px(s, x, y, c)
    lay(im, s, 'y6')
    px(im, int(cx) - 1, int(cy) - 2, 'white')
    return im


# ------------------------------------------------------------------ regnbåge 96x40 (halvgenomskinlig)
def rainbow():
    im = new(96, 40)
    cx, cy = 47.5, 40.0
    bands = ['r2', 'o3', 'y2', 'g3', 'w3', 'l3']
    for y in range(40):
        for x in range(96):
            dx, dy = (x + 0.5 - cx), (y + 0.5 - cy)
            d = math.hypot(dx / 1.18, dy)
            i = int((39.0 - d) // 2)
            if 0 <= i < len(bands):
                r, g, b, _ = col(bands[i])
                a = 165
                # tonar ut mot fötterna
                if y > 30:
                    a = int(165 * max(0.25, (40 - y) / 10))
                im.putpixel((x, y), (r, g, b, a))
    # små moln vid fötterna (täckande)
    for fx_ in (11, 84):
        cl = new(96, 40)
        for (ox, oy, rx, ry) in ((-4, 36, 4, 3), (1, 34, 4.5, 4), (5, 36.5, 4, 3)):
            ball(cl, fx_ + ox, oy, rx, ry, 'n1', 'n2', 'n3')
        for x in range(96):
            for y in range(38, 40):
                if cl.getpixel((x, y))[3]:
                    px(cl, x, y, 'n3')
        outline(cl, 'n5')
        im.alpha_composite(cl)
    return im


# ------------------------------------------------------------------ ringar på vattnet 12x4 x 4
def ripple(k):
    im = new(12, 4)
    rx = (1.6, 3.0, 4.4, 5.6)[k]
    ry = (0.6, 1.0, 1.4, 1.7)[k]
    cx, cy = 6.0, 2.0
    for y in range(4):
        for x in range(12):
            d = ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2
            if 0.45 <= d <= 1.25:
                if k == 3 and (x + y) % 2:
                    continue
                px(im, x, y, 'w1' if y < cy else 'w2')
    if k == 0:
        pts(im, [(5, 2), (6, 2)], 'w1')
    return im


def build(put):
    P_ = ['stand', 'stand2', 'peck1', 'peck2', 'shake1', 'shake2']
    pf = [pigeon(p) for p in P_]
    put('pigeon', 'fx/pigeon.png', pf, fps=4, anims={'stand': [0, 2, 2], 'peck': [2, 2, 6], 'shake': [4, 2, 8]})
    ff = [frog(p) for p in ('sit', 'blink', 'crouch', 'jump')]
    put('frog', 'fx/frog.png', ff, fps=6, anims={'sit': [0, 1, 1], 'blink': [1, 1, 1], 'jump': [2, 2, 8]})
    sf = [snail(k) for k in range(4)]
    put('snail', 'fx/snail.png', sf, fps=3)
    pp = [petal(k, ('p1', 'p2', 'p4')) for k in range(4)]
    py = [petal(k, ('y1', 'y2', 'y4')) for k in range(4)]
    put('petal_p', 'fx/petal_p.png', pp, fps=8)
    put('petal_y', 'fx/petal_y.png', py, fps=8)
    sp = [sparkle(k) for k in range(4)]
    put('sparkle', 'fx/sparkle.png', sp, fps=10)
    br = [bloom_ring(k) for k in range(6)]
    put('bloom_ring', 'fx/bloom_ring.png', br, fps=12)
    sd = [seed(k) for k in range(4)]
    put('seed', 'fx/seed.png', sd, fps=12)
    st = [star(k) for k in range(4)]
    put('star_fly', 'fx/star_fly.png', st, fps=12)
    put('rainbow', 'fx/rainbow.png', rainbow(), alpha_ok=True)
    rp = [ripple(k) for k in range(4)]
    put('ripple', 'fx/ripple.png', rp, fps=8)
    # granskning
    strip_preview('b_fx_animals', pf + ff + sf, scale=6, perrow=6)
    preview('b_fx_particles', pp + py + sp + sd + st, scale=8, cols=8)
    strip_preview('b_fx_ring', br + rp, scale=4, perrow=6)
    preview('b_fx_rainbow', [rainbow()], scale=4, cols=1, bg='#3f5d78')
    gif('b_fx_pigeon', pf[0:2] * 2 + pf[2:4] * 2 + pf[4:6] * 3, scale=8, fps=4)
    gif('b_fx_frog', ff[0:1] * 4 + ff[1:2] + ff[0:1] * 2 + ff[2:4] + ff[0:1], scale=8, fps=6)
    gif('b_fx_snail', sf, scale=8, fps=3)
    gif('b_fx_star', st, scale=8, fps=12)
    gif('b_fx_bloom_ring', br, scale=6, fps=12)
