# -*- coding: utf-8 -*-
"""Nomenclature Excel de la V1.3, générée depuis les corps du modèle NØDE CAD (lots_v13/corps.json).

Règle du projet : tout ce qui s'imprime en 3D sans perte de fonction est imprimé. Les pièces que la CAO décrit encore
en matière du commerce mais qui passent en impression (table IMPRIME) sont converties ici ; chaque pièce restée du
commerce porte sa justification (table RAISONS)."""
import os, json, re
from collections import OrderedDict
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
CAO = os.path.dirname(os.path.abspath(__file__))           # dossier cao/ du dépôt
DEPOT = os.path.dirname(CAO)                                # racine du dépôt
corps = json.load(open(os.path.join(CAO, "lots_v13", "corps.json"), encoding="utf-8"))
RHO = {"PLA": 0.62e-3, "PETG": 0.66e-3, "PETCF": 0.70e-3, "TPU": 1.21e-3, "ALU": 2.70e-3, "MDF": 0.75e-3, "PMMA": 1.19e-3, "ACIER": 7.85e-3,
       "CAOUT": 1.10e-3}
PROC = {"PLA": "Impression 3D PLA mat", "PETG": "Impression 3D PETG", "PETCF": "Impression 3D PET-CF", "TPU": "Impression 3D TPU 95A (souple)",
        "MDF": "Découpe MDF", "PMMA": "Découpe laser PMMA", "ACIER": "Commerce (acier)", "CAOUT": "Commerce (caoutchouc)",
        "COM": "Commerce", "ALU": "Commerce (aluminium)"}
NOM = {"PLA": "PLA", "PETG": "PETG", "PETCF": "PET-CF", "TPU": "TPU 95A", "ALU": "Aluminium", "MDF": "MDF", "PMMA": "PMMA", "ACIER": "Acier",
       "CAOUT": "Caoutchouc", "COM": "Composant du commerce"}
PRINT = ("PETCF", "PETG", "PLA", "TPU")

# pièces passées en impression 3D (référence d'origine -> matière, nouvelle désignation, remarque)
IMPRIME = {
    "5.5 Pêne de verrouillage à rampe 6°": ("PETG", "5.5 Pêne de verrouillage (PETG, PA-CF si disponible)",
                                             "Pièce d'usure imprimée, à réimprimer si marquée"),
    "Patin caoutchouc 0,8 mm": ("TPU", "6.6 Patin de mors", "Imprimé à 100 % de remplissage"),
    "Embout caoutchouc Ø14": ("TPU", "6.7 Embout de poussoir", ""),
    "Patin antidérapant Ø20": ("TPU", "1.9 Patin antidérapant Ø20", ""),
    "Poulie GT2 20 dents alésage 5": ("PETG", "Poulie GT2 20 dents (moyeu sur le palonnier du servo)",
                                      "Couche de 0,12 mm ; poulie alu du commerce en secours"),
    "Compensateur à ressort de traction (corps)": ("PETG", "Compensateur d'épaule - corps",
                                                   "Ressort de traction du commerce logé dedans"),
    "Compensateur à ressort de traction (tige)": ("PETG", "Compensateur d'épaule - tige", ""),
    "Repère de couleur d'outil": ("PLA", "Repère de couleur d'outil", "PLA de la couleur de l'outil"),
    "Étiquette de couleur": ("PLA", "Étiquette de bac", "PLA de la couleur du bac"),
    "2.5 Flasque de convoyeur (PMMA fumé 6)": ("PETG", "2.5 Flasque de convoyeur",
                                               "330 mm : imprimée en 2 moitiés à queue d'aronde"),
    "4.1 Bac de tri (PMMA teinté 3)": ("PETG", "4.1 Bac de tri", "PETG translucide teinté"),
    "2.9 Sole de glissement (MDF 3)": ("PETG", "2.9 Sole de glissement", ""),
}
# pièces restées du commerce : catégorie et justification
RAISONS = [
    (r"contacts à ressort", "Électronique", "Composant électronique ou électrique"),
    (r"Roulement", "Guidage", "Roulement à billes : rigidité et durée de vie des articulations"),
    (r"Courroie|Bande", "Transmission", "Courroie armée : le pas des dents doit rester exact"),
    (r"Bille|Goupille", "Changeur d'outil", "Contacts en acier trempé du couplage : répétabilité, le plastique se marquerait"),
    (r"Tube aluminium", "Guidage", "Tube de guidage des mors : rectitude et glissement qu'une pièce imprimée ne tient pas"),
    (r"Axe fixe|Tige filetée", "Axe", "Axe en flexion : l'acier évite la flèche du rouleau"),
    (r"Plateau", "Support", "870 × 890 mm : trop grand pour une imprimante, sert de table"),
    (r"Élastique|ressort", "Ressort", "Élément élastique du commerce"),
    (r".", "Électronique", "Composant électronique ou électrique"),
]


def raison(ref):
    for rx, cat, txt in RAISONS:
        if re.search(rx, ref):
            return cat, txt


IUT = lambda ref: "IUT" in ref
bom = OrderedDict()
for n, c in corps.items():
    mat, ref, rem, mass = c["mat"], c["ref"], "", c.get("mass")
    if ref in IMPRIME:
        mat, ref, rem = IMPRIME[ref]
        mass = None
    m = mass if mass is not None else c["volume"] * RHO.get(mat, 0)
    if mat not in PRINT:
        rem = raison(ref)[1]
    b = bom.setdefault(ref, dict(ref=ref, qte=0, mat=mat, masse=m, rem=rem, conv=c["ref"] in IMPRIME))
    b["qte"] += 1
order = {"PETCF": 0, "PETG": 1, "PLA": 2, "TPU": 3, "PMMA": 4, "MDF": 5, "ACIER": 6, "ALU": 7, "CAOUT": 8, "COM": 9}


def key(b):
    m = re.match(r"(\d+)\.(\d+)", b["ref"])
    return (order[b["mat"]], (int(m.group(1)), int(m.group(2)), b["ref"]) if m else (99, 0, b["ref"]))


rows = sorted(bom.values(), key=key)
n_tot = sum(b["qte"] for b in rows)
n_imp = sum(b["qte"] for b in rows if b["mat"] in PRINT)
meca = [b for b in rows if b["mat"] in PRINT or raison(b["ref"])[0] != "Électronique"]
n_meca = sum(b["qte"] for b in meca)
m_imp = sum(b["qte"] * b["masse"] for b in rows if b["mat"] in PRINT)

wb = openpyxl.Workbook(); ws = wb.active; ws.title = "Nomenclature V1.3"
F = "Arial"; thin = Side(style="thin", color="BFBFBF"); B = Border(left=thin, right=thin, top=thin, bottom=thin)
HEAD = PatternFill("solid", fgColor="1F4E5F"); GREEN = PatternFill("solid", fgColor="E2F0D9"); GREY = PatternFill("solid", fgColor="F2F2F2")
NC = 9
ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=NC)
ws["A1"] = "Nomenclature V1.3 - robot 5 axes à carters, 8 servos MG996R et une Arduino Mega de l'IUT, changeur à 3 mors et connecteur magnétique (CAO NØDE CAD)"
ws["A1"].font = Font(name=F, size=13, bold=True, color="FFFFFF"); ws["A1"].fill = HEAD; ws.row_dimensions[1].height = 24
ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=NC)
ws["A2"] = ("Règle : tout ce qui s'imprime sans perte de fonction est imprimé. Impression 3D : %d pièces sur %d ; hors électronique, "
            "%d pièces mécaniques sur %d sont imprimées (%d %%), soit ≈ %s kg de filament. Masses : volume CAO x densité "
            "(PETG et PLA à 50 %% de matière, TPU plein), valeurs catalogue pour le commerce. Visserie, inserts et câbles non modélisés."
            % (n_imp, n_tot, n_imp, n_meca, round(100.0 * n_imp / n_meca), ("%.1f" % (m_imp / 1000.0)).replace(".", ",")))
ws["A2"].font = Font(name=F, size=9, italic=True, color="555555"); ws["A2"].alignment = Alignment(wrap_text=True); ws.row_dimensions[2].height = 42
hd = ["Repère / désignation", "Qté", "Matière", "Procédé / approvisionnement", "Imprimé 3D", "Fourni IUT", "Masse unitaire (g)",
      "Masse totale (g)", "Remarque / pourquoi pas imprimé"]
for c, h in enumerate(hd, 1):
    x = ws.cell(4, c, h); x.font = Font(name=F, size=10, bold=True, color="FFFFFF"); x.fill = HEAD; x.border = B
    x.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
r = 5
for b in rows:
    imp = b["mat"] in PRINT
    vals = [b["ref"], b["qte"], NOM[b["mat"]], PROC[b["mat"]], "oui" if imp else "non", "oui" if IUT(b["ref"]) else "",
            round(b["masse"], 1), "=B%d*G%d" % (r, r), b["rem"]]
    for c, v in enumerate(vals, 1):
        x = ws.cell(r, c, v); x.font = Font(name=F, size=10); x.border = B
        if c in (2, 5, 6, 7, 8): x.alignment = Alignment(horizontal="center")
        if c in (7, 8): x.number_format = "0.0"
        if imp: x.fill = GREEN
    r += 1
ws.cell(r, 1, "TOTAL").font = Font(name=F, size=10, bold=True)
ws.cell(r, 2, "=SUM(B5:B%d)" % (r - 1)).font = Font(name=F, size=10, bold=True)
ws.cell(r, 5, '=SUMIF(E5:E%d,"oui",B5:B%d)&" imprimées"' % (r - 1, r - 1)).font = Font(name=F, size=10, bold=True)
ws.cell(r, 8, "=SUM(H5:H%d)" % (r - 1)).font = Font(name=F, size=10, bold=True); ws.cell(r, 8).number_format = "0"
for c in range(1, NC + 1):
    ws.cell(r, c).border = B; ws.cell(r, c).fill = GREY
for col, w in zip("ABCDEFGHI", [52, 6, 14, 30, 11, 10, 12, 12, 60]):
    ws.column_dimensions[col].width = w
ws.freeze_panes = "A5"; ws.auto_filter.ref = "A4:I%d" % (r - 1)

# ---------------------------------------------------------------- bilan impression 3D
w2 = wb.create_sheet("Bilan impression 3D")
w2.merge_cells("A1:D1"); w2["A1"] = "Ce qui est imprimé, ce qui ne l'est pas et pourquoi"
w2["A1"].font = Font(name=F, size=13, bold=True, color="FFFFFF"); w2["A1"].fill = HEAD; w2.row_dimensions[1].height = 24
r2 = 3
for c, h in enumerate(["Famille", "Pièces", "Justification", "Exemples"], 1):
    x = w2.cell(r2, c, h); x.font = Font(name=F, size=10, bold=True, color="FFFFFF"); x.fill = HEAD; x.border = B
r2 += 1
fam = OrderedDict()
fam["Imprimé 3D"] = [b for b in rows if b["mat"] in PRINT]
for _, cat, _t in RAISONS:
    fam.setdefault(cat, [])
for b in rows:
    if b["mat"] not in PRINT:
        fam[raison(b["ref"])[0]].append(b)
for cat, bs in fam.items():
    if not bs:
        continue
    just = "PETG pour les pièces porteuses, PLA pour les carters et repères, TPU pour les pièces souples" if cat == "Imprimé 3D" \
        else [t for _, c2, t in RAISONS if c2 == cat][0]
    ex = ", ".join(sorted({re.sub(r"^\d+\.\d+ ", "", b["ref"]) for b in bs})[:6])
    for c, v in enumerate([cat, sum(b["qte"] for b in bs), just, ex], 1):
        x = w2.cell(r2, c, v); x.font = Font(name=F, size=10); x.border = B; x.alignment = Alignment(wrap_text=True, vertical="top")
        if cat == "Imprimé 3D": x.fill = GREEN
    r2 += 1
r2 += 1
w2.cell(r2, 1, "Passées du commerce à l'impression 3D dans cette version").font = Font(name=F, size=11, bold=True); r2 += 1
for b in rows:
    if b["conv"]:
        for c, v in enumerate([b["ref"], b["qte"], NOM[b["mat"]], b["rem"]], 1):
            x = w2.cell(r2, c, v); x.font = Font(name=F, size=10); x.border = B; x.fill = GREEN
        r2 += 1
for col, w in zip("ABCD", [44, 9, 62, 70]):
    w2.column_dimensions[col].width = w

os.makedirs(os.path.join(DEPOT, "nomenclature"), exist_ok=True)
wb.save(os.path.join(DEPOT, "nomenclature", "Nomenclature_V1.3.xlsx"))
print(len(rows), "références,", n_tot, "pièces ; imprimées :", n_imp, "; mécaniques imprimées : %d/%d" % (n_imp, n_meca),
      "; filament ≈ %.0f g" % m_imp)
print("passées en impression :", sum(b["qte"] for b in rows if b["conv"]), "pièces")
print("restées du commerce hors électronique :", [(b["ref"], b["qte"]) for b in meca if b["mat"] not in PRINT])
