# -*- coding: utf-8 -*-
"""C1: bygger de tre typsnitten + provbilder. Kör: python tools/pix/c/fonts.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fontlib import *  # noqa: F401,F403
from fontlib import parse, pen, compose, finish, Font, CHARSET, BASE_CHARSET
import fontext
from cutil import new, col, save, PREV, Image
import font_small_data, font_med_data, font_big_data

_cache = {}
MODS = {'font_small': font_small_data, 'font_med': font_med_data, 'font_big': font_big_data}


def glyphs_of(mod):
    g = parse(mod.DATA)
    top = mod.BASE - mod.CAP; max_row = mod.H - top - 1
    new = [ch for ch in CHARSET if ch not in BASE_CHARSET]
    if mod is font_big_data:
        # fler språk: byggs i skelettet (pennan lägger en rad nedåt, så luften och golvet räknas en rad snålare)
        fontext.extend(g, new, -top, max_row - 1, 2)
        g = {ch: (dy, pen(rows)) for ch, (dy, rows) in g.items()}
        for ch, v in parse(mod.FINAL).items():
            if ch in g:
                raise ValueError('dubbelt tecken ' + ch)
            g[ch] = v
    mod.accents(g, compose)
    if mod is not font_big_data:
        fontext.extend(g, new, -top, max_row, 1, small=mod is font_small_data)
    finish(g)
    return g


def load(name):
    if name not in _cache:
        mod = MODS[name]
        _cache[name] = Font(name, glyphs_of(mod), mod.CAP, mod.BASE, mod.H, mod.LH, mod.SPACE)
    return _cache[name]


def all_fonts():
    return [load(n) for n in ('font_small', 'font_med', 'font_big')]


def build():
    man = {}
    for f in all_fonts():
        save(f.strip, 'ui/%s.png' % f.name)
        man[f.name] = f.manifest()
    return man


SAMPLES = [
    'Wren vrider rännan så att regnet når rosorna!',
    'Wren tips the gutter so the rain finds the roses.',
    'Växthuset på taket – Åsa, Örjan & Ärla får frön.',
    'The quick brown fox jumps over the lazy dog?',
    '0O 1lI 5S 8B 2Z 6G rn m cl d – 0123456789',
    'Bana 12 • 3/5 ★ ×2 +10% (tips: 4) [OK] 07:45',
    'Café «Drizzlewick» – Über-skur… 18°C ♥ ✓',
]
CHARLINES = [
    ' !"#%&\'()*+,-./0123456789:;<=>?@',
    'ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_',
    'abcdefghijklmnopqrstuvwxyz{|}~',
    'ÅÄÖåäöÉéÜü«»…–•×°★♥→←↑↓✓',
]


def sheet(f, lines, fg, bg, w):
    im = new(w, len(lines) * f.lh + 8, col(bg))
    y = 4
    for t in lines:
        f.draw(im, 3, y, t, fg)
        y += f.lh
    return im


def previews():
    os.makedirs(PREV, exist_ok=True)
    for f in all_fonts():
        lines = SAMPLES + CHARLINES
        w = max(f.width(t) for t in lines) + 6
        a = sheet(f, lines, 'ink', 'n1', w)
        b = sheet(f, lines, 'n1', 'n7', w)
        im = new(w, a.height + b.height)
        im.alpha_composite(a, (0, 0)); im.alpha_composite(b, (0, a.height))
        sc = 4 if w * 4 <= 1500 else (3 if w * 3 <= 1500 else 2)
        im = im.resize((im.width * sc, im.height * sc), Image.NEAREST)
        im.convert('RGB').save(os.path.join(PREV, 'c_%s.png' % f.name))
    # remsorna själva (förstorade, med rutnät per tecken) för kontroll av glyph-tabellen
    for f in all_fonts():
        s = f.strip; sc = 3 if f.name != 'font_small' else 4
        im = Image.new('RGBA', (s.width, s.height + 2), col('n7'))
        for ch in CHARSET[1:]:
            x, w = f.pos[ch]
            for i in range(x, x + w):
                im.putpixel((i, s.height + 1), col('y3') if CHARSET.index(ch) % 2 else col('r2'))
        for i in range(s.width):
            im.putpixel((i, f.base), col('n6'))
        im.alpha_composite(s, (0, 0))
        # dela upp i bitar om remsan är lång
        parts = []; step = 420 if sc == 3 else 330
        for x0 in range(0, im.width, step):
            parts.append(im.crop((x0, 0, min(im.width, x0 + step), im.height)))
        out = Image.new('RGBA', (step, len(parts) * (im.height + 3)), col('n8'))
        for k, p in enumerate(parts):
            out.alpha_composite(p, (0, k * (im.height + 3)))
        out = out.resize((out.width * sc, out.height * sc), Image.NEAREST)
        out.convert('RGB').save(os.path.join(PREV, 'c_%s_strip.png' % f.name))


if __name__ == '__main__':
    m = build()
    previews()
    for k, v in m.items():
        print(k, {a: b for a, b in v.items() if a != 'glyphs'}, len(v['glyphs']))
