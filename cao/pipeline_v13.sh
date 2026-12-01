#!/bin/zsh
# Construction complète de la V1.3 dans NØDE CAD : lots géométriques, assemblage, mouvements, rendus.
# NODECAD_CLI : chemin de node-cad-cli (par défaut, celui trouvé dans le PATH).
cd "$(dirname "$0")" || exit 2
CLI="${NODECAD_CLI:-node-cad-cli}"
export NODECAD_CLI="$CLI" LOTS="$PWD/lots_v13" BUILD="$PWD/build_v13"
python3 -u construire.py ${1:-1} || exit 3
for i in 11 12; do
  src=$( [ $i = 11 ] && echo lots_v13/11_assemblage.json || echo lots_v13/12_mouvements.json )
  [ $i = 12 ] && rm -rf anim_v13 && mkdir -p anim_v13
  debut=$(date +%s)
  nice -n 5 "$CLI" run "$src" --in build_v13/c$((i-1)).nodecad --save build_v13/c$i.nodecad --results --timings --json-out build_v13/r$i.json --quiet --validation off > build_v13/e$i.txt 2>&1
  code=$?
  echo "ÉTAPE $i : code $code en $(( $(date +%s) - debut )) s"
  [ $code -eq 0 ] || { tail -c 1500 build_v13/e$i.txt; exit 4; }
done
./rendus_v13.sh build_v13/c12.nodecad vues_v13
echo "PIPELINE TERMINÉ"
