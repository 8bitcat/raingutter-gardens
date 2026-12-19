#!/usr/bin/env bash
# Väntar tills 1.1 (hos Apple sedan 17 dec) är ute och skickar sedan in 1.2 «Let It Rain: Pipe Puzzle» med köpet
# Wrens garderob och topplistan Veckans storm i samma inskick. När 1.2 är ute skickas PPO-testet och startas.
# Kopierad från NapMaximizer/tools/vanta-och-skicka.sh 2026-12-19 (App Store-läget: «lita inte på att någon väcker dig»).
#   bash tools/vanta-och-skicka.sh            (startas dolt av tools/vanta-och-skicka.cmd, loggar till vanta-och-skicka.log)
# Läget läses med app/tools/vanta-lage.mjs (ett anrop, tar hänsyn till _lock/asc-paus.json) var 30:e minut, eftersom
# asc-app.mjs koll gör hundratals anrop och nyckeln är strypt (429).
# PPO-testet går på versionen som är ute och avbryts om en ny version släpps. Därför skickas det på 1.2 när 1.2 är ute,
# inte på 1.1 (asc-ppo.mjs stoppar ändå så länge en nyare version väntar hos Apple).
# Avvisas en version stannar skriptet med «STOPP», och då ska en session läsa avvisningen och rätta.
set -u
cd "$(dirname "$0")/.."
FORRA=1.1; NASTA=1.2; BYGGE=5
lage() { node app/tools/vanta-lage.mjs lage "$1" 2>/dev/null; }
vanta() { # vanta <version> [godkand]
  while true; do
    l=$(lage "$1"); echo "$(date '+%m-%d %H:%M') $1: ${l:-okänt (ASC-paus eller inget svar)}"
    case "$l" in
      READY_FOR_SALE|READY_FOR_DISTRIBUTION) return 0 ;;
      PENDING_DEVELOPER_RELEASE|PROCESSING_FOR_APP_STORE) [ "${2:-}" = godkand ] && return 0 ;;
      REJECTED|METADATA_REJECTED|INVALID_BINARY|DEVELOPER_REJECTED) echo "STOPP: $1 är $l – läs avvisningen i ASC och rätta"; exit 1 ;;
    esac
    sleep 1800
  done
}
forsok() { for f in 1 2 3; do "$@" && return 0; echo "($* misslyckades, försök $f av 3, väntar 5 min)"; sleep 300; done; echo "STOPP: $* gick inte efter tre försök"; exit 1; }

L=$(lage "$NASTA")
if [ -z "$L" ] || [ "$L" = PREPARE_FOR_SUBMISSION ]; then
  vanta "$FORRA"
  echo "== $FORRA är ute, skickar in $NASTA"
  forsok node app/tools/asc-app.mjs nyversion --version "$NASTA"
  for steg in info version "bilder --om" granskning bygge; do forsok node app/tools/asc-app.mjs $steg; done
  b=$(node app/tools/vanta-lage.mjs bygge "$NASTA")
  [ "$b" = "$BYGGE" ] || { echo "STOPP: $NASTA har bygge '${b}', inte $BYGGE – koppla rätt bygge och skicka in för hand"; exit 1; }
  forsok node app/tools/asc-gamecenter.mjs version --version "$NASTA"
  forsok node app/tools/asc-gamecenter.mjs inskick --version "$NASTA"
  forsok node app/tools/asc-app.mjs skicka
  sleep 30
  echo "$(date '+%m-%d %H:%M') $NASTA: $(lage "$NASTA")"
  node app/tools/asc-app.mjs inskick 2>&1 | tail -8
  node app/tools/asc-testflight.mjs --bundle io.eightbitcat.raingutter 2>&1 | tail -8
  echo "KLART: $NASTA inskickad med bygge $BYGGE (id ovan)"
fi
vanta "$NASTA"
forsok node app/tools/asc-ppo.mjs skicka "$NASTA"
for i in $(seq 1 96); do
  node app/tools/asc-ppo.mjs starta "$NASTA" 2>&1 | tee /dev/stderr | grep -q "✓" && { echo "KLART: PPO-testet går"; exit 0; }
  sleep 1800
done
echo "STOPP: PPO-testet godkändes inte inom två dygn – kör node app/tools/asc-ppo.mjs lage"
