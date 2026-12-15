# Raingutter Gardens – överlämning (15 dec 2026 kväll, raingutter-gardens-6e)

## Läget nu
- **App Store:** 1.0 (bygge 2) är ute. App-id 6846880020, bundle `io.eightbitcat.raingutter`. Köpen floor, raincoat och storm är APPROVED.
- **Självuppdatering 1.0.2 är ute** (d45888c, tag v1.0.2): «Julskurarna» 19 dec–1 jan. Pages serverar version.json 1.0.2,
  och sha256 stämmer mot zippen. Datumen läses ur `handelse.json` på Pages.
- **1.1 är på väg** (tornets «Bygg om och skicka in», bonus 11–13). Den innehåller Game Center (eget tillägg
  app/plugins/raingutter-gamecenter), @capacitor/share och nya butiksbilder i Drömgården-stilen.
  Webbkoden i 1.1 är densamma som i 1.0.2, och VERSION står kvar som 1.0.2.

## Vad som körs i bakgrunden
- **ASC-kedjan.** Steget och loggen står i scratchpad `asc-kedja.log`. Ordningen:
  1. händelsen: skapa, bilder och skicka in (eget inskick)
  2. 1.1: `nyversion`, `version` (texter och What's New), `bilder --om`
  3. Game Center: `asc-gamecenter.mjs allt`
  4. PPO: `skapa` och `bilder`
  Alla verktyg väntar ut tornets ASC-paus och 429.
- **Bygget av 1.1:** job-000161 (bygg:116), `jobb.mjs kor … bygg.sh raingutter 1.1`. Det väntar på sin tur i BYGGKO.

## Nästa steg (i ordning)
1. När bygget är VALID:
   - `node app/tools/asc-testflight.mjs --bundle io.eightbitcat.raingutter`. Raden IN_BETA_TESTING och Carls rad
     ACCEPTED/INSTALLED ska båda vara ✓.
   - Kör sedan `asc-app.mjs bygge`, `asc-gamecenter.mjs koll` (inget «UTAN BILD») och
     `asc-gamecenter.mjs inskick --version 1.1`.
   - Avsluta med `asc-app.mjs skicka`. Det skickar in med AFTER_APPROVAL, och prestationerna går i samma inskick.
2. När 1.1 är READY_FOR_SALE: `asc-ppo.mjs skicka 1.1`. När experimentet är godkänt: `asc-ppo.mjs starta 1.1`.
   Utvärdera efter 14 dagar eller mer, enligt kommentaren i asc-ppo.mjs.
3. job-000082 (de 22 ljudeffekterna) är fortfarande inte klart. När det är klart släpps ljudet som självuppdatering
   1.0.3 med `tools/slapp.mjs`. Den gäller både 1.0 och 1.1.
4. Januari: nästa händelse. Skriv ett nytt id och nya datum i handelse.json. Nya texter och belöning går ut via
   självuppdatering, och en ny In-App Event skapas med asc-event.mjs.

## Prov och bevis
- `node tools/handelse-prov.mjs`: händelsen och Game Center med låst datum, 16/16 gröna. Skärmbilderna ligger i shots/jul-*.png.
- `node tools/rok.mjs`: röktestet.
- Bilder:
  - Game Center-medaljerna: app/store/gamecenter/ (översiktsbild i `_ark.png`)
  - händelsen i App Store: app/store/event/julskurar/
  - PPO-varianterna: app/store/ppo-*/
- Alla val står i BESLUT.md.
