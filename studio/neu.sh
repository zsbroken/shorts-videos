#!/bin/sh
# neues Video:  sh studio/neu.sh ordner Dateiname NN     (aus /home/claude/vs)
set -e; cd "$(dirname "$0")/.."; D=$1; N=$2; B=$3; mkdir -p "$D"; for f in kl.wav sprich2.py zeitplan.py check.py probe.py fertig.sh; do cp -n z873/$f "$D"/ || true; done
sed -i "s/bild36/bild$B/g; s/mix36/mix$B/g; s/Zimmer_873/$N/g" "$D/probe.py" "$D/fertig.sh"
grep -q drehbuch "$D/fertig.sh" || sed -i '1i python3 ../studio/drehbuch.py laenge || exit 1' "$D/fertig.sh"
cat > "$D/stimme.sh" <<'X'
python3 ../studio/drehbuch.py start || exit 1
python3 sprich2.py > sprich.log 2>&1 && python3 zeitplan.py > zp.log 2>&1 && python3 ../studio/drehbuch.py laenge >> zp.log
X
echo "Ordner $D bereit"
