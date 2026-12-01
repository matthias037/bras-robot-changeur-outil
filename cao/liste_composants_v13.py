# -*- coding: utf-8 -*-
"""Liste des composants à réunir pour la V1.3 (Excel) : commerce, fournis par l'IUT, filament des pièces imprimées."""
import os, json, collections
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.comments import Comment

CAO = os.path.dirname(os.path.abspath(__file__))           # dossier cao/ du dépôt
DEPOT = os.path.dirname(CAO)                                # racine du dépôt
OUT = os.path.join(DEPOT, "nomenclature", "Liste_des_composants_V1.3.xlsx")
os.makedirs(os.path.dirname(OUT), exist_ok=True)
corps = json.load(open(os.path.join(CAO, "lots_v13", "corps.json"), encoding="utf-8"))
RHO = {"PLA": 0.62e-3, "PETG": 0.66e-3, "PETCF": 0.70e-3, "TPU": 1.21e-3}
DISP = {"PETCF": "PET-CF", "PETG": "PETG", "PLA": "PLA", "TPU": "TPU"}

IUT, ACH = "Fourni par l'IUT", "À acheter"
R_TINY = "Rapport de recherche (Tinytronics, 3,00 €)"
R_ZORO = "Rapport de recherche (Zoro, 6,45 $)"
R_BAMBU = "Rapport de recherche (Bambu EU, 16,99 à 22,99 €/kg)"
EST = "Estimation"
# catégorie, désignation, caractéristiques, rôle, qté CAO, qté à prévoir, fourni par, prix unitaire (€), source du prix, remarque
ROWS = [
    ("Actionneurs", "Servomoteur MG996R", "TowerPro MG996R, 11 kg·cm à 6 V, 55 g", "J1 à J5, verrou à 3 mors du changeur, pince 1, pince à mors larges", 8, 10, IUT, 0, "",
     "Remplace aussi les Parallax (absents de l'IUT), même encombrement. 2 de rechange. Mesurer la course de chacun (500 à 2 500 µs) : "
     "garder les plus grandes courses pour J1 (164° utilisés) et les pinces (143°) ; verrou 126°, J5 90° pendant le cycle"),
    ("Actionneurs", "Moteur pas-à-pas 28BYJ-48 + driver ULN2003", "5 V, réducteur 1:64", "Convoyeur", 1, 1, IUT, 0, "", "Kit de l'an dernier, à confirmer avec l'IUT"),
    ("Cartes de commande", "Arduino Mega 2560", "Carte unique, dans l'embase", "Pilote tout : 7 servos du bras (J1 à J5, verrou, pince), 6 capteurs du bras maître, "
     "convoyeur, RFID, pupitre, cellule", 1, 1, IUT, 0, "", "Plus de Nano ni de bus RS-485 : les signaux des servos montent directement par la nappe de J1"),
    ("Alimentation et sécurité", "Alimentation 12 V 10 A", "120 W, bornier à vis", "Puissance générale", 0, 1, ACH, 22, EST, "Non dessinée dans la CAO"),
    ("Alimentation et sécurité", "Régulateur UBEC 6 V 10 A", "Sortie 6 V", "Module d'alimentation A, tourelle (J2, J3)", 1, 1, ACH, 15, EST, "Intégré au module d'alimentation A dans la CAO"),
    ("Alimentation et sécurité", "Régulateur UBEC 6 V 5 A", "Sortie 6 V, 15 A en crête", "Module d'alimentation B, avant-bras (J4, J5, verrou, pince)", 1, 1, ACH, 9, EST, "Intégré au module d'alimentation B dans la CAO"),
    ("Alimentation et sécurité", "Régulateur UBEC 6 V 3 A", "Sortie 6 V", "Embase (J1)", 0, 1, ACH, 6, EST, "Non dessiné"),
    ("Alimentation et sécurité", "Arrêt d'urgence Ø22", "Contact NF, au moins 10 A en continu", "Pupitre", 1, 1, ACH, 8, EST, ""),
    ("Alimentation et sécurité", "Interrupteur général", "10 A", "Entrée 12 V", 0, 1, ACH, 3, EST, "Non dessiné"),
    ("Alimentation et sécurité", "Fusibles et porte-fusibles", "10 A (général) et 5 A (branche bras)", "Distribution 12 V", 0, 2, ACH, 2, EST, "Non dessinés"),
    ("Alimentation et sécurité", "MOSFET canal P", "Ex. AO3401 ou IRF9540N", "Commutation du 6 V de l'outil (module B)", 0, 2, ACH, 1, EST, "L'outil n'est alimenté qu'une fois verrouillé et identifié"),
    ("Alimentation et sécurité", "Polyfusible 1 A + diode TVS 6,8 V", "Protection de la ligne outil", "Module B", 0, 2, ACH, 1.5, EST, ""),
    ("Alimentation et sécurité", "Condensateurs 1 000 µF 10 V", "Électrolytiques", "Découplage des modules d'alimentation et de l'embase", 0, 3, ACH, 0.5, EST, ""),
    ("Alimentation et sécurité", "Assortiment de résistances", "1 kΩ (série PWM), 10 kΩ (tirage ID), 1 % pour les ID d'outil", "Signaux des servos, identification des outils", 0, 1, ACH, 5, EST, "ID proposées : 2,2 k / 4,7 k / 10 kΩ pour les 3 outils"),
    ("Capteurs", "Capteur magnétique AS5600 + aimant diamétral", "Sortie analogique", "Bras maître : 5 articulations + gâchette", 6, 7, ACH, 3.0, R_TINY, "1 de rechange"),
    ("Capteurs", "Capteur à effet Hall + aimant néodyme Ø6 × 2", "Ex. A3144", "Présence d'outil sur chaque râtelier", 3, 4, ACH, 1.5, EST, "Aimant collé dans la plaque outil"),
    ("Capteurs", "Micro-interrupteur", "Levier court", "Fin de course du disque à cames (en série avec l'ID de l'outil)", 1, 2, ACH, 1, EST, ""),
    ("Capteurs", "Module RFID RC522", "13,56 MHz, SPI", "Lecture des pièces sur le convoyeur", 1, 1, ACH, 4, EST, ""),
    ("Capteurs", "Tags RFID autocollants Ø25", "13,56 MHz (MIFARE)", "1 par pièce à trier", 9, 15, ACH, 0.4, EST, ""),
    ("Capteurs", "Capteur infrarouge d'obstacle", "Sortie numérique", "Arrivée de la pièce en bout de convoyeur", 1, 1, ACH, 1.5, EST, ""),
    ("Changeur d'outil", "Connecteur magnétique 5 points (paire mâle + femelle)", "Pas 2,54 mm, contacts à ressort, environ 2 A par contact, aimants de guidage",
     "Mâle sur la face du changeur, femelle sur chaque outil", 4, 4, ACH, 4, EST, "1 mâle + 3 femelles utilisés ; acheter 4 paires (1 de rechange)"),
    ("Transmission et guidage", "Roulement 6812-2RS (60 × 78 × 10)", "Étanche, grand diamètre", "Tourelle J1 (repris du SO-ARM102)", 1, 2, ACH, 6.0, "SO-ARM102 (BOM, 5,9 $)", "Un seul roulement porte toute la tourelle"),
    ("Transmission et guidage", "Roulement 6806-2RS (30 × 42 × 7)", "Étanche", "J2 ×2, J3 ×2, rotor J5 ×1", 5, 6, ACH, 6.0, R_ZORO, ""),
    ("Transmission et guidage", "Roulement 6803-2RS (17 × 26 × 5)", "Étanche", "J4", 1, 2, ACH, 3, EST, ""),
    ("Transmission et guidage", "Roulement 608ZZ (8 × 22 × 7)", "Standard", "Rouleaux du convoyeur (3) + articulations du bras maître (5)", 3, 9, ACH, 0.8, EST, "Ceux du bras maître ne sont pas dessinés"),
    ("Transmission et guidage", "Courroie GT2 fermée 6 mm, 204 mm (102 dents)", "Pas 2 mm", "Épaule J2 (20 → 60 dents)", 1, 2, ACH, 3, EST, "Longueur calculée ; à défaut, longueur voisine et réglage de l'entraxe"),
    ("Transmission et guidage", "Courroie GT2 fermée 6 mm, 312 mm (156 dents)", "Pas 2 mm", "Coude J3 (20 → 60 dents)", 1, 2, ACH, 3.5, EST, "Idem"),
    ("Transmission et guidage", "Ressort de traction", "Raideur à choisir au banc", "Compensateur d'épaule (≈ 50 % du couple de gravité de J2)", 1, 2, ACH, 2, EST, "Logé dans le corps imprimé du compensateur"),
    ("Transmission et guidage", "Élastique de compensation", "Élastique rond Ø3", "Bras maître", 1, 3, ACH, 0.3, EST, ""),
    ("Transmission et guidage", "Tube aluminium Ø6 × 4, longueur 300 mm", "À couper en 86 mm, ébavurer", "Guidage des mors des 2 pinces (2 tubes par pince)", 4, 2, ACH, 4, "SO-ARM102 (BOM, 4,1 $)", "1 tube de 300 mm donne 3 tubes de 86 mm"),
    ("Transmission et guidage", "Joints toriques 8 × 2 (lot)", "Nitrile", "Friction des articulations du bras maître (repris du SO-ARM102)", 0, 1, ACH, 2.5, "SO-ARM102 (BOM, 2,3 $)", "Le maître garde sa pose quand on le lâche"),
    ("Transmission et guidage", "Bande de convoyeur 50 mm", "Développé 680 mm, caoutchouc ou PVC", "Convoyeur", 1, 1, ACH, 10, EST, ""),
    ("Transmission et guidage", "Axes M8 (axe L36 + tige filetée L96, écrous)", "Acier", "Rouleaux du convoyeur", 2, 2, ACH, 1.5, EST, ""),
    ("Câblage et connectique", "Nappe souple 16 conducteurs", "Pas 1,27 mm (20,3 mm de large), 1 m", "Spirale de câbles de J1 : 12 V ×4, masse ×4, "
     "6 signaux servo (J2 à J5, verrou, pince), ID outil, commande outil", 1, 1, ACH, 4, EST, "Remplace la nappe 10 conducteurs : sans nœuds, chaque servo a son fil"),
    ("Câblage et connectique", "Nappe souple 8 conducteurs", "Pas 1,27 mm, 1 m", "Spirale de câbles de J5", 1, 1, ACH, 3, EST, ""),
    ("Câblage et connectique", "Fil silicone 20 AWG rouge et noir", "2 × 2 m", "Tronc d'alimentation 12 V et 6 V", 0, 1, ACH, 6, EST, "Non dessiné"),
    ("Câblage et connectique", "Fil 22 / 26 AWG multicolore", "Lot", "Signaux servos, capteurs", 0, 1, ACH, 8, EST, "Non dessiné"),
    ("Câblage et connectique", "Kit connecteurs JST XH + pince à sertir", "Pas 2,5 mm", "Toutes les jonctions détrompées", 0, 1, ACH, 25, EST, ""),
    ("Câblage et connectique", "Connecteurs XT30 (paires)", "Puissance", "Tronc 12 V", 0, 4, ACH, 1, EST, ""),
    ("Câblage et connectique", "Gaine thermorétractable", "Assortiment", "Câblage", 0, 1, ACH, 5, EST, ""),
    ("Visserie", "Inserts laiton à chaud M3", "Longueur 4 à 5 mm", "Assemblage des pièces imprimées", 0, 100, ACH, 0.08, EST, "Non dessinés ; quantité estimée"),
    ("Visserie", "Vis CHC M3 (6 à 30 mm), écrous, rondelles", "Assortiment", "Assemblage", 0, 1, ACH, 12, EST, "Non dessinées"),
    ("Pupitre et signalisation", "Écran LCD 16 × 2 I2C", "5 V", "Pupitre", 1, 1, ACH, 5, EST, ""),
    ("Pupitre et signalisation", "Bouton poussoir Ø16", "Contact NO", "Pupitre (marche, validation)", 2, 2, ACH, 1.5, EST, ""),
    ("Pupitre et signalisation", "Bouton de couplage (homme mort)", "Contact NO, petit format", "Poignée du bras maître", 1, 2, ACH, 1, EST, ""),
    ("Pupitre et signalisation", "Commutateur rotatif 2 positions", "AUTO / MIMIC", "Pupitre", 1, 1, ACH, 3, EST, ""),
    ("Pupitre et signalisation", "LED 5 mm", "Jaune, rouge, bleue", "Pupitre", 3, 5, ACH, 0.1, EST, ""),
    ("Pupitre et signalisation", "Barrette LED d'état", "5 V", "Voyant de l'embase", 1, 1, ACH, 2, EST, ""),
    ("Structure", "Plateau MDF 10 mm 870 × 890", "Laqué anthracite", "Support de la cellule", 1, 1, ACH, 25, EST, "Ou une table de l'IUT"),
]

# matériel probablement présent au fablab / en salle d'automatisme et robotique de l'IUT (orange), économies validées
PROB = "Probablement à l'IUT"
FAB = "Courant au fablab ou en salle d'automatisme ; à vérifier avant d'acheter"
OVR = {
    "Moteur pas-à-pas 28BYJ-48 + driver ULN2003": dict(who=PROB, pu=5, rem="Kit de l'an dernier ou salle d'automatisme ; à vérifier"),
    "Alimentation 12 V 10 A": dict(who=PROB, rem="Alimentations de la salle d'automatisme ; à vérifier"),
    "Arrêt d'urgence Ø22": dict(who=PROB, rem=FAB), "Interrupteur général": dict(who=PROB, rem=FAB),
    "Fusibles et porte-fusibles": dict(who=PROB, rem=FAB), "MOSFET canal P": dict(who=PROB, rem="Stock de composants du fablab ; à vérifier"),
    "Condensateurs 1 000 µF 10 V": dict(who=PROB, rem="Stock de composants du fablab ; à vérifier"),
    "Assortiment de résistances": dict(who=PROB, rem="Stock de composants du fablab ; ID proposées : 2,2 k / 4,7 k / 10 kΩ"),
    "Capteur à effet Hall + aimant néodyme Ø6 × 2": dict(who=PROB, rem="Présent dans les kits de capteurs Arduino ; à vérifier"),
    "Micro-interrupteur": dict(who=PROB, rem=FAB),
    "Module RFID RC522": dict(who=PROB, rem="Présent dans la plupart des kits Arduino ; à vérifier"),
    "Capteur infrarouge d'obstacle": dict(who=PROB, rem="Présent dans les kits de capteurs Arduino ; à vérifier"),
    "Roulement 6812-2RS (60 × 78 × 10)": dict(qp=1, rem="Un seul roulement porte toute la tourelle ; sans rechange"),
    "Roulement 6806-2RS (30 × 42 × 7)": dict(qp=5, rem="Axes chargés : à garder ; sans rechange"),
    "Roulement 6803-2RS (17 × 26 × 5)": dict(qp=1, rem="Sans rechange"),
    "Roulement 608ZZ (8 × 22 × 7)": dict(qp=8, who=PROB, rem="Très courant au fablab ; sinon bagues imprimées (articulations peu chargées)"),
    "Courroie GT2 fermée 6 mm, 204 mm (102 dents)": dict(qp=1, rem="Indispensable (réduction 3:1) ; sans rechange"),
    "Courroie GT2 fermée 6 mm, 312 mm (156 dents)": dict(qp=1, rem="Indispensable (réduction 3:1) ; sans rechange"),
    "Ressort de traction": dict(qp=1, rem="Indispensable : sans lui l'épaule passe à 75 % du couple du servo"),
    "Élastique de compensation": dict(who=PROB, rem=FAB),
    "Tube aluminium Ø6 × 4, longueur 300 mm": dict(d="Tige ou tube aluminium Ø6, longueur 300 mm", car="Barre de l'atelier, coupée à 86 mm",
                                                  who=PROB, rem="Stock de l'atelier GMP ; un tube Ø6 × 4 allège la pince (SO-ARM102)"),
    "Joints toriques 8 × 2 (lot)": dict(who=PROB, rem="Assortiments de la salle d'automatisme (pneumatique) ; à vérifier"),
    "Bande de convoyeur 50 mm": dict(d="Bande de convoyeur (chambre à air de vélo)", car="Largeur ≈ 50 mm, développé 680 mm", who=PROB,
                                     rem="Récupération, comme prévu dans le premier budget"),
    "Axes M8 (axe L36 + tige filetée L96, écrous)": dict(who=PROB, rem="Barre et tige filetée de l'atelier"),
    "Nappe souple 16 conducteurs": dict(who=PROB, rem=FAB), "Nappe souple 8 conducteurs": dict(who=PROB, rem=FAB),
    "Fil silicone 20 AWG rouge et noir": dict(who=PROB, rem=FAB), "Fil 22 / 26 AWG multicolore": dict(who=PROB, rem=FAB),
    "Kit connecteurs JST XH + pince à sertir": dict(who=PROB, rem="Pince à sertir et connecteurs souvent au fablab ; à vérifier"),
    "Gaine thermorétractable": dict(who=PROB, rem=FAB),
    "Inserts laiton à chaud M3": dict(who=PROB, rem="Consommable courant des fablabs ; à vérifier"),
    "Vis CHC M3 (6 à 30 mm), écrous, rondelles": dict(who=PROB, rem=FAB),
    "Écran LCD 16 × 2 I2C": dict(who=PROB, rem="Présent dans les kits Arduino ; à vérifier"),
    "Bouton poussoir Ø16": dict(who=PROB, rem=FAB), "Bouton de couplage (homme mort)": dict(who=PROB, rem=FAB),
    "Commutateur rotatif 2 positions": dict(who=PROB, rem=FAB), "LED 5 mm": dict(who=PROB, rem=FAB),
    "Barrette LED d'état": dict(who=PROB, rem=FAB),
    "Plateau MDF 10 mm 870 × 890": dict(d="Plateau support 870 × 890 (table ou plaque de l'IUT)", who=PROB, rem="Table ou plaque de récupération"),
}
# réponses de l'IUT (fichier rendu le 30/11/2026) : « oui » = disponible à l'IUT, « non » = à acheter
REP = json.load(open(os.path.join(CAO, "reponses_iut_2026-11-30.json"), encoding="utf-8"))
REP["Nappe souple 16 conducteurs"] = REP["Nappe souple 10 conducteurs"]     # la nappe s'élargit avec la Mega unique
REP_PU = {"Tags RFID autocollants Ø25": (None, None, "Disponibles mais non autocollants : à loger dans la pièce imprimée ou à coller"),
          "Nappe souple 16 conducteurs": (None, None, "Non disponible à l'IUT (réponse donnée pour la nappe 10 conducteurs)")}


def reponse(d):
    """Provenance d'après la réponse de l'IUT (None si la ligne n'a pas reçu de réponse)."""
    a = REP.get(d)
    if a is None:
        return None
    return IUT if a.lower().startswith("oui") else ACH


_rows = []
for (cat, d, car, role, qc, qp, who, pu, psrc, rem) in ROWS:
    o = OVR.get(d, {})
    who2, pu2, rem2, psrc2 = o.get("who", who), o.get("pu", pu), o.get("rem", rem), psrc
    rp = reponse(d)
    if rp is not None:
        who2 = rp
        if d in REP_PU:
            npu, nsrc, nrem = REP_PU[d]
            if npu is not None and rp == ACH:
                pu2, psrc2 = npu, nsrc
            rem2 = nrem
        elif rp == ACH and rem2 in (FAB,) or (rp == ACH and "vérifier" in rem2):
            rem2 = "Non disponible à l'IUT"
        elif rp == IUT and "vérifier" in rem2:
            rem2 = "Disponible à l'IUT"
        rem2 = (rem2 + " — réponse IUT : %s" % REP[d]).strip(" —")
    _rows.append((cat, o.get("d", d), o.get("car", car), role, qc, o.get("qp", qp), who2, pu2, psrc2, rem2))
ROWS = _rows

# ---------------------------------------------------------------- pièces imprimées (depuis la CAO)
printed = collections.OrderedDict()
for n, c in corps.items():
    if c["mat"] in RHO:
        k = (c["ref"], c["mat"])
        b = printed.setdefault(k, dict(q=0, m=c["volume"] * RHO[c["mat"]]))
        b["q"] += 1
order = {"PETCF": 0, "PETG": 1, "PLA": 2, "TPU": 3}
printed = sorted(printed.items(), key=lambda t: (order[t[0][1]], t[0][0]))

F = "Arial"
thin = Side(style="thin", color="BFBFBF")
B = Border(left=thin, right=thin, top=thin, bottom=thin)
HEAD = PatternFill("solid", fgColor="1F4E5F")
CAT = PatternFill("solid", fgColor="DDEBF7")
YEL = PatternFill("solid", fgColor="FFFF00")
VERT = PatternFill("solid", fgColor="C6EFCE")          # composant déjà disponible à l'IUT
ORANGE = PatternFill("solid", fgColor="FCD5B4")        # composant probablement présent au fablab / en salle d'automatisme
GRY = PatternFill("solid", fgColor="F2F2F2")
BLUE, BLACK, GREEN = "0000FF", "000000", "008000"
EUR = '#,##0.00 €;-#,##0.00 €;"-"'
INT = '0;-0;"-"'
wb = openpyxl.Workbook()

# ================================================================ feuille 2 : pièces à imprimer (construite d'abord pour les liens)
ws2 = wb.active
ws2.title = "Pièces à imprimer"
ws2.merge_cells("A1:E1")
ws2["A1"] = "Pièces imprimées en 3D de la V1.3 (masses calculées depuis la CAO NØDE CAD)"
ws2["A1"].font = Font(name=F, size=13, bold=True, color="FFFFFF"); ws2["A1"].fill = HEAD; ws2.row_dimensions[1].height = 24
ws2.merge_cells("A2:E2")
ws2["A2"] = ("Masse = volume CAO × densité : PETG et PLA à 50 % de matière (parois + remplissage), TPU plein. "
             "La marge couvre les supports, les réglages et les impressions ratées.")
ws2["A2"].font = Font(name=F, size=9, italic=True, color="555555"); ws2["A2"].alignment = Alignment(wrap_text=True)
ws2.row_dimensions[2].height = 28
hd2 = ["Repère / désignation", "Matière", "Qté", "Masse unitaire (g)", "Masse totale (g)"]
for c, h in enumerate(hd2, 1):
    x = ws2.cell(4, c, h); x.font = Font(name=F, size=10, bold=True, color="FFFFFF"); x.fill = HEAD; x.border = B
    x.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
r = 5
for (ref, mat), b in printed:
    vals = [ref, DISP[mat], b["q"], round(b["m"], 1), "=C%d*D%d" % (r, r)]
    for c, v in enumerate(vals, 1):
        x = ws2.cell(r, c, v); x.border = B
        x.font = Font(name=F, size=10, color=BLUE if c in (3, 4) else BLACK)
        if c in (2, 3): x.alignment = Alignment(horizontal="center")
        if c in (4, 5): x.number_format = "0.0"
    r += 1
last2 = r - 1
r += 1
ws2.cell(r, 1, "Marge filament (supports, réglages, ratés)").font = Font(name=F, size=10, bold=True)
ws2.cell(r, 3, 1.3).font = Font(name=F, size=10, color=BLUE); ws2.cell(r, 3).fill = YEL; ws2.cell(r, 3).number_format = "0.0"
ws2.cell(r, 3).comment = Comment("Coefficient appliqué aux masses de la CAO (hypothèse : +30 %). Modifiable.", "Projet")
MARGE = "'Pièces à imprimer'!$C$%d" % r
r += 2
for c, h in enumerate(["Matière", "Pièces", "Masse CAO (g)", "Masse avec marge (g)", "Bobines"], 1):
    x = ws2.cell(r, c, h); x.font = Font(name=F, size=10, bold=True, color="FFFFFF"); x.fill = HEAD; x.border = B
    x.alignment = Alignment(horizontal="center")
r += 1
SPOOL = {"PETCF": 500, "PETG": 1000, "PLA": 1000, "TPU": 500}
ROLLS = {}
for mat in ("PETCF", "PETG", "PLA", "TPU"):
    vals = [DISP[mat], '=SUMIF($B$5:$B$%d,A%d,$C$5:$C$%d)' % (last2, r, last2), '=SUMIF($B$5:$B$%d,A%d,$E$5:$E$%d)' % (last2, r, last2),
            "=C%d*$C$%d" % (r, r - 5 + (0 if mat == "PETG" else 0)), "=MAX(1,ROUNDUP(D%d/%d,0))" % (r, SPOOL[mat])]
    for c, v in enumerate(vals, 1):
        x = ws2.cell(r, c, v); x.border = B; x.font = Font(name=F, size=10)
        if c > 1: x.alignment = Alignment(horizontal="center")
        if c in (3, 4): x.number_format = "#,##0"
    ROLLS[mat] = "'Pièces à imprimer'!$E$%d" % r
    r += 1
# corrige la référence de marge (cellule fixe)
for rr in range(r - 4, r):
    ws2.cell(rr, 4).value = "=C%d*%s" % (rr, MARGE.split("!")[1])
ws2.cell(r, 1, "Bobines de 1 kg (PETG, PLA) et de 0,5 kg (PET-CF, TPU)").font = Font(name=F, size=9, italic=True, color="555555")
for col, w in zip("ABCDE", [62, 12, 10, 18, 18]):
    ws2.column_dimensions[col].width = w
ws2.freeze_panes = "A5"

# ================================================================ feuille 1 : composants
ws = wb.create_sheet("Composants à prévoir", 0)
NC = 14
ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=NC)
ws["A1"] = "Liste des composants à réunir - bras robot V1.3 (8 servos MG996R et une Arduino Mega de l'IUT, inspirée du SO-ARM102) - groupe CPD 4"
ws["A1"].font = Font(name=F, size=13, bold=True, color="FFFFFF"); ws["A1"].fill = HEAD; ws.row_dimensions[1].height = 24
ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=NC)
ws["A2"] = ("Légende : texte bleu = valeur saisie (quantités, prix estimés) ; texte noir = formule ; texte vert = lien vers l'onglet "
            "« Pièces à imprimer ». LIGNES EN VERT = déjà à l'IUT (confirmé : servos et cartes Arduino) ; LIGNES EN ORANGE = probablement "
            "au fablab ou en salle d'automatisme et robotique, à vérifier avant d'acheter (non comptées dans les achats, valeur en colonne N) ; "
            "lignes sans couleur = à acheter. "
            "Colonne « Statut » à remplir par l'équipe. « Qté CAO » = nombre dessiné dans la CAO ; "
            "« Qté à prévoir » inclut les rechanges et ce qui n'est pas dessiné. Les prix sont des estimations à vérifier chez les fournisseurs.")
ws["A2"].font = Font(name=F, size=9, italic=True, color="555555"); ws["A2"].alignment = Alignment(wrap_text=True, vertical="top")
ws.row_dimensions[2].height = 54
hd = ["N°", "Catégorie", "Désignation", "Caractéristiques", "Rôle dans la cellule", "Qté CAO", "Qté à prévoir", "Fourni par",
      "Prix unitaire estimé (€)", "Coût estimé (€)", "Source du prix", "Statut", "Remarque", "Si absent de l'IUT (€)"]
for c, h in enumerate(hd, 1):
    x = ws.cell(4, c, h); x.font = Font(name=F, size=10, bold=True, color="FFFFFF"); x.fill = HEAD; x.border = B
    x.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
ws.row_dimensions[4].height = 30
fil = [("Consommables", "Filament PET-CF 1,75 mm (bobine 0,5 kg)", "Fiberon PET-CF17 ou équivalent", "Pièces porteuses internes, dentures, plaques outils, fourches",
        ROLLS["PETCF"], 25, "SO-ARM102 (BOM, 25 $ les 0,5 kg)"),
       ("Consommables", "Filament PETG 1,75 mm (bobine 1 kg)", "PETG HF, gris clair", "Coques, corps de pince, boîtier du changeur, cellule",
        ROLLS["PETG"], 20, R_BAMBU),
       ("Consommables", "Filament PLA mat gris clair 1,75 mm (bobine 1 kg)", "Proche RAL 7035", "Carters, repères, bras maître", ROLLS["PLA"], 20, R_BAMBU),
       ("Consommables", "Filament TPU 95A 1,75 mm (bobine 0,5 kg)", "Souple", "Patins, embout, patins antidérapants", ROLLS["TPU"], 18, EST)]
FIL_WHO = {"Filament PETG 1,75 mm (bobine 1 kg)": PROB, "Filament PLA mat gris clair 1,75 mm (bobine 1 kg)": PROB}
rows = list(ROWS) + [(cat, d, car, role, 0, "=" + link, FIL_WHO.get(d, ACH), pu, src,
                      "Quantité tirée de l'onglet « Pièces à imprimer »" + (" ; stock du fablab à vérifier" if d in FIL_WHO else ""))
                     for cat, d, car, role, link, pu, src in fil]
dv = DataValidation(type="list", formula1='"À demander,À vérifier,À commander,Commandé,Reçu"', allow_blank=True)
ws.add_data_validation(dv)
r = 5
for i, (cat, d, car, role, qc, qp, src_by, pu, psrc, rem) in enumerate(rows, 1):
    cost = '=IF(H%d="%s",G%d*I%d,0)' % (r, ACH, r, r)
    status = "À demander" if src_by == IUT else ("À vérifier" if src_by == PROB else "À commander")
    reserve = '=IF(H%d="%s",G%d*I%d,0)' % (r, PROB, r, r)
    vals = [i, cat, d, car, role, qc, qp, src_by, pu, cost, psrc if src_by != IUT else "", status, rem, reserve]
    for c, v in enumerate(vals, 1):
        x = ws.cell(r, c, v); x.border = B
        col = BLACK
        if c in (6, 9) or (c == 7 and not str(v).startswith("=")):
            col = BLUE
        if c == 7 and str(v).startswith("="):
            col = GREEN
        x.font = Font(name=F, size=10, color=col)
        x.alignment = Alignment(vertical="top", wrap_text=c in (3, 4, 5, 11, 13), horizontal="center" if c in (1, 6, 7, 8, 12) else None)
        if c in (6, 7): x.number_format = INT
        if c in (9, 10, 14): x.number_format = EUR
        if src_by == IUT: x.fill = VERT
        elif src_by == PROB: x.fill = ORANGE
    dv.add("L%d" % r)
    r += 1
last = r - 1
ws.cell(r, 3, "TOTAL").font = Font(name=F, size=10, bold=True)
ws.cell(r, 7, "=SUM(G5:G%d)" % last).font = Font(name=F, size=10, bold=True)
ws.cell(r, 10, "=SUM(J5:J%d)" % last).font = Font(name=F, size=10, bold=True)
ws.cell(r, 14, "=SUM(N5:N%d)" % last).font = Font(name=F, size=10, bold=True)
ws.cell(r, 7).number_format = INT; ws.cell(r, 10).number_format = EUR; ws.cell(r, 14).number_format = EUR
for c in range(1, NC + 1):
    ws.cell(r, c).border = B; ws.cell(r, c).fill = GRY
for col, w in zip("ABCDEFGHIJKLMN", [5, 20, 38, 34, 38, 8, 9, 14, 12, 12, 26, 13, 44, 13]):
    ws.column_dimensions[col].width = w
ws.freeze_panes = "D5"
ws.auto_filter.ref = "A4:N%d" % last

# ================================================================ feuille 3 : synthèse
ws3 = wb.create_sheet("Synthèse", 1)
ws3.merge_cells("A1:E1")
ws3["A1"] = "Synthèse par catégorie"
ws3["A1"].font = Font(name=F, size=13, bold=True, color="FFFFFF"); ws3["A1"].fill = HEAD; ws3.row_dimensions[1].height = 24
for c, h in enumerate(["Catégorie", "Lignes", "Pièces à prévoir", "Coût estimé à acheter (€)", "Si l'orange manque (€)"], 1):
    x = ws3.cell(3, c, h); x.font = Font(name=F, size=10, bold=True, color="FFFFFF"); x.fill = HEAD; x.border = B
    x.alignment = Alignment(horizontal="center", wrap_text=True)
cats = list(collections.OrderedDict.fromkeys(rw[0] for rw in rows))
S = "'Composants à prévoir'!"
r = 4
for cat in cats:
    vals = [cat, '=COUNTIF(%s$B$5:$B$%d,A%d)' % (S, last, r), '=SUMIF(%s$B$5:$B$%d,A%d,%s$G$5:$G$%d)' % (S, last, r, S, last),
            '=SUMIF(%s$B$5:$B$%d,A%d,%s$J$5:$J$%d)' % (S, last, r, S, last), '=SUMIF(%s$B$5:$B$%d,A%d,%s$N$5:$N$%d)' % (S, last, r, S, last)]
    for c, v in enumerate(vals, 1):
        x = ws3.cell(r, c, v); x.border = B; x.font = Font(name=F, size=10, color=GREEN if c > 1 else BLACK)
        if c in (2, 3): x.number_format = INT; x.alignment = Alignment(horizontal="center")
        if c in (4, 5): x.number_format = EUR
    r += 1
ws3.cell(r, 1, "TOTAL").font = Font(name=F, size=10, bold=True)
for c, col in ((2, "B"), (3, "C"), (4, "D"), (5, "E")):
    x = ws3.cell(r, c, "=SUM(%s4:%s%d)" % (col, col, r - 1)); x.font = Font(name=F, size=10, bold=True); x.border = B; x.fill = GRY
    x.number_format = EUR if c >= 4 else INT
ws3.cell(r, 1).border = B; ws3.cell(r, 1).fill = GRY
tot_row = r
r += 2
ws3.cell(r, 1, "Par fournisseur").font = Font(name=F, size=11, bold=True)
r += 1
for c, h in enumerate(["Fourni par", "Lignes", "Pièces à prévoir", "Coût estimé (€)"], 1):
    x = ws3.cell(r, c, h); x.font = Font(name=F, size=10, bold=True, color="FFFFFF"); x.fill = HEAD; x.border = B
r += 1
sup0 = r
for who in (IUT, PROB, ACH):
    vals = [who, '=COUNTIF(%s$H$5:$H$%d,A%d)' % (S, last, r), '=SUMIF(%s$H$5:$H$%d,A%d,%s$G$5:$G$%d)' % (S, last, r, S, last),
            '=SUMIF(%s$H$5:$H$%d,A%d,%s$J$5:$J$%d)+SUMIF(%s$H$5:$H$%d,A%d,%s$N$5:$N$%d)' % (S, last, r, S, last, S, last, r, S, last)]
    for c, v in enumerate(vals, 1):
        x = ws3.cell(r, c, v); x.border = B; x.font = Font(name=F, size=10, color=GREEN if c > 1 else BLACK)
        if c in (2, 3): x.number_format = INT; x.alignment = Alignment(horizontal="center")
        if c == 4: x.number_format = EUR
        if who == IUT: x.fill = VERT
        elif who == PROB: x.fill = ORANGE
    r += 1
ws3.cell(r, 1, "À acheter si rien n'est trouvé à l'IUT").font = Font(name=F, size=10, bold=True)
x = ws3.cell(r, 4, "=D%d+D%d" % (sup0 + 1, sup0 + 2)); x.number_format = EUR; x.font = Font(name=F, size=10, bold=True)
for c in range(1, 5):
    ws3.cell(r, c).border = B; ws3.cell(r, c).fill = GRY
r += 2
ws3.cell(r, 1, ("Repère : le rapport de recherche estimait les achats complémentaires entre 360 et 570 € (servos et Arduino fournis). "
                "Les prix « Estimation » n'ont pas été vérifiés chez des fournisseurs européens.")).font = Font(name=F, size=9, italic=True, color="555555")
ws3.merge_cells(start_row=r, start_column=1, end_row=r, end_column=5)
ws3.cell(r, 1).alignment = Alignment(wrap_text=True)
ws3.row_dimensions[r].height = 30
for col, w in zip("ABCDE", [30, 10, 16, 24, 22]):
    ws3.column_dimensions[col].width = w
wb.calculation.fullCalcOnLoad = True          # Excel et Numbers recalculent toutes les formules à l'ouverture
wb.save(OUT)
print("écrit :", OUT, "|", len(rows), "lignes de composants,", len(printed), "références imprimées")
