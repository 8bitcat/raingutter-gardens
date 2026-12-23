# python tools/visa.py ut.png skala spritenamn …   (manifestets bilder förstorade på taket/himlens färg, för granskning)
import sys, json, fnmatch
from PIL import Image
S = {}
for l in 'abc': S.update(json.load(open('assets/manifest-%s.json' % l, encoding='utf8'))['sprites'])
ut, k = sys.argv[1], int(sys.argv[2]); names = [n for p in sys.argv[3:] for n in S if fnmatch.fnmatch(n, p)]
im = [Image.open('assets/' + S[n]['file']).convert('RGBA') for n in dict.fromkeys(names)]
W = 1800 // k; x = y = h = 2; pos = []
for i in im:
    if x + i.width + 2 > W and x > 2: x = 2; y += h + 3; h = 0
    pos.append((x, y)); x += i.width + 3; h = max(h, i.height)
o = Image.new('RGBA', (W, y + h + 2), '#b8d4dc')
for i, p in zip(im, pos): o.alpha_composite(i, p) if p[0] + i.width <= W else o.alpha_composite(i.crop((0, 0, W - p[0], i.height)), p)
o.resize((o.width * k, o.height * k), 0).convert('RGB').save(ut); print(o.size)
