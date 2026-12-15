# Raingutter Gardens – överlämning (15 dec 2026)

## Läget nu
- **App Store:** 1.0 (bygge 2) är godkänd och ute (READY_FOR_SALE, AFTER_APPROVAL, 174 länder; CHN av).
  App-id 6846880020, bundle `io.eightbitcat.raingutter`.
- **Köp i appen:** floor, raincoat, storm – alla APPROVED.
- **Självuppdatering (OTA):** 1.0.1 är släppt (tag `v1.0.1`, commit 9e93a7a). Den innehåller:
  - delning med riktig App Store-länk via `flerspel8.dela`
  - «Fler spel» från https://appar.8bitcat.io/flerspel via `flerspel8.hamta`, med den inbyggda listan som reserv
  - Drömgården-grafiken (all grafik omritad, sel-out-kontur, varm dagsljuspalett)
  - AI-musiken
- Tornet (appstore-oversikt-4e) har kvitterat 1.0.1.

## Vad som väntar och på vad
- **Grafikkortet:** job-000082 (Stable Audio, de 22 ljudeffekter som saknas × 3) står QUEUED, plats 17 i KO.md.
  Jobbet körs fristående under `jobb.mjs kor`. Tills det körts spelas de effekterna som syntljud.
- Ingen väntan på Apple.

## Nästa steg (när job-000082 är klart)
1. Kontrollera `D:\GamesProjects\ai-ljud\ut-rg-kontroll.log`: inga `SAKNAS`-rader (i dag 1 rad som räknar 22 saknade).
2. Kopiera in effekterna enligt rg_kedja.sh om de inte redan landat i `audio/`, och kör `node tools/rok.mjs` (ska ge ALLT OK).
3. `node tools/slapp.mjs 1.0.2 "Alla ljudeffekter"`. Skriptet bygger zip, skriver version.json, taggar och pushar med 8bitcat-token.
4. Verifiera att https://8bitcat.github.io/raingutter-gardens/version.json visar 1.0.2 och att sha256 stämmer mot zippen.
5. Skriv en rad i BESLUT.md, uppdatera memory och svara appstore-oversikt-4e med «Nu: … · Nästa: …».

## Öppna frågor
- Bilderna i App Store visar den gamla grafiken. De går bara att byta med en ny App Store-version, så de tas om vid nästa inskick (1.1).

## Var bevisen finns
- BESLUT.md: alla val, med tid.
- `tools/rok.mjs`: rök-testet. `tools/dela-prov.mjs`: Playwright-provet av delningen och «Fler spel» online och offline.
  `tools/shot*.mjs`: skärmbilderna.
- `assets/_preview/`: förhandsbilder av all grafik.
- Git-historiken på 8bitcat/raingutter-gardens (main): 2663321 (grafiken), 9e93a7a (1.0.1).
