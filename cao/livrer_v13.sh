#!/usr/bin/env bash
# Rassemble les livrables de la V1.3 dans les dossiers du dépôt (modele/, docs/images/, nomenclature/), après pipeline_v13.sh,
# et l'export URDF dans simulation/ (ignoré par git : il est publié à part, dans la Release).
# NODE_CAD_CLI : chemin de node-cad-cli, version 0.61 ou plus récente (par défaut, celui du PATH).
cd "$(dirname "$0")" || exit 2
CLI="${NODE_CAD_CLI:-node-cad-cli}"
D=".."
IMG="$D/docs/images"
mkdir -p "$D/modele" "$IMG" "$D/simulation/urdf"
cp build_v13/c11.nodecad "$D/modele/Cellule_V1.3_pose_origine.nodecad"
cp build_v13/c12.nodecad "$D/modele/Cellule_V1.3_avec_etudes_de_mouvement.nodecad"
cp vues_v13/*.png "$IMG/"
echec() { echo "ÉCHEC : $1"; touch build_v13/livraison_ko; }
rm -f build_v13/livraison_ko
# animation : 6 phases bout à bout
rm -rf anim_tmp && mkdir anim_tmp && k=0
for ph in 1 2 3 4 5 6; do
  for f in anim_v13/phase$ph/frame-*.png; do k=$((k+1)); cp "$f" "anim_tmp/f$(printf %04d $k).png"; done
done
echo "animation : $k images"
( ffmpeg -y -loglevel error -framerate 20 -i anim_tmp/f%04d.png -vf "pad=ceil(iw/2)*2:ceil(ih/2)*2" -c:v libx264 -pix_fmt yuv420p -crf 20 "$IMG/Animation_V1.3_tri_et_changement_outil.mp4" && echo "mp4 ok" || echec "mp4" ) &
( ffmpeg -y -loglevel error -framerate 20 -i anim_tmp/f%04d.png -vf "fps=12,scale=760:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=110[p];[b][p]paletteuse=dither=bayer:bayer_scale=4" "$IMG/Animation_V1.3_tri_et_changement_outil.gif" && echo "gif ok" || echec "gif" ) &
# exports
( nice -n 8 "$CLI" run --in build_v13/c11.nodecad --out "$D/modele/Cellule_V1.3.step" >/dev/null 2>&1 && echo "STEP ok" || echec "STEP" ) &
( nice -n 8 "$CLI" run --in build_v13/c11.nodecad --out "$D/simulation/urdf/robot_v13.urdf" >/dev/null 2>&1 && echo "URDF ok" || echec "URDF" ) &
python3 nomenclature_v13.py || echec "nomenclature"
wait
rm -rf anim_tmp
[ -e build_v13/livraison_ko ] && { rm build_v13/livraison_ko; echo "LIVRAISON INCOMPLÈTE"; exit 4; }
echo "LIVRAISON TERMINÉE"
