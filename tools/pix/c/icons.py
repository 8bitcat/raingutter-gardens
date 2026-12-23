# -*- coding: utf-8 -*-
"""C3: ikoner 16×16 (stjärnor 24×24, små 10×10). Kör: python tools/pix/c/icons.py

Ikonerna ritas som teckenrutnät utan kontur; konturen (1 px, mörk) läggs på automatiskt runt silhuetten.
'#' och '=' skuggas automatiskt med ikonens ramp (ljus kant uppe/vänster, mörk nere/höger)."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cutil import *  # noqa: F401,F403
from cutil import new, col, px, paint, circle, erode, edge, outline, save, sheet, check_alpha, Image

LEG = {
    'k': 'ink', 'K': 'ink2', 'w': 'inkwarm', 'Q': 'inkgreen',
    '1': 'n1', '2': 'n2', '3': 'n3', '4': 'n4', '5': 'n5', '6': 'n6', '7': 'n7', '8': 'n8',
    'a': 'w1', 'b': 'w2', 'c': 'w3', 'd': 'w4', 'D': 'w5',
    'y': 'y1', 'Y': 'y2', 'o': 'y3', 'O': 'y4', 'u': 'y5', 'U': 'y6',
    'p': 'r1', 'P': 'r2', 'r': 'r3', 'R': 'r4', 'q': 'r5',
    'C': 'cu1', 'x': 'cu2', 'X': 'cu3', 'z': 'cu4', 'Z': 'cu5',
    'i': 'g1', 'j': 'g2', 'J': 'g3', 'l': 'g4', 'L': 'g5', 'G': 'g6',
    'm': 'p1', 'M': 'p2', 'n': 'p3', 'N': 'p4', 'v': 'p5',
    'H': 't1', 't': 't2', 'T': 't3', 's': 't4', 'S': 't5',
    'A': 'e1', 'e': 'e2', 'E': 'e3', 'B': 'e4', 'F': 'e5',
    'g': 's1', 'V': 's2', 'W': 's3', '9': 's4', '0': 's5',
    'f': 'l2', 'h': 'l3',
    '@': 'o1', '$': 'o2', '+': 'white',
}
RAMP = {
    'navy': ('e2', 'e3', 'e4'), 'green': ('g2', 'g3', 'g4'), 'red': ('r2', 'r3', 'r4'),
    'gold': ('y2', 'y3', 'y4'), 'copper': ('cu2', 'cu3', 'cu4'), 'water': ('w2', 'w3', 'w4'),
    'steel': ('s1', 's2', 's3'), 'cream': ('#fff4dc', '#f2e0b8', '#e0c890'), 'pink': ('p2', 'p3', 'p4'),
    'storm': ('n4', 'n5', 'n6'), 'cloud': ('n1', 'n2', 'n3'), 'wood': ('e1', 'e2', 'e3'),
    'terra': ('t2', 't3', 't4'), 'ice': ('w1', 'w2', 'w3'), 'dark': ('e4', 'e5', 'e6'), 'frost': ('w3', 'w4', 'w5'),
}


def render(rows, ramp='navy', ramp2='gold', size=16, ink='ink', dx=0, dy=0):
    """Rutnät -> ikon size×size, centrerad, med automatisk kontur."""
    w = max(len(r) for r in rows)
    for r in rows:
        if len(r) != w:
            raise ValueError('ojämn rad %r (%d != %d)' % (r, len(r), w))
    hh = len(rows)
    im = new(size, size)
    ox = (size - w) // 2 + dx; oy = (size - hh) // 2 + dy
    inside = {(i, j) for j, r in enumerate(rows) for i, ch in enumerate(r) if ch != '.'}
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch == '.':
                continue
            if ch in '#=':
                rp = RAMP[ramp if ch == '#' else ramp2]
                if (i, j - 1) not in inside or (i - 1, j) not in inside:
                    c = rp[0]
                elif (i, j + 1) not in inside or (i + 1, j) not in inside:
                    c = rp[2]
                else:
                    c = rp[1]
            else:
                c = LEG[ch]
            px(im, ox + i, oy + j, c)
    if ink:
        outline(im, ink)
    return im


def mask_rows(m, w, hh, ch='#'):
    return [''.join(ch if (x, y) in m else '.' for x in range(w)) for y in range(hh)]


def overlay(rows, extra, x0=0, y0=0):
    """Lägg tecken från extra (samma format, '.' = behåll) ovanpå rows."""
    rows = [list(r) for r in rows]
    for j, r in enumerate(extra):
        for i, ch in enumerate(r):
            if ch != '.' and 0 <= y0 + j < len(rows) and 0 <= x0 + i < len(rows[0]):
                rows[y0 + j][x0 + i] = ch
    return [''.join(r) for r in rows]


# ---------------------------------------------------------------- procedurella former
def star_mask(n, R, rin=0.47, cx=None, cy=None):
    cx = (n / 2) if cx is None else cx; cy = (n / 2 + R * 0.1) if cy is None else cy
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        r = R if k % 2 == 0 else R * rin
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    m = set()
    for y in range(n):
        for x in range(n):
            X, Y = x + 0.5, y + 0.5
            ins = False; j = len(pts) - 1
            for i in range(len(pts)):
                xi, yi = pts[i]; xj, yj = pts[j]
                if (yi > Y) != (yj > Y) and X < (xj - xi) * (Y - yi) / (yj - yi) + xi:
                    ins = not ins
                j = i
            if ins:
                m.add((x, y))
    return m


def star(size=16, empty=False):
    n = size - 2
    m = star_mask(n, n / 2 + 0.6)
    im = new(size, size)
    cx = n / 2
    if empty:
        lo, mid, hi_, dk = 'e3', 'e2', 'e1', 'e4'
    else:
        lo, mid, hi_, dk = 'y4', 'y3', 'y2', 'y5'
    for (x, y) in m:
        t = (x - cx) * 0.6 + (y - n / 2) * 0.8
        c = mid
        if t > n * 0.18:
            c = lo
        if (x, y - 1) not in m or (x - 1, y) not in m:
            c = hi_
        elif (x + 1, y) not in m and (x, y + 1) not in m:
            c = dk
        elif (x, y + 1) not in m:
            c = lo if c == mid else dk
        px(im, x + 1, y + 1, c)
    if not empty:
        # glans
        s = n / 14.0
        for (a, b) in ((cx - 2.2 * s, n / 2 - 1.2 * s), (cx - 1.2 * s, n / 2 - 2.0 * s)):
            px(im, int(a) + 1, int(b) + 1, 'y1')
        if size >= 24:
            for (a, b) in ((cx - 3.2, n / 2 - 0.4), (cx - 2.2, n / 2 - 2.2), (cx - 1.2, n / 2 - 3.2)):
                px(im, int(a) + 1, int(b) + 1, 'y1')
    else:
        # tom: mörkt «hål» med ljus kant (stjärnan saknas)
        inner = erode(m, 1 if size < 24 else 2)
        for (x, y) in inner:
            px(im, x + 1, y + 1, 'e4')
        for (x, y) in edge(inner, 't'):
            px(im, x + 1, y + 1, 'e5')
    kant = {(x + dx + 1, y + dy + 1) for (x, y) in m for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))} - {(x + 1, y + 1) for (x, y) in m}
    for (x, y) in kant:                      # tydlig mörk kant, även mot de gula rutorna
        px(im, x, y, "#6a3626")
    return im


def drop_rows(w=10, hh=13):
    """Droppe: rund botten, spets upptill."""
    cx = w / 2; r = w / 2 - 0.1; cy = hh - r - 0.3
    m = set()
    for y in range(hh):
        for x in range(w):
            X, Y = x + 0.5, y + 0.5
            if (X - cx) ** 2 + (Y - cy) ** 2 <= r * r:
                m.add((x, y))
            elif Y < cy:
                # konen upp mot spetsen
                t = (cy - Y) / (cy)            # 0 vid cirkelns mitt, 1 vid toppen
                half = r * (1 - t) ** 1.25
                if abs(X - cx) <= half + 0.15:
                    m.add((x, y))
    return mask_rows(m, w, hh)


def disk_rows(n, r=None, cx=None, cy=None):
    r = (n / 2 - 0.05) if r is None else r
    cx = n / 2 if cx is None else cx; cy = n / 2 if cy is None else cy
    return mask_rows(circle(cx, cy, r), n, n)


# ---------------------------------------------------------------- ikonerna
def icons16():
    I = {}

    I['star'] = star(16)
    I['star_empty'] = star(16, True)

    d = drop_rows(10, 13)
    d = overlay(d, ['..', '..', '..', '..', '..', '..a', '.ab', '.a.'], 2, 0)
    I['drop'] = render(d, 'water')

    I['can'] = render([
        '...uuuu.......',
        '..u....u......',
        '..u....u....Oo',
        '.YYYYYYYYo..oO',
        '.YyyYYYYoo.oO.',
        '.YyYYYYYoooO..',
        '.YYYYYYoooO...',
        '.YYYYYYooo....',
        '.YYYYYoooO....',
        '.YYYYooooO....',
        '.YoooooooO....',
        '.OoooooOOO....',
        '..uuuuuuu.....'])

    I['raincoat'] = render([
        '.....YYYY.....',
        '....YyyYYo....',
        '...YYUUUUoo...',
        '...YyUUUUOo...',
        '..YYYYUUOooo..',
        '.YyYYYkYoooOo.',
        '.YYYYYYYooooO.',
        '.YYYYYkYoooOO.',
        '.YY.YYYYoooOO.',
        '.Ok.YYkYooo.O.',
        '....YYYYoooO..',
        '...YYYYYooooO.',
        '...uuuuuuuuu..'])

    I['storm'] = render([
        '....###.......',
        '..#######.##..',
        '.###########..',
        '.############.',
        '##############',
        '##############',
        '.############.',
        '...6YO6666....',
        '....YO........',
        '...YYYYO......',
        '.....YO.......',
        '....YO........',
        '...O..........'], 'storm')

    I['floor'] = render([
        '......ZZ......',
        '.....ZabZ.....',
        '....ZabbbZ....',
        '...ZabbbbbZ...',
        '..ZZZZZZZZZZ..',
        '..ZyYZYYZYoZ..',
        '..ZYoZYoZooZ..',
        '.ZZZZZZZZZZZZ.',
        '..ZabZbbZbcZ..',
        '..ZbbZddZbcZ..',
        '..ZbbZddZccZ..',
        '..ZbcZddZccZ..',
        '..ZZZZZZZZZZ..'], ink='ink')

    I['seed'] = render([
        '....##....',
        '...####...',
        '...#B##...',
        '..##B##B..',
        '..#AB##B..',
        '.##AB##B#.',
        '.##AB##B#.',
        '.###B##B#.',
        '.###B##B#.',
        '..##B##B..',
        '..######..',
        '...####...'], 'wood', ink='inkwarm')

    I['lock'] = render([
        '...VVVVVV...',
        '..VVWWWWWW..',
        '..VW....W9..',
        '..VW....W9..',
        '..VW....W9..',
        '.YYYYYYYYYo.',
        '.YyyYYYYYoo.',
        '.YyYYkkYYoO.',
        '.YYYYkkYooO.',
        '.YYYYYkYooO.',
        '.YYYoYkoooO.',
        '.OoooooooOO.',
        '..uuuuuuuu..'])

    # kugghjul (procedurellt)
    m = set(); cxg = cyg = 7.0
    for y in range(14):
        for x in range(14):
            X, Y = x + 0.5 - cxg, y + 0.5 - cyg
            r = math.hypot(X, Y); a = math.atan2(Y, X)
            tooth = math.cos(a * 8) > 0.15
            if (r <= 5.0 or (r <= 6.9 and tooth)) and r > 2.0:
                m.add((x, y))
    g = mask_rows(m, 14, 14)
    I['gear'] = render(g, 'steel')

    def xshape(n, t):
        mm = set()
        for y in range(n):
            for x in range(n):
                if abs(x - y) <= t or abs(x + y - (n - 1)) <= t:
                    mm.add((x, y))
        return mask_rows(mm, n, n)

    I['close'] = render(xshape(11, 1), 'navy')
    I['cross'] = render(xshape(11, 1), 'red')

    chk = ['..........##',
           '.........###',
           '........###.',
           '.......###..',
           '##....###...',
           '###..###....',
           '.######.....',
           '..####......',
           '...##.......']
    I['check'] = render(chk, 'green')

    I['back'] = render([
        '...#.........',
        '..##.........',
        '.#########...',
        '###########..',
        '.##########..',
        '..##.....###.',
        '...#......###',
        '..........###',
        '..........###',
        '.........###.',
        '....########.',
        '....#######..',
        '....######...'], 'navy')

    I['play'] = render([
        '##.........',
        '####.......',
        '######.....',
        '########...',
        '##########.',
        '###########',
        '###########',
        '##########.',
        '########...',
        '######.....',
        '####.......',
        '##.........'], 'green', dx=1)

    I['pause'] = render(['####..####'] * 12, 'navy')

    I['calendar'] = render([
        '..V......V...',
        '.rVrrrrrrVrr.',
        '.PPPPPPPPPPP.',
        '.rrrrrrrrrrr.',
        '.RRRRRRRRRRR.',
        '.11111111111.',
        '.13313313311.',
        '.13313313311.',
        '.11111111111.',
        '.133133YY311.',
        '.133133YY311.',
        '.11111111111.',
        '.22222222222.'])

    sd = drop_rows(9, 12)
    sd = overlay(sd, ['.', '.', '.', '.', '.', 'a', 'a'], 2, 0)
    st = [r + '.....' for r in sd]
    st = overlay(st, ['....Y.',
                      '...YoY',
                      '..YooO',
                      '...oO.'], 8, 0)
    I['streak'] = render(st, 'water')

    I['gift'] = render([
        '..YYY...YYY..',
        '.Y..YY.YY..Y.',
        '.YY..YYY..YY.',
        'PPPPPPYPPPPPP',
        'rrrrrrorrrrrR',
        'RRRRRRORRRRRR',
        '.rrrrroOrrrR.',
        '.PrrrroOrrrR.',
        '.rrrrroOrrrR.',
        '.rrrrroOrrrR.',
        '.rrrrroOrrRR.',
        '.RRRRRuuRRRq.'])

    I['friends'] = render([
        '...444........',
        '..45556.......',
        '..45556..YYY..',
        '..45566.YoooO.',
        '...666..YoooO.',
        '.4455556YoooO.',
        '455555666OOO..',
        '45555566YYYYO.',
        '4555566YoooooO',
        '4555566YoooooO',
        '6666666YoooooO',
        '.......OOOOOOO'])

    I['share'] = render([
        '.....##.....',
        '....####....',
        '...######...',
        '..###==###..',
        '.....==.....',
        '.....==.....',
        '##...==...##',
        '##...==...##',
        '##........##',
        '##........##',
        '############',
        '############'], 'navy', 'navy')

    I['shop'] = render([
        '.rr11rr11rr1.',
        'rrr11rr11rr11',
        'PPp22PP22PP22',
        'RRR33RR33RR33',
        '.q.q..q..q.q.',
        '.e.........e.',
        '.e..oo.mn..e.',
        '.e.oOO.nN..e.',
        'AAAAAAAAAAAAA',
        'eeeeeeeeeeeeE',
        'EEEEEEEEEEEEB',
        'BBBBBBBBBBBBB'], ink='ink')

    I['book'] = render([
        '.1111....1111.',
        '611112..211116',
        '6133312213336.',
        '6111112211116.',
        '6133312213336.',
        '6111112211116.',
        '6133312213336.',
        '6111112211116.',
        '6111122221116.',
        '66666622666666',
        '.777777777777.'], ink='ink')

    I['music'] = render([
        '.....######',
        '.....######',
        '.....#....#',
        '.....#....#',
        '.....#....#',
        '.....#....#',
        '.....#....#',
        '..####..###',
        '.#####.####',
        '######.###.',
        '#####..###.',
        '.###.......'], 'navy')

    I['sound'] = render([
        '.....#.......',
        '....##....=..',
        '...###..=..=.',
        '####Y#...=.=.',
        '#####Y#..=..=',
        '#####Y#..=..=',
        '#####Y#..=..=',
        '####Y#...=.=.',
        '...###..=..=.',
        '....##....=..',
        '.....#.......'], 'navy', 'water')

    I['bell'] = render([
        '.....Oo.....',
        '....YYoo....',
        '...YyYooO...',
        '..YyYYoooO..',
        '..YyYYoooO..',
        '..YYYYoooO..',
        '.YYYYoooooO.',
        '.YYYoooooOO.',
        'YYoooooooOOO',
        'OOOOOOOOOOOu',
        '....uZZu....',
        '.....uu.....'])

    gl = disk_rows(13)
    gw = []
    for y, r in enumerate(gl):
        s = ''
        for x, ch in enumerate(r):
            if ch == '.':
                s += '.'; continue
            land = ((x - 3) ** 2 / 6 + (y - 4) ** 2 / 4 < 1.4) or ((x - 8.5) ** 2 / 4 + (y - 8.5) ** 2 / 6 < 1.2) \
                or (x in (9, 10) and y in (2, 3))
            s += 'J' if land else '#'
        gw.append(s)
    landset = {(i, j) for j, rr in enumerate(gw) for i, c in enumerate(rr) if c == 'J'}
    g2 = [''.join('j' if (c == 'J' and (x, y - 1) not in landset) else c for x, c in enumerate(r))
          for y, r in enumerate(gw)]
    g2 = overlay(g2, ['....', '....', '..a.', '.a..'], 0, 0)
    I['globe'] = render(g2, 'water')

    I['heart'] = render([
        '.PPP...PPP..',
        'PppPP.PpPrR.',
        'PpPrrrrrrrrR',
        'PPrrrrrrrrrR',
        'Prrrrrrrrrrq',
        '.rrrrrrrrrq.',
        '..rrrrrrrq..',
        '...rrrrRq...',
        '....rrRq....',
        '.....Rq.....'])

    cl = disk_rows(14)
    cm = {(x, y) for y, r in enumerate(cl) for x, ch in enumerate(r) if ch == '#'}
    face = erode(cm, 2)
    crows = []
    for y in range(14):
        s = ''
        for x in range(14):
            if (x, y) in face:
                s += '1' if (x + y) < 15 else '2'
            elif (x, y) in cm:
                s += '#'
            else:
                s += '.'
        crows.append(s)
    crows = overlay(crows, ['......k',
                            '......k',
                            '......k',
                            '......kkk',
                            '.........k'], 0, 3)
    crows = overlay(crows, ['k'], 6, 2)
    crows = overlay(crows, ['3'], 6, 11)
    crows = overlay(crows, ['3'], 2, 7)
    crows = overlay(crows, ['3'], 11, 7)
    I['clock'] = render(crows, 'copper')

    I['trophy'] = render([
        '..YYYYYYYYY..',
        'YYYyYYYYoooOu',
        'Y.YyYYYYoooOu',
        'Y.YyYYYYoooOu',
        '.YYYYYYYooOO.',
        '..YYYYYoooO..',
        '...YYYooOO...',
        '.....oOO.....',
        '.....oOO.....',
        '....YoooO....',
        '...zzzzzzz...',
        '...zxxxxxz...',
        '..ZZZZZZZZZ..'])

    ar = ['......#.....',
          '......##....',
          '......###...',
          '##########..',
          '###########.',
          '############',
          '###########.',
          '##########..',
          '......###...',
          '......##....',
          '......#.....']
    I['arrow_r'] = render(ar, 'navy')
    I['arrow_l'] = render([r[::-1] for r in ar], 'navy')

    inf = disk_rows(14)
    inf = overlay(inf, ['......', '......++', '......++', '........', '.....+++', '......++', '......++',
                        '......++', '......++', '.....++++'], 0, 2)
    I['info'] = render(inf, 'water')

    I['more'] = render([
        '.x.........x..',
        '.xx.......xX..',
        '.xCx.....xzX..',
        '.xCxxxxxxxzX..',
        '.xxxxxxxxxxX..',
        'xxxxxxxxxxxxX.',
        'xxkkxxxxxkkxX.',
        'xxk+xxxxxk+xX.',
        'xxxxxxvxxxxxX.',
        'xxxxxkxkxxxxX.',
        '.xxxxxxxxxxX..',
        '..XXXXXXXXX...'])

    I['home'] = render([
        '......ZZ......',
        '.....ZabZ.....',
        '....ZabbbZ....',
        '...ZabbbbbZ...',
        '..ZabbbbbbbZ..',
        '.ZZZZZZZZZZZZ.',
        '..ZabZJlZbbZ..',
        '..ZbbZ@@ZbcZ..',
        '..ZjJZ@@ZjjZ..',
        '..ZJlZ@$ZJlZ..',
        '..ZZZZZZZZZZ..'])

    I['city'] = render([
        '.......VV.....',
        '..s....VV.....',
        '.sss..TTTT....',
        'sssss.TTTTT...',
        '.e@e.TTTTTTT..',
        '.e$e..eeeee...',
        '.eee..e@e$e...',
        'TTTTT.eeeee.s.',
        '.e@e..e$e@e.s.',
        '.eFe..eeFee.s.',
        'BBBBBBBBBBBBB.'], ink='inkwarm')

    I['rain'] = render([
        '....###.......',
        '..#######.##..',
        '.###########..',
        '.############.',
        '##############',
        '##############',
        '.############.',
        '..............',
        '..c...c...c...',
        '.cd..cd..cd...',
        '..............',
        '...c...c...c..',
        '..cd..cd..cd..'], 'cloud')

    hd = drop_rows(10, 13)
    hd = overlay(hd, ['.', '.', '.', '.', '.', '.a', 'ab', '.a'], 2, 0)
    hd = [r + '....' for r in hd]
    hd = overlay(hd, ['...+..',
                      '...+..',
                      '.+++++',
                      '...+..',
                      '...+..'], 8, 0)
    I['hint'] = render(hd, 'water')

    I['crown'] = render([
        '.p....r....p.',
        'pPp..rRr..pPp',
        '.Y...YoO...o.',
        '.YY.YYooO.oo.',
        '.YYYYYoooooo.',
        '.YyYYYooooOO.',
        '.YYYbYoocooO.',
        '.YYYYYooooOO.',
        '.OOOOOOOOOOO.',
        '..uuuuuuuuu..'])

    sn = disk_rows(14)
    sn = overlay(sn, ['....a....',
                      '.b..a..b.',
                      '..b.a.b..',
                      '...aaa...',
                      'aaaa+aaaa',
                      '...aaa...',
                      '..b.a.b..',
                      '.b..a..b.',
                      '....a....'], 3, 3)
    sn = overlay(sn, ['+'], 7, 3)
    I['snow'] = render(sn, 'frost')     # snöflinga på en marinblå bricka (frysskydd)

    I['mail'] = render([
        '2222222222222',
        '2311111111132',
        '2131111111312',
        '2113111113112',
        '2111311131112',
        '2112131312112',
        '2121113111212',
        '2211111111122',
        '2111111111112',
        '3333333333333'], ink='ink')

    I['plus'] = render([
        '....####....',
        '....####....',
        '....####....',
        '....####....',
        '############',
        '############',
        '############',
        '############',
        '....####....',
        '....####....',
        '....####....',
        '....####....'], 'green')

    I['umbrella'] = render([
        '......#......',
        '....#####....',
        '..#########..',
        '.###########.',
        '#############',
        '#############',
        'RR.qq.W.qq.RR',
        '......W......',
        '......W......',
        '......W......',
        '......W......',
        '...W..W......',
        '...WWWW......'], 'red')

    I['harvest'] = render([
        '...BBBBBBBB...',
        '..B........B..',
        '..B........B..',
        '.B.BeBjJB.e.B.',
        'eeYoBeJlYoBeeE',
        'AAAAAAAAAAAAAE',
        '.eEeEeEeEeEeB.',
        '.AeAeAeAeAeAB.',
        '.eEeEeEeEeEeB.',
        '..AeAeAeAeAB..',
        '..BBBBBBBBBB..'], ink='inkwarm')

    I['plant'] = render([
        '.....jj.......',
        '..jjjJl.jj....',
        '.jJJJlJjJJJ...',
        '..LLLJlJJlL...',
        '......l.LL....',
        '......l.......',
        '.HHHHHHHHHHH..',
        '.ttttttttttT..',
        '..TTTTTTTTs...',
        '..tTTTTTTTs...',
        '...TTTTTTs....',
        '...TTTTTTs....',
        '....ssssS.....'], ink='ink')

    I['trowel'] = render([
        '...........EB',
        '..........EeB',
        '.........eEB.',
        '........eEB..',
        '.......zZ....',
        '......ZZ.....',
        '..VVVgZ......',
        '.VgggVV......',
        'VgVVVVW......',
        'VgVVVW9......',
        'VVVVW9.......',
        'VWW99........',
        'W99..........'], ink='ink')

    # build: en hammare (Bygg ditt eget tak, rapporten s7)
    I['build'] = render([
        '...gVVVVW....',
        '..gVVVVVW9...',
        '.gVVVVVVW90..',
        '.VVVVVVVW90..',
        '..99AeW900...',
        '.....AeB.....',
        '.....AeB.....',
        '.....AeB.....',
        '.....AeB.....',
        '.....AeB.....',
        '.....AeB.....',
        '.....eEB.....',
        '.....EBF.....'], ink='ink')

    # retry: rund pil (procedurell ring, öppen uppe till höger, pilspets som pekar uppåt i högra änden)
    def ring_arrow(mirror=False):
        n = 14; cxr, cyr = 6.5, 7.5
        mm = set()
        for y in range(n):
            for x in range(n):
                X, Y = x + 0.5 - cxr, y + 0.5 - cyr
                r = math.hypot(X, Y)
                ang = math.degrees(math.atan2(-Y, X))
                if 3.4 <= r <= 5.8 and not (-8 <= ang <= 75):
                    mm.add((x, y))
                # pilspetsen: triangel med spetsen uppåt, basen strax ovanför ringens högra ände
                if 2.0 <= y + 0.5 <= 7.0:
                    half = (y + 0.5 - 2.0) * 0.62
                    if abs(x + 0.5 - 11.2) <= half + 0.2:
                        mm.add((x, y))
        rows = mask_rows(mm, n, n)
        if mirror:
            rows = [r[::-1] for r in rows]
        return rows

    I['retry'] = render(ring_arrow(), 'navy')
    rr = ring_arrow(True)
    rr = overlay(rr, ['.YY.', 'YyoO', 'YooO', '.OO.'], 5, 6)     # ett litet guldmynt (köpet) i mitten
    I['restore'] = render(rr, 'navy')
    return I


def icons_big():
    return {'star_big': star(24), 'star_big_empty': star(24, True)}


def icons_small():
    S = {}
    S['s_star'] = star(10)
    S['s_drop'] = render(['..##..', '..##..', '.####.', '.#a###', '##a###', '######', '.####.'], 'water', size=10)
    S['s_lock'] = render([
        '..VVW..',
        '.V...W.',
        '.V...W.',
        'YYYYYoo',
        'YyYkoOO',
        'YYYkoOO',
        'OOOOOOu'], size=10)
    S['s_check'] = render([
        '......##',
        '.....##.',
        '##..##..',
        '.####...',
        '..##....'], 'green', size=10)
    cm = circle(4, 4, 4)
    rows = []
    for y in range(8):
        s = ''
        for x in range(8):
            if (x, y) in erode(cm, 1):
                s += '1'
            elif (x, y) in cm:
                s += '#'
            else:
                s += '.'
        rows.append(s)
    rows = overlay(rows, ['k', 'k', 'kk'], 4, 2)
    S['s_clock'] = render(rows, 'copper', size=10)
    d = ['..##....', '..##....', '.####...', '.#a###..', '##a###..', '######..', '.####...']
    d = overlay(d, ['....o', '...oY', '...oO'], 3, 0)
    S['s_streak'] = render(d, 'water', size=10)
    S['s_seed'] = render([
        '..##..',
        '.#B##.',
        '.#B#B#',
        '#AB#B#',
        '#AB#B#',
        '.#B#B.',
        '..##..'], 'wood', size=10, ink='inkwarm')
    return S


ORDER16 = ['star', 'star_empty', 'drop', 'can', 'raincoat', 'storm', 'floor', 'seed', 'lock', 'gear', 'close', 'back',
           'play', 'pause', 'calendar', 'streak', 'gift', 'friends', 'share', 'shop', 'book', 'check', 'cross', 'music',
           'sound', 'bell', 'globe', 'restore', 'heart', 'clock', 'trophy', 'arrow_l', 'arrow_r', 'info', 'more',
           'home', 'city', 'retry', 'rain', 'hint', 'crown', 'snow', 'mail', 'plus', 'umbrella', 'harvest', 'plant',
           'trowel', 'build']
ORDERBIG = ['star_big', 'star_big_empty']
ORDERS = ['s_star', 's_drop', 's_lock', 's_check', 's_clock', 's_streak', 's_seed']


def build():
    I = icons16(); I.update(icons_big()); I.update(icons_small())
    out = []; man = {}
    for name in ORDER16 + ORDERBIG + ORDERS:
        im = I[name]
        save(im, 'icons/%s.png' % name)
        check_alpha(im, name)
        man[name] = {'file': 'icons/%s.png' % name, 'w': im.width, 'h': im.height}
        out.append((name, im))
    missing = set(I) - set(man)
    if missing:
        raise ValueError('ikoner utan plats i ordningen: %s' % missing)
    return out, man


def previews(out):
    d = dict(out)
    sheet('c_icons', [d[n] for n in ORDER16], scale=5, cols=12, bgs=('#f4f9fb', '#2b4257', '#5b7f99'))
    sheet('c_icons_ovr', [d[n] for n in ORDERBIG + ORDERS], scale=6, cols=9, bgs=('#f4f9fb', '#2b4257'))
    # skarpt 1:1 och 2:1 (så som de syns i spelet)
    sheet('c_icons_1x', [d[n] for n in ORDER16], scale=2, cols=24, bgs=('#f4f9fb', '#2b4257'))


if __name__ == '__main__':
    o, m = build()
    previews(o)
    print(len(o), 'ikoner')
