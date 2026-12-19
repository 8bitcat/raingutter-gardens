# Raingutter Gardens / Let It Rain – överlämning (17 dec 2026 ~10:45, raingutter-gardens-35)

## Läget nu
- **1.1 är inskickad till App Review** 17 dec 09:11 UTC. reviewSubmission 34f59354 står WAITING_FOR_REVIEW med bygge 3
  och AFTER_APPROVAL. I inskicket ligger versionen och 20 Game Center-poster. Köpen hade inget nytt att skicka.
  Tornet meddelar själv när Apple har beslutat.
- **1.2 bygge 4 är VALID och ligger i TestFlight** (0f8e6831, job-000172 klart). Det står IN_BETA_TESTING, och Carl är
  INSTALLED. Bygget har webbkoden från HEAD (15 språk och ljudrättningen) och hemskärmsnamnet «Let It Rain».
- **Namnvalet (NAMNVAL.md «ja (byt)»):** i 1.2 heter appen «Let It Rain: Pipe Puzzle» i butiken. Texterna i
  `app/appstore*.md` har nytt namn och ny undertitel på alla 15 språk, och beskrivningarna börjar med «Let It Rain».
  Anteckningen till granskningen (en-US) är 3977 tecken, och punkt 13 beskriver 1.2.
- **Butiksbilder:** 18 per språk för alla 15 språk finns i `app/store/skarmbilder/<id>/` och är committade (374623b).
- Självuppdatering 1.0.5 (ljudet på iPhone) är ute sedan 16 dec.

## Nästa steg
1. **När 1.1 är READY_FOR_SALE:**
   - `asc-app.mjs nyversion --version 1.2`
   - `info`: namnet och undertiteln går in i appInfo-lokaliseringarna. Kolla att alla 15 får «Let It Rain: Pipe Puzzle».
   - `version`, `bilder --om` och `granskning`
   - `bygge` kopplar **bygge 5** (19 dec, VALID, IN_BETA_TESTING, Carl INSTALLED): webbkod 1.0.12 med Vårskurarna,
     veckans storm, grannarnas beställningar och Wrens garderob, så att granskaren ser köpet `coats` i bygget.
     Köpet `coats` (READY_TO_SUBMIT) följer med i samma inskick av sig självt (`skicka`).
   - **Game Center (19 dec):** topplistan `raingutter.veckans` (Veckans storm, s6) är skapad och ska granskas med 1.2:
     `asc-gamecenter.mjs version --version 1.2` och `asc-gamecenter.mjs inskick --version 1.2` före `skicka`.
   - `skicka` skickar med AFTER_APPROVAL.
   - Läs NAMNVAL.md igen precis före inskicket.
   - Följ ASC-pausen (`_lock/asc-paus.json`).
2. **När 1.1 är READY_FOR_SALE:** `asc-ppo.mjs skicka 1.1`. När PPO är godkänt: `asc-ppo.mjs starta 1.1` (6e:s spår).
3. **Logotypen «Let It Rain» är klar (1.0.16, 19 dec):** sprite `logo_rain` (tools/pix/c/logo.py). js/appnamn.js läser
   appens version (CapacitorUpdater.current().native) och visar nya logotypen, och «Let It Rain» i delningar och
   notiser, först i 1.2 och senare. Den byts alltså av sig själv när 1.2 når butiken. Prov i webbläsaren: `?namn=ny`.
4. Game Center på 13 nya språk (frivilligt): varje ny lokal behöver en egen bild, annars blir det 409 (APPLE-FEL, Hollowmere).

## Fallgrop
- Flytten till NVMe gav CRLF i ios-linux-filer, trots eol=lf. Kolla med `git ls-files --eol ios-linux/ | grep w/crlf`
  före bygget. «set: pipefail: invalid option name» betyder CRLF.

## Väntar på
- Apple: granskningen av 1.1 (34f59354). Tornet väcker sessionen när läget ändras. Det finns inga egna vakter, loopar
  eller köjobb kvar i sessionen. job-000172 är klart, och byggkön är fri från Raingutter.

## Öppna frågor
- Inga till Carl. Valen står i BESLUT.md (17 dec).

## Bevis
- Inskicket: `asc-app.mjs inskick` visar 34f59354 WAITING_FOR_REVIEW 2026-12-17T09:11:14Z.
- Bygget: «KLART: Let It Rain 1.2 (4) är VALID i TestFlight», `asc-testflight.mjs`: IN_BETA_TESTING ✓ och Carl INSTALLED ✓.
- Commits: 6b21451 (hemskärmsnamnet), b4cfe5e (butikstexterna och anteckningen), 374623b (butiksbilderna).
