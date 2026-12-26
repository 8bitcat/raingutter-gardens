# Beslut (Carl frågas inte – rekommenderat val, en rad per beslut)

- 2026-12-13 Namnet «Raingutter Gardens» var ledigt och är reserverat: io.eightbitcat.raingutter, Apple ID 6846880020 (App ID D6LMA3H3MD). Statistiknamn `raingutter`, sparnycklar `raingutter.*`, server `raingutter.8bitcat.io`.
- 2026-12-13 Appskalet (köp, notiser, statistik, betygsfrågan, självuppdatering, vänner/server, hemmabygget i WSL, ASC-verktygen) kopieras från Greenhouse Grid Logic (HEAD 21103d3), som konceptet nämner som motor för banstruktur och stjärnor. Spelet, vattensimuleringen och all grafik är nya.
- 2026-12-13 **Stående skärm**, taket 11×13 rutor à 16 px. Vattnet är en partikelsimulering i celler om 2×2 px (js/sim.js), deterministisk med fast frö (777), så att samma lösning alltid fungerar.
- 2026-12-13 **Banorna genereras och bevisas** (tools/banor.mjs): varje tak simuleras i alla lägen; det måste finnas ett läge med tre stjärnor (även med ett annat frö), startläget ska ge noll stjärnor och högst en tredjedel av lägena får fungera. Konceptets «60 handgjorda tak» blev 4 kvarter × 15 tak + Stormkvarteret 30 + 120 dagens skurar.
- 2026-12-13 **Kvarteren och mekaniken:** Kopparbacken (vridbara rännor), Bladgränd (+ stora blad), Luckhusen (+ luckor, en stängd lucka delar vattnet), Stuprörstorget (+ snurrande stuprör), Stormkvarteret (allt, svårare, köp). Pumpar, frost och ånga sparas till kommande kvarter via självuppdatering (konceptets «nytt kvarter varje vecka»).
- 2026-12-13 **Stjärnor:** alla krukor fulla = 1, guldkannan halvfull = 2, full = 3. Tak med ett smalt moln (en vattenstråle) har en kruka och ingen kanna, och ger tre stjärnor när krukan blommar.
- 2026-12-13 **Tipset** ställer en bit som står fel rätt och låser den (konceptet: «tips som visar en ränna som står rätt»). Tips kommer från dagens gåva, regnliljan i växthuset och köpet Regnrock.
- 2026-12-13 **Bitarna går att trycka på även medan det regnar** (lugnare och mer förlåtande; lösningen behöver det inte).
- 2026-12-13 **Växthuset:** sju sorter (solros, tomat, ros, regnlilja, lavendel, pumpa, månblomma) som låses upp med frön, planteras i 6 lådor och växer i verklig tid (20 min – 12 h). Regnliljan ger tips. Notisen «Dina solrosor i växthuset har blommat» planeras när första plantan mognar.
- 2026-12-13 **Priser:** Regnrock $2.99 (29 kr i konceptet, förbrukningsköp: 10 tips + 300 frön), Växthusvåning $4.99 (49 kr, engångsköp), Stormkvarteret $7.99 (79 kr, engångsköp). Apple räknar om till kronor.
- 2026-12-13 **Erbjudandena:** Regnrocken i förlustrutan efter fyra misslyckade försök på samma tak (först efter 10 klarade tak, en gång per tak), Växthusvåningen när alla sex lådor är fulla, Stormkvarteret när Luckhusen är klart.
- 2026-12-13 **Wren nynnar inte** (Orpheus) i 1.0: taket blommar med kort klockspelsfras från Stable Audio i stället. Röstrepliken kan läggas till senare.
- 2026-12-13 **Krockande bildnamn** mellan manifesten (regnslöjan `rain`, kannan `can`, fröet `seed`) döps om när de laddas (js/assets.js) i stället för att grafikerna gör om.
- 2026-12-14 01:00 · Ljudet (gpu:27) står som nr 15 i GPU-kön (~10 h). Rekommenderat val: 1.0 byggs och skickas in med spelets syntljud (SYNTH i js/sound.js), och AI-musiken och effekterna läggs in som OTA (version.json) när kön gått igenom. Samma väg som Greenhouse Grid Logic. Allt annat är klart och spelet blir inte sämre av att vänta på köp eller inskick.
- 2026-12-14 01:00 · Fyra ljudfiler saknas tills OTA: spelet tystar inte, utan syntljuden tar över per effekt (sound.js faller tillbaka när filen inte finns).
- 2026-12-14 01:10 · Provade större skala (spelbredd 184 px) för större bitar: växthusets sortrad, butiken och kartan får inte plats. Rekommenderat val: skalan som förut (bredd 200–264). Bitarna är ~27 pt och tryckytan ~43 pt, som Apples minsta knappstorlek.
- 2026-12-14 01:40 · Avbockning före inskick (APPLE-FEL.md + tio grundregler + SPELMENYER): 1 egna pixelmenyer ✓ · 2 korta vägar (Spela/Dagens skur + sex runda knappar på start) ✓ · 3 ljud från lokal AI: **väntar i GPU-kön (gpu:27)**. Rekommenderat val: skicka in nu med spelets egna syntljud (inte köpta, inte molnet) och lägg AI-ljudet som OTA så fort kön gått igenom, troligen innan granskningen är klar · 4 lokala notiser (gåva, dagens skur, moget växthus, svit) ✓ · 5 servernotiser raingutter.8bitcat.io (deployad, APNS_KEY satt) ✓ · 6 progression (karta, kvarter med stjärnkrav, växthussorter) ✓ · 7 tre köp i 1.0 (storm, floor, raincoat), i samma inskick ✓ · 8 betygsfråga vid 3 stjärnor (vinst 8, var 25:e, dagens) ✓ · 9 Fler spel ✓ · 10 stats8 + App Privacy ✓ · Guide: 3 steg på första taket, Hoppa över, «Visa guiden igen» i inställningarna, sv+en ✓ · Ikon och splash egna (inte GGL:s) ✓ · Kina otillgänglig ✓ · iPad-bilder 13" (UIDeviceFamily 1,2) ✓ · skärmbilder ur riktigt spel ✓ · ingen ATT ✓.
- 2026-12-14 02:10 · 1.0 (1) inskickad till App Review (reviewSubmission 6310159c…) med köpen storm, floor och raincoat, AFTER_APPROVAL. Integritetssidan publicerad på GitHub Pages (8bitcat/raingutter-gardens, publikt repo som Greenhouse Grid Logic).
- 2026-12-14 07:15 · Tornet «Pusha alla»: inget steg kvar att ta. 1.0 (1) WAITING_FOR_REVIEW (6310159c), TestFlight IN_BETA_TESTING, Carls inbjudan omskickad (INVITED). Ljud via OTA när gpu:27 är klart (10 jobb före i kön). Rekommenderat val: vänta, ingen dubbel ljudkörning.
- 2026-12-14 07:40 · Carl testade bygge 1 i TestFlight: fastnade på Kopparbacken tak 6, för lätt för länge, för få blommor, oklart att släppa regnet. Felet var att skuren hängde sig 100 s (en droppe vandrade på en full kruka, 22 tak). Rättat: skuren slutar när allt är fullt eller inget rör sig nedåt på 1,5 s; svårare tak (två krukor från tak 2, 5–9 bitar senare, mindre extravatten); studsande pil mot Släpp regnet och tunt duggregn före skuren.
- 2026-12-14 07:45 · Rekommenderat val: inskicket av bygge 1 (6310159c, ännu inte under granskning) dras tillbaka, så att granskaren inte fastnar på samma tak. Bygge 2 (job-000052) skickas in med AFTER_APPROVAL när det är VALID. Butiksbilderna tas om eftersom taken ändrats.
- 2026-12-14 07:36 · Bygge 2 VALID (job-000052, inskickskoll 0 fel), IN_BETA_TESTING, Carl INSTALLED. Butiksbilderna omtagna och uppladdade. Inskickad igen: 7ff6e12f-7d55-4836-a19a-c2ffba3ea616 med version 1.0 (2) och de tre köpen, AFTER_APPROVAL.
- 2026-12-14 13:05 · Tornet «Pusha alla»: inget steg kvar att ta. 1.0 (2) WAITING_FOR_REVIEW (7ff6e12f), TestFlight bygge 2 IN_BETA_TESTING, Carl INSTALLED. Ljudet job-000030 (gpu:27) har 6 jobb före sig och startas av den väntande kor-processen (rg_start.cmd). Rekommenderat val: vänta; ljudet går ut som OTA när det är klart.
- 2026-12-14 18:56 · Ljudjobbet job-000030 hängde två gånger i Stable Audio (process vid liv, 0 % GPU, ett ljud >7 min mot ~35 s): stoppat (min egen process), heavy.lock frigjort åt kön. Klart: 3 låtar + klick/oppna/stang/sida. Rekommenderat val: resten (22 ljud) som eget jobb job-000082 (gpu:40, kor med stoppvakt, rg_start.cmd), och en enda OTA med allt ljud när det är klart i stället för halvt AI-ljud nu.

- 2026-12-14 23:20 – 1.0 (2) godkänd av App Review och ute (READY_FOR_SALE, 174 länder, Sverige släppt 14 dec); köpen floor, raincoat, storm APPROVED. Ljud del 2 (job-000082) står plats 17 i GPU-kön; allt ljud går ut som en OTA när det är klart.
- 2026-12-15 – Grafiken följer Drömgården-stilen (grafikstilar/dromgarden): Drömgårdens palett, sel-out-kontur, dagsljus i stället för regnkväll (himmel, stad, karta, startbild, växthus), pergament- och träpaneler, ikoner i trä, markskugga under krukor och Wren, himlen ritas i naturlig storlek. Ut med samma OTA som ljudet; butiksbilderna tas om till nästa version.
- 2026-12-15 01:40 – Tornet (Carl): delningen går via flerspel8.dela (iOS delningsruta, annars kopiera) med https://apps.apple.com/app/id6846880020; «Fler spel» läser appar.8bitcat.io/flerspel, inbyggda listan är reserv. Släpps som självuppdatering 1.0.1 (inget nativt ändrat, @capacitor/share saknas så navigator.share används). Rekommenderat val: Drömgården-grafiken och AI-musiken (3 låtar + 4 effekter, resten syntljud tills job-000082 är klart) följer med i samma 1.0.1 i stället för att hållas tillbaka.

## Kontrolltornet «Bygg om och skicka in» – bonus 11–13 (2026-12-15 kväll, raingutter-gardens-6e)

- **Händelsen i spelet: «Julskurarna» / «Holiday Showers», 19 dec 2026 – 1 jan 2027 (14 dagar).** Valt i stället för en
  händelse som räknas från första starten (Frostline): julen är samma dagar för alla, och In-App Event i App Store kan visa
  exakt de dagarna. En julgåva per dag (frön, tips dag 3/7/10/14), dagens utmaning «Rädda 3 tak i dag» (40 frön + 1 tips),
  och efter fem klarade utmaningar julrosen, en egen sort i växthuset som finns kvar efter julen. Snö på startskärmen och
  en skylt under logotypen (före start «Börjar 19 dec»). Notis på morgonen 19 dec och «dagens julgåva» som morgonnotis
  under händelsen. Prov: `node tools/handelse-prov.mjs` (låst datum, 16 rader gröna).
- **Datumen styrs från servern (G4):** handelse.json på Pages ({id, start, dagar}) läses vid start. Nästa månads händelse
  (minst en i månaden) kan läggas utan bygge: nytt id + datum i handelse.json och texter via självuppdatering.
- **Händelsen går ut som självuppdatering 1.0.2 före 1.1**, så att App Store-händelsen pekar på något som redan finns i
  appen som är ute och kan granskas för sig, utan att vänta på 1.1.
- **Game Center (1.1, nytt bygge):** eget litet tillägg app/plugins/raingutter-gamecenter (Frostline Anglers, GameKit),
  tyst inloggning, aldrig en ruta vid start, knappen Game Center i inställningarna bara när det finns. 22 prestationer
  på 970 poäng (tak, kvarter, stjärnor, dagens skur, svit, växthus, vän, julros) och tre topplistor: stjärnor, skördar
  och dagens skur (tid i hundradelar, lägst vinner, nollas varje dygn 00:00 svensk tid; bara tider med tre stjärnor).
  Prestationerna räknas fram ur sparningen (js/prestationer.js), så den som redan spelat får allt första gången.
  app/gamecenter.json skrivs av tools/gc-json.mjs ur samma tabell.
- **Språk:** Game Center-texterna, händelsen och PPO är på svenska och engelska, de två språk spelet har. Tornets uppdrag
  gällde bonuspunkterna; de 13 andra språken (grundregel 0) blir ett eget steg när tornet skickar det.
- **Delning i appen:** @capacitor/share följer med i 1.1 (navigator.share finns inte i WKWebView), så «Dela» öppnar
  iOS delningsruta i stället för att kopiera.
- **PPO (bonus 13):** experimentet «Skarmbilder: taket, vaxthuset eller staden (dec 2026)», 66 % trafik. Originalet är
  1.1:s nya bilder i Drömgården-stilen (pusslet först), varianterna samma riktiga bilder i annan ordning: växthuset först
  och staden först (tools/ppo-bilder.mjs). Skapas och laddas upp nu; skickas och startas när 1.1 är READY_FOR_SALE
  (ett test på 1.0 skulle avbrytas av 1.1). **Valt:** inga ikonvarianter. Inget av våra hemmabyggen har alternativa
  ikoner i asset-katalogen än, och ett okänt byggsteg ska inte riskera 1.1. Tas när någon app har bevisat det.

## 15 dec 2026 kväll – 15 språk (tornet 20:44, «Bygg om och skicka in», grundregel 0)
- **Språken:** samma 15 som Jupiter Incident och Moon Dust: en sv da de es fr id it nb nl pl pt tr vi ar. Butikens
  lokaler: en-US sv da de-DE es-ES fr-FR id it no nl-NL pl pt-BR tr vi ar-SA. Översatt av fyra agenter ur
  tools/i18n-kalla.json (sv-nyckel + engelska + var i koden). Alla 204 texter kollade med tools/i18n-koll.mjs.
- **Typsnitten:** accenterna byggs ur grundbokstaven och pixelmärken (tools/pix/c/fontext.py, Unicode NFD) i alla tre
  typsnitten, så att polska, turkiska och vietnamesiska ritas i samma pixelstil. **Valt** framför systemtypsnitt, som
  hade gett blandade stilar (pixelstilen: «blandade pixelstorlekar underkänns först»).
- **Arabiska:** ritas som hel rad i systemets typsnitt, höger till vänster (ui.js). **Valt:** en pixel-arabiska
  med sammanbundna bokstäver är ett eget projekt. Layouten speglas inte, bara stycken står mot högerkanten.
- **Språkväljaren:** inställningarnas språkknapp öppnar en lista med alla 15. Utan val gäller telefonens språk
  (no/nn blir norska), annars engelska.
- **Namnen på vännerna:** varje språk har egna ordlistor. Vietnamesiska och arabiska sätter växten först (NAMN_ORDNING).
- **Servern:** pushtexterna och namnen finns på alla 15 språk. Okänt språk ger engelska.
- **Butiken:** beskrivningen säger «finns på 15 språk», och What's New börjar med språken. Skärmbilder tas på varje
  språk med `node tools/shot.mjs --butik --lang <id>`. Saknas de används de engelska.

## 16 dec 2026 – ljudet på iPhone (superprio, LJUDFIX-16-DEC.md)
- **Självuppdatering 1.0.5 «Ljudet spelas nu på iPhone»** (71004c2, tag v1.0.5, sha256 b1e2746f…, kollad mot Pages). Den
  har rättningen 77d0ae6 (sound.js godtar status 0) och når både 1.0 och 1.1 vid nästa start, utan nytt bygge. Bygge
  1.2 (job-000172) tar webbkoden från HEAD och får rättningen ändå. **Valt:** ingen tillbakadragning av 1.1.
- Alla `fetch` i js/ genomgångna: bara sound.js hämtar lokala ljudfiler. assets.js läser manifesten lokalt via samma
  filserver och godtar nu också status 0. appupdate, handelse, vänner, stats och flerspel går mot riktiga servrar.
- Prov: `node tools/ljud0-prov.mjs` (nytt) låtsas vara iPhone (status 0, ok = false) och kräver att samma 7 ljudfiler
  laddas. Det underkänner den gamla raden och godkänner den nya. rok, sprak-prov och handelse-prov: alla gröna.
  `tools/prov.mjs` är en kvarleva från appskalet (importerar js/puzzle.js som inte finns) och används inte.
- Ljudeffekterna från job-000082 släpps nu som 1.0.6, inte 1.0.5.

## 17 dec 2026 – 1.1 inskickad, 1.2 med namnvalet (raingutter-gardens-35, tornets väckning)
- **1.1 skickades aldrig in** (reviewSubmission 34f59354 stod READY_FOR_REVIEW sedan 15 dec). Kollat: posterna var versionen
  1.1 och 20 Game Center-poster, och köpen hade inget nytt. Inskickat 17 dec 09:11 UTC med `asc-app skicka` (bygge 3,
  AFTER_APPROVAL), nu WAITING_FOR_REVIEW. **Valt:** 1.1 först och inte direkt 1.2. 1.1 var klar, och självuppdatering
  1.0.4/1.0.5 ger den 15 språk och ljudet ändå.
- `asc-app.mjs` stoppade på att anteckningen till granskningen (en-US) var 4112 tecken (gränsen är 4000). Den texten var
  redan skriven för 1.2. Den är nu kortad till 3977 tecken, och punkt 13 beskriver 1.2.
- **Namnvalet (NAMNVAL.md: «ja (byt)»):** i 1.2 heter appen i butiken «Let It Rain: Pipe Puzzle» på alla 15 språk.
  Undertiteln är «Cozy water flow garden game», översatt per språk (högst 30 tecken). Beskrivningarna börjar med «Let It
  Rain». Hemskärmen heter «Let It Rain» (CFBundleDisplayName i alla 15 lproj och i variant.sh), eftersom hela namnet
  skulle kapas under ikonen. **Valt:** logotypen på startskärmen («Raingutter Gardens») behålls i 1.2. Den är ritad
  pixelgrafik och kan bytas med en självuppdatering (1.0.6) utan nytt bygge. Anteckningen till granskningen förklarar det.
  Bundle-id och SKU är oförändrade.
- Flytten till NVMe gav Windows-radslut (CRLF) i ios-linux/forbered.sh, xtool.yml och Info.plist, trots eol=lf i
  .gitattributes. Bygget stoppade på «set: pipefail: invalid option name». Filerna är utcheckade på nytt med LF.

## 19 dec 2026 – apprapporten (tornets väckning, rules/rapport.md)
- Rapporten med fem flikar ligger i tornet: https://kingensdator.taildec823.ts.net/rapport/raingutter-gardens/ (31 förslag:
  u1–u5, m1–m7, a1–a6, s1–s7, p1–p6). Verktygen ligger i `kontrolltorn/app/rapporter/_verktyg/raingutter/`. **Valt:** alla
  förslag byggs utan att vänta på kryss (startfilen: «genomför allt»), i ordningen a1 → a2 → m1 → u1 … som självuppdatering.
  Nya köp (p6) och 1.2/PPO (p1–p2) väntar på att 1.1 godkänns. Inga Apple Ads, och inga priser ändras.
- 19 dec: självuppdatering 1.0.6 med rapportens u1–u5, m1–m7, a1–a2. **Valt:** taket ritas i skala S+1 bara i
  spelscenen (menyerna behåller S, tryckytorna räknas om i ui.xf). Dagens skur låses till tak 5 i stället för ett
  lätt dagens tak (billigast och inga nya banor). Vänkodens tangenter sex i bredd. Prov: `node tools/rapport-prov.mjs`.
- 19 dec: självuppdatering 1.0.7 med rapportens p3–p5 och a3–a6. **Valt:** butik_oppnad:<plats>, erbjudande_visat:<köp>_<plats>,
  kop:<köp>. Regnrocken i «Tipsen är slut» från tak 6 (förlustrutan oförändrad, tak 10). Stormkvarterets provtak = storm:0,
  erbjuds en gång efter tre stjärnor i Luckhusen (från tak 5 där). Wren har inget ledset läge: hon använder «turn» och en svettdroppe.
- 2026-12-19: s2 Vårskurarna (15–28 feb 2027) via handelse.json:s lista, med tema (namn, texter, tulpan, kronblad på startskärmen). Rekommenderat val: start 15 feb, 14 dagar, samma belöningar som julen.
- 2026-12-19: s4 Drizzlewick blommar: alla takträdgårdar börjar torra och slår ut per kvarter (Kopparbacken får de 6 som syns bäst), nya växer upp med glitter. Rekommenderat val: torr stad för nya spelare.
- 2026-12-19: s6 Veckans storm: knapp «Vecka» bredvid Dagens skur efter 15 tak, 52 tak med få droppar över (js/veckans.js), 60 frön första gången, topplistan raingutter.veckans (veckovis, granskas med 1.2), notis måndag 10:00. Rekommenderade val: öppnas efter 15 tak, 60 frön.
- 2026-12-19: s3 Grannarnas beställningar i växthuset: en granne i taget beställer 1–3 av en upplåst sort, ger 0,6 × skörden + 20 frön och 1 tips, nästa efter 2 h. Öppnas efter guiden och två skördar. Rekommenderade val: 1 tips per beställning, 2 h paus.
- 2026-12-19: p6 Wrens garderob: engångsköp io.eightbitcat.raingutter.coats $1.99 (≈19 kr), tre rockar (röd/blå stövlar, blå/gula, grön/bruna), byts i butiken. Skapat i ASC (READY_TO_SUBMIT, granskningsbild), följer med 1.2:s inskick. Syns i appen först när App Store har ett pris. Rekommenderade val: $1.99, namnet Wrens garderob. 1.2 byggs om (bygge 5) så att granskaren ser köpet i bygget.
- 2026-12-19: s1 Pumphuset: femte kvarteret, 15 tak med pumpar (tryck = på/av) som lyfter vattnet genom ett rör till ett utlopp 2–4 rutor upp. Genererade och bevisade med banor.mjs (minst en pump måste vara på för tre stjärnor, röret får inte passera en annan pump). Öppnas vid 130 stjärnor. Pumpguiden går vidare först vid tryck på pumpen. Flera pumpar på ett tak får färgprickar per par. Rekommenderat val: 130 stjärnor (k1–k4 ger högst 180).
- 2026-12-19: s5 Frostkvarteret och Ångbacken: två nya kvarter med 15 tak var. Frost: isblock stoppar vattnet tills en kamin bredvid tänds, och en kamin smälter isen på båda sidor. Ånga: pannan gör vattnet till ånga som stiger snett två rutor upp och regnar ner där, och tryck vänder ventilen. Genererade och bevisade med banor.mjs, de gamla banorna oförändrade. Rekommenderade val: öppnas vid 170 och 210 stjärnor, kvarteren ligger före Stormkvarteret.
- 2026-12-19: s7 Bygg ditt eget tak: knappen Bygg på startskärmen (efter 10 tak) öppnar Egna tak. Byggläget använder takskärmen med en palett (moln, ränna, mur/hylla/takfall, kruka, sudda och bitarna från öppnade kvarter), högst 8 vridbara bitar. Prova taket provar alla lägen med simuleringen, väljer ett startläge långt från lösningen och ger en kod på ~20 tecken. Vännen klistrar in hela meddelandet eller öppnar raingutter://tak/<kod>. Egna tak ger inga stjärnor eller tips. Rekommenderade val: koden i texten (ingen server), krukorna kräver 6 droppar, pumpen ingår inte i bygget.
- 2026-12-19: p1 (förberett) Logotypen «Let It Rain» i samma stil, och namnet i delningar och notiser. Visas bara när appen är 1.2 eller senare (appens egen version via uppdateraren), så den byts samtidigt som namnet i App Store. Rekommenderat val: ingen manuell växling, appikonen oförändrad. Inskicket av 1.2 väntar på att 1.1 godkänns.
- 2026-12-19 19:10: tornets «Bygg om och skicka in» (15 språk + PPO). Kollat i ASC: 1.1 är fortfarande WAITING_FOR_REVIEW (sedan 17 dec), 1.0 är ute, båda appInfos har 2 språk (det är dem regelkollen räknar). En appInfo som ligger hos Apple går inte att ändra, och 1.2 kan inte skapas förrän 1.1 är godkänd. **Valt:** inget dras tillbaka. De 15 språken (namn och undertitel inom gränserna, appstore-*.md, kollat offline) och spelets 15 språk följer med 1.2, enligt HANDOVER steg 1. PPO-testet f9e71645 finns redan med två varianter och bilder på en-US och sv (PREPARE_FOR_SUBMISSION). Det skickas med `asc-ppo.mjs skicka 1.1` när 1.1 är READY_FOR_SALE, eftersom testet går på versionen som är ute och skulle avbrytas när 1.1 släpps. Övriga språk visar originalbilderna i testet. Inget nytt bygge behövs.
- 2026-12-19 19:10 (App Store-läget: «lita inte på att någon väcker dig»): väntskriptet `tools/vanta-och-skicka.sh` går dolt och skickar in 1.2 själv när 1.1 är ute: info, texter, bilder, granskning, bygge 5 (kollas), Game Center och köpet coats i samma inskick, AFTER_APPROVAL. Förkollat: likhetskollen ok (högst 12 % mot greenhouse-grid-logic), bygge 5 har gått igenom inskickskoll i bygg.sh, Kina otillgänglig, skärmbilder för 15 språk, ingen ATT, APPLE-FEL genomgången. **Valt:** «What's New» för 1.2 är omskriven på 15 språk (nytt namn, tre kvarter, Veckans storm, eget tak, garderoben) med spelets egna namn, i stället för 1.1:s text om språken. PPO skickas på 1.2 när den är ute, eftersom asc-ppo stoppar när en nyare version väntar och ett test på 1.1 avbryts när 1.2 släpps.
- 2026-12-20 03:06 (tornet väckte «Rapportval»): 1.1 fortfarande WAITING_FOR_REVIEW (loggen 02:40), väntskriptet PID 81524 lever. **Valt:** p1 och p2 satta som --vantar i tornet (väntar bara på Apple), inget att göra för hand. Väntskriptet skickar in 1.2 och startar PPO själv.
- 2026-12-20 11:31: Apple godkände 1.1 (READY_FOR_SALE 10:40). Väntskriptet skickade in 1.2 med bygge 5 (inskick 5f6c1979-bcce-488c-9107-fa04bf1aa399, WAITING_FOR_REVIEW, AFTER_APPROVAL) med 15 språk, namnet «Let It Rain: Pipe Puzzle», köpet coats och 7 Game Center-saker (bl.a. topplistan raingutter.veckans). Carl är INSTALLED i TestFlight. p1 bockad i tornet (30/31). Kvar: p2 (PPO), som väntskriptet startar när 1.2 är ute.
- 2026-12-23: balansen (balansagenten, gren balans, ej släppt). Förut var allt köpt dag 2 och växthuset gav 26 gånger mer frön än taken. Nytt: Wrens verkstad (js/fron.js) med regntunnan (150 nivåer, klarade tak ger mer frön), bakgårdar (105 nya tak, k1b–k7b i js/gardar.js, tre i taget för 350–3 000 frön) och ett extra tips (200 frön, dubblas samma dag). **Valt:** höj takens frön i stället för att sänka växthusets, så att ingen spelare eller köpare av Växthusvåningen får mindre. Speldagarna räknas aldrig ner (sviten finns kvar bara för Game Center), högst ett erbjudande per spelpass, kvällsnotisen hotar inte längre med att sviten går ut. Bygg om bakgårdarna: node tools/banor.mjs --gardar. Prov: node tools/balans-prov.mjs. Inga köp eller priser i App Store ändrade. krav.mjs: 11 av 17 mål, 5 inte aktuella, 1 missas knappt (9 av 10 köp inom 5,0 min, målet är högst 5; inom 10 %). En spelare som bara tittar in kort får fortfarande 3,1 gånger mer från växthuset än från taken och nytt 8 av 14 dagar. Efter dag 22 finns bara plantering och tips att köpa.
- 2026-12-23: omritningen (OMRITNING.md). All grafik omritad i Drömgården-stilen: hus, himmel, kartor, takbitar, moln, plantor, växthus, knappar, logga och ikon. **Valt:** bitarnas och krukornas mått är oförändrade eftersom fysiken räknar på dem. Kartan och växthuset ritas mindre på iPad, eftersom de första taken och lådorna hamnade utanför skärmen. Ingen version granskades, så det går ut som självuppdatering 1.0.18 och version 1.3 direkt. Ekonomin är inte rörd: balansens enda miss (nio av tio köp inom 1–5 min) är kvar från 1.0.17.
- 23 dec: självuppdatering 1.0.19 före inskicket av 1.3 (APPLE-FEL.md avsnitt D). **Valt:** stats8 version 2, köpflödet mäts med
  vara, pris och plats (kop_start, kop, kop_avbrutet, kop_fel, kop_vantar, aterstall). «Tack!» visas direkt efter köpet (förut låg rutan
  i kö bakom butiken) och bara när varan är upplåst. Svaret på ett misslyckat köp står på en papperslapp som går att läsa.
  Prov: `node tools/kop-prov.mjs` (låtsad App Store, alla fyra varor, omstart, återställ, avbrutet, väntande, fel). Ett riktigt
  köp i TestFlight är inte gjort. 1.3 byggs om (bygge 7) med 1.0.19 i.
- 2026-12-26: balansen (balans fixaren), självuppdatering 1.0.21. Det sista målet missades knappt: nio av tio köp kom inom 301 s, gränsen är 300 s. **Valt:** bakgårdarna kostar 20 frön mindre före avrundningen (`gardPris` i js/fron.js, 350 → 330 + 60n + 0,5n²). Nu I BALANS: 257 s, nytt 14 av 14 dagar, allt upplåst dag 21. Köppriserna är oförändrade.
