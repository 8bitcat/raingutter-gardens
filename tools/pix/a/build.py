# -*- coding: utf-8 -*-
"""Bygger om all miljögrafik (A) och skriver assets/manifest-a.json.

    python tools/pix/a/build.py            # allt + översiktsbilder
    python tools/pix/a/build.py board bg   # översiktsbilder bara för vissa delar (alla filer byggs ändå)
"""
import sys, os, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

PARTS = ['board', 'bg', 'title', 'citymap', 'greenhouse']


def main():
    want = [a for a in sys.argv[1:] if not a.startswith('-')] or PARTS
    reg = Reg()
    extra = {}
    mods = {}
    for p in PARTS:
        try:
            mods[p] = importlib.import_module(p)
        except ModuleNotFoundError as e:
            if e.name != p:
                raise
            continue
        r = mods[p].build(reg)
        if isinstance(r, dict):
            extra.update(r)
    data = {'sprites': reg.sprites}
    data.update(extra)
    write_manifest('a', data)
    if '--noprev' not in sys.argv:
        for p in want:
            if p in mods and hasattr(mods[p], 'previews'):
                mods[p].previews(reg)
    print('klart: %d sprites%s' % (len(reg.sprites), ', ' + ', '.join(sorted(extra)) if extra else ''))


if __name__ == '__main__':
    main()
