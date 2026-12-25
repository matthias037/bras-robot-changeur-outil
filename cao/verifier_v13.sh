#!/usr/bin/env bash
# Génère la CAO dans FreeCAD et la contrôle, avant de la construire dans NØDE CAD :
#   lots -> interférences à l'arrêt, trajets de câbles, sortie du câble de chaque servo -> interférences en mouvement
#   -> assemblage et études de mouvement -> efforts -> STL -> nomenclature.
# FREECADCMD : chemin de freecadcmd (par défaut, celui du PATH, sinon celui de l'application macOS).
# SANS_BALAYAGE=1 : saute le contrôle en mouvement.
# Ne pas lancer pendant pipeline_v13.sh, qui lit lots_v13/.
cd "$(dirname "$0")" || exit 2
FC="${FREECADCMD:-$(command -v freecadcmd || command -v FreeCADCmd || echo /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd)}"
[ -x "$FC" ] || { echo "freecadcmd introuvable : donner son chemin dans FREECADCMD"; exit 2; }
export FREECADCMD="$FC"
mkdir -p build_v13
fc() {                                             # fc script.py [variables globales, en JSON] [suffixe du journal]
  local log="build_v13/fc_$(basename "$1" .py)${3:+_$3}.log"
  SCRIPT="$1" GLOBALS="$2" "$FC" "$PWD/lancer_fc.py" > "$log" 2>&1
  grep -q "^FIN OK" "$log" || { echo "ÉCHEC de $1 : voir cao/$log"; tail -15 "$log"; return 3; }
}
fc gen_v13.py || exit 3
grep -E "Corps invalides|Alertes de fixation|sans passage" build_v13/fc_gen_v13.log
# contrôles indépendants, lancés ensemble
PIDS=()
for k in 0 1 2 3; do fc interferences_v13.py "{\"PART\": $k, \"NPART\": 4}" $k & PIDS+=($!); done
fc cables_v13.py & PIDS+=($!)
fc sorties_servos_v13.py & PIDS+=($!)
KO=0; for p in "${PIDS[@]}"; do wait "$p" || KO=1; done
[ $KO = 0 ] || exit 5
N=$(cat build_v13/fc_interferences_v13_[0-3].log | grep -c "<->")
cat build_v13/fc_interferences_v13_[0-3].log | grep "<->"
echo "interférences à l'arrêt : $N"
grep -E "trajets libres|BLOQUÉ" build_v13/fc_cables_v13.log
grep -E "sorties de câble libres|BLOQUÉ" build_v13/fc_sorties_servos_v13.log
[ "$N" = 0 ] && ! grep -q "BLOQUÉ" build_v13/fc_cables_v13.log build_v13/fc_sorties_servos_v13.log || { echo "ÉCHEC d'un contrôle : ci-dessus"; exit 5; }
if [ -z "$SANS_BALAYAGE" ]; then
  ./balayage.sh || { echo "ÉCHEC : collisions ci-dessus"; exit 4; }
fi
# assemblage et études de mouvement, avec l'export des images de l'animation (le balayage écrit ces deux lots sans lui)
fc gen_assemblage_v13.py '{"ANIM": "anim_v13", "CAM": {"target": [-30, -40, 90], "yaw": -0.75, "pitch": 0.48, "distance": 1750, "fov": 0.5}}' || exit 3
fc calculs_v13.py || exit 3
fc fabrication_v13.py || exit 3
grep -oE "STL écrits : [0-9]*|STL ORPHELIN.*" build_v13/fc_fabrication_v13.log
python3 nomenclature_v13.py || exit 3
echo "VÉRIFICATION TERMINÉE"
