# Raingutter Gardens / Let It Rain – överlämning (19 dec 2026, kingensdator-synchronous-otter)

## Läget nu
- **Apprapporten är gjord och 29 av 31 förslag är byggda och ute.**
  - Rapporten: https://kingensdator.taildec823.ts.net/rapport/raingutter-gardens/
  - Framstegen: `framsteg.mjs --rapport raingutter-gardens` (29/31).
- **Självuppdateringar ute:**

  | Version | Förslag | Innehåll |
  |---|---|---|
  | 1.0.6 | u1–u5, m1–m7, a1–a2 | |
  | 1.0.7 | p3, p4, p5, a3–a6 | |
  | 1.0.8 | s2 | Vårskurarna |
  | 1.0.9 | s4 | Drizzlewick blommar |
  | 1.0.10 | s6 | Veckans storm |
  | 1.0.11 | s3 | Grannarnas beställningar |
  | 1.0.12 | p6 | Wrens garderob |
  | 1.0.13 | s1 | Pumphuset |
  | 1.0.14 | s5 | Frostkvarteret och Ångbacken |
  | 1.0.15 | s7 | Bygg ditt eget tak |
  | 1.0.16 | Logotypen «Let It Rain» (del av p1) | Visas bara när appen är 1.2 eller senare (js/appnamn.js). |

  1.0.16 är kontrollerad live i version.json.
- **1.1 väntar på App Review:** reviewSubmission 34f59354 har stått i WAITING_FOR_REVIEW sedan 17 dec 09:11 UTC (kollat 19 dec).
- **1.2 bygge 5 är klart:** VALID, IN_BETA_TESTING, och Carl har det installerat (INSTALLED). Bygget har webbkod 1.0.12.
  Självuppdateringen ger 1.0.16 vid start.
- **Väntar i App Store Connect på att skickas in med 1.2:**
  - köpet `io.eightbitcat.raingutter.coats` ($1.99, READY_TO_SUBMIT)
  - topplistan `raingutter.veckans`

## Nästa steg (när tornet väcker sessionen för att 1.1 är READY_FOR_SALE)
1. **p1: skicka in 1.2** («Let It Rain: Pipe Puzzle»). Kör i `app/`:
   - Läs NAMNVAL.md och `_lock/asc-paus.json` först.
   - `node tools/asc-app.mjs nyversion --version 1.2`
   - `info`: kolla att alla 15 språk får namnet «Let It Rain: Pipe Puzzle» och undertiteln «Cozy water flow garden game».
   - `version`, `bilder --om`, `granskning`
   - `bygge`: koppla **bygge 5**.
   - `node tools/asc-gamecenter.mjs version --version 1.2` och `inskick --version 1.2`
   - `skicka`, med AFTER_APPROVAL. Köpet `coats` följer med av sig självt.
   - Före inskicket:
     - likhetskollen
     - guiden: 3–6 steg som går vidare på riktiga tryck, på alla språk
     - APPLE-FEL.md
     - Kina (CHN) otillgänglig
     - Carl ACCEPTED eller INSTALLED i TestFlight
2. **p2:** `node tools/asc-ppo.mjs skicka 1.1`. När PPO-testet är godkänt: `asc-ppo.mjs starta 1.1`.
3. Efter båda:
   - `framsteg.mjs --rapport raingutter-gardens --klar p1` och `--klar p2`
   - en BESLUT-rad per del
   - en `klart.mjs`-notis till Carl med version, bygge, inskicks-id och de rekommenderade valen
4. Frivilligt: Game Center på 13 nya språk. Varje ny lokal behöver en egen bild, annars blir det 409 (APPLE-FEL).

## Väntar på
- **Apple:** granskningen av 1.1. Det är det enda som stoppar p1 och p2.
- **Väntskriptet (19 dec 19:10) gör p1 och p2 själv:** `tools/vanta-och-skicka.sh`, startat dolt via
  `tools/vanta-och-skicka.cmd`, med loggen `vanta-och-skicka.log` i roten.
  - Det kollar 1.1 var 30:e minut med `app/tools/vanta-lage.mjs`. Det tar hänsyn till asc-paus.json och gör ett anrop.
  - När 1.1 är ute gör det steg 1 ovan, kollar att 1.2 har bygge 5 och skickar in. Sedan kör det asc-testflight.
  - PPO skickas på **1.2** när 1.2 är ute (inte 1.1, som skulle avbrytas när 1.2 släpps), och startas när testet är godkänt.
  - Står det «STOPP» i loggen ska en session ta över. Kolla med `tasklist | grep bash` att skriptet lever.
    Stängs fönstret: starta om med `.cmd`. Skriptet hoppar över inskicket om 1.2 redan är inskickad.
- **Inget annat:** inga köjobb och inget på grafikkortet.

## Fallgropar
- Det fanns redan en `js/namn.js` (ordlistan för spelarnamnen). Modulen för appnamnet heter därför `js/appnamn.js`.
- `git push` med standardkontot ger 403. `tools/slapp.mjs` pushar själv med 8bitcat-token.
- Nya kvarter i `tools/banor.mjs` läggs SIST i KV, annars ändras de andra kvarterens frön.
- Flytten till NVMe gav CRLF i ios-linux-filer. Kolla `git ls-files --eol ios-linux/ | grep w/crlf` före ett bygge.

## Öppna frågor
- Inga till Carl. De rekommenderade valen står i BESLUT.md (19 dec).

## Bevis
- **Prov:**
  - `node tools/rok.mjs` → ALLT OK
  - `node tools/rapport-prov.mjs s1 s5 s7` → Inga fel
  - Skärmbilderna ligger i `work/rapport-prov/`.
- **Commits:**

  | Commit | Innehåll |
  |---|---|
  | 4004250 | s1 |
  | 3068243 | s5 |
  | 4d6f6ae | s7 |
  | ab86ca3 | logotypen |

- **Bygget:** `asc-testflight.mjs --bundle io.eightbitcat.raingutter` → bygge 5 IN_BETA_TESTING ✓ och Carl INSTALLED ✓.
- **Granskningen:** `asc-app.mjs inskick` → 34f59354 WAITING_FOR_REVIEW.
