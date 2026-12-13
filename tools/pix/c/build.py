# -*- coding: utf-8 -*-
"""Bygger om hela gränssnittsgrafiken (C): python tools/pix/c/build.py

Skriver assets/ui, assets/icons, assets/logo, assets/manifest-c.json och provbilder assets/_preview/c_*."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cutil import *  # noqa: F401,F403
from cutil import new, col, px, rect, nine, write_manifest, ASSETS, PREV, Image
import fonts, panels, icons, logo
from fontlib import CHARSET


def check_fonts_on_disk():
    """Oberoende kontroll: läs remsorna från disk och jämför med manifestets glyph-tabell."""
    man = json.load(open(os.path.join(ASSETS, 'manifest-c.json'), encoding='utf-8'))
    for name, f in man['fonts'].items():
        im = Image.open(os.path.join(ASSETS, f['file'])).convert('RGBA')
        assert im.height == f['h'], name
        p = im.load()
        lit = [any(p[x, y][3] for y in range(im.height)) for x in range(im.width)]
        used = [False] * im.width
        assert set(f['glyphs']) == set(CHARSET), '%s: teckenlistan stämmer inte' % name
        for ch in CHARSET[1:]:
            x, w = f['glyphs'][ch]
            assert w > 0 and x + w <= im.width, (name, ch)
            assert lit[x] and lit[x + w - 1], '%s: %r börjar/slutar inte med en tänd kolumn' % (name, ch)
            for i in range(x, x + w):
                assert not used[i], '%s: %r överlappar' % (name, ch)
                used[i] = True
        stray = [i for i in range(im.width) if lit[i] and not used[i]]
        assert not stray, '%s: tända kolumner utanför tecknen: %s' % (name, stray[:5])
        cols = {p[x, y] for x in range(im.width) for y in range(im.height)}
        assert cols <= {(255, 255, 255, 255), (0, 0, 0, 0)} | {(r, g, b, 0) for (r, g, b, a) in cols if a == 0}, name
        # versaler sitter på baslinjen
        top = f['base'] - f['cap']
        for ch in 'HEIOX':
            x, w = f['glyphs'][ch]
            rows = [y for y in range(im.height) if any(p[i, y][3] for i in range(x, x + w))]
            assert rows[0] == top and rows[-1] == f['base'] - 1, '%s: %r har fel höjd (%s)' % (name, ch, rows)
    print('typsnitt: glyph-tabellerna stämmer mot remsorna (%d tecken × %d typsnitt)' % (len(CHARSET), len(man['fonts'])))


def mock(ui, ic, lg):
    """Sammansatt provbild: tänkt startmeny + bana-klar-ruta, 234×506 (iPhone i spelpixlar)."""
    W, H = 234, 506
    im = new(W, H, col('n7'))
    for y in range(H):
        c = 'n8' if y < 90 else ('n7' if y < 300 else 'n6')
        for x in range(W):
            px(im, x, y, c)
    for k in range(70):
        x = (k * 53) % W; y = (k * 97) % H
        px(im, x, y, 'n5'); px(im, x - 1, y + 2, 'n5')
    fs, fm, fb = fonts.load('font_small'), fonts.load('font_med'), fonts.load('font_big')
    man = panels.build()[1]

    def n(name, x, y, w, hh):
        im.alpha_composite(nine(ui[name], man[name]['slice'], w, hh, bool(man[name].get('tile'))), (x, y))

    def btn(kind, x, y, w, hh, label, icon=None, down=False):
        n('btn_%s%s' % (kind, '_down' if down else ''), x, y, w, hh)
        tc = {'yellow': 'ink', 'blue': 'n1', 'green': 'ink', 'terra': 'n1', 'cream': 'ink'}[kind]
        font = fb if hh >= 26 else fm
        dy = 2 if down else 0
        iw = (16 + 3) if icon else 0
        lw = font.width(label)
        cx = x + (w - iw - lw) // 2
        mid = y + (hh - 4) // 2 + dy
        if icon:
            im.alpha_composite(ic[icon], (cx, mid - 8)); cx += iw
        font.draw(im, cx, mid - font.cap // 2, label, tc)

    # överst: räknare på immigt glas
    n('panel_glass', 4, 6, 226, 22)
    im.alpha_composite(ic['star'], (9, 9)); fm.draw(im, 27, 13, '128', 'ink')
    im.alpha_composite(ic['seed'], (58, 9)); fm.draw(im, 76, 13, '1 250', 'ink')
    im.alpha_composite(ic['streak'], (118, 9)); fm.draw(im, 136, 13, '7 dagar', 'ink')
    im.alpha_composite(ui['btn_round'], (204, 5)); im.alpha_composite(ic['gear'], (208, 8))
    im.alpha_composite(lg, ((W - lg.width) // 2, 34))
    # papperspanel med kopparskylt
    n('panel_paper', 12, 132, 210, 214)
    n('panel_wood', 42, 123, 150, 24)
    fb.draw(im, W // 2, 128, 'Kopparbacken', 'inkwarm', 'c')
    fb.draw(im, W // 2, 127, 'Kopparbacken', 'n1', 'c')
    fm.draw(im, W // 2, 155, 'Fru Pell har fått nya rosor på taket.', 'ink', 'c')
    fm.draw(im, W // 2, 165, 'Leder du regnet rätt? Åh, så vått!', 'ink', 'c')
    btn('yellow', 34, 180, 166, 30, 'Spela', 'play')
    btn('green', 34, 216, 166, 22, 'Mitt växthus', 'home')
    btn('blue', 34, 242, 80, 22, 'Butik', 'shop', down=True)
    btn('terra', 120, 242, 80, 22, 'Gåvor', 'gift')
    btn('cream', 34, 268, 166, 22, 'Inställningar', 'gear')
    n('bar_bg', 34, 300, 120, 8); n('bar_fill', 35, 300, 78, 8)
    fs.draw(im, 160, 302, '13/20 krukor', 'ink')
    fs.draw(im, W // 2, 318, 'Bana 12 • 3/5 ★ • 07:45 • ÅÄÖ åäö', 'n6', 'c')
    im.alpha_composite(ui['btn_round'], (34, 324)); im.alpha_composite(ic['hint'], (38, 327))
    im.alpha_composite(ui['dot'], (52, 322))
    im.alpha_composite(ui['btn_round_down'], (64, 324)); im.alpha_composite(ic['retry'], (68, 329))
    im.alpha_composite(ui['btn_round'], (94, 324)); im.alpha_composite(ic['sound'], (98, 327))
    im.alpha_composite(ui['badge'], (112, 334)); fs.draw(im, 118, 337, '3', 'ink', 'c')
    # ikonrad på mörk emalj
    n('panel_dark', 12, 354, 210, 28)
    for k, name in enumerate(('home', 'city', 'calendar', 'shop', 'book', 'friends', 'trophy', 'mail', 'more')):
        im.alpha_composite(ic[name], (20 + k * 22, 360))
    # vinstruta
    n('panel_seed', 12, 392, 210, 100)
    n('ribbon', 52, 384, 130, 18)
    fm.draw(im, W // 2, 389, 'Taket räddat!', 'r5', 'c'); fm.draw(im, W // 2, 388, 'Taket räddat!', 'n1', 'c')
    for k in range(3):
        im.alpha_composite(ic['star_big' if k < 2 else 'star_big_empty'], (80 + k * 26, 408))
    fm.draw(im, W // 2, 438, '+3 frön  •  rekord!', 'ink', 'c')
    btn('yellow', 40, 456, 76, 22, 'Nästa', 'arrow_r')
    btn('cream', 122, 456, 72, 22, 'Igen', 'retry')
    im.resize((W * 3, H * 3), Image.NEAREST).convert('RGB').save(os.path.join(PREV, 'c_prov_meny.png'))

    # sida 2: gåvor, guiden, pratbubbla, flikar, valrad
    W2, H2 = 234, 300
    im = new(W2, H2, col('n6'))
    n('tab', 16, 6, 60, 18); n('tab_sel', 80, 4, 70, 20); n('tab', 154, 6, 60, 18)
    fm.draw(im, 46, 12, 'Kartan', 'n7', 'c'); fm.draw(im, 115, 10, 'Gåvor', 'ink', 'c'); fm.draw(im, 184, 12, 'Butik', 'n7', 'c')
    n('panel_paper', 10, 23, 214, 62)
    for k, nm in enumerate(('card_taken', 'card_taken', 'card_today', 'card', 'card', 'card', 'card_big')):
        im.alpha_composite(ui[nm], (16 + k * 29, 34))
    for k in range(7):
        fs.draw(im, 31 + k * 29, 61, 'Dag %d' % (k + 1), 'ink', 'c')
    n('panel_note', 10, 92, 130, 92)
    fm.draw(im, 22, 100, 'Wrens anteckningar', 'inkwarm')
    im.alpha_composite(ic['s_drop'], (20, 113)); fs.draw(im, 33, 115, 'tryck på rännan: den vrids', 'ink')
    im.alpha_composite(ic['s_check'], (20, 125)); fs.draw(im, 33, 127, 'fyll alla krukor', 'ink')
    im.alpha_composite(ic['s_star'], (20, 137)); fs.draw(im, 33, 139, 'kannan ger tre stjärnor', 'ink')
    im.alpha_composite(ic['s_clock'], (20, 149)); fs.draw(im, 33, 151, 'frön växer medan du sover', 'ink')
    im.alpha_composite(ic['s_lock'], (20, 161)); fs.draw(im, 33, 163, 'låst: 15 stjärnor till', 'ink')
    im.alpha_composite(ic['s_streak'], (98, 161)); im.alpha_composite(ic['s_seed'], (110, 161))
    n('panel_seed', 146, 92, 78, 92)
    fs.draw(im, 185, 102, 'REGNROCK', 'y6', 'c')
    im.alpha_composite(ic['raincoat'], (177, 114))
    fs.draw(im, 185, 136, 'utan reklam', 'ink', 'c')
    btn('green', 156, 152, 58, 22, '29 kr')
    n('bubble', 46, 192, 178, 36); im.alpha_composite(ui['bubble_tail'], (60, 227))
    fm.draw(im, 54, 198, 'Hej! Jag heter Wren.', 'ink'); fm.draw(im, 54, 208, 'Ska vi rädda taket?', 'ink')
    n('panel_wood', 10, 238, 214, 54)
    for k in range(6):
        nm = 'slot_sel' if k == 1 else 'slot'
        x = 16 + k * 34
        im.alpha_composite(ui[nm], (x, 248))
        im.alpha_composite(ic[('seed', 'plant', 'harvest', 'can', 'umbrella', 'lock')[k]], (x + 7, 252))
        fs.draw(im, x + 15, 274, ('×4', '×2', '×1', '×3', '×12', '–')[k], 'ink', 'c')
    im.resize((W2 * 3, H2 * 3), Image.NEAREST).convert('RGB').save(os.path.join(PREV, 'c_prov_meny2.png'))


def main():
    sprites = {}
    fman = fonts.build(); fonts.previews()
    po, pman = panels.build(); panels.previews(po, pman)
    io, iman = icons.build(); icons.previews(io)
    lg, icn, lman = logo.build(); logo.previews(lg, icn)
    for part in (pman, iman, lman):
        for k in part:
            if k in sprites:
                raise ValueError('dubbelt namn ' + k)
        sprites.update(part)
    write_manifest('c', {'sprites': sprites, 'fonts': fman,
                         'appicon': {'icon_1024': 'logo/icon_1024.png', 'icon_180': 'logo/icon_180.png'}})
    check_fonts_on_disk()
    ai = Image.open(os.path.join(ASSETS, 'logo', 'icon_1024.png'))
    assert ai.mode == 'RGB' and ai.size == (1024, 1024), (ai.mode, ai.size)
    mock(dict(po), dict(io), lg)
    print('klart: %d bilder, %d typsnitt, appikon %s %s' % (len(sprites), len(fman), ai.mode, ai.size))


if __name__ == '__main__':
    main()
