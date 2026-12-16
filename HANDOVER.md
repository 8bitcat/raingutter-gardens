# Raingutter Gardens – överlämning (15 dec 2026 22:30, PAUSAD för flytten till NVMe)

Två spår har gått parallellt i den här mappen:
- **1.1** – Game Center, händelsen och PPO. Sessionen var raingutter-gardens-6e.
- **15 språk** – självuppdatering 1.0.4 och App Store-version 1.2. Sessionen var «Spelbalans och regnkontroll».

## Läget nu
- **16 dec: självuppdatering 1.0.5 «Ljudet spelas nu på iPhone» är ute** (71004c2, tag v1.0.5, sha256 b1e2746f…
  kollad mot Pages). Ljudet laddas nu på iPhone (status 0 från Capacitors filserver). Prov: `node tools/ljud0-prov.mjs`.
  Carl hör ljudet efter nästa start + en omstart av appen; ingen har lyssnat på telefonen än.
- **App Store:**
  - 1.0 (bygge 2) är ute. App-id 6846880020, bundle `io.eightbitcat.raingutter`.
  - Köpen floor, raincoat och storm är APPROVED.
- **1.1:**
  - Enligt 6e 22:15 är bygge 3 VALID och kopplat, och Carl är INSTALLED i TestFlight.
  - ASC-kedjan är klar: Game Center (22 prestationer) och PPO.
  - 6e skulle skicka in den med `asc-gamecenter inskick --version 1.1` och `asc-app skicka`.
  - Kolla med `node app/tools/asc-app.mjs koll` om inskicket blev av.
  - Webbkoden i bygge 3 har bara sv/en.
- **Självuppdatering 1.0.4 är ute** (e236527, tag v1.0.4, «15 språk»).
  - Pages serverar version.json 1.0.4, och sha256 778f53c0… stämmer mot zippen.
  - Den gäller både 1.0 och 1.1, så spelarna har alla 15 språk.
- **Servern** (raingutter.8bitcat.io) är uppdaterad: pushtexter och vännernas namn finns på alla 15 språk. `server/test.mjs` är godkänt.

## 15 språk – vad som är klart
- **Spelet:**
  - Språken är en sv da de es fr id it nb nl pl pt tr vi ar, i `js/i18n-<id>.js`.
  - `node tools/i18n-koll.mjs` ger 204/204 för alla.
  - Språkväljaren ligger i Inställningar (`M.show('sprak')`).
  - Pixeltypsnitten får accenterna från `tools/pix/c/fontext.py`.
  - Arabiska ritas höger till vänster med systemets typsnitt (ui.js).
  - Nya texter i spelet: lägg nyckeln i alla 14 filer, kör `node tools/i18n-tecken.mjs` och sedan `python tools/pix/c/build.py`.
- **Butiken:**
  - Texterna ligger i `app/appstore-<locale>.md` för 13 nya lokaler.
  - `asc-app.mjs` läser dem automatiskt.
  - Beskrivningen säger «15 språk», och What's New börjar med språken. De texterna är skrivna för 1.2.
- **Bygget:** `ios-linux/mall/Info.plist` har CFBundleLocalizations med 15 språk, och `app/ios/App/App/<l>.lproj` finns för alla 15. `forbered.sh` och `xtool.yml` kopierar dem.

## Vad som väntar och på vad
- **job-000172 (bygg:126, 1.2) är PAUSAD** i BYGGKO med `jobb.mjs pausa`, på grund av flytten. WSL svarade dessutom
  E_UNEXPECTED vid 22:25.
- **Butiksbilder per språk:** bara en, två och tre språk var gjorda när jag pausade. Den halva da-mappen är borttagen.
- **1.2 kan skapas i ASC** först när 1.1 är godkänd, eller avvisad och tillbakadragen.

## Nästa steg (i ordning, när mappen är flyttad och WSL fungerar)
1. Starta bygget igen:
   - `cd D:\GamesProjects\kontrolltorn\app\jobb && node jobb.mjs fortsätt job-000172`
   - Kör sedan `MSYS_NO_PATHCONV=1 node jobb.mjs kor job-000172 -- wsl.exe -d Ubuntu -- bash /mnt/d/GamesProjects/raingutter-gardens/ios-linux/bygg.sh raingutter 1.2`
     i bakgrunden.
   - Bygget tar webbkoden från 1.0.4.
2. Butiksbilder: `for l in da de es fr id it nb nl pl pt tr vi ar; do node tools/shot.mjs --butik --lang $l; done`.
   Det ger `app/store/skarmbilder/<id>/` med 18 bilder per språk. Committa dem.
3. När bygget är VALID: `node app/tools/asc-testflight.mjs --bundle io.eightbitcat.raingutter`. Både IN_BETA_TESTING och Carls rad ACCEPTED/INSTALLED ska vara ✓.
4. När 1.1 är READY_FOR_SALE:
   - `asc-app.mjs nyversion` (1.2), `asc-app.mjs info`, `version` och `bilder --om`
   - `granskning` (anteckning 9 räknar upp de 15 språken)
   - `asc-app.mjs bygge` och sedan `asc-app.mjs skicka` med AFTER_APPROVAL
   - Följ ASC-pausen (`_lock/asc-paus.json`) och gör högst ett anrop var 3:e sekund.
5. Game Center på 13 nya språk (frivilligt, i 1.2): varje ny lokal på en prestation kräver en egen bild, annars blir
   det 409 vid inskicket (APPLE-FEL, Hollowmere). Bilderna ligger i app/store/gamecenter/<id>.png, och samma bild fungerar för alla språk.
   Rör inte js/handelse.js, js/prestationer.js eller handelse.json (6e:s).
6. Spår 1.1 (6e): när 1.1 är READY_FOR_SALE: `asc-ppo.mjs skicka 1.1`, och när den är godkänd `asc-ppo.mjs starta 1.1`.
7. job-000082 (de 22 ljudeffekterna, gpu-kön) är fortfarande inte klart. Ljudet släpps som nästa självuppdatering (1.0.6) med `tools/slapp.mjs`.
8. Flytten: raingutter-gardens står i `D:\GamesProjects\_lock\flytta-till-nvme-paus.txt`. Ta bort raden när
   job-000172 och 1.1-inskicket är klara (eller säg till sessionen «Flytt av iPhone-appar till NVMe-disken»).

## Öppna frågor
- Inga till Carl. Valen står i BESLUT.md (15 dec kväll, «15 språk»).

## Prov och bevis
- `node tools/i18n-koll.mjs`: 204/204 för alla 13 språk.
- `node tools/sprak-prov.mjs`: alla 13 startar, språkväljaren fungerar och konsolen har inga fel. Bilden är shots/sprak-valjare.png.
- `node tools/rok.mjs`: ALLT OK.
- `server/test.mjs`: SERVERTEST GODKÄNT.
- Skärmbilder: shots/iphone-start-ar.png, iphone-vinst-vi.png, iphone-start-de.png och assets/_preview/font-sprak.png.
- 1.1-spåret: `node tools/handelse-prov.mjs` (16/16), app/store/gamecenter/, app/store/event/julskurar/ och app/store/ppo-*/.
