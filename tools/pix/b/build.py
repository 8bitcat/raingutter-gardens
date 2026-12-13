# -*- coding: utf-8 -*-
"""Grafiker B: bygger om alla figurer (krukplantor, moln och kanna, Wren, växthusets plantor, djur och partiklar),
manifestet assets/manifest-b.json och översiktsbilderna assets/_preview/b_*.

    python tools/pix/b/build.py            # allt
    python tools/pix/b/build.py plants     # bara en del: plants cloud wren gplants fx
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

MAN = {'sprites': {}}


def add(name, rel, w, hh, **kw):
    d = {'file': rel, 'w': w, 'h': hh}
    d.update(kw)
    MAN['sprites'][name] = d


def put(name, rel, frames_or_im, fps=None, anims=None, alpha_ok=False):
    """Spara en bild eller remsa och lägg den i manifestet."""
    if isinstance(frames_or_im, list):
        fr = frames_or_im
        w, hh = fr[0].size
        assert all(f.size == (w, hh) for f in fr), name
        im = strip(fr)
        kw = {'frames': len(fr)}
        if fps:
            kw['fps'] = fps
        if anims:
            kw['anims'] = anims
    else:
        im = frames_or_im
        w, hh = im.size
        kw = {}
    if not alpha_ok:
        check_alpha(im, name)
    add(name, save(im, rel), w, hh, **kw)
    return im


# ------------------------------------------------------------------ B1
def build_plants():
    import plants
    allfr = {}
    for name, _ in plants.PLANTS:
        fr = plants.frames(name)
        assert len(fr) == 11 and all(f.size == (16, 32) for f in fr)
        put('plant_' + name, 'plants/plant_%s.png' % name, fr, fps=6,
            anims={'wilt': [0, 1, 1], 'fill': [1, 3, 1], 'pop': [4, 3, 10], 'happy': [7, 4, 5]})
        gif('b_plant_%s' % name, fr[0:7] + fr[7:11] * 3, scale=6, fps=5)
        allfr[name] = fr
        put('icon_' + name, 'plants/icon_%s.png' % name, plants.icon(name))
    rows = []
    for name, _ in plants.PLANTS:
        rows += allfr[name]
    strip_preview('b_plants', rows, scale=5, perrow=11)
    # provbild: krukornas kant markerad (geometrikontroll)
    chk = []
    for name, _ in plants.PLANTS:
        f = allfr[name][7].copy()
        for x in range(16):
            if x in (0, 1, 14, 15):
                for y in (20, 21):
                    px(f, x, y, '#00ff00')
        chk.append(f)
    strip_preview('b_plants_rimcheck', chk, scale=6)
    ic = [plants.icon(n) for n, _ in plants.PLANTS]
    preview('b_plant_icons', ic, scale=8, cols=4)


# ------------------------------------------------------------------ B2
def build_cloud():
    import cloud
    cloud.build(put)


# ------------------------------------------------------------------ B3
def build_wren():
    import wren
    wren.build(put)


# ------------------------------------------------------------------ B4
def build_gplants():
    import gplants
    gplants.build(put)


# ------------------------------------------------------------------ B5
def build_fx():
    import fx
    fx.build(put)


PARTS = {'plants': build_plants, 'cloud': build_cloud, 'wren': build_wren, 'gplants': build_gplants, 'fx': build_fx}

if __name__ == '__main__':
    what = sys.argv[1:] or list(PARTS)
    mp = os.path.join(ASSETS, 'manifest-b.json')
    if os.path.exists(mp) and sys.argv[1:]:
        MAN = json.load(open(mp, encoding='utf-8'))
    here = os.path.dirname(os.path.abspath(__file__))
    for w_ in what:
        mod = {'plants': 'plants', 'cloud': 'cloud', 'wren': 'wren', 'gplants': 'gplants', 'fx': 'fx'}[w_]
        if not os.path.exists(os.path.join(here, mod + '.py')):
            print('hoppar över', w_)
            continue
        PARTS[w_]()
        print('klar:', w_)
    MAN['sprites'] = dict(sorted(MAN['sprites'].items()))
    write_manifest('b', MAN)
    print('manifest-b.json:', len(MAN['sprites']), 'bilder')
