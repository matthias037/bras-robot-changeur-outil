# -*- coding: utf-8 -*-
"""Contrôle de la sortie du câble de chaque servo MG996R (robot en pose d'origine), à lancer dans FreeCAD après gen_v13.py.
Sur les MG996R du projet, le câble sort de la petite face côté arbre (vérifié sur les servos le 11/12/2026) par un embout
moulé de 6,5 mm de long, de 2 à 7 mm au-dessus du fond (fiche TowerPro). Deux contrôles par servo :
  1. embout : une sonde de 0,2 mm plus grande que l'embout, sur toute sa longueur, ne doit toucher aucune pièce (servo J1 :
     embout ramené à 4,6 mm de large au cutter, dans la fente du fond imprimé) ;
  2. trajet du câble : un faisceau de Ø2,4 mm (comme cables_v13.py) part du bout de l'embout et doit arriver libre au-delà.
Usage : SCRIPT=sorties_servos_v13.py freecadcmd lancer_fc.py ; résultat dans lots_v13/sorties_servos.json"""
import json, os
import Part
from FreeCAD import Vector as V, Matrix, Placement

LOTS = globals().get("LOTS", os.path.join(os.path.dirname(os.path.abspath(__file__)), "lots_v13") + os.sep)
A, TIP = 10.25, 42.9                     # MG996R (STD dans gen_v13.py) : face côté arbre à 10,25 mm de l'axe, bout d'arbre à 42,9 mm du fond
PROF, Z0, Z1 = 6.5, 1.8, 7.2             # embout (PF_L, PF_Z0, PF_Z1)
DEMI_L = {"Servo J1 (MG996R)": 2.4}      # demi-largeur de la sonde (3,6 par défaut)
R = 1.2                                  # rayon du faisceau
ZC = -TIP + 4.5                          # hauteur de la sortie
DROIT = [(A + PROF + 1.4, 0, ZC), (A + 16.0, 0, ZC)]
TRAJETS = {                              # trajet du câble dans le repère du servo (défaut : tout droit sur 12 mm)
    "Servo J5 (MG996R)": [(A + 7.95, 0, ZC), (A + 7.95, -11.6, ZC), (A + 7.95, -11.6, -TIP + 2.1),
                          (0.0, -11.6, -TIP + 2.1)],   # vers le dégagement, puis le trajet « Servo J5 -> canal »
    "Servo J4 (MG996R)": [(A + 8.0, 0, ZC), (A + 6.0, 9.0, ZC), (A + 3.0, 13.2, ZC), (A + 3.0, 13.2, -41.4),
                          (0.0, 13.2, -41.4)],         # bout arrondi de l'avant-bras : retour le long du servo jusqu'au faisceau
    "T1 Servo de pince (MG996R)": [(A + 7.95, 0, ZC), (A + 12.0, 0, ZC), (A + 12.0, -12.0, ZC)],     # vers la plaque outil
    "T2 Servo de pince (MG996R)": [(A + 7.95, 0, ZC), (A + 12.0, 0, ZC), (A + 12.0, -12.0, ZC)],
}

comp = Part.Shape()
comp.read(LOTS + "reference.brep")
names = json.load(open(LOTS + "ordre_corps.json", encoding="utf-8"))
SH = dict(zip(names, comp.childShapes()))


def repere(s):
    """Repère local du servo retrouvé sur sa forme : Z = arbre, X = du corps vers l'arbre, origine au bout d'arbre."""
    f = [f for f in s.Faces if f.Surface.__class__.__name__ == "Cylinder" and abs(f.Surface.Radius - 2.8) < 1e-3][0]
    a = V(f.Surface.Axis).normalize()
    c = (s.Solids[0] if s.ShapeType == "Compound" else s).CenterOfMass
    pts = [v.Point for v in f.Vertexes]
    p = f.Surface.Center
    if (pts[0] - c).dot(a) < 0:
        a = a * -1
    o = p + a * max((q - p).dot(a) for q in pts)
    d = c - o
    d = d - a * d.dot(a)
    x = (d * -1).normalize()
    return o, x, a.cross(x), a


def sonde(o, x, y, z, x0, x1, l):
    b = Part.makeBox(x1 - x0, 2 * l, Z1 - Z0)
    b.Placement = Placement(Matrix(x.x, y.x, z.x, 0, x.y, y.y, z.y, 0, x.z, y.z, z.z, 0, 0, 0, 0, 1))
    b.translate(o + x * x0 + y * (-l) + z * (-TIP + Z0))
    return b


def tube(P):
    s = None
    for a, b in zip(P[:-1], P[1:]):
        c = Part.makeCylinder(R, (b - a).Length, a, b - a)
        s = c if s is None else s.fuse(c)
    for p in P:
        s = s.fuse(Part.makeSphere(R, p))
    return s


def touche(forme, sauf):
    out = []
    for m, t in SH.items():
        if m == sauf or not forme.BoundBox.intersect(t.BoundBox):
            continue
        v = forme.common(t).Volume
        if v > 0.05:
            out.append((m, round(v, 1)))
    return out


bilan = []
for n, s in SH.items():
    if "Servo" not in n or "MG996R" not in n:
        continue
    o, x, y, z = repere(s)
    t1 = touche(sonde(o, x, y, z, A + 0.05, A + PROF, DEMI_L.get(n, 3.6)), n)
    t2 = touche(tube([o + x * u + y * v + z * w for u, v, w in TRAJETS.get(n, DROIT)]), n)
    bilan.append(dict(servo=n, passe_fil=t1, trajet=t2, libre=not t1 and not t2))
    print("%-30s embout %-8s trajet %s" % (n, "libre" if not t1 else "BLOQUÉ par %s" % t1, "libre" if not t2 else "BLOQUÉ par %s" % t2))
json.dump(bilan, open(LOTS + "sorties_servos.json", "w"), ensure_ascii=False, indent=1)
print("sorties de câble libres : %d / %d" % (sum(b["libre"] for b in bilan), len(bilan)))
assert all(b["libre"] for b in bilan), "câble de servo bloqué : corriger les encoches de gen_v13.py"
