# -*- coding: utf-8 -*-
"""Typsnittsmotorn för gränssnittet (C1). Glyferna står som teckenrutnät i font_*_data.py.

Format i datafilerna:
    >A            rubrikrad: '>' + tecknet (+ ev. dy = raden där rutnätet börjar, räknat från versaltoppen;
                  negativt = ovanför versaltoppen, t.ex. accenter)
    .###.         rader: '#' = fylld pixel, '.' = tom

Remsan: alla tecken i CHARSET på en rad, vita på genomskinligt. Mellanslag tar inget utrymme i remsan
(spelet lägger `space` px), övriga tecken ligger med 1 px mellanrum. Manifestet: glyphs[tecken] = [x, w].
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cutil import *  # noqa: F401,F403
from cutil import new, col, px

CHARSET = (' !"#%&\'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_'
           'abcdefghijklmnopqrstuvwxyz{|}~ÅÄÖåäöÉéÜü«»…–•×°★♥→←↑↓✓')
BASE_CHARSET = CHARSET
# fler språk (fontext.py): bokstäverna i extra.txt läggs sist i remsan, så att de gamla positionerna står kvar
from fontext import extra_chars as _extra
CHARSET = CHARSET + ''.join(ch for ch in _extra() if ch not in CHARSET)

# tecken som görs som spegelbilder (vågrätt) eller vändas (lodrätt) om de inte är ritade
MIRROR = {')': '(', ']': '[', '}': '{', '>': '<', '»': '«', '←': '→', '\\': '/'}
FLIP = {'↓': '↑'}


def parse(txt):
    """-> {tecken: (dy, [rader])}"""
    out = {}; cur = None
    for line in txt.split('\n'):
        line = line.rstrip()
        if not line:
            continue
        if line[0] == '>':
            ch = line[1]
            rest = line[2:].strip()
            cur = [int(rest) if rest else 0, []]
            if ch in out:
                raise ValueError('dubbelt tecken ' + ch)
            out[ch] = cur
        else:
            if set(line) - set('#.'):
                raise ValueError('skräp i rad %r (%r)' % (line, cur))
            cur[1].append(line)
    for ch, (dy, rows) in out.items():
        if not rows or len(set(len(r) for r in rows)) != 1:
            raise ValueError('ojämna/tomma rader i %r: %r' % (ch, rows))
    return {k: (v[0], v[1]) for k, v in out.items()}


def pen(rows, pw=2, ph=2):
    """Skelett (1 px streck) -> tjocka streck: varje pixel blir ett pw×ph-block åt höger/nedåt."""
    hh = len(rows); w = len(rows[0])
    grid = [[False] * (w + pw - 1) for _ in range(hh + ph - 1)]
    for j, r in enumerate(rows):
        for i, c in enumerate(r):
            if c == '#':
                for b in range(ph):
                    for a in range(pw):
                        grid[j + b][i + a] = True
    return [''.join('#' if v else '.' for v in r) for r in grid]


def drop_row(rows, k):
    rows = list(rows); del rows[k]; return rows


def center(acc, w, shift=0):
    """Placera accentrader (smalare än w) mitt över en bredd w."""
    aw = len(acc[0])
    l = (w - aw) // 2 + shift
    l = max(0, min(w - aw, l))
    return ['.' * l + r + '.' * (w - aw - l) for r in acc]


def compose(glyphs, base, acc, top, drop=(), shift=0, overlap=False):
    """Bokstav + accent (i färdiga pixlar). acc = accentrader, top = accentens dy (relativt versaltoppen).
    drop = radindex i grundbokstaven som tas bort (bokstaven trycks ihop och flyttas ner lika många rader).
    overlap=True: accentens nedersta rad får ligga på bokstavens översta (ringen i Å)."""
    dy, rows = glyphs[base]
    rows = list(rows)
    for k in sorted(drop, reverse=True):
        del rows[k]
        dy += 1
    w = len(rows[0])
    if len(acc[0]) > w:
        raise ValueError('accent bredare än ' + base)
    a = center(acc, w, shift)
    gap = dy - (top + len(a))
    if overlap:
        if gap != -1:
            raise ValueError('överlapp kräver gap -1 (%s, gap %d)' % (base, gap))
        merged = [''.join('#' if (p == '#' or q == '#') else '.' for p, q in zip(a[-1], rows[0]))]
        return (top, a[:-1] + merged + rows[1:])
    if gap < 0:
        raise ValueError('accent krockar med %s (gap %d)' % (base, gap))
    return (top, a + ['.' * w] * gap + rows)


def finish(glyphs):
    for ch, src in MIRROR.items():
        if ch not in glyphs:
            dy, rows = glyphs[src]
            glyphs[ch] = (dy, [r[::-1] for r in rows])
    for ch, src in FLIP.items():
        if ch not in glyphs:
            dy, rows = glyphs[src]
            # vänd kring tecknets mitt i höjdled: behåll samma dy
            glyphs[ch] = (dy, rows[::-1])
    return glyphs


class Font:
    def __init__(self, name, glyphs, cap, base, hh, lh, space):
        self.name, self.g, self.cap, self.base, self.h, self.lh, self.space = name, glyphs, cap, base, hh, lh, space
        miss = [c for c in CHARSET if c != ' ' and c not in glyphs]
        if miss:
            raise ValueError('%s saknar: %s' % (name, ''.join(miss)))
        extra = [c for c in glyphs if c not in CHARSET]
        if extra:
            raise ValueError('%s har tecken utanför listan: %s' % (name, ''.join(extra)))
        self.top = base - cap
        x = 0; self.pos = {' ': (0, space)}
        for ch in CHARSET[1:]:
            dy, rows = glyphs[ch]
            w = len(rows[0])
            y0 = self.top + dy
            if y0 < 0 or y0 + len(rows) > hh:
                raise ValueError('%s: %r går utanför remsan (y %d..%d, h %d)' % (name, ch, y0, y0 + len(rows) - 1, hh))
            if not any('#' in r for r in rows):
                raise ValueError('%s: %r är tomt' % (name, ch))
            if rows[0].count('#') == 0 or rows[-1].count('#') == 0:
                pass
            self.pos[ch] = (x, w); x += w + 1
        self.strip = new(x - 1, hh)
        for ch in CHARSET[1:]:
            dy, rows = glyphs[ch]
            gx = self.pos[ch][0]
            for j, r in enumerate(rows):
                for i, c in enumerate(r):
                    if c == '#':
                        self.strip.putpixel((gx + i, self.top + dy + j), (255, 255, 255, 255))
        self.verify()

    def verify(self):
        """Kontrollera remsan mot glyph-tabellen: varje tecken ska börja och sluta med en tänd kolumn och
        mellanrummen mellan tecknen ska vara tomma (så att tabellen stämmer exakt)."""
        sp = self.strip.load(); W = self.strip.width
        lit = [any(sp[x, y][3] for y in range(self.h)) for x in range(W)]
        owned = [False] * W
        for ch in CHARSET[1:]:
            x, w = self.pos[ch]
            if not lit[x] or not lit[x + w - 1]:
                raise ValueError('%s: %r har tom kant (x %d, w %d)' % (self.name, ch, x, w))
            for i in range(x, x + w):
                owned[i] = True
        for i in range(W):
            if lit[i] and not owned[i]:
                raise ValueError('%s: tänd pixel utanför tecken i kolumn %d' % (self.name, i))
        for p in self.strip.getdata():
            if p[3] not in (0, 255) or (p[3] and p[:3] != (255, 255, 255)):
                raise ValueError('%s: remsan är inte ren vit/genomskinlig' % self.name)

    def manifest(self):
        return {'file': 'ui/%s.png' % self.name, 'h': self.h, 'base': self.base, 'cap': self.cap, 'lh': self.lh,
                'space': self.space, 'glyphs': {ch: [self.pos[ch][0], self.pos[ch][1]] for ch in CHARSET}}

    def width(self, text):
        w = 0
        for ch in text:
            w += self.pos.get(ch, self.pos['?'])[1] + 1
        return max(0, w - 1)

    def draw(self, im, x, y, text, c='ink', align='l'):
        """Rita text som spelet gör: y = versalhöjdens överkant. align l/c/r kring x."""
        c = col(c)
        if align == 'c':
            x -= self.width(text) // 2
        elif align == 'r':
            x -= self.width(text)
        top = y - self.top
        sp = self.strip.load()
        for ch in text:
            gx, w = self.pos.get(ch, self.pos['?'])
            if ch != ' ':
                for j in range(self.h):
                    for i in range(w):
                        if sp[gx + i, j][3]:
                            px(im, x + i, top + j, c)
            x += w + 1
        return x

    def draw_shadow(self, im, x, y, text, c='n1', sh='ink', align='l'):
        self.draw(im, x, y + 1, text, sh, align)
        return self.draw(im, x, y, text, c, align)
