# -*- coding: utf-8 -*-
"""Couples statiques de gravité de la V1.3 (masses de la CAO), le long des cycles et en pire cas, et couple vu par chaque servo."""
import sys, os, json, math, importlib
# Dossier cao/ du dépôt (celui de ce script). Si le code est lancé par exec() sans __file__,
# on prend la variable d'environnement CAO_DIR, sinon le dossier courant.
_f = globals().get("__file__")
HERE = os.path.dirname(os.path.abspath(_f)) if _f else os.path.abspath(os.environ.get("CAO_DIR", os.getcwd()))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import Part
from FreeCAD import Vector as V, Placement, Rotation
import cine_v13 as K
importlib.reload(K)
LOTS = HERE + "/lots_v13/"
RHO = {"PLA": 0.62e-3, "PETG": 0.66e-3, "PETCF": 0.70e-3, "TPU": 1.21e-3, "ALU": 2.70e-3, "MDF": 0.75e-3, "PMMA": 1.19e-3, "ACIER": 7.85e-3, "CAOUT": 1.10e-3}
corps = json.load(open(LOTS + "corps.json", encoding="utf-8"))
names = json.load(open(LOTS + "ordre_corps.json", encoding="utf-8"))
comp = Part.Shape()
comp.read(LOTS + "reference.brep")
SH = dict(zip(names, comp.childShapes()))
_asm = os.path.join(HERE, "gen_assemblage_v13.py")
ns = {"__name__": "__couples__", "__file__": _asm}
exec(open(_asm, encoding="utf-8").read(), ns)
G = ns["G"]
PAYLOAD = 0.100                     # kg au point outil (pièce de 30 mm et marge)


def mass_com(bodies):
    m, mx = 0.0, V()
    for b in bodies:
        c = corps[b]
        mb = (c["mass"] if c.get("mass") is not None else c["volume"] * RHO.get(c["mat"], 0)) / 1000.0
        m += mb
        s = SH[b].Solids[0] if SH[b].Solids else SH[b]
        mx += s.CenterOfMass * mb
    return m, mx * (1.0 / m)


# masses des segments à la pose d'origine (outil 1 monté)
seg = {}
for name in ("Bras", "Avant-bras", "Poignet", "Rotor J5", "Disque à cames", "Mors de verrou 1", "Mors de verrou 2", "Mors de verrou 3",
             "Pignon de verrou", "T1 Outil", "T1 Pignon", "T1 Mors A", "T1 Mors B", "Compensateur - tige"):
    seg[name] = mass_com(G[name])
H = K.chain([0, 0, 0, 0, 0])
for k, (m, c) in seg.items():
    print("%-22s %6.0f g" % (k, m * 1000))
dist_bras = ("Bras",)
dist_fa = ("Avant-bras",)
dist_w = ("Poignet", "Rotor J5", "Disque à cames", "Mors de verrou 1", "Mors de verrou 2", "Mors de verrou 3", "Pignon de verrou",
          "T1 Outil", "T1 Pignon", "T1 Mors A", "T1 Mors B")
IDX = {"Bras": 1, "Avant-bras": 2, "Poignet": 3}
for k in dist_w[1:]:
    IDX[k] = 4


def torques(q):
    ch = K.chain(q)
    pts = []
    for k in dist_bras + dist_fa + dist_w:
        i = IDX[k]
        m, c = seg[k]
        pts.append((m, ch[i].multVec(H[i].inverse().multVec(c))))
    pts.append((PAYLOAD, K.tcp(q, 1)))
    S = V(0, 0, K.ZS)
    E = ch[2].Base
    Wp = ch[3].Base
    g = 9.81
    # couple autour de +Y (gravité selon -Z) : tau = sum m g (x_i - x_axe), en N.m ; ramené au plan vertical du bras
    u = V(math.cos(math.radians(q[0])), math.sin(math.radians(q[0])), 0)
    t2 = sum(m * g * (p - S).dot(u) for m, p in pts) / 1000.0
    t3 = sum(m * g * (p - E).dot(u) for m, p in pts[len(dist_bras):]) / 1000.0
    t4 = sum(m * g * (p - Wp).dot(u) for m, p in pts[len(dist_bras) + len(dist_fa):]) / 1000.0
    return t2, t3, t4


kgcm = lambda nm: nm / 0.0981
S = []
for b in range(3):
    S += K.cycle_tri(b, 10)
for a, c, ph in ((1, 2, K.BIN_ANGLES[1]), (2, 3, 0), (3, 1, 0)):
    S += K.changement_outil(a, c, ph, 10)
cyc = [torques(s["q"]) for s in S]
worst_cycle = [max(abs(t[i]) for t in cyc) for i in range(3)]
# pire cas dans les butées : bras et avant-bras les plus en porte-à-faux
best = [0, 0, 0]
for q2 in range(K.LIM["J2"][0], K.LIM["J2"][1] + 1, 5):
    for q3 in range(K.LIM["J3"][0], K.LIM["J3"][1] + 1, 4):
        for q4 in (-60, -30, 0, 30, 60, 90, 120):
            t = torques([0, q2, q3, q4, 0])
            best = [max(best[i], abs(t[i])) for i in range(3)]
MG996R = 11.0
print("couple au joint, cycle max (kg.cm)   : J2 %.1f  J3 %.1f  J4 %.1f" % tuple(kgcm(x) for x in worst_cycle))
print("couple au joint, pire cas butées      : J2 %.1f  J3 %.1f  J4 %.1f" % tuple(kgcm(x) for x in best))
sv2 = kgcm(best[0]) * 0.5 / 3 / 0.95
sv3 = kgcm(best[1]) / 3 / 0.95
sv4 = kgcm(best[2])
print("au servo (pire cas) : J2 %.1f (3:1 + ressort 50 %%, %d %% du MG996R)  J3 %.1f (3:1, %d %%)  J4 %.1f (direct, %d %%)"
      % (sv2, 100 * sv2 / MG996R, sv3, 100 * sv3 / MG996R, sv4, 100 * sv4 / MG996R))
json.dump(dict(cycle=[kgcm(x) for x in worst_cycle], pire=[kgcm(x) for x in best], servo=[sv2, sv3, sv4],
               masses={k: v[0] * 1000 for k, v in seg.items()}),
          open(LOTS + "couples.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
