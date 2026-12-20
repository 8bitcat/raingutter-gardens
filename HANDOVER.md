# Raingutter Gardens / Let It Rain – överlämning (20 dec 2026 kl. 10:20)

## Läget nu
- **1.1 granskas av Apple:** IN_REVIEW sedan 20 dec 09:10 (innan dess WAITING_FOR_REVIEW från 17 dec 09:11 UTC,
  reviewSubmission 34f59354). 1.0 är ute.
- **1.2 är förberedd för inskick:**
  - Bygge 5 (1.2) är VALID och IN_BETA_TESTING, och Carl hade det INSTALLED.
  - Texterna finns på 15 språk med namnet «Let It Rain: Pipe Puzzle». «What's New» skrevs om 19 dec (`app/tools/nytt-1.2.mjs`).
  - Skärmbilderna finns: 15 språk × 18.
  - Köpet `io.eightbitcat.raingutter.coats` ($1.99, READY_TO_SUBMIT) och topplistan `raingutter.veckans` väntar på inskicket.
- **Självuppdateringen är 1.0.16**, och 29 av 31 förslag i apprapporten är ute
  (https://kingensdator.taildec823.ts.net/rapport/raingutter-gardens/). Kvar: p1 (inskicket av 1.2) och p2 (PPO).
- **Tornets regelkoll:** «2 av 15 språk» räknar appInfo-lokaliseringarna i ASC, och de blir 15 med 1.2. «PPO» blir grön när
  testet går. Båda väntar alltså bara på att Apple godkänner 1.1.

## Väntskriptet går (App Store-läget bad om det 19 dec, «lita inte på att någon väcker dig»)
- Det lämnades igång när fönstret stängdes 20 dec, eftersom det körs fristående och inte håller VS Code-fönstret öppet.
  Kontrollerat 20 dec 10:18: PID 81524 lever, och loggens sista rad är «12-20 10:10 1.1: IN_REVIEW».
- `tools/vanta-och-skicka.sh` är startat dolt via `tools/vanta-och-skicka.cmd` och körs fristående från VS Code-fönstret
  (bash PID 81524, cmd/bash 63460/114060). Loggen ligger i `vanta-och-skicka.log` i roten.
- Det kollar 1.1 var 30:e minut med `app/tools/vanta-lage.mjs` (ett anrop, respekterar `_lock/asc-paus.json`).
- **När 1.1 är READY_FOR_SALE** gör det i ordning:
  1. `asc-app.mjs nyversion --version 1.2`, sedan `info`, `version`, `bilder --om`, `granskning` och `bygge`
  2. kollar att 1.2 har bygge 5 och stoppar annars
  3. `asc-gamecenter.mjs version` och `inskick --version 1.2`
  4. `asc-app.mjs skicka` (AFTER_APPROVAL, köpet coats följer med)
  5. `asc-app.mjs inskick` (id:t hamnar i loggen) och `asc-testflight.mjs`
- **När 1.2 är READY_FOR_SALE:** `asc-ppo.mjs skicka 1.2`, och sedan `starta 1.2` var 30:e minut tills Apple godkänt testet.
  PPO går på 1.2, inte 1.1: verktyget stoppar så länge en nyare version väntar, och ett test på 1.1 avbryts när 1.2 släpps.
- **Stoppa skriptet:** `taskkill /PID 81524 /F` (och 63460/114060). **Starta om:** kör `tools/vanta-och-skicka.cmd` dolt
  (`powershell Start-Process … -WindowStyle Hidden`). Skriptet hoppar över inskicket om 1.2 redan är inskickad.

## Nästa steg när sessionen väcks
- **Står det «KLART: 1.2 inskickad» i loggen:**
  - Läs inskicks-id:t på raden före och skicka det till App Store-läget.
  - Kolla att Carl är ACCEPTED/INSTALLED (raden från asc-testflight).
  - Kör `node D:/GamesProjects/kontrolltorn/app/tools/framsteg.mjs --rapport raingutter-gardens --klar p1`.
  - Skriv en BESLUT-rad.
- **Står det «KLART: PPO-testet går»:** `framsteg.mjs … --klar p2`, en BESLUT-rad och en klart.mjs-notis till Carl.
- **Står det «STOPP»:** läs raden, rätta och starta om skriptet (eller gör stegen ovan för hand).
- **Lever inte skriptet och 1.1 är ute:** gör stegen för hand eller starta om `.cmd`.
- Frivilligt senare: Game Center på 13 nya språk. Varje ny lokal behöver en egen bild, annars blir det 409 (APPLE-FEL).

## Väntar på
- **Apple:** granskningen av 1.1. Inget annat stoppar.
- Inga köjobb, inget på grafikkortet och inga bakgrundsskal i den här sessionen.

## Förkollat inför 1.2 (19 dec)
- Likhetskollen är ok: högst 12 % mot greenhouse-grid-logic, gränsen är 30 %.
- Bygge 5 gick igenom inskickskoll i `ios-linux/bygg.sh`.
- Kina (CHN) är otillgänglig.
- Appen använder ingen ATT, och APPLE-FEL är genomgången.
- Texterna håller Apples gränser (asc-app.mjs läser och kollar dem vid start).

## Fallgropar
- `asc-app.mjs koll` gör hundratals anrop och hänger när nyckeln är strypt (429). Använd `app/tools/vanta-lage.mjs`.
- Det fanns redan en `js/namn.js` (ordlistan för spelarnamn), så modulen för appnamnet heter `js/appnamn.js`.
- `git push` med standardkontot ger 403. `tools/slapp.mjs` pushar själv med 8bitcat-token.
- Nya kvarter i `tools/banor.mjs` läggs SIST i KV.
- CRLF i ios-linux-filer efter NVMe-flytten: kolla `git ls-files --eol ios-linux/ | grep w/crlf` före ett bygge.

## Öppna frågor
- Inga till Carl. De rekommenderade valen står i BESLUT.md (19 dec).

## Bevis
- **Commits:**
  - 58362c6: BESLUT, språk och PPO
  - c540eed: väntskriptet, vanta-lage.mjs och What's New på 15 språk
- **Loggen:** `vanta-och-skicka.log`, raden 19:10 «1.1: WAITING_FOR_REVIEW» och 20 dec 09:10 «1.1: IN_REVIEW».
- **Läsningen 19 dec 19:05:** båda appInfos har 2 språk, och PPO-testet f9e71645 är PREPARE_FOR_SUBMISSION med två
  varianter (en-US och sv).
