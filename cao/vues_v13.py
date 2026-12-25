# -*- coding: utf-8 -*-
"""Vues de présentation de la V1.3 rendues par NØDE CAD.

Une image isolée demande 2 à 3 min de calcul, car chaque commande « snapshot » recalcule toute la cellule. Ici, chaque fichier n'est
ouvert qu'une fois et toutes ses vues sortent d'un coup, par motion.export_animation : la dernière image de l'étude 6 pour la cellule
en service, un axe J1 qui ne bouge pas pour la pose d'origine. Les fichiers .nodecad ne sont pas modifiés.
Usage : python3 vues_v13.py [dossier de sortie, par défaut vues_v13]"""
import json, os, shutil, subprocess, sys, tempfile, time
from multiprocessing.pool import ThreadPool

H = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(H, "build_v13")
CLI = os.environ.get("NODE_CAD_CLI", "node-cad-cli")
OUT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(H, "vues_v13"))
TMP = tempfile.mkdtemp(prefix="vues_")


def cam(cible, yaw, pitch, distance):
    return {"target": cible, "yaw": yaw, "pitch": pitch, "distance": distance, "fov": 0.5}


ROBOT = cam([40, 0, 220], -0.80, 0.28, 980)
COURROIES = cam([40, 0, 220], -2.55, 0.28, 980)
SERVICE = {"01_cellule": cam([-30, -40, 90], -0.75, 0.48, 1750), "02_vue_de_dessus": cam([-35, -35, 0], 0.0, 1.5707963, 2100),
           "03_robot": ROBOT, "04_robot_cote_courroies": COURROIES,
           "06_rateliers": cam([120, -190, 90], -0.58, 0.32, 640), "07_bras_maitre": cam([-265, -330, 125], -0.55, 0.38, 860),
           "10_ecran_tactile": cam([-385, -405, 55], -0.35, 0.72, 430)}
ORIGINE = {"05_poignet_changeur": cam([235, 0, 350], -0.55, 0.25, 520)}          # le changeur se lit mieux outil horizontal
ECORCHE = {"08_ecorche_robot": ROBOT, "09_ecorche_cote_courroies": COURROIES}
etude = [c["params"]["study"] for c in json.load(open(os.path.join(H, "lots_v13", "12_mouvements.json"), encoding="utf-8"))["commands"]
         if c["command"] == "motion.play"][-1]
transparences = json.load(open(os.path.join(H, "lots_v13", "13_ecorche.json"), encoding="utf-8"))["commands"]


def image(nom, camera, mouvement):
    return {"command": "motion.export_animation",
            "params": dict(mouvement, path=os.path.join(TMP, nom), samples=2, width=1600, height=1000, grid=False, axes=False, camera=camera)}


def rend(tache):
    nom, fichier, commandes = tache
    f = os.path.join(TMP, nom + ".json")
    json.dump({"commands": commandes}, open(f, "w", encoding="utf-8"), ensure_ascii=False)
    t = time.time()
    p = subprocess.run(["nice", "-n", "5", CLI, "run", f, "--in", os.path.join(B, fichier), "--quiet", "--validation", "off"],
                       capture_output=True, text=True)
    print("  %-8s code %d en %.0f s" % (nom, p.returncode, time.time() - t), flush=True)
    return p.returncode, (p.stdout + p.stderr)[-1000:]


fixe = {"joint": "J1", "from": 0, "to": 0.001}
taches = [("service", "c12.nodecad", [image(n, c, {"study": etude}) for n, c in SERVICE.items()]),
          ("origine", "c11.nodecad", [image(n, c, fixe) for n, c in ORIGINE.items()] + transparences + [image(n, c, fixe) for n, c in ECORCHE.items()])]
with ThreadPool(2) as pool:
    for code, texte in pool.map(rend, taches):
        if code:
            print(texte)
            sys.exit(4)
os.makedirs(OUT, exist_ok=True)
noms = list(SERVICE) + list(ORIGINE) + list(ECORCHE)
for n in noms:
    images = sorted(os.listdir(os.path.join(TMP, n)))
    shutil.copy(os.path.join(TMP, n, images[-1]), os.path.join(OUT, n + ".png"))
shutil.rmtree(TMP)
print("vues :", len(noms), "dans", OUT)
