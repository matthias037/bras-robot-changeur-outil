#!/bin/zsh
# Vues de présentation de la V1.3 rendues par NØDE CAD (par défaut build_v13/c12.nodecad).
# NODECAD_CLI : chemin de node-cad-cli (par défaut, celui trouvé dans le PATH).
cd "$(dirname "$0")" || exit 2
CLI="${NODECAD_CLI:-node-cad-cli}"
IN=${1:-build_v13/c12.nodecad}
OUTD=${2:-vues_v13}
mkdir -p "$OUTD"
vue() { nice -n 5 "$CLI" snapshot --in "$IN" --out "$OUTD/$1.png" --width ${3:-1600} --height ${4:-1000} --camera "$2" --no-axes --no-grid >/dev/null 2>&1 && echo "vue $1 : ok" || echo "vue $1 : ÉCHEC"; }
vue 01_cellule            '{"target":[-30,-40,90],"yaw":-0.75,"pitch":0.48,"distance":1750,"fov":0.5}'
vue 02_vue_de_dessus      '{"target":[-35,-35,0],"yaw":0.0,"pitch":1.5707963,"distance":2100,"fov":0.5}'
vue 03_robot              '{"target":[40,0,220],"yaw":-0.80,"pitch":0.28,"distance":980,"fov":0.5}'
vue 04_robot_cote_courroies '{"target":[40,0,220],"yaw":-2.55,"pitch":0.28,"distance":980,"fov":0.5}'
vue 05_poignet_changeur   '{"target":[150,20,330],"yaw":-0.55,"pitch":0.25,"distance":520,"fov":0.5}'
vue 06_rateliers          '{"target":[120,-190,90],"yaw":-0.58,"pitch":0.32,"distance":640,"fov":0.5}'
vue 07_bras_maitre        '{"target":[-200,-300,140],"yaw":-0.55,"pitch":0.35,"distance":700,"fov":0.5}'
