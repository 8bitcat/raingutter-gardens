# Raingutter Gardens

*Fysikpussel (styr vattenflöde)* · koncept k-202612132309-2 från Studions konceptfabrik, släppt i produktion av Carl 2026-12-13 23:40:22

> Vrid stuprör, blad och rännor så att regnet hittar fram till de törstiga plantorna i stadens takträdgårdar.

I den regniga staden Drizzlewick odlar grannarna små trädgårdar på varje tak, men regnet hamnar alltid fel. Du är takrörmokaren Wren som med ett tryck vrider rännor, fäller ut stora blad och öppnar luckor så att varje droppe hamnar rätt. Varje tak du räddar blommar upp och ger dig frön till ditt eget växthus högst upp i staden.

## Så spelas det
- Välj nästa tak på stadskartan, där vissna tak är grå och räddade tak blommar.
- Molnet skickar en skur med droppar som rinner ner över taket.
- Tryck på rännor och blad för att vrida dem, och dra luckor för att öppna och stänga.
- Vattnet rinner längs vägen du byggt, och en del droppar spills om vägen läcker.
- Plantorna fylls tills de slår ut, och fångar du extra i guldkannan får du tre stjärnor.
- Taket blommar i en kort animation och du får frön.
- Plantera fröna i ditt växthus och se det växa.

## Kärnloop
- Läs av taket och var plantorna står
- Vrid rännor och blad till en väg
- Släpp regnet och se vattnet rinna
- Plantorna blommar och du får stjärnor och frön
- Plantera i växthuset och lås upp nästa kvarter

## Huvudskärmen (skiss)
```
 KVARTER 2  TAK 12   * * .
 +--------------------------+
 |  ~~~ MOLN ~~~   [skur]   |
 |   ..  ..  ..             |
 |  ===/     [blad]         |
 |      |   ====    o lucka |
 |      |       ====        |
 |  [ranna]---     |        |
 |  (tomat)    (ros) (kanna)|
 |  ######## TAK ########## |
 +--------------------------+
  DROPPAR 40   VATTNAT 0/3
  [OMSTART]  [SLAPP REGNET]
```

## Progression
Stadskartan visar kvarter efter kvarter. Räddade tak blommar och de grå visar vart du ska härnäst. Varje kvarter för in en ny del (pumpar, stuprör som snurrar, frost som gör vatten till is, varm ånga). Växthuset överst har en synlig rad med växter att låsa upp med frön.

## Skäl att komma tillbaka
- Växthusets plantor växer i realtid och ska skördas för frön nästa dag.
- Dagens skur: ett gemensamt tak för alla, med en delningsbild som visar droppvägen.
- Ett nytt kvarter med ny mekanik varje vecka genom fjärrstyrda banor (OTA).

## Notiser
- Lokal: «Dina solrosor i växthuset har blommat, skörda fröna!»
- Lokal: «Det regnar i Drizzlewick i dag, ett nytt tak väntar.»
- Server: «Ville klarade dagens skur med 3 stjärnor.»

## Så får vi folk att betala
Gratis med alla banor spelbara. Köpen ger tips, fler frön till växthuset och ett paket med extra kvarter för den som vill ha mer.

- Regnrock (29 kr): 10 tips som visar en ränna som står rätt, plus 300 frön – erbjuds: När spelaren har försökt samma tak fyra gånger, i en liten ruta i spelets stil
- Växthusvåning (49 kr): En våning till i växthuset med dubbel växttakt – erbjuds: I växthuset när de första sex odlingsplatserna är fulla
- Stormkvarteret (79 kr): 30 extra svåra tak i ett åskväderskvarter och ett eget tema – erbjuds: När kvarter 3 är klart

Första erbjudandet: Tidigast när spelaren fastnat på ett tak, efter minst 10 klarade banor. Inga annonser och ingen spårning. Alla tak i grundspelet går att klara utan att betala, och tips går också att tjäna i växthuset.

## Stil
Regnig och mysig pixelgrafik sedd snett framifrån. Tegeltak, kopparrännor, gröna blad som paraplyer, krukor med tomater och rosor och en guldkanna. Wren har gul regnrock och röda stövlar. Vattnet är blått och genomskinligt med pixelstänk. När ett tak räddas blommar det i rosa och gult.

Palett: #22303f, #5b7f99, #dce8ee, #f2c14e, #d9534f

## Ljud
Lugn lo-fi med regn och piano från ACE-Step. Droppar, porl och klunk från Stable Audio. Plantorna gör ett glatt «pling» när de slår ut. Wren nynnar en kort fras när taket blommar (Orpheus).

## Motor
Ny partikelsimulering för vattnet. Banstruktur och stjärnor från Greenhouse Grid Logic, växthus med realtidsväxt från Farm Dreams (dromgarden).

## Konkurrensen i App Store (App Store-data)
- Magic Sort! (GRAND GAMES OYUN VE YAZILIM ANONIM SIRKETI): 785494 betyg, 4.7★, Free
- Water Sort Puzzle (IEC GLOBAL PTY LTD): 324131 betyg, 4.7★, Free
- Cut the Rope: Physics Puzzle (ZeptoLab UK Limited): 289184 betyg, 4.8★, Free
- Royal Smash! - Physics Puzzle (CYPHER GAMES YAZILIM PAZARLAMA ANONIM SIRKETI): 208266 betyg, 4.7★, Free
- Water Sort Puzzle: Get Color (Tripledot Studios Limited): 152596 betyg, 4.8★, Free

## Risker
- Vattensimulering med många partiklar kan bli seg på äldre iPhones, så antalet droppar måste begränsas.
- Banor kräver handgjord design, och 60 bra tak tar tid.
- Vattenpussel kopieras mycket, så temat och växthuset måste sticka ut i skärmbilderna.

## Varför
Det är tillfredsställande att se vatten rinna rätt, och det syns direkt i skärmbilder och video. Spelet passar en bred och lugn publik, och växthuset ger en anledning att komma tillbaka varje dag. Det återanvänder två av våra motorer.

Konceptsidan med bilder: tornet → Studio → Öppna sidan
