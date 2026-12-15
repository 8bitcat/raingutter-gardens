# -*- coding: utf-8 -*-
"""Fler språk i pixeltypsnitten (15 språk, dec 2026): bokstäver med accenter byggs ur grundbokstaven + pixelmärken.

Varje tecken delas upp med Unicode NFD (á = a + ́ , ấ = a + ̂ + ́ ) och märkena ritas som små pixelmönster ovanför
eller under bokstaven, med samma regler som de handritade ÄÖÜÉÅ: en rads luft om det finns plats, annars direkt
på bokstaven, och bara i nödfall trycks bokstaven ihop en rad (vietnamesiska versaler med två märken).
Tecken som inte går att dela upp (ß æ œ ø ł đ ı ¡ ¿) byggs av befintliga glyfer.
Stort typsnitt: allt byggs i skelettet (1 px streck) och får sedan pennan som resten av typsnittet.
Vilka tecken som byggs står i extra.txt (skrivs av tools/i18n-tecken.mjs ur översättningarna).
"""
import os, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))


def extra_chars():
    p = os.path.join(HERE, 'extra.txt')
    if not os.path.exists(p):
        return ''
    s = open(p, encoding='utf-8').read()
    return ''.join(ch for ch in dict.fromkeys(s) if not ch.isspace())


# märkena som 1 px skelett ('#' tänd)
ABOVE = {
    '̀': ['#.', '.#'],            # grav
    '́': ['.#', '#.'],            # akut
    '̂': ['.#.', '#.#'],          # cirkumflex
    '̃': ['.#.#', '#.#.'],        # tilde
    '̆': ['#..#', '.##.'],        # breve
    '̇': ['#'],                   # prick
    '̊': ['.#.', '#.#', '.#.'],   # ring
    '̌': ['#.#', '.#.'],          # hake
    '̉': ['##', '.#'],            # krok (vietnamesiska)
    '̋': ['.#.#', '#.#.'],        # dubbel akut
    '̄': ['###'],                 # streck
}
SMALL_ABOVE = {'̆': ['#.#', '.#.']}
BELOW = {
    '̣': (['#'], 'c', 1),         # prick under (vietnamesiska)
    '̧': (['.#', '##'], 'c', 0),  # cedilj
    '̨': (['#.', '.#'], 'r', 0),  # ogonek
}
TONES = {'̀', '́', '̉', '̃'}


def blank(w):
    return '.' * w


def dotless(dy, rows):
    """i/j utan prick: rader fram till och med första tomma raden tas bort."""
    for k, r in enumerate(rows):
        if '#' not in r:
            return dy + k + 1, list(rows[k + 1:])
    return dy, list(rows)


def diaer(w):
    return ['#' + '.' * max(1, w - 2) + '#'] if w >= 3 else ['#.#']


def side(a, b, raise_b=1):
    """a och b bredvid varandra, b en rad högre (vietnamesisk ton bredvid cirkumflex/breve)."""
    h = max(len(a), len(b) + 0, len(a) + raise_b)
    wa, wb = len(a[0]), len(b[0])
    out = []
    for j in range(h):
        ja = j - (h - len(a))
        jb = j - (h - len(a) - raise_b)
        ra = a[ja] if 0 <= ja < len(a) else blank(wa)
        rb = b[jb] if 0 <= jb < len(b) else blank(wb)
        out.append(ra + rb)
    return out


def stack(top, bottom):
    w = max(len(top[0]), len(bottom[0]))
    c = lambda rows: [blank((w - len(r)) // 2) + r + blank(w - len(r) - (w - len(r)) // 2) for r in rows]
    return c(top) + c(bottom)


def drop_one(rows):
    """Ta bort en rad i mitten, helst en som är lik grannen (lodräta staplar)."""
    n = len(rows); mid = n // 2
    order = sorted(range(1, n - 1), key=lambda k: abs(k - mid))
    for k in order:
        if rows[k] == rows[k - 1] or rows[k] == rows[k + 1]:
            return rows[:k] + rows[k + 1:]
    return rows[:mid] + rows[mid + 1:]


class Grid:
    """Fritt rutnät i tecknets koordinater (y relativt versaltoppen)."""

    def __init__(self):
        self.p = set()

    def put(self, x, y, rows):
        for j, r in enumerate(rows):
            for i, c in enumerate(r):
                if c == '#':
                    self.p.add((x + i, y + j))

    def glyph(self):
        xs = [x for x, _ in self.p]; ys = [y for _, y in self.p]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        rows = [''.join('#' if (x, y) in self.p else '.' for x in range(x0, x1 + 1)) for y in range(y0, y1 + 1)]
        return y0, rows, x0


class Builder:
    def __init__(self, g, top_lim, max_row, gap, small=False):
        self.g, self.top_lim, self.max_row, self.gap, self.small = g, top_lim, max_row, gap, small

    def base(self, ch, with_above):
        dy, rows = self.g[ch]
        if with_above and ch in 'ij':
            dy, rows = dotless(dy, rows)
        return dy, list(rows)

    def mark(self, m, w):
        if m == '̈':
            return diaer(w)
        if self.small and m in SMALL_ABOVE:
            return SMALL_ABOVE[m]
        return ABOVE[m]

    def build(self, ch):
        sp = self.special(ch)
        if sp:
            return sp
        d = unicodedata.normalize('NFD', ch)
        b, marks = d[0], list(d[1:])
        if b not in self.g or not marks:
            raise ValueError('kan inte bygga %r (%s)' % (ch, ' '.join('U+%04X' % ord(c) for c in d)))
        above = [m for m in marks if m in ABOVE or m == '̈']
        below = [m for m in marks if m in BELOW]
        horn = '̛' in marks
        rest = [m for m in marks if m not in above and m not in below and m != '̛']
        if rest:
            raise ValueError('okänt märke i %r: %s' % (ch, ' '.join('U+%04X' % ord(c) for c in rest)))
        dy, rows = self.base(b, bool(above))
        w = len(rows[0])
        grp = None
        if len(above) == 1:
            grp = self.mark(above[0], w)
        elif len(above) == 2:
            a, t = above
            if a not in ('̂', '̆') or t not in TONES:
                raise ValueError('två märken jag inte kan ställa ihop i %r' % ch)
            ma, mt = self.mark(a, w), self.mark(t, w)
            grp = stack(mt, ma) if t == '̃' else side(ma, mt)
        elif above:
            raise ValueError('för många märken i %r' % ch)
        # plats ovanför: luft om det går, annars direkt på bokstaven, sist ihoptryckt bokstav
        if grp:
            gh = len(grp)
            placed = None
            for nd in range(0, 3):
                r2 = rows
                for _ in range(nd):
                    r2 = drop_one(r2)
                d2 = dy + nd
                for gap in range(self.gap, -1, -1):
                    mt_ = d2 - gap - gh
                    if mt_ >= self.top_lim:
                        placed = (d2, r2, mt_); break
                if placed:
                    break
            if not placed:
                raise ValueError('märket får inte plats över %r' % ch)
            dy, rows, mtop = placed
        G = Grid()
        W = max(w, len(grp[0]) if grp else 0)
        bx = (W - w) // 2
        G.put(bx, dy, rows)
        if grp:
            G.put((W - len(grp[0])) // 2, mtop, grp)
        if horn:   # liten krok uppe till höger
            G.put(bx + w, dy, ['#']); G.put(bx + w, dy - 1, ['#'])
        bottom = dy + len(rows) - 1
        for m in below:
            pat, al, gap = BELOW[m]
            if self.gap > 1 and gap:
                gap = self.gap
            y = bottom + 1 + gap
            while y + len(pat) - 1 > self.max_row and gap > 0:
                gap -= 1; y = bottom + 1 + gap
            y = min(y, self.max_row - len(pat) + 1)
            mw = len(pat[0])
            x = bx + (w - mw) // 2 if al == 'c' else bx + w - mw
            G.put(x, y, pat)
        y0, out, _ = G.glyph()
        return (y0, out)

    # ---------- tecken som inte går att dela upp ----------
    def special(self, ch):
        g = self.g
        if ch == 'ı':
            return dotless(*g['i'])
        if ch == '¡':
            dy, rows = g['!']; return (dy, rows[::-1])
        if ch == '¿':
            dy, rows = g['?']; return (dy, [r[::-1] for r in rows[::-1]])
        if ch in 'øØ':
            dy, rows = g['o' if ch == 'ø' else 'O']
            rows = [list(r) for r in rows]; h, w = len(rows), len(rows[0])
            for j in range(h):
                i = round((h - 1 - j) * (w - 1) / max(1, h - 1)); rows[j][i] = '#'
            return (dy, [''.join(r) for r in rows])
        if ch in 'łŁ':
            dy, rows = g['l' if ch == 'ł' else 'L']
            mid = len(rows) // 2 + (1 if ch == 'Ł' else 0)
            stem = min(r.index('#') for r in rows if '#' in r)
            G = Grid(); G.put(1, dy, rows)
            G.put(stem, dy + mid, ['#']); G.put(stem + 2, dy + mid - 1, ['#'])
            y0, out, _ = G.glyph(); return (y0, out)
        if ch == 'Đ':
            dy, rows = g['D']; mid = len(rows) // 2
            G = Grid(); G.put(1, dy, rows); G.put(0, dy + mid, ['###'])
            y0, out, _ = G.glyph(); return (y0, out)
        if ch == 'đ':
            dy, rows = g['d']; w = len(rows[0])
            G = Grid(); G.put(0, dy, rows); G.put(w - 2, dy + 1, ['###'])
            y0, out, _ = G.glyph(); return (y0, out)
        if ch in 'æÆœŒ':
            a, b = {'æ': 'ae', 'Æ': 'AE', 'œ': 'oe', 'Œ': 'OE'}[ch]
            (da, ra), (db, rb) = g[a], g[b]
            if da != db or len(ra) != len(rb):
                raise ValueError('kan inte foga ihop ' + ch)
            G = Grid(); G.put(0, da, ra); G.put(len(ra[0]) - 1, db, rb)
            y0, out, _ = G.glyph(); return (y0, out)
        if ch == 'ß':
            dy, rows = g['B']
            # B med öppen rygg uppåt till vänster: rita ett ß av B:s mått
            h, w = len(rows), len(rows[0])
            mid = h // 2
            out = []
            for j in range(h):
                if j == 0:
                    out.append('.' + '#' * (w - 2) + '.')
                elif j < mid:
                    out.append('#' + '.' * (w - 2) + '#' if j != mid - 1 else '#' + '.' * (w - 3) + '#.')
                elif j == mid:
                    out.append('#' + '.' * (w - 3) + '#.' if w > 3 else '##.')
                elif j < h - 1:
                    out.append('#' + '.' * (w - 2) + '#')
                else:
                    out.append('#' + '.' * (w - 3) + '#.' if w > 3 else '##.')
            return (dy, out)
        return None


def extend(g, chars, top_lim, max_row, gap, small=False):
    """Lägg till tecknen i chars som saknas i g. Returnerar listan över byggda tecken."""
    b = Builder(g, top_lim, max_row, gap, small)
    done = []
    for ch in chars:
        if ch in g:
            continue
        g[ch] = b.build(ch)
        done.append(ch)
    return done
