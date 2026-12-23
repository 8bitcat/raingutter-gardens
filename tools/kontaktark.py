# Kontaktark: python tools/ark.py ut.png skala kolumner bild …   (skala = bredd per bild i px)
import sys
from PIL import Image
ut, w, k = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
im = [Image.open(f).convert('RGB') for f in sys.argv[4:]]
im = [i.resize((w, i.height * w // i.width), Image.LANCZOS if w < i.width else Image.NEAREST) for i in im]
h = max(i.height for i in im)
o = Image.new('RGB', (w * k, h * ((len(im) + k - 1) // k)))
for n, i in enumerate(im): o.paste(i, (n % k * w, n // k * h))
o.save(ut)
