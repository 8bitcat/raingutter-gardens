# Ljudet i Raingutter Gardens

All musik och alla ljudeffekter görs med vår lokala AI på grafikkortet, inga tjänster på nätet och inga nycklar:

- **Musik:** ACE-Step v1 3.5B (Apache 2.0), instrumental och utan röster. Tre låtar, två kandidater per låt.
- **Ljudeffekter:** Stable Audio Open 1.0 (Stability AI Community License, fritt kommersiellt bruk under 1 MUSD om
  året). Tre varianter per ljud.

Det automatiska valet tar den bästa kandidaten på mått (tystnad, längd, jämn slinga, sömmen i musiken), eftersom ingen
lyssnar medan kedjan kör. Byt en variant för hand med `rg_valj.py koda` och `rg_valj.py musik` (se nedan).

## Filerna

Spelet laddar `audio/sfx/<namn>.m4a` och `audio/music/<namn>.m4a`. Kodningen och ljudstyrkan är samma som i Greenhouse
Grid Logic: toppen ligger på -1 dBFS. Effekterna är AAC mono med 72 kbit/s, och slingorna och de längre fraserna har
96 kbit/s. Musiken är AAC stereo med 112 kbit/s och klipps till en sömlös slinga.

**Musik (`music/`)**

| Fil | Stämning |
|---|---|
| `meny` | Lugn lo-fi med piano och mjukt regn, varm och hemtrevlig (100 s genereras) |
| `tak` | Lekfull lo-fi under pusslet: piano, mjuk kontrabas, borstar på trumman, regnstämning (130 s) |
| `vaxthus` | Varm och ljus: akustisk gitarr, kalimba och piano, morgonsol efter regnet (130 s) |

**Effekter (`sfx/`)**

| Grupp | Filer |
|---|---|
| Gränssnitt | `klick` (knack på kopparplåt), `oppna`/`stang` (paraply fälls upp/ihop), `sida`, `fel` (dov plåtbonk) |
| Taket | `vrid` (ränna vrids), `blad` (blad fälls ut), `lucka` (trälucka), `snurr` (stuprör), `pump` (handpump) |
| Vatten | `regn` (skuren sväller upp, ca 2 s), `droppe` (på blad), `plask` (på tegel), `klunk` (i kruka), `kanna` (plink i kannan) |
| Toner och belöningar | `pling` (planta slår ut), `lost` (taket räddat, ca 2 s), `stjarna`, `tips`, `gava`, `kop`, `kvarter`, `skord`, `plantera` |
| Slingor | `regnloop` (regn på tak och rännor, 9 s), `porl` (vatten i en ränna, 5 s) |

Det är 24 effekter och 2 slingor.

## Så görs det

Skripten ligger i `D:\GamesProjects\ai-ljud\` och är kopior av Greenhouse-kedjan (`gh_*`):

| Skript | Vad det gör |
|---|---|
| `rg_kedja.sh` | Hela kedjan: tre låtar (en process per låt), sedan alla effekter, sedan val och kodning |
| `gen_rg_musik.py` | Låtarna med ACE-Step → `ai-ljud/ut-rg/musik/<namn>_<1\|2>.wav` |
| `gen_rg_sfx.py` | Effekterna med Stable Audio → `ai-ljud/ut-rg/sfx/raw/<namn>_<1..3>.wav` |
| `rg_valj.py` | Trimmar, väljer och kodar till `raingutter-gardens/audio/` (ingen grafikkort-användning) |
| `rg_start.cmd` | Startar kedjan fristående via jobbsystemet, så att den överlever att Claude-sessionen slutar |

Grafikkortet delas med andra spel. Kedjan står därför i kön (`D:\GamesProjects\_lock\KO.md`, raden «Raingutter-ljud»),
och `jobb.mjs kor` väntar på turen, skickar hjärtslag och tar bort raden när kedjan är klar.

Loggarna ligger i `D:\GamesProjects\ai-ljud\`: `ut-rg-kedja.log` (hela kedjan), `ut-rg-musik-<låt>.log`, `ut-rg-sfx.log`,
`ut-rg-valj.log` och `ut-rg-kontroll.log` (längd och ljudstyrka för varje färdig fil).

## Köra om

Färdiga filer hoppas över, så en avbruten kedja fortsätter där den slutade.

```bash
# 1. se vad som skulle göras (ingen modell, inget lås)
bash /d/GamesProjects/ai-ljud/rg_kedja.sh --torr

# 2. ställ dig sist i grafikkortskön och starta kedjan fristående
node D:/GamesProjects/kontrolltorn/app/jobb/jobb.mjs ny --ko gpu --session "Raingutter Gardens" \
  --jobb "Raingutter-ljud: rg_kedja.sh – 3 låtar (ACE-Step) + 26 ljud × 3 (Stable Audio)" --tid "~60 min"
powershell -NoProfile -Command "Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{CommandLine='cmd.exe /c D:\GamesProjects\ai-ljud\rg_start.cmd gpu:<nr>'}"
```

Göra om enstaka ljud eller låtar (radera först de gamla wav-filerna i `ut-rg/`, eller ge nya frön med `--fran 4`):

```bash
cd /d/GamesProjects/ai-ljud
SANTA_LAS_I_SKRIPTET=1 venv/Scripts/python.exe santa_kor.py venv/Scripts/python.exe gen_rg_sfx.py vrid pump --fran 4
SANTA_LAS_I_SKRIPTET=1 venv/Scripts/python.exe santa_kor.py venv-ace/Scripts/python.exe gen_rg_musik.py tak --fro 3
```

Kör de här bara när det är din tur i kön.

Välja och koda för hand, utan grafikkortet:

```bash
cd /d/GamesProjects/ai-ljud
venv-ace/Scripts/python.exe rg_valj.py analys            # mått och spektrogram (ut-rg/sfx/ark_*.png) + förslag
venv-ace/Scripts/python.exe rg_valj.py koda vrid=2 pump=4
venv-ace/Scripts/python.exe rg_valj.py musik tak=2       # tak=2@8: slingan börjar 8 s in
venv-ace/Scripts/python.exe rg_valj.py kontroll          # varnar för tysta, för korta eller saknade filer
```

Det automatiska valet sparas i `ai-ljud/ut-rg/val.json`, och musiksömmarna i `ai-ljud/ut-rg/musik/slinga.json`.
