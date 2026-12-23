# Bygger tornsidan för omritningen (före/efter): python tools/tornsida.py "<statusrad>"
import os, sys, html
from PIL import Image
UT = 'D:/GamesProjects/kontrolltorn/app/rapporter/raingutter-gardens-omritning'
B = 'tools/out/omritning'
os.makedirs(UT + '/b', exist_ok=True)
K = ['k1', 'k2', 'k3', 'k4', 'k5', 'k6', 'k7', 'storm']
NAMN = dict(zip(K, ['Kopparbacken', 'Bladgränd', 'Luckhusen', 'Stuprörstorget', 'Pumphuset', 'Frostkvarteret', 'Ångbacken', 'Stormkvarteret']))
SEK = [('start', 'Startskärmen', [('start', 'Staden blommar'), ('start-torr', 'Ny spelare')]),
       ('tak', 'Taken', [('tak1-guide', 'Första taket med guiden')] + [('tak-' + k, NAMN[k]) for k in K] + [('bygglage', 'Bygg ett tak')]),
       ('regn', 'När det regnar', [('regn-' + k, NAMN[k]) for k in K] + [('blommar', 'Taket blommar'), ('vinst', 'Taket räddat'), ('nastan', 'Nästan')]),
       ('karta', 'Stadskartan', [('karta-' + k, NAMN[k]) for k in K] + [('karta-last', 'Låst kvarter')]),
       ('hus', 'Växthuset', [('vaxthus', 'Med plantor'), ('vaxthus-tomt', 'Tomt'), ('vaxthus-vaning', 'Övervåningen')]),
       ('menyer', 'Menyerna', [('meny-' + a, b) for a, b in [('pause', 'Paus'), ('shop', 'Butiken'), ('gift', 'Dagens gåva'), ('settings', 'Inställningar'), ('sprak', 'Språk'), ('more', 'Fler spel'), ('friends', 'Vänner'), ('notis', 'Påminnelser'), ('nohints', 'Tipsen är slut'), ('egen', 'Egna tak'), ('vecka', 'Veckans storm'), ('event', 'Julskurarna'), ('verkstad', 'Wrens verkstad'), ('confirm', 'Börja om'), ('beloning', 'Belöning')]])]
def par(f, e, n):
    return f'<div class="par"><figure><img loading="lazy" src="b/{f}" alt="Före"><figcaption>Före</figcaption></figure><figure><img loading="lazy" src="b/{e}" alt="Efter"><figcaption class="e">Efter</figcaption></figure><p class="bas">{html.escape(n)}</p></div>'
def jpg(im, ut, w=585):
    im = im.convert('RGB'); im.resize((w, round(im.height * w / im.width)), Image.LANCZOS).save(f'{UT}/b/{ut}', quality=86)
ut = []; antal = 0
for sid, rub, vyer in SEK:
    r = []
    for v, n in vyer:
        for led in ('fore', 'efter'): jpg(Image.open(f'{B}/{v}-{led}.png'), f'{v}-{led}.jpg')
        r.append(par(f'{v}-fore.jpg', f'{v}-efter.jpg', n)); antal += 1
    ut.append(f'<section id="{sid}"><h2>{rub} <span>{len(r)} vyer</span></h2><div class="rad">{"".join(r)}</div></section>')
# ikon och App Store-bilder: före ur git (d1c2f40)
import subprocess, io
def fore(p): return Image.open(io.BytesIO(subprocess.run(['git', 'show', 'd1c2f40:' + p], capture_output=True, check=True).stdout))
r = []
for i, (p, n) in enumerate([('assets/logo/icon_1024.png', 'Appikonen'), ('app/ios/App/App/Assets.xcassets/Splash.imageset/splash-2732x2732.png', 'Bilden när appen startar')] + [(f'app/store/skarmbilder/sv/iphone69-{k}.png', f'App Store-bild {k}') for k in range(1, 7)] + [('app/store/skarmbilder/sv/ipad-4.png', 'iPad: växthuset'), ('app/store/skarmbilder/sv/ipad-6.png', 'iPad: kartan (nu går alla tak att nå)'), ('app/store/gamecenter/_ark.png', 'Game Center')]):
    jpg(fore(p), f'butik{i}-fore.jpg'); jpg(Image.open(p), f'butik{i}-efter.jpg'); r.append(par(f'butik{i}-fore.jpg', f'butik{i}-efter.jpg', n))
ut.append(f'<section id="butik"><h2>Ikon och App Store</h2><div class="rad">{"".join(r)}</div></section>')
nav = ' '.join(f'<a href="#{s}">{n}</a>' for s, n, _ in SEK) + ' <a href="#butik">Ikon och App Store</a>'
css = '''body{margin:0;background:#33251f;color:#fff8ec;font:16px/1.5 system-ui,sans-serif}header{background:#885032;padding:18px 20px;border-bottom:3px solid #fdd24a}
h1{margin:0 0 4px;font-size:22px}header p{margin:0 0 4px;color:#f6e6c8}nav{position:sticky;top:0;background:#33251ff2;padding:10px 12px;overflow-x:auto;white-space:nowrap;z-index:2;border-bottom:1px solid #6b4a3a}
nav a{color:#fdd24a;text-decoration:none;margin-right:14px;font-size:15px}main{max-width:1500px;margin:0 auto;padding:12px}h2{font-size:19px;border-bottom:2px solid #6b4a3a;padding-bottom:4px}h2 span{font-size:13px;color:#d9c2a8;font-weight:normal}
section{scroll-margin-top:50px;margin-bottom:28px}.rad{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,440px),1fr));gap:12px}.par{display:grid;grid-template-columns:1fr 1fr;gap:8px;background:#4a342a;padding:8px;border-radius:8px;align-content:start}
figure{margin:0;min-width:0}img{width:100%;height:auto;border-radius:4px;display:block}figcaption{font-size:13px;color:#d9c2a8}figcaption.e{color:#b2e05a;font-weight:600}.bas{grid-column:1/-1;margin:0;font-size:13px;color:#f6e6c8}'''
open(UT + '/index.html', 'w', encoding='utf8').write(f'<!doctype html><html lang="sv"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Let It Rain – omritningen, före och efter</title><style>{css}</style></head><body><header><h1>Let It Rain – all grafik omritad</h1><p>{antal} vyer, före till vänster och efter till höger. Samma stil som förut, med nya hus, moln, blommor, tak, kartor, växthus och knappar.</p><p><b>{html.escape(sys.argv[1])}</b></p></header><nav>{nav}</nav><main>{"".join(ut)}</main></body></html>')
print('klart', antal)
