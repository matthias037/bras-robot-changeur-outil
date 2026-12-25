# -*- coding: utf-8 -*-
"""Contrôle des interférences à l'arrêt : volume commun de chaque couple de corps, dans la pose d'origine.
Lancer après gen_v13.py : SCRIPT=interferences_v13.py freecadcmd lancer_fc.py. GLOBALS : PART et NPART pour répartir les couples
entre plusieurs processus (verifier_v13.sh en lance 4)."""
import json, os
import Part
D = globals().get("D", os.path.join(os.path.dirname(os.path.abspath(__file__)), "lots_v13") + os.sep)
comp = Part.Shape(); comp.read(D + "reference.brep")
names = json.load(open(D + "ordre_corps.json", encoding="utf-8"))
sh = comp.childShapes()
PART, NPART = globals().get("PART", 0), globals().get("NPART", 1)      # pour répartir les couples entre plusieurs processus
n = 0
for i in range(PART, len(sh), NPART):
    bi = sh[i].BoundBox
    for j in range(i + 1, len(sh)):
        if bi.intersect(sh[j].BoundBox):
            v = sh[i].common(sh[j]).Volume
            if v > 0.05:
                n += 1
                print("%-42s <-> %-42s %.2f mm3" % (names[i], names[j], v))
print("couples en interférence :", n)
