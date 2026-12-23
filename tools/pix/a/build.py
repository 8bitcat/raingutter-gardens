# -*- coding: utf-8 -*-
"""Bygger om all miljögrafik (A) och skriver assets/manifest-a.json.

    python tools/pix/a/build.py            # allt + översiktsbilder
    python tools/pix/a/build.py board bg   # översiktsbilder bara för vissa delar (alla filer byggs ändå)
"""
import sys, os, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

PARTS = ['board', 'bg', 'title', 'citymap', 'greenhouse']


def en(p):
    reg = Reg()
    try:
        m = importlib.import_module(p)
    except ModuleNotFoundError:
        return {}, {}
    r = m.build(reg)
    return reg.sprites, r if isinstance(r, dict) else {}


def main():
    """Delarna byggs samtidigt i egna processer. Med namn: bara de delarna, resten av manifestet behålls."""
    want = [a for a in sys.argv[1:] if not a.startswith('-')]
    mp = os.path.join(ASSETS, 'manifest-a.json')
    data = json.load(open(mp, encoding='utf-8')) if want else {'sprites': {}}
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(5) as ex:
        for sp, extra in ex.map(en, want or PARTS):
            data['sprites'].update(sp); data.update(extra)
    write_manifest('a', data)
    print('klart: %d sprites' % len(data['sprites']))


if __name__ == '__main__':
    main()
