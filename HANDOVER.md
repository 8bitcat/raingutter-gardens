# Raingutter Gardens / Let It Rain – överlämning (23 dec 2026)

## Läget nu
- **Omritningen är klar (23 dec, OMRITNING.md):** all grafik är omritad i spelets egen stil. Den går ut som självuppdatering
  1.0.18 och som App Store-version 1.3 med ny ikon, ny startbild och nya App Store-bilder på 15 språk.
  Tornsidan: https://kingensdator.taildec823.ts.net/rapport/raingutter-gardens-omritning/
- **App Store-bilderna och ikonen byttes 23 dec 2026.** Siffror före och efter den dagen går inte att jämföra rakt av.
- 1.1 och 1.2 är ute (READY_FOR_SALE).
- **1.3 (bygge 7) är inskickad 23 dec** (inskick c25869a6, WAITING_FOR_REVIEW, släpps automatiskt efter godkännandet). Bygget har 1.0.19 i sig.
- **1.0.19 är ute:** köpen mäts med vara och plats, och «Tack!» visas direkt. Prov: `node tools/kop-prov.mjs`. Ett riktigt köp i TestFlight är inte gjort.
  Kolla `kop_fel_rader` i `stats.8bitcat.io/r` dagen efter släppet.
- Balansen (1.0.17) är ute sedan 23 dec. Kvar: ett mål missas («nio av tio köp kommer inom 1–5 min», se BESLUT.md).
- Väntskriptet (`tools/vanta-och-skicka.sh`) dog 20 dec och behövs inte längre. Starta det inte igen.

## Kvar att göra
- **När 1.3 är READY_FOR_SALE:**
  - Byt Game Center-bilderna i ett eget inskick (de nya ligger i `app/store/gamecenter/`).
  - PPO-testet (f9e71645, en-US och sv) skickades aldrig. Gör om bilderna med `tools/ppo-bilder.mjs` först, de visar den gamla
    grafiken. Skicka sedan med `app/tools/asc-ppo.mjs`. Det är rapportens p2.
- Julskurarnas händelsebild i App Store är den gamla. Händelsen slutar 1 jan, så den byts inte.

## Så byggs grafiken
- `python tools/pix/a/build.py [board bg title citymap greenhouse]` (miljö), `tools/pix/b/build.py` (figurer) och
  `tools/pix/c/build.py` (gränssnitt, logga, ikon). Kör sedan `node app/tools/ikon.mjs`.
- Före- och efterbilder: `node tools/omritning.mjs efter alla 1/3` (och 2/3, 3/3 samtidigt). Butiksbilder: `tools/shot.mjs --butik --lang xx`.
- Bitarnas, krukornas och kannans mått styr fysiken och får inte ändras.

## Fallgropar
- `asc-app.mjs koll` gör hundratals anrop och hänger när nyckeln är strypt (429). Använd `app/tools/vanta-lage.mjs`.
- Modulen för appnamnet heter `js/appnamn.js`, eftersom `js/namn.js` redan är ordlistan för spelarnamn.
- `git push` med standardkontot ger 403. `tools/slapp.mjs` pushar själv med 8bitcat-token.
- Nya kvarter i `tools/banor.mjs` läggs SIST i KV.
- CRLF i ios-linux-filer efter NVMe-flytten: kolla `git ls-files --eol ios-linux/ | grep w/crlf` före ett bygge.

## Öppna frågor
- Inga till Carl. De rekommenderade valen står i BESLUT.md.
