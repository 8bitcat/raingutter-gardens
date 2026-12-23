# -*- coding: utf-8 -*-
"""Engångsbyte av paletten (omritningen 23 dec 2026): gammal hex -> ny hex, i ritkoden och i spelets js."""
import re, glob, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
M = dict(x.split('>') for x in '''2a1c1e>33192a 1e1416>24101f 52301e>552a26 2c3a20>1f3a2e dcecf0>e2f2f2 a8d4e0>a9dce6 8cb0c0>84b6cc 6a8ea4>5f8fb2
4e6e86>466c98 364e68>354a78 2a2a3c>2b2a50 e4f8fc>eafcf8 a8e4f0>a4eef2 6cc4e4>5ccdee 3e9ad0>349cdf 2a70b0>2c6cc0 fff8c8>fffbd0 fff0a0>fff096
f6d050>fdd24a d8a030>e89f34 a87020>b86a2c ffb8a4>ffc0a6 ff9a84>ff9c80 e8604c>f0604e c23e3a>c83a48 8c2636>8e2448 ffd8a8>ffe4ae f0a868>fab469
d87a40>e57f3e a4542e>b55232 74362a>7f3434 52261e>552334 c4ecd0>cdf6d4 86ccaa>86dab2 56a088>4aae94 3a7060>337a7a d8ee8c>e6f690 a8d65a>b2e05a
86c04a>82c548 67a63e>54a544 4c8a36>358243 386c2e>24633f ffb8cc>ffbcd0 f080a4>fa82a8 c8507c>d44c86 8c3460>93306c e0b8f0>e6c2fa c494e0>c896ee
a874d0>a56fdc 7a4ca8>7446b2 f4a080>ffb48c e8705a>f3805e c8503e>d9574a a03a32>b03c44 762a2a>802a40 521e20>561f36 e8b878>f3c884 c98e52>d99e58
a46a3a>b3743f 7c4a2a>885032 56321e>603430 3c2418>43222c d8d0c0>e4dccb b0a898>beb2a6 8a8278>948894 645e58>6b6078 443e3c>483e5a ffe0c0>ffe6c6
f4c098>fac49a d8986e>e29a70 d8843c>e58a3e a8582c>b3572f 74382a>7a3432 fff4c8>fff6cc ffd880>ffdc82 f6a848>fca94a 96643c>9a643e 74482c>784636
86bcd8>6fb6e4 98c8e0>86c6ea acd4e8>a0d6ee c0e0ee>bce4ee d4eaf2>d8efe6 1e1a14>3a1c38 fff8ec>fff9ec'''.split())
def byt(s):
    s = re.sub(r'#([0-9a-fA-F]{6})\b', lambda m: '#' + M.get(m.group(1).lower(), m.group(1)), s)
    return s.replace('rgba(42,28,30', 'rgba(51,25,42').replace('rgba(30,26,20', 'rgba(58,28,56').replace('rgba(30,20,22', 'rgba(36,16,31')
n = 0
for f in glob.glob(R + '/js/*.js') + [g for d in 'abc' for g in glob.glob(R + '/tools/pix/%s/*.py' % d)] + [R + '/tools/pix/common.py', R + '/index.html']:
    if re.search(r'i18n|banor|gardar|veckans|font_\w+_data', f): continue
    a = open(f, encoding='utf8', newline='').read(); b = byt(a)
    if a != b: open(f, 'w', encoding='utf8', newline='').write(b); n += 1
print(n, 'filer')
