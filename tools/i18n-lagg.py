# Lägger nya texter i alla språkfiler (js/i18n-<sprak>.js) på en gång, före slutet av första objektet.
#   python tools/i18n-lagg.py nya.json     där nya.json = {"Svensk nyckel": {"en": "...", "de": "...", ...}}
# Kör sedan «node tools/i18n-koll.mjs» (alla nycklar, platshållare och tecken som typsnittet har).
import json, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
nya = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding='utf-8'))
sprak = sorted({l for v in nya.values() for l in v})
for l in sprak:
    f = ROOT / 'js' / f'i18n-{l}.js'
    s = f.read_text(encoding='utf-8')
    i = s.index('\n};')
    rader = ''
    for k, v in nya.items():
        if l not in v:
            print(f'SAKNAS {l}: {k}'); continue
        if f'\n  {json.dumps(k, ensure_ascii=False)}:' in s:
            continue
        rader += f'\n  {json.dumps(k, ensure_ascii=False)}: {json.dumps(v[l], ensure_ascii=False)},'
    f.write_text(s[:i] + rader + s[i:], encoding='utf-8')
    print(l, 'ok')
