# Varianten för bygget i WSL (kopierat från mobilfabriken/ios-linux, 2026-12-13). Raingutter Gardens har bara en variant.
#   . ios-linux/variant.sh [raingutter]     sätter VARIANT APPNAMN BUNDLE APPID NAMN SCHEMA
# APPNAMN = SwiftPM-produkten (körbara filen, modulen, ~/xt/<APPNAMN>, ~/xt/ut/<APPNAMN>.ipa).
# APPID = appens Apple ID i App Store Connect.
VARIANT=${1:-raingutter}
case "$VARIANT" in
  raingutter) APPNAMN=Raingutter; BUNDLE=io.eightbitcat.raingutter; APPID=6846880020; NAMN="Raingutter Gardens"; SCHEMA=raingutter ;;
  *) echo "okänd variant «$VARIANT» (raingutter)" >&2; return 1 2>/dev/null || exit 1 ;;
esac
export VARIANT APPNAMN BUNDLE APPID NAMN SCHEMA
