# -*- coding: utf-8 -*-
"""Bilderna till App Store-händelsen «Julskurarna»: app/store/event/julskurar/kort.jpg (1920×1080) och
sida.jpg (1080×1920). Ingen text i bilden.

En vinterkväll i Drizzlewick: skymningshimmel med måne, snö på taken, kopparrännor med istappar, ljusslingor längs
takfoten, krukor med vita julrosor och Wren med röd halsduk på en snöig takkant, lätt snöfall.
Ritas i 240×135 (kortet) och 135×240 (sidan) bildpunkter och förstoras ×8 med NEAREST – går jämnt upp.
Det viktiga (Wren och krukorna) ligger i mitten: Apple lägger text och knappar nedtill på kortet och beskär sidan olika.

    python tools/pix/event_bilder.py
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ritverk import *  # noqa
from PIL import Image

SCALE = 8
OUT = os.path.join(ROOT, 'app', 'store', 'event', 'julskurar')

# skymningshimlen uppifrån och ner: skiffer → lila → rosa → kopparljus vid horisonten
SKY = ['#364e68', '#4e6e86', '#6a8ea4', '#8c9cb4', '#b4a8c0', '#dcb4b4', '#f4c8a8', '#ffd8a8']
LIGHTS = ['y2', 'r3', 'v2', 'o2', 'w2', 'r2']


def sky(im, horizon):
    """Platta band (med en rad rutmönster emellan) från toppen ner till horisonten."""
    n = len(SKY)
    # banden blir smalare närmare horisonten
    edges = [int(horizon * (1 - (1 - k / float(n)) ** 1.35)) for k in range(n + 1)]
    for k in range(n):
        for y in range(edges[k], edges[k + 1] if k < n - 1 else im.height):
            for x in range(im.width):
                c = SKY[k]
                if y == edges[k] and k > 0 and (x + y) % 2 == 0:
                    c = SKY[k - 1]
                px(im, x, y, c)


def moon(im, cx, cy, r=6):
    for y in range(cy - r - 3, cy + r + 4):
        for x in range(cx - r - 3, cx + r + 4):
            d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
            if r < d <= r + 2 and (x + y) % 2 == 0:
                tint(im, x, y, 'o1', 0.25)                 # svagt sken
    lay_ = new(im.width, im.height)
    for y in range(cy - r - 1, cy + r + 2):
        for x in range(cx - r - 1, cx + r + 2):
            d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
            d2 = math.hypot(x + 0.5 - (cx + 3.2), y + 0.5 - (cy - 1.6))
            if d <= r and d2 > r * 0.86:
                px(lay_, x, y, 'white' if (x - cx) + (y - cy) < 0 else 'o1')
    commit(im, lay_)


def stars(im, ymax, rnd, n):
    for _ in range(n):
        x, y = rnd.randrange(im.width), rnd.randrange(int(ymax))
        apx(im, x, y, 'y1' if rnd.random() < 0.6 else 'white')
        if rnd.random() < 0.15:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                apx(im, x + dx, y + dy, SKY[1])


def far_town(im, base, rnd, haze_c='#6a7898'):
    """Avlägsna hus i skymningen: platt silhuett med snö på taken och tända fönster."""
    lay_ = new(im.width, im.height)
    x = -4
    while x < im.width + 4:
        w = rnd.randint(7, 13)
        top = base - rnd.randint(8, 18)
        gable = rnd.random() < 0.55
        for xx in range(x, x + w):
            t = top - (min(xx - x, x + w - 1 - xx) // 2 if gable else 0)
            for yy in range(t, im.height):
                px(lay_, xx, yy, haze_c)
            px(lay_, xx, t, '#a8b4c8')                     # snö på taket
            if gable and min(xx - x, x + w - 1 - xx) % 2 == 0:
                px(lay_, xx, t + 1, '#a8b4c8')
        if rnd.random() < 0.5:
            cx = x + rnd.randint(1, max(1, w - 3))
            for yy in range(top - 5, top):
                px(lay_, cx, yy, haze_c); px(lay_, cx + 1, yy, haze_c)
            px(lay_, cx, top - 5, '#a8b4c8'); px(lay_, cx + 1, top - 5, '#a8b4c8')
        for yy in range(top + 3, base + 6, 4):
            for xx in range(x + 2, x + w - 1, 3):
                if rnd.random() < 0.3:
                    px(lay_, xx, yy, 'o2' if rnd.random() < 0.7 else 'o3')
        x += w - 1
    im.alpha_composite(lay_)


def snow_on_top(lay_, ramp=('white', 'n2'), every=1):
    """Snö på det översta i varje kolumn av lagret (takens kanter, ås, skorstenar)."""
    a = lay_.load()
    w, hh = lay_.size
    tops = []
    for x in range(w):
        for y in range(hh):
            if a[x, y][3]:
                tops.append((x, y))
                break
    for (x, y) in tops:
        px(lay_, x, y, ramp[0])
        px(lay_, x, y + 1, ramp[0] if x % 3 else ramp[1])
        if x % 5 in (1, 2):
            px(lay_, x, y - 1, ramp[0])
    # snö också där taket möter väggen (takfoten): rader där taket slutar ovanför en ljus vägg lämnas – för enkelt
    return tops


def light_string(im, x0, x1, y, sag=2.5, hook=16, seed=0, glow=True, spacing=4, big=False):
    """Ljusslinga: tråd i bågar mellan krokar, en lampa var fjärde punkt, svagt sken runt varje."""
    rnd = random.Random(seed)
    lay_ = new(im.width, im.height)
    bulbs = []
    xs = list(range(x0, x1 + 1))
    for x in xs:
        u = ((x - x0) % hook) / float(hook)
        yy = int(round(y + sag * math.sin(math.pi * u)))
        px(lay_, x, yy, 'e5')
        if (x - x0) % spacing == spacing // 2:
            bulbs.append((x, yy + 1))
    for i, (bx, by) in enumerate(bulbs):
        c = LIGHTS[(i + seed) % len(LIGHTS)]
        if glow:
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 2), (-1, 1), (1, 1)):
                tint(im, bx + dx, by + dy, c, 0.35)
        px(lay_, bx, by, c); px(lay_, bx, by + 1, c)
        if big:
            px(lay_, bx + 1, by, c); px(lay_, bx + 1, by + 1, c); px(lay_, bx, by + 2, c)
            if glow:
                for dx, dy in ((2, 0), (2, 1), (1, 2), (-1, 2), (0, 3)):
                    tint(im, bx + dx, by + dy, c, 0.3)
        px(lay_, bx, by, 'white' if c in ('y2', 'o2') else c)
    im.alpha_composite(lay_)


def icicles(im, x0, x1, y, rnd, density=0.45, maxlen=6):
    lay_ = new(im.width, im.height)
    x = x0
    while x <= x1:
        if rnd.random() < density:
            ln = rnd.randint(2, maxlen)
            for k in range(ln):
                px(lay_, x, y + k, 'white' if k == 0 else ('w1' if k < ln - 1 else 'w2'))
                if k < ln // 2 and ln >= 4:
                    px(lay_, x + 1, y + k, 'n2' if k else 'w1')
            x += 2 if ln >= 4 else 1
        x += 1 + (1 if rnd.random() < 0.4 else 0)
    commit(im, lay_)


def big_gutter(im, x0, x1, y):
    """Kopparrännan längs takkanten (5 rader), med snö ovanpå och fästen."""
    lay_ = new(im.width, im.height)
    for x in range(x0, x1 + 1):
        px(lay_, x, y, 'cu3')
        px(lay_, x, y + 1, 'cu1' if x % 23 in (3, 4) else 'cu2')
        px(lay_, x, y + 2, 'cu3')
        px(lay_, x, y + 3, 'cu3' if x % 7 else 'cu4')
        px(lay_, x, y + 4, 'cu4')
    for bx in range(x0 + 5, x1, 17):
        px(lay_, bx, y + 1, 's2'); px(lay_, bx, y + 2, 's3'); px(lay_, bx, y + 3, 's4')
    for (x, c) in ((x0 + 12, 'v3'), (x0 + 13, 'v2'), (x0 + 41, 'v3')):
        px(lay_, x, y + 3, c)
    commit(im, lay_)


def roof_tiles(im, y0, y1, rnd):
    """Det närmaste taket nedanför rännan: tegelrader i kvällsljus, snö som ligger kvar på radernas kanter."""
    for y in range(y0, y1):
        j = y - y0
        r = j % 4
        for x in range(im.width):
            off = (j // 4) % 2 * 4
            c = ['t3', 't4', 't5', 't5'][r]
            if (x + off) % 8 == 0 and r != 0:
                c = 't6'
            if r == 0 and (x + off) % 8 in (1, 2):
                c = 't2'
            px(im, x, y, c)
    # snödrivor längs tegelradernas överkant: två rader tjocka med rundade ändar
    for row in range(y0 + 4, y1, 4):
        x = rnd.randint(-10, 0)
        while x < im.width:
            if rnd.random() < 0.5:
                w = rnd.randint(8, 22)
                for xx in range(x, x + w):
                    e = min(xx - x, x + w - 1 - xx)
                    if e >= 1:
                        px(im, xx, row - 1, 'white')
                    px(im, xx, row, 'white' if e >= 1 else 'n2')
                    px(im, xx, row + 1, 'n2' if e >= 2 else 'n3')
                x += w
            x += rnd.randint(4, 12)


def ledge(im, x0, x1, y):
    """Takkanten (stenkant) som Wren och krukorna står på, täckt av snö. y = översta snöraden."""
    for x in range(x0, x1 + 1):
        bump = 1 if (x // 5) % 3 == 0 else 0
        px(im, x, y - bump, 'white')
        px(im, x, y, 'white')
        px(im, x, y + 1, 'white' if x % 4 else 'n2')
        px(im, x, y + 2, 'n2')
        px(im, x, y + 3, 's1')
        px(im, x, y + 4, 's2' if x % 12 else 's4')
        px(im, x, y + 5, 's3' if x % 12 else 's4')
        px(im, x, y + 6, 's4')


def rose_pot(mood='smile'):
    """Kruka (spelets egen) med en julros i, 24×42; fot (12, 41)."""
    out = new(24, 42)
    plant = sprite('gplant_christmasrose', 3).crop((0, 0, 24, 30))
    pot = PL.pot(2, mood)
    snowy = pot.copy()
    for x in (2, 3, 4, 11, 12):
        px(snowy, x, 20, 'white')
    out.alpha_composite(plant, (0, 0))
    out.alpha_composite(snowy, (4, 10))
    return out


def mid_houses(im, base, x_from, x_to, rnd, lit=0.8, hz=0.22):
    """En rad hus mellan takkanten och den avlägsna staden: snö på taken, tända fönster, ljusslingor."""
    pals = ['brick', 'cream', 'blue', 'ochre', 'green', 'rose', 'stone', 'cream']
    rp = ['tile', 'slate', 'tile', 'copper', 'tile', 'dark', 'slate', 'tile']
    roofs = ['hip', 'gable', 'hip', 'gable', 'hip', 'gable', 'hip', 'gable']
    x = x_from
    i = rnd.randint(0, 7)
    eaves = []
    while x < x_to:
        w = rnd.randint(16, 24)
        wh = rnd.randint(16, 24)
        b = base + rnd.randint(-2, 2)
        L = new(im.width, im.height)
        info = T.house(L, x, b, w, wh, roof=roofs[i % 8], rh=rnd.randint(8, 11), wallpal=pals[i % 8],
                       tex='brick' if pals[i % 8] == 'brick' else 'plaster', roofpal=rp[i % 8], rnd=rnd, detail=1,
                       chim=(rnd.randint(2, max(3, w - 5)), 7) if rnd.random() < 0.6 else None, gut=True, lit=lit,
                       win=(2, 3), oc=None, glow=True, smoke=0)
        snow_on_top(L)
        outline(L)
        T.haze(L, hz, 'n6')
        im.alpha_composite(L)
        eaves.append((x - 2, x + w + 1, b - wh))
        x += w + rnd.randint(1, 4)
        i += 1
    return eaves


def scene(W, H, layout):
    rnd = random.Random(1225)
    im = Image.new('RGBA', (W, H), col(SKY[0]))
    hz = layout['horizon']
    sky(im, hz)
    stars(im, hz * 0.5, random.Random(5), layout['stars'])
    moon(im, *layout['moon'])
    far_town(im, hz + 6, random.Random(9))
    eaves = []
    for (base, seed, hz_) in layout['rows']:
        eaves = mid_houses(im, base, -6 - seed % 7, W + 6, random.Random(seed), hz=hz_)
    for i, (a, b, y) in enumerate(eaves):
        if i % 2 == 0 or layout.get('all_lights'):
            light_string(im, a, b, y + 2, sag=1.6, hook=max(8, (b - a) // 2), seed=i)
    # den närmaste takkanten
    ly = layout['ledge']
    ledge(im, 0, W - 1, ly)
    big_gutter(im, 0, W - 1, ly + 7)
    roof_tiles(im, ly + 12, H, random.Random(4))
    icicles(im, 0, W - 1, ly + 12, random.Random(8), density=0.22, maxlen=7)
    light_string(im, 0, W - 1, ly + 11, sag=4, hook=layout['hook'], seed=2, spacing=6, big=True)
    # Wren och krukorna med julrosor på snön
    cx = layout['wren_x']
    for (px_, mood) in layout['pots']:
        pot_im = rose_pot(mood)
        ground_shadow(im, px_, ly + 0.5, 7, 1.4)
        paste(im, pot_im, px_ - 12, ly + 1 - 42)
    ground_shadow(im, cx, ly + 0.5, 8, 1.6)
    paste(im, wren_scarf(0), cx - 12, ly + 1 - 32)
    # snöfall överst
    fr = random.Random(77)
    for _ in range(int(W * H / 170)):
        x, y = fr.randrange(W), fr.randrange(H)
        big_ = fr.random() < 0.15
        flake(im, x, y, big_, 'white', 'n2')
    return im.convert('RGB')


LAYOUT_CARD = dict(horizon=66, stars=36, moon=(38, 17, 7), rows=[(92, 3, 0.22)], ledge=90, hook=24,
                   wren_x=116, pots=[(64, 'smile'), (86, 'joy'), (148, 'lookup'), (170, 'smile')])
LAYOUT_PAGE = dict(horizon=100, stars=45, moon=(32, 34, 8), rows=[(126, 11, 0.38), (150, 6, 0.2)], ledge=148, hook=27,
                   wren_x=66, pots=[(22, 'smile'), (42, 'joy'), (92, 'lookup'), (112, 'smile')], all_lights=True)


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, (w, hh), lay_ in (('kort', (240, 135), LAYOUT_CARD), ('sida', (135, 240), LAYOUT_PAGE)):
        small = scene(w, hh, lay_)
        big = small.resize((w * SCALE, hh * SCALE), Image.NEAREST)
        assert big.size == ((1920, 1080) if name == 'kort' else (1080, 1920))
        big.save(os.path.join(OUT, name + '.jpg'), quality=92, subsampling=0)
    print('klart:', OUT)


if __name__ == '__main__':
    main()
