# Raingutter Gardens / Let It Rain – överlämning (20 dec 2026 kl. 11:55)

## Läget nu
- **Balansen är klar på grenen `balans` (23 dec), inte släppt:** blir 1.0.17 som självuppdatering. Se BESLUT 2026-12-23.
- **1.1 är ute:** Apple godkände den, READY_FOR_SALE 20 dec 10:40.
- **1.2 granskas av Apple:** inskickad 20 dec 11:31 av väntskriptet, WAITING_FOR_REVIEW, AFTER_APPROVAL.
  - Inskicket: `5f6c1979-bcce-488c-9107-fa04bf1aa399`, bygge 5.
  - Med i inskicket: 15 språk, namnet «Let It Rain: Pipe Puzzle», skärmbilder 15 × 18, köpet
    `io.eightbitcat.raingutter.coats` ($1.99) och 7 Game Center-saker, bland dem topplistan `raingutter.veckans`.
  - Carl är INSTALLED i TestFlight, och bygge 5 är IN_BETA_TESTING.
- **Självuppdateringen är 1.0.16.** I apprapporten är 30 av 31 förslag klara (p1 bockad 20 dec,
  https://kingensdator.taildec823.ts.net/rapport/raingutter-gardens/). Kvar är bara p2 (PPO).

## Väntskriptet går fortfarande (fristående, håller inte fönstret öppet)
- `tools/vanta-och-skicka.sh`, bash PID 81524, startat dolt via `tools/vanta-och-skicka.cmd`. Loggen ligger i
  `vanta-och-skicka.log` i roten. Den 20 dec 11:50 levde processen och sista raden var «12-20 11:31 1.2: WAITING_FOR_REVIEW».
- Steg 1 är klart: det skickade in 1.2 och skrev «KLART: 1.2 inskickad». Nu kollar det 1.2 var 30:e minut.
- **När 1.2 är READY_FOR_SALE:** skriptet kör `asc-ppo.mjs skicka 1.2` och sedan `starta 1.2` var 30:e minut, tills Apple har
  godkänt PPO-testet (f9e71645, två varianter: en-US och sv).
- **Stoppa:** `taskkill /PID 81524 /F`. **Starta om:** kör `tools/vanta-och-skicka.cmd` dolt
  (`powershell Start-Process … -WindowStyle Hidden`). Det hoppar över inskicket, eftersom 1.2 redan är inskickad.

## Nästa steg när sessionen väcks
- **Står det «KLART: PPO-testet går» i loggen:**
  - Kör `node D:/GamesProjects/kontrolltorn/app/tools/framsteg.mjs --rapport raingutter-gardens --klar p2`.
  - Skriv en BESLUT-rad.
  - Skicka en klart.mjs-notis till Carl (`--typ slappt`).
- **Står det «STOPP»:** läs raden, rätta felet och starta om skriptet (eller gör PPO-stegen för hand).
- **1.2 avvisad (REJECTED):** läs Apples svar (Resolution Center), rätta, svara och skicka in igen enligt reglerna.
  Kolla APPLE-FEL.md först.
- **Lever inte skriptet och 1.2 är ute:** kör `node app/tools/asc-ppo.mjs skicka 1.2` och sedan `starta 1.2` för hand.
- Frivilligt senare: Game Center på 13 nya språk. Varje ny lokal behöver en egen bild, annars blir det 409 (APPLE-FEL).

## Väntar på
- **Apple:** granskningen av 1.2, och sedan godkännandet av PPO-testet.
- Inga köjobb, inget på grafikkortet och inga bakgrundsskal i den här sessionen.

## Fallgropar
- `asc-app.mjs koll` gör hundratals anrop och hänger när nyckeln är strypt (429). Använd `app/tools/vanta-lage.mjs`.
- Modulen för appnamnet heter `js/appnamn.js`, eftersom `js/namn.js` redan är ordlistan för spelarnamn.
- `git push` med standardkontot ger 403. `tools/slapp.mjs` pushar själv med 8bitcat-token.
- Nya kvarter i `tools/banor.mjs` läggs SIST i KV.
- CRLF i ios-linux-filer efter NVMe-flytten: kolla `git ls-files --eol ios-linux/ | grep w/crlf` före ett bygge.

## Öppna frågor
- Inga till Carl. De rekommenderade valen står i BESLUT.md.

## Bevis
- **Loggen** `vanta-och-skicka.log`:
  - rad 32: «12-20 10:40 1.1: READY_FOR_SALE»
  - rad 411–417: inskicket 5f6c1979 och «inskickad till App Review: 1.2 med bygge 5»
  - rad 433: «Carl: INSTALLED»
  - rad 434–435: «KLART: 1.2 inskickad» och «1.2: WAITING_FOR_REVIEW»
- **Tornet:** `framsteg.mjs --klar p1` gav «30/31 klara».
- **BESLUT.md:** raden 2026-12-20 11:31.
