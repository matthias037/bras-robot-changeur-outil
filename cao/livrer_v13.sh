#!/bin/zsh
# Rassemble les livrables de la V1.3 dans les dossiers du dépôt (modele/, docs/images/, nomenclature/)
# et dans simulation/ (URDF, ignoré par git : il est publié à part, dans la Release).
# NODECAD_CLI : chemin de node-cad-cli (par défaut, celui trouvé dans le PATH).
cd "$(dirname "$0")" || exit 2
CLI="${NODECAD_CLI:-node-cad-cli}"
D=".."
IMG="$D/docs/images"
mkdir -p "$D/modele" "$IMG" "$D/simulation"
cp build_v13/c11.nodecad "$D/modele/Cellule_V1.3_pose_origine.nodecad"
cp build_v13/c12.nodecad "$D/modele/Cellule_V1.3_avec_etudes_de_mouvement.nodecad"
cp vues_v13/*.png "$IMG/"
# le poignet et le changeur se lisent mieux en pose d'origine (outil horizontal)
nice -n 5 "$CLI" snapshot --in build_v13/c11.nodecad --out "$IMG/05_poignet_changeur.png" --width 1600 --height 1000 \
  --camera '{"target":[235,0,350],"yaw":-0.55,"pitch":0.25,"distance":520,"fov":0.5}' --no-axes --no-grid >/dev/null 2>&1 && echo "vue 05 (pose d'origine) : ok"
# vue écorchée
nice -n 5 "$CLI" run lots_v13/13_ecorche.json --in build_v13/c11.nodecad --save build_v13/ecorche.nodecad --quiet --validation off >/dev/null 2>&1
for v in "08_ecorche_robot:{\"target\":[40,0,220],\"yaw\":-0.80,\"pitch\":0.28,\"distance\":980,\"fov\":0.5}" "09_ecorche_cote_courroies:{\"target\":[40,0,220],\"yaw\":-2.55,\"pitch\":0.28,\"distance\":980,\"fov\":0.5}"; do
  n=${v%%:*}; c=${v#*:}
  nice -n 5 "$CLI" snapshot --in build_v13/ecorche.nodecad --out "$IMG/$n.png" --width 1600 --height 1000 --camera "$c" --no-axes --no-grid >/dev/null 2>&1 && echo "vue $n : ok"
done
# animation : 6 phases bout à bout
rm -rf anim_tmp && mkdir anim_tmp && k=0
for ph in anim_v13/phase1 anim_v13/phase2 anim_v13/phase3 anim_v13/phase4 anim_v13/phase5 anim_v13/phase6; do
  for f in $(ls $ph/frame-*.png | sort); do k=$((k+1)); cp "$f" anim_tmp/f$(printf %04d $k).png; done
done
ffmpeg -y -loglevel error -framerate 20 -i anim_tmp/f%04d.png -vf "pad=ceil(iw/2)*2:ceil(ih/2)*2" -c:v libx264 -pix_fmt yuv420p -crf 20 "$IMG/Animation_V1.3_tri_et_changement_outil.mp4"
ffmpeg -y -loglevel error -framerate 20 -i anim_tmp/f%04d.png -vf "fps=12,scale=760:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=110[p];[b][p]paletteuse=dither=bayer:bayer_scale=4" "$IMG/Animation_V1.3_tri_et_changement_outil.gif"
echo "animation : $k images"
# exports
nice -n 8 "$CLI" run --in build_v13/c11.nodecad --out "$D/modele/Cellule_V1.3.step" >/dev/null 2>&1 && echo "STEP ok"
mkdir -p "$D/simulation/urdf" && nice -n 8 "$CLI" run --in build_v13/c11.nodecad --out "$D/simulation/urdf/robot_v13.urdf" >/dev/null 2>&1 && echo "URDF ok"
python3 nomenclature_v13.py
echo "LIVRAISON TERMINÉE"
