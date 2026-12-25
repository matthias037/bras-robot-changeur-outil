# -*- coding: utf-8 -*-
"""Nomenclature Excel de la V1.3, générée depuis les corps du modèle NØDE CAD (lots_v13/corps.json).

Tout ce qui s'imprime en 3D sans perte de fonction est imprimé, en PLA Basic noir. Chaque pièce du commerce porte sa justification
(table RAISONS). Masses des pièces imprimées : matière déposée d'après le tranchage (lots_v13/masses_tranchees.json).
Lancer d'abord fabrication_v13.py (réglages de chaque pièce)."""
import json, os, re
from collections import OrderedDict
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
CAO = os.path.dirname(os.path.abspath(__file__))     # dossier cao/ du dépôt
DEPOT = os.path.dirname(CAO)
lot_ = lambda f: json.load(open(os.path.join(CAO, "lots_v13", f), encoding="utf-8"))
corps, MASSES = lot_("corps.json"), lot_("masses_tranchees.json")
RHO = {"PLA": 1.2e-3, "PETG": 1.2e-3, "PETCF": 1.2e-3, "TPU": 1.21e-3, "ALU": 2.70e-3, "MDF": 0.75e-3, "ACIER": 7.85e-3, "CAOUT": 1.10e-3}
PRINT = ("PETCF", "PETG", "PLA")                     # matières de la CAO, toutes imprimées en PLA Basic noir
PROC = {"MDF": "Découpe MDF", "ACIER": "Commerce (acier)", "CAOUT": "Commerce (caoutchouc)", "COM": "Commerce", "ALU": "Commerce (aluminium)",
        "TPU": "Commerce (patin adhésif ou néoprène)"}
NOM = {"TPU": "Caoutchouc", "ALU": "Aluminium", "MDF": "MDF", "ACIER": "Acier", "CAOUT": "Caoutchouc", "COM": "Composant du commerce"}
for k_ in PRINT:
    PROC[k_], NOM[k_] = "Impression 3D", "PLA Basic noir"
propre = lambda t: re.sub(r"\s*(,| -)?\s*\((PLA|PLA mat|TPU 95A|PA-CF ou PETG)\)", "", t)\
    .replace("Micro-interrupteur du verrou (en série avec l'identification)", "Poussoir tactile 3 × 6 × 5 : fin de course du verrou, collé (en série avec l'identification)")
propre = lambda t, f=propre: "Coup-de-poing de l'arrêt d'urgence (livré avec lui)" if t == "Bouton d'arrêt d'urgence Ø22" else f(t)
REGL = {r["nom"]: r["reglage"] for r in lot_("fabrication.json")}


def etat(b_, c_):
    return REGL[b_]


# pièces restées du commerce : catégorie et justification
RAISONS = [
    (r"Patin|Embout de poussoir", "Caoutchouc", "Remplace les pièces en TPU, qui ne sont pas imprimées : à coller"),
    (r"contacts à ressort", "Électronique", "Composant électronique ou électrique"),
    (r"Roulement", "Guidage", "Roulement à billes : rigidité et durée de vie des articulations"),
    (r"Courroie", "Transmission", "Courroie armée : le pas des dents doit rester exact"),
    (r"Bande", "Transmission", "Bande souple, qui passe sur les deux rouleaux du convoyeur"),
    (r"Tube aluminium", "Guidage", "Tube de guidage des mors : rectitude et glissement qu'une pièce imprimée ne tient pas"),
    (r"Plateau", "Support", "870 × 890 mm : trop grand pour une imprimante, sert de table"),
    (r"Élastique|ressort|Joint torique", "Ressort et joints", "Élément élastique du commerce"),
    (r"Étiquette", "Repérage", "Papier ou vinyle à coller"),
    (r".", "Électronique", "Composant électronique ou électrique"),
]


def raison(ref):
    for rx, cat, txt in RAISONS:
        if re.search(rx, ref):
            return cat, txt


IUT = lambda ref: "IUT" in ref
bom = OrderedDict()
for n, c in corps.items():
    mat, ref = c["mat"], propre(c["ref"])
    if ref.startswith("Roulement"):                     # « 8x22x7 » et « 8 × 22 × 7 » : une seule ligne
        ref = re.sub(r"\((\d+)\s*[x×]\s*(\d+)\s*[x×]\s*(\d+)\)", r"(\1 × \2 × \3)", ref)
    m = MASSES[n] if mat in PRINT else (c["mass"] if c.get("mass") is not None else c["volume"] * RHO.get(mat, 0))
    b = bom.setdefault(ref, dict(ref=ref, qte=0, mat=mat, total=0.0, etats=OrderedDict()))
    b["qte"] += 1
    b["total"] += m
    e_ = etat(n, c) if mat in PRINT else raison(ref)[1]
    b["etats"][e_] = b["etats"].get(e_, 0) + 1
for b in bom.values():
    b["masse"] = b["total"] / b["qte"]
    e = b["etats"]
    b["rem"] = " ; ".join(k if len(e) == 1 else "%d : %s" % (v, k[0].lower() + k[1:]) for k, v in e.items())
order = {"PETCF": 0, "PETG": 0, "PLA": 0, "TPU": 3, "MDF": 5, "ACIER": 6, "ALU": 7, "CAOUT": 8, "COM": 9}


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
ws["A1"] = "Nomenclature V1.3 - robot 5 axes à carters, 8 servos MG996R, une Arduino Mega et un écran tactile de l'IUT, changeur à 3 mors et connecteur magnétique (CAO NØDE CAD)"
ws["A1"].font = Font(name=F, size=13, bold=True, color="FFFFFF"); ws["A1"].fill = HEAD; ws.row_dimensions[1].height = 24
ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=NC)
ws["A2"] = ("Règle : tout ce qui s'imprime sans perte de fonction est imprimé. Impression 3D : %d pièces sur %d ; hors électronique, "
            "%d pièces mécaniques sur %d sont imprimées (%d %%), soit ≈ %s kg de PLA Basic noir. Masses : matière déposée d'après le tranchage, "
            "sans les supports ; valeurs catalogue pour le commerce. La visserie est dans la liste des composants, onglet « Visserie »."
            % (n_imp, n_tot, n_imp, n_meca, round(100.0 * n_imp / n_meca), ("%.1f" % (m_imp / 1000.0)).replace(".", ",")))
ws["A2"].font = Font(name=F, size=9, italic=True, color="555555"); ws["A2"].alignment = Alignment(wrap_text=True); ws.row_dimensions[2].height = 42
hd = ["Repère / désignation", "Qté", "Matière", "Procédé / approvisionnement", "Imprimé 3D", "Fourni IUT", "Masse unitaire (g)",
      "Masse totale (g)", "Réglages d'impression, ou pourquoi acheté"]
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
for col, w in zip("ABCDEFGHI", [70, 6, 20, 34, 11, 10, 12, 12, 74]):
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
    just = "Tout en PLA Basic noir ; remplissage renforcé pour les pièces porteuses, plein pour les pignons et les moyeux" if cat == "Imprimé 3D" \
        else [t for _, c2, t in RAISONS if c2 == cat][0]
    ex = ", ".join(sorted({re.sub(r"^\d+\.\d+ ", "", b["ref"]) for b in bs})[:6])
    for c, v in enumerate([cat, sum(b["qte"] for b in bs), just, ex], 1):
        x = w2.cell(r2, c, v); x.font = Font(name=F, size=10); x.border = B; x.alignment = Alignment(wrap_text=True, vertical="top")
        if cat == "Imprimé 3D": x.fill = GREEN
    r2 += 1
for col, w in zip("ABCD", [44, 9, 62, 70]):
    w2.column_dimensions[col].width = w

os.makedirs(os.path.join(DEPOT, "nomenclature"), exist_ok=True)
wb.save(os.path.join(DEPOT, "nomenclature", "Nomenclature_V1.3.xlsx"))   # les totaux se calculent à l'ouverture
print(len(rows), "références,", n_tot, "pièces ; imprimées :", n_imp, "; mécaniques imprimées : %d/%d" % (n_imp, n_meca),
      "; filament ≈ %.0f g" % m_imp)
print("restées du commerce hors électronique :", [(b["ref"], b["qte"]) for b in meca if b["mat"] not in PRINT])
