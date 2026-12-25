#!/usr/bin/env bash
# Construction complète de la V1.3 dans NØDE CAD : lots géométriques, assemblage, mouvements, vues.
# Usage : ./pipeline_v13.sh [premier lot à refaire, 1 à 10 ; 11 = seulement l'assemblage et les mouvements]
# NODE_CAD_CLI : chemin de node-cad-cli, version 0.61 ou plus récente (par défaut, celui du PATH).
cd "$(dirname "$0")" || exit 2
export NODE_CAD_CLI="${NODE_CAD_CLI:-node-cad-cli}" LOTS="$PWD/lots_v13" BUILD="$PWD/build_v13"
command -v "$NODE_CAD_CLI" >/dev/null || { echo "node-cad-cli introuvable : donner son chemin dans NODE_CAD_CLI"; exit 2; }
if [ "${1:-1}" -le 10 ]; then python3 -u construire.py "${1:-1}" || exit 3; fi
debut=$(date +%s)
nice -n 5 "$NODE_CAD_CLI" run lots_v13/11_assemblage.json --in build_v13/c10.nodecad --save build_v13/c11.nodecad --results --timings --json-out build_v13/r11.json --quiet --validation off > build_v13/e11.txt 2>&1
code=$?
echo "ÉTAPE 11 : code $code en $(( $(date +%s) - debut )) s"
[ $code -eq 0 ] || { tail -c 1500 build_v13/e11.txt; exit 4; }
python3 -u mouvements_v13.py || exit 4                   # étape 12, phases contrôlées en parallèle
python3 analyse_r12.py build_v13/r12.json || exit 4      # arrêt si une collision est réelle ou si un contrôle est incomplet
python3 -u vues_v13.py || exit 4
echo "PIPELINE TERMINÉ"
