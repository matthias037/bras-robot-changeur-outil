# -*- coding: utf-8 -*-
"""Dossier de fabrication de la V1.3 (à la manière du SO-ARM102) : un STL par pièce imprimée, rangé par sous-ensemble,
et un guide d'impression (profil de réglage par type de pièce, masse, quantité). À lancer dans FreeCAD."""
import os, re, json, collections
import Part, Mesh, MeshPart
from FreeCAD import Vector as V

# Dossier cao/ du dépôt (celui de ce script). Si le code est lancé par exec() sans __file__,
# on prend la variable d'environnement CAO_DIR, sinon le dossier courant.
_f = globals().get("__file__")
CAO = os.path.dirname(os.path.abspath(_f)) if _f else os.path.abspath(os.environ.get("CAO_DIR", os.getcwd()))
DEPOT = os.path.dirname(CAO)                       # racine du dépôt
LOTS = os.path.join(CAO, "lots_v13") + os.sep
OUTD = globals().get("OUTD", os.path.join(DEPOT, "fabrication"))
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

# profils d'impression (repris des réglages publiés du SO-ARM102, adaptés à nos matières)
PROFILS = collections.OrderedDict([
    ("A", ("Porteur PET-CF", "PET-CF (Fiberon PET-CF17 ou équivalent)", "0,20 mm", "6", "6 / 6", "30 % cubique",
           "Recuit conseillé 1 h à 65-70 °C (fluage divisé par 10 dans les essais du SO-ARM102), sauf pièces exposées aux chocs.")),
    ("B", ("Denture et came", "PET-CF", "0,16 mm", "4", "5 / 5", "100 %", "Pignons, crémaillères, cames, mors : remplissage plein, comme conseillé pour la pince du SO-ARM102.")),
    ("C", ("Coque PETG", "PETG gris clair (proche RAL 7035)", "0,20 mm", "4", "4 / 4", "25 % gyroïde", "Coques porteuses visibles : face de jointure à plat sur le plateau.")),
    ("D", ("Carter PLA mat", "PLA mat gris clair", "0,20 mm", "3", "4 / 4", "15 % gyroïde", "Carters, capots, trappes, repères : pièces d'aspect.")),
    ("E", ("Bras maître PLA", "PLA", "0,20 mm", "3", "4 / 4", "15 % gyroïde", "Le bras maître ne porte rien : léger et rapide à imprimer.")),
    ("F", ("Souple TPU", "TPU 95A", "0,20 mm", "3", "3 / 3", "100 %", "Patins de mors, embout, patins antidérapants.")),
])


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
    s.translate(V(-bb.XMin, -bb.YMin, -bb.ZMin))                      # pièce ramenée à l'origine (orientation laissée au trancheur)
    m = MeshPart.meshFromShape(Shape=s, LinearDeflection=0.05, AngularDeflection=0.3, Relative=False)
    fn = safe(("%s %s" % (num, b)).strip()) + ".stl"
    m.write(os.path.join(d, fn))
    rows.append(dict(lot=LOTN[lot], num=num, nom=b, ref=ref, mat=c["mat"], profil=pr, masse=c["volume"] * RHO[c["mat"]] * (2.0 if pr in ("B", "F") and c["mat"] != "TPU" else 1.0),
                     dims="%.0f × %.0f × %.0f" % (bb.XLength, bb.YLength, bb.ZLength), fichier="STL/%s/%s" % (LOTN[lot], fn)))

# guide d'impression (Markdown)
MATN = {"PETCF": "PET-CF", "PETG": "PETG", "PLA": "PLA", "TPU": "TPU 95A"}
L = ["# Guide d'impression de la V1.3", "",
     "Un fichier STL par pièce imprimée, rangé par sous-ensemble dans `STL/`. Les pièces sont ramenées à l'origine ; "
     "l'orientation se choisit dans le trancheur (conseils ci-dessous). Masses : volume CAO × densité, à 50 % de matière "
     "pour les profils A, C, D, E et pleines pour les dentures (B) et le TPU (F). Réglages inspirés de ceux publiés pour le "
     "SO-ARM102 (Robonine), à valider sur une première impression.", "",
     "## Profils de réglage", "",
     "| Profil | Usage | Matière | Couche | Parois | Dessus / dessous | Remplissage | Remarque |", "|---|---|---|---|---|---|---|---|"]
for k, (u, mat, h, w, tb, inf, rem) in PROFILS.items():
    L.append("| **%s** | %s | %s | %s | %s | %s | %s | %s |" % (k, u, mat, h, w, tb, inf, rem))
tot = collections.defaultdict(float)
for r in rows:
    tot[r["mat"]] += r["masse"]
L += ["", "## Filament", "", "| Matière | Pièces | Masse CAO | Avec 30 % de marge |", "|---|---|---|---|"]
for mat in ("PETCF", "PETG", "PLA", "TPU"):
    n = sum(1 for r in rows if r["mat"] == mat)
    L.append("| %s | %d | %.0f g | %.0f g |" % (MATN[mat], n, tot[mat], tot[mat] * 1.3))
L += ["", "## Conseils d'orientation", "",
      "- **Demi-coques de tourelle, de bras et d'avant-bras** : face de jointure à plat sur le plateau, supports arborescents dans la coque.",
      "- **Arbres creux et plateau de tourelle** : axe vertical, bride ou plateau en bas.",
      "- **Pignons, poulies, disque à cames** : à plat, denture verticale (aucun support).",
      "- **Mors de verrou et mors de pince** : couchés sur leur grande face, la pointe à 45° vers le haut.",
      "- **Plaques outils** : face de couplage sur le plateau (planéité de la face d'appui du changeur).",
      "- **Corps de pince et boîtier du changeur** : ouverture vers le haut, supports dans les logements de servo.",
      "- **Pièces longues** : lignes de couche dans le sens de la longueur, comme conseillé pour le SO-ARM102.", "",
      "## Liste des pièces", "", "| Sous-ensemble | Repère | Pièce | Matière | Profil | Encombrement (mm) | Masse (g) | Fichier |",
      "|---|---|---|---|---|---|---|---|"]
for r in rows:
    L.append("| %s | %s | %s | %s | %s | %s | %.0f | `%s` |" % (r["lot"][3:], r["num"], r["nom"], MATN[r["mat"]], r["profil"], r["dims"], r["masse"], r["fichier"]))
open(os.path.join(OUTD, "Guide_impression_V1.3.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
json.dump(dict(pieces=len(rows), masses={MATN[k]: round(v) for k, v in tot.items()}), open(LOTS + "fabrication.json", "w"), ensure_ascii=False)
print("STL écrits :", len(rows), "| masses (g) :", {MATN[k]: round(v) for k, v in tot.items()})
