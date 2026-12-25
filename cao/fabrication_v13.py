# -*- coding: utf-8 -*-
"""Dossier de fabrication de la V1.3 (à la manière du SO-ARM102) : un STL par pièce imprimée, rangé par sous-ensemble
dans fabrication/STL/, et la liste des pièces avec leurs réglages (lots_v13/fabrication.json).
Lancer : SCRIPT=fabrication_v13.py freecadcmd lancer_fc.py"""
import os, re, json, collections
import Part, Mesh, MeshPart
from FreeCAD import Vector as V

CAO = os.path.dirname(os.path.abspath(__file__))                    # dossier cao/ du dépôt
LOTS = os.path.join(CAO, "lots_v13") + os.sep
OUTD = globals().get("OUTD", os.path.join(os.path.dirname(CAO), "fabrication"))
corps = json.load(open(LOTS + "corps.json", encoding="utf-8"))
ordre = json.load(open(LOTS + "ordre_corps.json", encoding="utf-8"))
att = json.load(open(LOTS + "attendus.json", encoding="utf-8"))
comp = Part.Shape()
comp.read(LOTS + "reference.brep")
SH = dict(zip(ordre, comp.childShapes()))
RHO = {"PLA": 0.62e-3, "PETG": 0.66e-3, "PETCF": 0.70e-3, "TPU": 1.21e-3}
LOTN = {"01_embase": "01 Embase", "02_tourelle": "02 Tourelle", "03_bras": "03 Bras", "04_avant_bras": "04 Avant-bras",
        "05_poignet": "05 Poignet et changeur", "06_outil1": "06 Pince 1 et ratelier", "07_outil2": "07 Pince a mors larges et ratelier",
        "08_outil3": "08 Poussoir et ratelier", "09_maitre": "09 Bras maitre", "10_cellule": "10 Cellule"}
lot_of, k0 = {}, 0
for a in att:
    for b in ordre[k0:a["corps"]]:
        lot_of[b] = a["lot"]
    k0 = a["corps"]

# profils d'impression, tous en PLA, sauf F
REGLAGE = {"A": "6 parois, cubique 35 %", "B": "plein, 100 %", "C": "4 parois, gyroïde 25 %", "D": "3 parois, 15 %", "E": "3 parois, 15 %",
           "F": "à découper dans du caoutchouc"}
LEGER = re.compile(r"Potence|Repère")                                # imprimés avec le profil léger, comme la cellule
COQUE = re.compile(r"Embase - (platine|guide)|Rotor J5 - fourreau|Maître - capuchon")   # petites pièces : 4 parois, comme les coques


def profil(nom, mat):
    if mat == "TPU":
        return "F"
    if nom.startswith("Maître - "):
        return "E"
    if mat == "PLA":
        return "D"
    if re.search(r"Pignon|Poulie|Disque à cames|Mors de verrou|Mors A|Mors B", nom):
        return "B"
    if mat == "PETCF":
        return "A"
    return "C"


def safe(s):
    s = s.replace("/", "-").replace(":", "").replace("°", "")
    return re.sub(r"\s+", " ", s).strip()


rows = []
for b in ordre:
    c = corps[b]
    if c["mat"] not in RHO:
        continue
    lot = lot_of[b]
    ref = c["ref"]
    num = ref.split(" ")[0] if re.match(r"^\d+\.\d+$", ref.split(" ")[0]) else ""
    pr = profil(b, c["mat"])
    d = os.path.join(OUTD, "STL", LOTN[lot])
    os.makedirs(d, exist_ok=True)
    s = SH[b].copy()
    bb = s.BoundBox
    for x0, x1, y0, y1, z0, z1 in c.get("voiles") or []:              # voiles à casser : ils tiennent un plafond trop bas pour un support
        s = s.fuse(Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0)))
    if c.get("voiles"):
        s = s.removeSplitter()
        assert len(s.Solids) == 1, b
    s.translate(V(-bb.XMin, -bb.YMin, -bb.ZMin))                      # pièce ramenée à l'origine (orientation laissée au trancheur)
    m = MeshPart.meshFromShape(Shape=s, LinearDeflection=0.05, AngularDeflection=0.3, Relative=False)
    fn = safe(("%s %s" % (num, b)).strip()) + ".stl"
    m.write(os.path.join(d, fn))
    rows.append(dict(lot=LOTN[lot], num=num, nom=b, ref=ref, mat=c["mat"], profil=pr, masse=c["volume"] * RHO[c["mat"]] * (2.0 if pr in ("B", "F") and c["mat"] != "TPU" else 1.0),
                     dims="%.0f × %.0f × %.0f" % (bb.XLength, bb.YLength, bb.ZLength), fichier="STL/%s/%s" % (LOTN[lot], fn)))

for r in rows:                                                          # lu par nomenclature_v13.py
    leger = r["lot"] == "10 Cellule" and r["mat"] != "TPU" or LEGER.match(r["nom"])
    r["reglage"] = REGLAGE["D" if leger else "C" if COQUE.match(r["nom"]) else r["profil"]]
json.dump(rows, open(LOTS + "fabrication.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
faits = {os.path.join(OUTD, r["fichier"]) for r in rows}
for d, _s, fs in os.walk(os.path.join(OUTD, "STL")):                      # un STL d'une pièce disparue serait imprimé par erreur
    for f in fs:
        if f.endswith(".stl") and os.path.join(d, f) not in faits:
            print("STL ORPHELIN (pièce disparue de la CAO) :", os.path.relpath(os.path.join(d, f), OUTD))
print("STL écrits :", len(rows))
