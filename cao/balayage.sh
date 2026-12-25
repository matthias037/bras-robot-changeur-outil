#!/usr/bin/env bash
# Contrôle des interférences en mouvement, réparti sur 8 processus FreeCAD. Usage : [DECAL=degrés] ./balayage.sh
# DECAL : erreur volontaire sur les pignons, pour vérifier que le contrôle la voit.
cd "$(dirname "$0")" || exit 2
FC="${FREECADCMD:-$(command -v freecadcmd || command -v FreeCADCmd || echo /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd)}"
[ -x "$FC" ] || { echo "freecadcmd introuvable : donner son chemin dans FREECADCMD"; exit 2; }
mkdir -p build_v13; rm -f lots_v13/balayage_[0-7].json
for k in 0 1 2 3 4 5 6 7; do
  SCRIPT=balayage_v13.py GLOBALS="{\"PART\": $k, \"NPART\": 8, \"DECAL\": ${DECAL:-0}}" "$FC" "$PWD/lancer_fc.py" > build_v13/fc_balayage_$k.log 2>&1 &
done
wait
python3 - <<'PY'
import json, sys, os
R = {}
for k in range(8):
    f = "lots_v13/balayage_%d.json" % k
    if not os.path.exists(f):
        sys.exit("balayage : la partie %d n'a pas abouti, voir cao/build_v13/fc_balayage_%d.log" % (k, k))
    for ph, a, b, v, ii in json.load(open(f, encoding="utf-8")):
        r = R.setdefault((ph, a, b), [0.0, []]); r[0] = max(r[0], v); r[1] += ii
    os.remove(f)
for (ph, a, b), (v, ii) in sorted(R.items(), key=lambda t: -t[1][0]):
    print("%-12s %-34s %-34s %8.2f mm3  poses %s..%s (%d)" % (ph, a, b, v, min(ii), max(ii), len(ii)))
print("interférences en mouvement :", len(R))
sys.exit(1 if R else 0)
PY
