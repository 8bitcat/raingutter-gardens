# Raingutter Gardens – grafikspec (2026-12-13)

Grafiken är det som säljer spelet i skärmbilderna: hellre få saker som är riktigt fina än många slarviga.

## Spelet

Ett lugnt fysikpussel på iPhone, **stående skärm**. I den regniga staden **Drizzlewick** odlar grannarna små
trädgårdar på varje tak, men regnet hamnar alltid fel. Du är **Wren**, en ung takrörmokare i **gul regnrock och röda
stövlar**. Ett moln ovanför taket släpper en skur. Spelaren trycker på **kopparrännor** (vrids åt vänster/höger),
**stora blad** (fälls ut/ihop), **luckor** (öppnas/stängs) och **stuprör** (snurrar utloppet) så att dropparna rinner
ner i **krukorna** (tomater, rosor, solrosor, lavendel) och den **gyllene vattenkannan**. När alla krukor är fulla
blommar taket i rosa och gult och man får frön till sitt eget **växthus** högst upp i staden.

**Känslan:** regnigt och mysigt. Skymning, varma fönsterljus, blankt vått tegel, koppar som glänser, klargröna blad,
blått genomskinligt vatten. 16-bitarsstil (SNES-eran), mjuka former, sedd **från sidan / snett framifrån**.
**Helt egen grafik**: inga figurer, logotyper eller motiv från något befintligt spel.

## Teknik (gäller alla)

- Spelet ritar i en canvas med **heltalsskala** (×3–×8), utan utjämning. Skärmen är ca **206–264 px bred och
  330–510 px hög** i spelpixlar (iPhone: ~234 × 506).
- **PNG med alfakanal, rena pixlar.** Alfa är 0 eller 255, utom där det står «halvgenomskinlig».
- **Kontur:** mörk färgad kontur, aldrig ren svart: `ink` #22303f på det mesta, `inkwarm` på trä/tegel/hud,
  `inkgreen` på växter. Ljuset kommer **uppifrån vänster**. 3–4 toner per yta, lite dithering där det passar.
- **Paletten** står i `tools/pix/common.py` (`P`, ca 90 färger kring konceptets #22303f #5b7f99 #dce8ee #f2c14e
  #d9534f). Håll dig till den. Enstaka mellantoner får läggas till i din egen kod.
- Skriv **generatorskript i Python** (Pillow) i din egen mapp `tools/pix/<a|b|c>/` med en `build.py` som gör om allt.
  `from common import *` (se filens topp). **Ändra inte `common.py`.**
- Allt hamnar under `D:\GamesProjects\raingutter-gardens\assets\<mapp>\`. Du skriver **din egen manifestfil**
  `assets/manifest-<a|b|c>.json` (format sist). Rör inte de andras mappar eller manifest.
- **Animationer är vågräta remsor**: alla bildrutor lika breda, i en PNG. Manifestet säger `w`, `h`, `frames`,
  `fps` och ev. `anims`.
- **Granska ditt eget arbete:** spara översiktsbilder med `preview(...)` (förstorade, i `assets/_preview/`) och
  **titta på dem med Read-verktyget**. Rätta det som ser fel ut och titta igen. Minst två granskningsvarv per grupp.
  För animationer: gör också en GIF och kontrollera att rörelsen är mjuk och att figuren inte hoppar.
- Inga texter i bilderna (texten ritas av spelet), utom logotypen.
- Teknisk förlaga (bara för hur koden kan se ut, **inte** för utseendet): `D:\GamesProjects\greenhouse-grid-logic\tools\pix\`.

---

## A. Miljön – `tools/pix/a/`, `assets/manifest-a.json`

### A1. Taket (pusselbitarna) – `assets/board/`

Banan är ett rutnät av **16 × 16 px**-rutor (11 kolumner × 13 rader), sett från sidan. Vattnet faller rakt ner.
Spelet räknar kollisionen i ett rutnät av 2×2 px, så **formerna måste stämma med geometrin som anges** (±1 px).
Allt annat i rutan är genomskinligt (himlen syns bakom).

| Namn | Storlek | Beskrivning |
|---|---|---|
| `gutter` | 16×16 × 5 rutor | **Vridbar kopparränna** (spelets viktigaste bit). Ruta 0: rännan lutar **ner åt höger**: rännans botten (där vattnet rinner) går från (0,4) till (15,10), själva rännan (halvrör i koppar med kant på båda sidor) ligger mellan y 4 och ca 13. Övre änden (vänster) har ett ändlock, nedre änden (höger) är öppen med en liten pip. En **nit/axel i mitten (8,8)** visar att den går att vrida. Ruta 2: vågrät (mellanläge i animationen). Ruta 4: lutar **ner åt vänster** (spegelbild av ruta 0 men med ljuset fortfarande uppifrån vänster). Ruta 1 och 3 är mellanlägen. Varm glänsande koppar med lite ärg (`v`-tonerna) |
| `gutter_fixed` | 16×16 × 2 | Samma ränna men **fast** (kan inte vridas): mörkare, lite rostig, utan axelnit, med två fästen som går upp ur bild. Ruta 0 ner åt höger, ruta 1 ner åt vänster |
| `leaf_r` | 16×16 × 4 | **Stort blad som fälls ut**, fäst vid en stjälk i **vänsterkanten**. Ruta 0: hopfällt (bladet rullat ihop, lodrätt längs vänsterkanten, x 0–4). Ruta 3: utfällt som ett paraply-blad som lutar ner åt höger: ovansidan går från (0,4) till (15,8), bladet är 2–3 px tjockt med mittnerv och sicksackkant. Ruta 1–2 mellanlägen. Klargrönt (`g`-tonerna) med vattenblänk |
| `leaf_l` | 16×16 × 4 | Samma, fäst i **högerkanten**, lutar ner åt vänster när det är utfällt (ovansidan från (15,4) till (0,8)) |
| `hatch` | 16×32 × 4 | **Trälucka** som ligger i rutans botten. Ruta 0 stängd: vågrät planka i y 12–15 över hela bredden, med järnbeslag och ett gångjärn till vänster. Ruta 3 öppen: luckan hänger rakt ner från gångjärnet vid vänsterkanten (x 0–3, y 12–31, alltså ner i rutan under). Ruta 1–2 mellanlägen. Bilden ritas i rutans övre vänstra hörn och sticker ner 16 px |
| `spout` | 16×16 × 4 | **Snurrande stuprör.** En tratt överst (öppning x 2–13, y 0–5, väggar i x 0–1 och 14–15), ett kort rör ner genom mitten (x 4–11) och en **krök nedtill som pekar ut åt höger** i ruta 0 (utloppet i högerkanten vid y 10–14) och **åt vänster** i ruta 3. Ruta 1–2 är vridningen. Koppar eller grönmålad plåt |
| `brick_a`, `brick_b`, `brick_c` | 16×16 | Tegelvägg/skorstensmur (fyller hela rutan). Våt, mörkröd, med fogar som går ihop när rutorna ligger intill varandra (både i sid- och höjdled). b har en liten mosstuva, c en sprucken sten |
| `brick_cap` | 16×16 | Översta stenen på en skorsten/mur: tegel med en ljus stenkant överst (2–3 px) och lite mossa |
| `ledge` | 16×16 | **Stenhylla** i rutans översta del: y 0–3 fast sten (över hela bredden), resten genomskinligt utom små konsoler under |
| `slope_r` | 16×16 | **Fast takfall** med takpannor: ytan går rakt diagonalt från (0,0) uppe till vänster till (15,15) nere till höger; allt under diagonalen är tak (tegelpannor i rader), allt över är genomskinligt |
| `slope_l` | 16×16 | Spegelbild: ytan från (15,0) till (0,15) |
| `roof_a`, `roof_b` | 16×16 | Taket som krukorna står på (raden under banan, kaklas i sidled): vågräta rader av tegelpannor sedda framifrån, blanka av regn, överkanten är en takås med ljus kant. b har en liten pöl/en mossig panna |
| `roof_edge_l`, `roof_edge_r` | 16×16 | Takets ände till vänster/höger (takfotens kant med en liten hängränna som droppar) |
| `hint_ring` | 20×20 × 4 | Varm gul glöd/ring som pulserar runt biten som tipset pekar på (halvgenomskinlig mitt) |
| `tap_ring` | 20×20 × 4 | Vit ring som växer och bleknar när man trycker på en bit |
| `tap_mark` | 6×6 × 2 | Liten glänsande kopparnit med en böjd pil (visar att biten går att trycka på), blinkar |
| `splash` | 10×6 × 4 | Litet plask när en droppe slår i taket eller ett blad (blått/vitt) |
| `spill` | 8×8 × 4 | Droppe som spills över takkanten (faller och tunnas ut) |

### A2. Bakgrunden bakom taket – `assets/bg/`

| Namn | Storlek | Beskrivning |
|---|---|---|
| `sky` | 8×300 | Regnig skymningshimmel, lodrät övergång (`n6`/`n7` överst → `n5`/`n4` mot horisonten med en aning varm `o`-ton allra längst ner). Dithering tillåten. Kaklas i sidled |
| `city_far` | 128×90 | Avlägsna hustak och skorstenar i silhuett (`n6`), några svaga fönsterljus. Kaklas i sidled, genomskinlig ovanför |
| `city_near` | 128×120 | Närmare hus: gavlar, takkupor, skorstenar med rök, tvättlina, **varma fönster** (`o`-tonerna). Mörkare och kontrastrikare än far men lugn, så att pusselbitarna syns tydligt framför. Kaklas i sidled |
| `rain` | 64×64 × 4 | **Halvgenomskinliga** regnstreck (snett, `n2`/`w1`, glest) som kaklas över hela skärmen; 4 rutor som faller |
| `title_bg` | 264×460 | **Startskärmens stora bild** (viktigast i A): Drizzlewick i regn och skymning: tak på tak i trappsteg uppför en kulle, små takträdgårdar (några gråa och vissna, några blommande i rosa och gult), kopparrännor som glänser, skorstenar, varma fönster, och **allra högst upp ett litet lysande glasväxthus**. Himlen upptar den övre tredjedelen (där ligger logotypen) och ska vara lugn. De nedersta 120 px är ett närmare tak (där ligger knapparna, inga viktiga detaljer). Viktigt innehåll inom de mittersta 200 px (sidorna beskärs) |
| `title_glint` | 16×16 × 4 | Ljusglimt/droppe som blänker till på koppar (läggs ut av spelet) |

### A3. Stadskartan – `assets/map/`

Kartan visar ett **kvarter i taget** (man bläddrar i sidled). Varje kvarter är en bild **264 × 360 px** av en
stadsdel snett ovanifrån-framifrån, med hus vars tak är banorna. Spelet ritar en **nod** (ett litet tak) på varje
banas plats. Lägg nodernas platser i manifestet (se nedan). Viktigt innehåll inom de mittersta 200 px; noderna ska
ligga inom x 30–234 och y 20–340, ordnade som en slingrande väg nerifrån och upp (bana 1 längst ner).

| id | Kvarter | Stämning |
|---|---|---|
| `k1` | Kopparbacken | Branta tak med kopparrännor, smala hus, kullersten, gatlyktor. 15 noder |
| `k2` | Bladgränd | Murgröna och jättelika blad över gränden, gröna takkupor. 15 noder |
| `k3` | Luckhusen | Vindar med trälucker, duvslag, trappor mellan taken. 15 noder |
| `k4` | Stuprörstorget | Ett torg med fontän och massor av stuprör längs fasaderna. 15 noder |
| `storm` | Stormkvarteret | Åska: mörklila/blå himmel, åskledare, blänkande våta tak, lite mystiskt. **30 noder** |

- `map_<id>` 264×360 – bakgrunden.
- `kv_<id>` 72×44 – miniatyr av kvarteret, inramad i koppar (för rubriken och butiken) + `kv_locked` 72×44 (igenimmad
  ruta med hänglås).
- `node_gray` 20×18 – ett litet vissnat takträdgårdstak (grått/brunt, slokande krukor) = ej klarat.
- `node_bloom` 20×18 × 2 – samma tak blommande i rosa och gult (svajar) = klarat.
- `node_lock` 20×18 – grått tak med litet hänglås.
- `node_next` 26×24 × 4 – pulserande gul ring/glöd runt nästa bana (genomskinlig mitt).
- `lightning` 40×120 × 3 – blixt (halvgenomskinlig glöd runt), för stormkvarteret.

### A4. Växthuset – `assets/greenhouse/`

Wrens eget växthus högst upp i staden, sett inifrån: glasväggar med regn som rinner, en varm lampa, utsikt över
taken. Spelaren planterar frön i lådor och skördar dem i verklig tid.

| Namn | Storlek | Beskrivning |
|---|---|---|
| `gh_room` | 264×210 | Bottenvåningen: glasvägg med spröjs och regnrännilar bakom, stadens tak och fönsterljus utanför, trägolv, en hylla, vattenkannor, en liten kamin. Plats för **6 odlingslådor** i två rader om tre (lägg deras fotpunkter i manifestet). Viktigt inom mittersta 200 px |
| `gh_floor2` | 264×130 | Övervåningen (köpet «Växthusvåning»): en galleri-våning med järnräcke, takfönster, hängande lampor, plats för **6 lådor** i en rad (fotpunkter i manifestet) |
| `gh_floor2_locked` | 264×130 | Samma våning ofärdig: brädor, dammskynken, en stege, en hink |
| `plot` | 32×18 | Odlingslåda av trä framifrån, med mörk fuktig jord |
| `plot_empty_fx` | 32×18 × 2 | Svagt blinkande ljus kant (visar att lådan är ledig) |

Manifest-tillägg:
```json
"kvarter": { "k1": { "bg": "map_k1", "nodes": [[120, 330], [90, 300], ...] }, ... },
"greenhouse": { "floor1": [[60, 150], ...6 st], "floor2": [[50, 110], ...6 st] }
```
Nodernas `[x, y]` = nodens fotpunkt (nederkant mitten) i kartbilden. Lådornas `[x, y]` = lådans fotpunkt i rummet.

---

## B. Figurerna – `tools/pix/b/`, `assets/manifest-b.json`

### B1. Plantorna i krukorna (på banan) – `assets/plants/`

Fyra plantor i **terrakottakrukor**, med små uttrycksfulla ansikten (två ögon, liten mun) på krukan eller blomman.
En bildruta är **16 × 32 px**: **krukan fyller rutans nedre del** (bildens y 20–31): krukans **kant (öppningen) ligger
på y 20–21 och är 16 px bred** (väggarna x 0–1 och 14–15), krukan smalnar av nedåt. Ovanför krukan (y 0–19) står
plantan. Vattnet faller ner genom plantan i krukan.

| id | Planta | Utseende |
|---|---|---|
| `tomato` | Tomat | Grön ranka med röda tomater när den blommar ut |
| `rose` | Ros | Rosa rosor |
| `sunflower` | Solros | Stor gul solros |
| `lavender` | Lavendel | Lila ax |

Remsa `plant_<id>.png` = **11 rutor** (176×32):
- 0 `wilt`: vissen, grå-brun, slokar, ledsen min
- 1–3 `fill`: piggnar till i tre steg (spelet väljer ruta efter hur mycket vatten krukan fått)
- 4–6 `pop`: knopp → slår ut med en liten studs (lite för stor) → utslagen
- 7–10 `happy`: utslagen, svajar glatt (loop)

Plus `icon_<id>` 16×16 (blomman/frukten) till texter och växthuset.

### B2. Molnet och vattenkannan – `assets/plants/`

| Namn | Storlek | Beskrivning |
|---|---|---|
| `cloud_l`, `cloud_m`, `cloud_r` | 16×20 × 2 | Ett mjukt **regnmoln** i delar som spelet sätter ihop över 2–5 rutor (vänster kant, mitt som kaklas, höger kant). Ljusgrått/blågrått (`n2`–`n5`), lite mörkare undersida. Ruta 2 är en liten puff |
| `cloud_face` | 16×12 × 4 | Molnets ansikte (ritas mitt på): 0 sömnigt (väntar), 1 pustar/regnar (kinderna fulla), 2 glatt, 3 ledset |
| `can` | 16×16 × 5 | **Den gyllene vattenkannan** (tre stjärnor): öppningen är överst (x 1–14, y 6–7), kannan står i rutans nedre del med pip åt höger. Ruta 0 tom, 1–3 fylls (vattenyta syns i öppningen), 4 full och glänsande |
| `can_shine` | 16×16 × 4 | Glitter runt den fulla kannan (halvgenomskinligt) |

### B3. Wren – `assets/chars/`

Ung takrörmokare, ca 12 år, **gul regnrock med huva** (`y`), **röda stövlar** (`r`), kort rödbrunt hår som sticker
ut under huvan, fräknar, en **kopparskiftnyckel** i bältet. Glad och modig. Egen figur.

- `wren.png`: rutor **24 × 32**, fotpunkt nederkant mitten. Animationer (`anims`):
  `idle` 4 (andas, blinkar, regnet droppar från huvan) · `walk` 6 (går åt höger; spelet speglar) ·
  `turn` 4 (vrider med skiftnyckeln) · `cheer` 4 (armarna upp, hoppar) · `umbrella` 4 (står med ett stort blad som paraply)
- Porträtt 40×40 (bröstbild till pratbubblan): `wren_face_neutral`, `_happy`, `_think`, `_wow`

### B4. Växthusets plantor – `assets/gplants/`

Sju sorter som planteras i växthusets lådor och växer i verklig tid. Ruta **24 × 32**, fotpunkt nederkant mitten
(står i lådans jord). Remsa `gplant_<id>.png` = 5 rutor: 0 grodd · 1 liten · 2 växer · 3 **mogen** (frukt/blommor
och fröhuvuden, tydligt «klar att skörda») · 4 mogen med ett litet blänk (spelet blinkar mellan 3 och 4).

`sunflower` solros · `tomato` tomat · `rose` ros · `lavender` lavendel · `pumpkin` pumpa · `moonflower` månblomma
(vit, lyser svagt blått) · `rainlily` regnlilja (blå, med en droppe – ger tips)

Plus `icon_g_<id>` 16×16 (fröpåse med plantans bild) för valraden.

### B5. Djur och partiklar – `assets/fx/`

| Namn | Storlek | Beskrivning |
|---|---|---|
| `pigeon` | 16×16 × 6 | Duva på taket: står (2), pickar (2), skakar av sig vatten (2) |
| `frog` | 12×12 × 4 | Liten takgroda i regnet: sitter, blinkar, hoppar |
| `snail` | 16×12 × 4 | Snigel som kryper |
| `petal_p`, `petal_y` | 6×6 × 4 | Rosa / gula kronblad som singlar (när taket blommar) |
| `sparkle` | 9×9 × 4 | Glitter |
| `bloom_ring` | 32×32 × 6 | Ring av ljus och blad som slår ut runt en kruka som blommar |
| `seed` | 8×8 × 4 | Ett frö som snurrar (flyger till räknaren) |
| `star_fly` | 14×14 × 4 | Stjärna som snurrar |
| `rainbow` | 96×40 | Liten regnbåge (halvgenomskinlig) som syns när taket är räddat |
| `ripple` | 12×4 × 4 | Ring på vattenytan i en kruka/kanna |

---

## C. Gränssnittet – `tools/pix/c/`, `assets/manifest-c.json`

Menyerna ska se ut som saker ur Drizzlewicks regniga gator: **emaljskyltar (dimvit med marinblå kant), gul
regnrockstyg med sömmar och tryckknappar, kopparplåt med nitar, immigt glas med droppar, röda gummistövlar**.
Mjuka rundade hörn. Lugnt och lättläst, inte plottrigt. Nyritat för det här spelet.

### C1. Typsnitt – `assets/ui/` (viktigast i C: all text i spelet ritas med dem)

Tre egna pixeltypsnitt, ritade av dig, varierande teckenbredd:

| Namn | Versalhöjd | Användning |
|---|---|---|
| `font_small` | 5 px (x-höjd 4) | små etiketter och siffror |
| `font_med` | 7 px (x-höjd 5), radhöjd 10 | brödtext, knappar – mycket lättläst, lite rundad |
| `font_big` | 11 px (x-höjd 8), radhöjd 15 | rubriker – rundad, vänlig «gatuskylt», tjocka streck (2 px) |

Tecken (alla tre): `` !"#%&'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\]^_abcdefghijklmnopqrstuvwxyz{|}~ÅÄÖåäöÉéÜü«»…–•×°★♥→←↑↓✓ `` (mellanslag först).
En PNG per typsnitt: alla tecken på en rad, **vit färg (#ffffff) på genomskinligt** (spelet färgar dem). Manifestet:
`"font_med": { "file": "ui/font_med.png", "h": 12, "base": 9, "cap": 7, "lh": 10, "space": 3, "glyphs": { "A": [x, w], … } }`
där `h` = remsans höjd, `base` = baslinjens y, `x`/`w` = tecknets läge och bredd i remsan (utan mellanrum; spelet
lägger 1 px mellan tecknen). Nedstaplar (g j p q y) får gå under baslinjen. Gör en provbild med en svensk och en
engelsk mening per typsnitt (t.ex. «Wren vrider rännan så att regnet når rosorna!») och granska den noga.

### C2. Paneler och knappar – `assets/ui/` (9-slice: hörnen behålls, kanter och mitt dras ut)

| Namn | Storlek / slice | Beskrivning |
|---|---|---|
| `panel_paper` | 32×32 / 10 | Den vanliga rutan: dimvit emaljskylt (`n1`/`n2`) med marinblå kant och små skruvar i hörnen |
| `panel_seed` | 32×32 / 10 | Gul regnrockstyg (`y2`/`y3`) med söm runt kanten och tryckknappar i hörnen (vinstrutan, butiken) |
| `panel_wood` | 32×32 / 8 | Kopparplåt med nitar (rubrikskyltar) |
| `panel_glass` | 32×32 / 8 | Immigt glas i smal järnram med några droppar, **halvgenomskinlig** mitt (räknarna överst) |
| `panel_dark` | 24×24 / 8 | Marinblå emaljskylt (`n7`/`n8`) med ljus kantlinje |
| `panel_note` | 32×32 / 10 | Sida ur Wrens anteckningsblock (rutat papper, en vattenfläck) – guiden |
| `bubble` | 24×24 / 8, `bubble_tail` 8×6 | Pratbubbla (dimvit, mörk kontur) och pekspets |
| `btn_yellow`, `btn_blue`, `btn_green`, `btn_terra`, `btn_cream` + `_down` | 24×22 / 8 | Knappar: rundade, ljus överkant, mörkare «tjocklek» nedtill (4 px) som trycks in i `_down` (innehållet flyttas 2 px ner av spelet). Gul = regnrock (huvudknapp), blå = regnblå, grön = bladgrön, terra = stövelröd, cream = dimvit |
| `btn_round` + `_down` | 24×24 | Rund knapp (dimvit emalj med kopparkant) för ikoner |
| `badge` | 12×12 | Liten rund bricka för antal |
| `dot` | 7×7 | Röd prick («något väntar») |
| `bar_bg`, `bar_fill` | 9-slice 12×8 / 3 | Mätare: glasrör (bakgrund) och **blått vatten** (fyllning) |
| `card`, `card_today`, `card_taken`, `card_big` | 30×40 | Dagens gåva: sju kort (små kuvert med frimärke/regndroppe). Vanligt, dagens (lyser, gul kant), taget (blekt med bock), dag 7 (guldkant) |
| `ribbon` | 9-slice 48×18 / 16 | Banderoll för «Taket räddat!» (stövelröd) |
| `tab`, `tab_sel` | 9-slice 24×18 / 8 | Flikar |
| `slot`, `slot_sel` | 30×36 | Fack i växthusets valrad (fröpåse-fack av koppar/trä); `_sel` = vald (gul kant) |

### C3. Ikoner – `assets/icons/` (16×16 om inget annat sägs; tydliga silhuetter, mörk kontur)

`star` · `star_empty` · `star_big` (24×24) · `star_big_empty` (24×24) · `drop` (tips: en blå droppe med glans) ·
`can` (guldkanna) · `raincoat` (gul regnrock – köpet Regnrock) · `storm` (åskmoln med blixt – Stormkvarteret) ·
`floor` (växthus med en extra våning – köpet Växthusvåning) · `seed` (frö/fröpåse – valutan) · `lock` · `gear` ·
`close` · `back` · `play` · `pause` · `calendar` · `streak` (en droppe med en liten låga/sol) · `gift` · `friends` ·
`share` · `shop` (paraply-stånd eller korg) · `book` · `check` · `cross` · `music` · `sound` · `bell` · `globe` ·
`restore` · `heart` · `clock` · `trophy` · `arrow_l` · `arrow_r` · `info` · `more` (kattansikte – «Fler spel») ·
`home` (växthus) · `city` (stadskarta/hustak) · `retry` (rund pil) · `rain` (moln med droppar – släpp regnet) ·
`hint` (droppe med stjärnglans) · `crown` · `snow` (frysskydd) · `mail` · `plus` · `umbrella` · `harvest` (korg med
frön) · `plant` (grodd i kruka) · `trowel` (spade)

Små varianter 10×10 för text i rad: `s_star`, `s_drop`, `s_lock`, `s_check`, `s_clock`, `s_streak`, `s_seed`.

### C4. Logotyp och appikon – `assets/logo/`

- `logo` ca 190×80: «RAINGUTTER» stort (egna bokstäver i glänsande koppar med marinblå kontur, en ränna som
  formar en båge över ordet och droppar som faller från den) och «GARDENS» mindre under, i grönt med små blad och en
  rosa blomma. Genomskinlig bakgrund. Ska gå att läsa mot mörkblå regnhimmel.
- `icon_1024.png` 1024×1024 **utan alfa** (ritad i 64×64 eller 128×128 och uppskalad med närmaste granne):
  en kopparränna som häller blå droppar ner i en terrakottakruka där en rosa ros slår ut, mot en marinblå
  regnhimmel med ett litet moln och ett varmt fönsterljus. Kanske en gul regnrocksärm. Inga texter. Fyll hela ytan
  (iOS rundar hörnen). Ska vara tydlig även som 60×60.
- `icon_180.png` (samma, 180×180).

---

## Manifestformat (alla)

```json
{
  "sprites": {
    "brick_a": { "file": "board/brick_a.png", "w": 16, "h": 16 },
    "gutter": { "file": "board/gutter.png", "w": 16, "h": 16, "frames": 5, "fps": 20 },
    "plant_rose": { "file": "plants/plant_rose.png", "w": 16, "h": 32, "frames": 11,
      "anims": { "wilt": [0, 1, 1], "pop": [4, 3, 10], "happy": [7, 4, 5] } },
    "panel_paper": { "file": "ui/panel_paper.png", "w": 32, "h": 32, "slice": 10 }
  },
  "fonts": { "font_med": { … } },
  "kvarter": { … }, "greenhouse": { … }
}
```
`anims`: namn → [första rutan, antal, bilder per sekund]. `w` är alltid EN rutas bredd. Namnen i `sprites` ska vara
exakt de som står i den här specen (spelkoden slår upp dem).

## Leverans

1. Alla filer + manifest + `build.py` som gör om allt (`python tools/pix/<x>/build.py`).
2. Översiktsbilder i `assets/_preview/` (och GIF:ar för animationerna).
3. En kort rapport: vad som gjordes, vad som avviker från specen (namn, storlekar) och vad du är minst nöjd med.
