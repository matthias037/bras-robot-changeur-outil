# -*- coding: utf-8 -*-
"""
Note de calcul de la V1.3 : masses, couples de gravité, compensateur d'épaule, charge des servos, courroies, accouplements
sur les cannelures, engrenages, inertie de J1. Les masses viennent de la CAO (lots_v13), la géométrie de cine_v13.

Lancer : SCRIPT=calculs_v13.py freecadcmd lancer_fc.py
Écrit lots_v13/calculs.json, repris dans le README du dépôt.
"""
import os, sys, json, math, importlib, tempfile
# Dossier cao/ du dépôt (celui de ce script). Si le code est lancé par exec() sans __file__,
# on prend la variable d'environnement CAO_DIR, sinon le dossier courant.
_f = globals().get("__file__")
HERE = os.path.dirname(os.path.abspath(_f)) if _f else os.path.abspath(os.environ.get("CAO_DIR", os.getcwd()))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import Part
from FreeCAD import Vector as V
import cine_v13 as K
importlib.reload(K)

LOTS = HERE + "/lots_v13/"
RHO = {"PLA": 0.62e-3, "PETG": 0.66e-3, "PETCF": 0.70e-3, "TPU": 1.21e-3, "ALU": 2.70e-3, "ACIER": 7.85e-3}  # g/mm3 (remplissage compris)
G0 = 9.81
try:                                               # masse réellement déposée, lue dans les fichiers tranchés : prioritaire
    TRANCHEES = json.load(open(LOTS + "masses_tranchees.json", encoding="utf-8"))
except IOError:
    TRANCHEES = {}
corps = json.load(open(LOTS + "corps.json", encoding="utf-8"))
names = json.load(open(LOTS + "ordre_corps.json", encoding="utf-8"))
fixations = json.load(open(LOTS + "fixations.json", encoding="utf-8"))
comp = Part.Shape()
comp.read(LOTS + "reference.brep")
SH = dict(zip(names, comp.childShapes()))
# gen_assemblage écrit 11 et 12 : on le fait travailler dans un dossier temporaire, sans toucher à ceux du projet
TMP = tempfile.mkdtemp(prefix="calculs_v13_") + "/"
for f in os.listdir(LOTS):
    if f not in ("11_assemblage.json", "12_mouvements.json"):
        os.symlink(LOTS + f, TMP + f)
ns = {"__name__": "__calc__", "__file__": HERE + "/gen_assemblage_v13.py", "LOTS": TMP}
exec(open(HERE + "/gen_assemblage_v13.py", encoding="utf-8").read(), ns)
for f in os.listdir(TMP):                          # liens et copies de travail seulement : les originaux restent dans lots_v13
    os.unlink(TMP + f)
os.rmdir(TMP)
GR = ns["G"]
R = {}


def masse(b):
    c = corps[b]
    if b in TRANCHEES:
        return TRANCHEES[b] / 1000.0
    return (c["mass"] if c.get("mass") is not None else c["volume"] * RHO.get(c["mat"], 0)) / 1000.0


def mc(bodies):
    m, mx = 0.0, V()
    for b in bodies:
        mb = masse(b)
        s = SH[b].Solids[0] if SH[b].Solids else SH[b]
        m += mb
        mx += s.CenterOfMass * mb
    return m, mx * (1.0 / m)


# ------------------------------------------------------------------ 1. masses et couples de gravité
IDX = {"Bras": 1, "Avant-bras": 2, "Poignet": 3}
SEGS = ["Bras", "Avant-bras", "Poignet", "Rotor J5", "Disque à cames", "Mors de verrou 1", "Mors de verrou 2", "Mors de verrou 3",
        "Pignon de verrou", "T1 Outil", "T1 Pignon", "T1 Mors A", "T1 Mors B"]
VISC = {"Bras": 0.030, "Avant-bras": 0.025, "Poignet": 0.015}   # visserie et câbles (kg), estimés, au centre de gravité
H = K.chain([0, 0, 0, 0, 0])
seg = {k: mc(GR[k]) for k in SEGS}
LOC = []
for k in SEGS:
    i = IDX.get(k, 4)
    m, c = seg[k]
    LOC.append((i, m + VISC.get(k, 0.0), H[i].inverse().multVec(c), k))
CHARGE = 0.100                                     # kg au point outil (pièce de 30 mm et marge)


def tau_g(q):
    ch = K.chain(q)
    S, E, W = V(0, 0, K.ZS), ch[2].Base, ch[3].Base
    u = V(math.cos(math.radians(q[0])), math.sin(math.radians(q[0])), 0)
    pts = [(m, ch[i].multVec(c), i) for i, m, c, _ in LOC] + [(CHARGE, K.tcp(q, 1), 4)]
    t2 = sum(m * G0 * (p - S).dot(u) for m, p, i in pts) / 1000.0
    t3 = sum(m * G0 * (p - E).dot(u) for m, p, i in pts if i >= 2) / 1000.0
    t4 = sum(m * G0 * (p - W).dot(u) for m, p, i in pts if i >= 3) / 1000.0
    return t2, t3, t4


poses = []
for b in range(3):
    poses += K.cycle_tri(b, 10)
for a, c, ph in ((1, 2, K.BIN_ANGLES[1]), (2, 3, 0), (3, 1, 0)):
    poses += K.changement_outil(a, c, ph, 10)
CYC = [(s["q"], tau_g(s["q"])) for s in poses]
GRID = []
for q2 in range(K.LIM["J2"][0], K.LIM["J2"][1] + 1, 5):
    for q3 in range(K.LIM["J3"][0], K.LIM["J3"][1] + 1, 5):
        for q4 in (-60, -30, 0, 30, 60, 90, 120):
            q = [0, q2, q3, q4, 0]
            GRID.append((q, tau_g(q)))
R["masses_g"] = {k: round(1000 * (m + VISC.get(k, 0.0))) for k, (m, c) in seg.items()}
R["masse_mobile_g"] = round(sum(R["masses_g"].values()) + 1000 * CHARGE)
R["gravite_Nm"] = dict(cycle=[round(max(abs(t[i]) for q, t in CYC), 2) for i in range(3)],
                       pire=[round(max(abs(t[i]) for q, t in GRID), 2) for i in range(3)])

# ------------------------------------------------------------------ 2. compensateur d'épaule
RS = K.RESSORT
G_ACIER = 79000.0
d, Dm, n, Fi = RS["fil"], RS["dm"], RS["spires"], RS["fi"]
k_r = G_ACIER * d ** 4 / (8 * Dm ** 3 * n)
L0 = (n + 1) * d + 1.6 * Dm                       # longueur libre intérieur des anneaux (anneaux allemands)
Rm = 2230.0 - 430.0 * math.log10(d)               # fil à ressort EN 10270-1 SH (ordre de grandeur)
Cw = Dm / d
Kw = (4 * Cw - 1) / (4 * Cw - 4) + 0.615 / Cw
A_C = V(*K.COMP_A)


def ressort(q2, reglage=0.0):
    """Couple du ressort au joint J2 (N.m), effort (N), entraxe A-B (mm), allongement (mm)."""
    B = K.comp_b(q2)
    l = (B - A_C).Length
    ls = l - (K.COMP_PIN_A + reglage) - K.COMP_PIN_B + 2 * RS["r_broche"]   # longueur intérieur des anneaux
    ext = ls - L0
    F = Fi + k_r * ext if ext > 0 else 0.0
    f = (A_C - B) * (F / l)
    return ((B.z - K.ZS) * f.x - B.x * f.z) / 1000.0, F, l, ext


def residu(reglage=0.0):
    wc = max(abs(t[0] + ressort(q[1], reglage)[0]) for q, t in CYC)
    wg = max(abs(t[0] + ressort(q[1], reglage)[0]) for q, t in GRID)
    return wc, wg


lims = [ressort(q2) for q2 in range(K.LIM["J2"][0], K.LIM["J2"][1] + 1)]
Fmax = max(x[1] for x in lims)
tau_max = 8 * Fmax * Dm * Kw / (math.pi * d ** 3)
tau_i = 8 * Fi * Dm / (math.pi * d ** 3)
R["ressort"] = dict(fil=d, d_moyen=Dm, d_ext=round(Dm + d, 1), spires=n, tension_initiale_N=Fi, raideur_N_mm=round(k_r, 2),
                    L0_mm=round(L0, 1), entraxe_mm=[round(min(x[2] for x in lims), 1), round(max(x[2] for x in lims), 1)],
                    allongement_mm=[round(min(x[3] for x in lims), 1), round(max(x[3] for x in lims), 1)],
                    effort_N=[round(min(x[1] for x in lims), 1), round(Fmax, 1)],
                    tau_max_MPa=round(tau_max), tau_adm_MPa=round(0.33 * Rm), tau_initiale_MPa=round(tau_i), Rm_MPa=round(Rm),
                    indice=round(Cw, 1))
RES = {r: residu(r) for r in K.COMP_REGLAGE}
REG = min(RES, key=lambda r: (round(RES[r][0], 2), RES[r][1]))      # trou conseillé : plus petit couple résiduel pendant le cycle
Freg = max(ressort(q2, REG)[1] for q2 in range(K.LIM["J2"][0], K.LIM["J2"][1] + 1))
R["compensateur"] = dict(trou_conseille_mm=K.COMP_PIN_A + REG, effort_max_a_ce_trou_N=round(Freg, 1),
                         tau_max_a_ce_trou_MPa=round(8 * Freg * Dm * Kw / (math.pi * d ** 3)), tau_adm_statique_MPa=round(0.45 * Rm),   # 0,45 Rm : EN 13906-2, sans fatigue
                         A=list(K.COMP_A), rb=K.COMP_RB, phi=K.COMP_PHI, broches=[K.COMP_PIN_A, K.COMP_PIN_B],
                         residu_Nm={("%.0f mm" % (K.COMP_PIN_A + r)): [round(x, 2) for x in RES[r]] for r in K.COMP_REGLAGE},
                         sans_ressort_Nm=[R["gravite_Nm"]["cycle"][0], R["gravite_Nm"]["pire"][0]])

# ------------------------------------------------------------------ 3. charge des servos (MG996R : 9,4 kg.cm à 4,8 V, 11 kg.cm à 6 V)
MG = 11.0 * 0.0981                                # couple de calage à 6 V, N.m
ETA, RED = 0.95, 3.0                              # rendement et rapport des courroies 20/60 dents
t2c, t2p = RES[REG]
t3c, t3p = R["gravite_Nm"]["cycle"][1], R["gravite_Nm"]["pire"][1]
t4c, t4p = R["gravite_Nm"]["cycle"][2], R["gravite_Nm"]["pire"][2]
srv = {"J2": (t2c / RED / ETA, t2p / RED / ETA), "J3": (t3c / RED / ETA, t3p / RED / ETA), "J4": (t4c, t4p)}
R["servos"] = {j: dict(cycle_Nm=round(c, 3), pire_Nm=round(p, 3), cycle_pct=round(100 * c / MG), pire_pct=round(100 * p / MG))
               for j, (c, p) in srv.items()}

# ------------------------------------------------------------------ 4. inertie autour de J1 et engrenage J1 (m1, 40/40 dents, largeur 6)
def inertie_j1(q):
    ch = K.chain(q)
    I = 0.0
    for i, m, c, _ in LOC:
        p = ch[i].multVec(c)
        I += m * (p.x ** 2 + p.y ** 2) * 1e-6
    p = K.tcp(q, 1)
    I += CHARGE * (p.x ** 2 + p.y ** 2) * 1e-6
    m_t, c_t = mc(GR["Tourelle"])
    I += m_t * (c_t.x ** 2 + c_t.y ** 2 + 0.045 ** 2 * 1e6) * 1e-6       # tourelle : rayon de giration ~45 mm
    return I * 1.3                                                      # + 30 % (inerties propres des segments)


I1 = max(inertie_j1(q) for q, t in GRID)
Y40 = 0.389                                       # facteur de Lewis, 40 dents, 20°
lewis = lambda T, r, b, m, Y: (T * 1000.0 / r) / (b * m * Y)
EF_J1 = 55.5                                      # MPa de pointe au pied de dent par N.m : éléments finis sur le contour réellement déposé (couronne 2.1, 22/12/2026)
ALPHA_J1 = 2.5                                    # rad/s2, limite à programmer : contrainte de pointe voisine de 20 MPa
R["j1"] = dict(inertie_kgm2=round(I1, 4), alpha_max_rad_s2=round(MG / I1, 1),
               limite_a_programmer_rad_s2=ALPHA_J1, couple_a_la_limite_Nm=round(I1 * ALPHA_J1, 2),
               pointe_EF_MPa={"limite": round(EF_J1 * I1 * ALPHA_J1), "calage du servo": round(EF_J1 * MG)},
               contrainte_dent_MPa={"limite": round(lewis(I1 * ALPHA_J1, 20.0, 6.0, 1.0, Y40), 1), "alpha 5 rad/s2": round(lewis(I1 * 5, 20.0, 6.0, 1.0, Y40), 1),
                                    "alpha 10 rad/s2": round(lewis(I1 * 10, 20.0, 6.0, 1.0, Y40), 1),
                                    "calage du servo": round(lewis(MG, 20.0, 6.0, 1.0, Y40), 1)})
# pinces (12 dents, r 6, largeur 5) et verrou (24 dents, r 12, largeur 5,5) : à ne pas caler
R["dentures_au_calage_MPa"] = {"pignon de pince 12 dents (2 crémaillères)": round(lewis(MG / 2, 6.0, 5.0, 1.0, 0.245), 0),
                               "pignon de verrou 24 dents": round(lewis(MG, 12.0, 5.5, 1.0, 0.337), 0)}
R["effort_de_serrage_pince_N"] = {"20 % du couple": round(0.2 * MG * 1000 / 6.0 / 2), "calage": round(MG * 1000 / 6.0 / 2)}

# ------------------------------------------------------------------ 5. courroies GT2 6 mm (20/60 dents)
rp20, rp60 = 20 * 2.0 / (2 * math.pi), 60 * 2.0 / (2 * math.pi)
R["courroies"] = dict(
    J2=dict(longueur=200, tension_utile_pire_N=round(t2p / (rp60 / 1000.0)), tension_au_calage_N=round(MG / (rp20 / 1000.0))),
    J3=dict(longueur=300, tension_utile_pire_N=round(t3p / (rp60 / 1000.0)), tension_au_calage_N=round(MG / (rp20 / 1000.0))))

# ------------------------------------------------------------------ 6. accouplements sur cannelure (PLA, alésage Ø5,6 emmanché)
tau_petg = 25.0                                   # MPa, cisaillement de la matière imprimée (prudent)
prise = 3.8                                       # mm de cannelure dans le moyeu : L_CAN de gen_v13.py (4,2 de cannelure moins 0,4 de jeu)
cap = math.pi * 5.9 * prise * tau_petg * 0.5 * (5.9 / 2) / 1000.0  # 50 % des dents en prise, N.m
R["cannelures"] = dict(capacite_Nm=round(cap, 2), calage_servo_Nm=round(MG, 2), coefficient=round(cap / MG, 1),
                       moyeux=fixations.get("moyeux", []))

# ------------------------------------------------------------------ 7. arbre J2 et bride (PLA, creux Ø30/Ø22)
T_arbre = MG * RED * ETA
Jp = math.pi * (30 ** 4 - 22 ** 4) / 32
R["arbre_J2"] = dict(couple_max_Nm=round(T_arbre, 2), contrainte_MPa=round(T_arbre * 1000 * 15 / Jp, 2),
                     effort_par_vis_bride_N=round(T_arbre * 1000 / (4 * 22)))

json.dump(R, open(LOTS + "calculs.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(R, ensure_ascii=False, indent=1))
