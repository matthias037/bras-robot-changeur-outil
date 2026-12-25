# -*- coding: utf-8 -*-
"""Contrôle des passages de câbles de la V1.3 (robot en pose d'origine), à lancer dans FreeCAD après gen_v13.py.
Chaque liaison est dessinée à son vrai diamètre, fils groupés comme ils le seront, et l'on cherche les corps qu'elle traverse.
Deux dessins : un faisceau rond (rayon), ou une nappe de fils séparés (colonnes × rangs [× diamètre]) là où la place est comptée.
Diamètres extérieurs : silicone 28 AWG 1,2 mm, 22 AWG 1,7 mm, 20 AWG 1,8 mm ; fils de servo 1,3 mm ; un faisceau rond rempli à 60 %.
Le 22/12, un seul Ø de 2,4 mm servait partout : il passait dans un trou Ø5 où 11 fils ne passent pas.
Les mouvements ont été contrôlés à part ; le résultat est dans la liste des composants, feuille « Câbles en mouvement »."""
import os, sys, json, math
# Dossier cao/ du dépôt (celui de ce script). Si le code est lancé par exec() sans __file__,
# on prend la variable d'environnement CAO_DIR, sinon le dossier courant.
_f = globals().get("__file__")
HERE = os.path.dirname(os.path.abspath(_f)) if _f else os.path.abspath(os.environ.get("CAO_DIR", os.getcwd()))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import Part
from FreeCAD import Vector as V, Placement
import cine_v13 as K

LOTS = globals().get("LOTS", HERE + "/lots_v13/")
comp = Part.Shape()
comp.read(LOTS + "reference.brep")
names = json.load(open(LOTS + "ordre_corps.json", encoding="utf-8"))
SH = dict(zip(names, comp.childShapes()))
FT, FB, FF, FW, FR = K.chain([0, 0, 0, 0, 0])
FC = K.coupling([0, 0, 0, 0, 0])
W = Placement()
FS = K.station(K.PHI_PICK)                                 # repère du convoyeur : x en travers (robot du côté -x), y le long de la bande
D5, XF, L2 = K.D5, K.D5 + K.XM, K.L2
RC = 27.5 * math.sqrt(0.5)                                 # trou des câbles de la boucle J5 dans le fond du rotor (45°)
X_, Y_, Z_ = (1, 0, 0), (0, 1, 0), (0, 0, 1)
FIL = 1.3                                                  # fil le plus gros des nappes (servo J5)
FA = "Faisceau J1 (10 fils silicone)"

# (liaison, repère, forme, points, corps autorisés). Forme : rayon d'un faisceau rond, ou (colonnes, rangs[, diamètre]) d'une nappe ;
# chaque point d'une nappe porte alors ses deux directions : (point, direction des colonnes, direction des rangs).
ROUTES = [
    ("Table -> embase : 3 nappes, 12 V et capteurs", W, (8, 2, 2.75), [((22, -92, 9.2), X_, Z_), ((22, -64, 9.2), X_, Z_), ((22, -59.5, 10.4), X_, Z_), ((22, -50, 10.4), X_, Z_)], []),
    ("Embase : nappes vers la carte d'extension", W, (8, 2, 2.75), [((14, -50, 14), Y_, Z_), ((-24, -44, 14), Y_, Z_)], []),
    ("Embase : 12 V vers la platine", W, 2.2, [(22, -50, 10.4), (46, -44, 9), (58, -30, 9), (59.5, 20, 10), (53, 48, 13), (50.7, 57, 14.3)], []),
    ("Voyant d'état -> haut de la platine -> carte d'extension", W, 1.4, [(63.4, 24.7, 39.5), (61, 40, 48), (52, 55, 58.2), (-40, 52, 58.2), (-43, 48, 57), (-44, 46, 52)], []),
    ("Carte d'extension -> guide central", W, 3.1, [(-29, 14, 12), (-20, 8, 10), (-3, 0, 10)], [FA]),
    ("Guide central -> arbre creux -> passant de tourelle", W, 3.1, [(0.2, 0, 14), (0.2, 0, 78), (13, -1.5, 84.4), (29.6, -1.5, 84.8), (30.2, 13.6, 84.8), (28.8, 27.3, 85), (28.3, 27.3, 93), (28.3, 22, 99)], [FA]),
    ("Carte A -> arbre J2", FT, 3.1, [(29.6, 18, 151.5), (29.6, 10.4, 155.2), (17, -14, 168), (10.6, -16, 172.6), (0, -14, 180), (0, 20, 180)], []),
    ("Régulateur A -> carte A, sous le compensateur", FT, 1.9, [(-22, 28.5, 89.8), (-8, 28.5, 90), (4, 28.5, 91.5), (7, 27.0, 94.5), (14, 25.8, 100)], []),
    ("Arbre J2 -> les deux colliers du bras", FB, 3.1, [(0, -10, 0), (-1, 46, 3), (-3.6, 54.2, 9), (-16, 54.2, 30), (-22, 51.2, 45), (-22, 50.8, 97)], []),
    ("Colliers du bras -> arbre J3", FB, 2.6, [(-22, 50.8, 92), (-10.5, 53.2, 127), (0.8, 55.2, 160), (1.4, 55.2, 170), (1.2, 52.6, 174), (0, 34, 179.5)], []),
    ("Arbre J3 -> passant -> carte B", FF, 2.6, [(0, 58, 0), (0, 9, 0), (0, 10.5, 16), (3, 10.5, 24), (14, 8, 24.5), (32, 4.5, 16), (44.5, 5.5, 11)], []),
    ("Carte B -> passants -> fente de l'avant-bras", FF, (4, 3), [((90, 6, 13.2), Z_, Y_), ((106, 11.6, 13.9), Z_, Y_), ((120, 11.6, 13.7), Z_, Y_), ((139, 11.6, 14.5), Z_, Y_), ((168, 14.4, 14.0), Z_, Y_),
                                                                ((178.5, 15.4, 14.0), Z_, Y_)], []),
    ("Fente -> axe creux J4", FF, (6, 2), [((180, 17.5, 13.0), X_, Z_), ((180, 21.7, 13.0), X_, (0, .5, .87)), ((180, 23.4, 11.0), X_, Y_), ((180, 23.4, 9.2), X_, Y_)], []),
    ("Axe creux J4 : de la lumière au capot", FF, (4, 3), [((180, 24.0, 7.0), X_, Y_), ((180, 25.2, 1.0), X_, (0, .8, .6)), ((180, 27.5, 0), X_, Z_), ((180, 33, 0), X_, Z_)], []),
    ("Axe creux J4 -> capot -> canal de la joue", FW, (4, 3), [((0, 30, 0), Z_, X_), ((0, 33.2, 0), Z_, X_), ((2.0, 35.3, 0), Z_, (-.7, .7, 0)), ((6, 35.4, 0), Z_, Y_),
                                                              ((15.5, 34.6, 0), Z_, (.5, .85, 0)), ((18.0, 30.4, 0), Z_, (.85, .5, 0)), ((22, 29.4, 0), Z_, Y_), ((29, 29.4, 0), Z_, Y_)], []),
    ("Servo J5 -> canal", FW, (3, 1), [((31, 11.6, 0), Z_, X_), ((32, 20, 0), Z_, X_), ((32, 29, 0), Z_, X_)], []),
    ("Canal du poignet et du nez -> boucle J5", FW, (4, 2), [((29, 29.4, 0), Z_, Y_), ((66, 29.4, 0), Z_, Y_), ((69.0, 29.4, -0.4), Z_, Y_)], ["Boucle de câbles J5"]),
    ("Boucle J5 -> chambre du changeur", FR, 2.2, [(D5 - 3, RC, RC), (D5 + 8, RC, RC)], ["Boucle de câbles J5"]),
    ("Chambre du changeur -> connecteur", FR, (4, 1, 1.22), [((XF - 12.5, 0, -36.6), Y_, Z_), ((XF - 9.0, 0, -36.8), Y_, Z_), ((XF - 7.2, 0, -35.4), Y_, X_), ((XF - 7.2, 0, -26.6), Y_, X_),
                                                          ((XF - 5.6, 0, -25.4), Y_, Z_)],
     ["Connecteur magnétique mâle"]),
    ("Connecteur de l'outil -> corps de pince", FC, (2, 2), [((6.4, 3.2, -25), Z_, X_), ((8.6, 5.6, -25), Y_, Z_), ((16, 6.4, -25), Y_, Z_)], ["T1 Connecteur magnétique femelle"]),
    ("Pupitre : câbles 12 V", W, 2.8, [(329, -350, 6.5), (329, -378, 10.4), (329, -388, 10.4), (326, -414, 12), (290, -441, 10), (244, -441, 10), (242.5, -428, 14)], ["Module relais 12 V"]),
    ("Pupitre : nappe de l'embase vers la carte P", W, (16, 1, 1.27), [((260, -350, 6.5), X_, Z_), ((260, -372.5, 8.4), X_, Z_), ((260, -384, 8.6), X_, Z_), ((260, -391, 27), X_, Y_)], ["Carte P (pupitre)"]),
    ("Écran : nappe 6 fils, du mur au bornier de l'Uno R4", W, 2.0, [(-381, -352, 6.5), (-381, -371, 9.8), (-381, -389, 9.8), (-370, -397, 13), (-369.5, -410, 20), (-372, -430, 30),
                                                                   (-390, -449, 35.5)], []),
    ("Écran : fils Dupont de l'Uno R4 (D6 à D13) à l'écran", W, (13, 1, 1.6), [((-403, -403.2, 33.0), X_, Y_), ((-403, -402.0, 38.5), X_, Y_), ((-403, -388, 41), X_, Z_), ((-403, -379, 46), X_, Y_),
                                                                             ((-403, -377.6, 53.0), X_, Y_)], []),
    ("Écran : fils Dupont de l'Uno R4 (A2, A3, 5 V, masse) à l'écran", W, 2.6, [(-386.5, -451.5, 35.0), (-386.5, -445, 38.0), (-388, -425, 41.5), (-392, -396, 46.5), (-395, -379.5, 50.5)], []),
    # Convoyeur : lecteur et capteur infrarouge sont prêtés, la nappe s'y enfiche par des fils Dupont (corps de 14 mm sous les broches)
    ("Convoyeur : fiches Dupont du lecteur RFID", FS, (8, 1, 2.54), [((0, 36.85, 45.9), X_, Y_), ((0, 36.85, 33.3), X_, Y_)], ["Lecteur RFID RC522"]),
    ("Convoyeur : fils du lecteur RFID, par le trou du flasque côté robot, puis au collier", FS, 2.6, [(0, 36.9, 29.5), (-8, 37, 26), (-24, 38, 24.5), (-39.5, 41, 24.5), (-39.5, 62, 28)], []),
    ("Convoyeur : fiches Dupont du capteur infrarouge", FS, (3, 1, 2.54), [((69, -15, 69.5), Y_, Z_), ((85, -15, 69.5), Y_, Z_)], ["Capteur IR"]),
    ("Convoyeur : fils du capteur infrarouge, à travers les deux flasques", FS, 1.6, [(86, -15, 69.5), (88, -12, 60), (70, 20, 40), (46, 32, 25), (30, 37, 24), (-24, 45, 27), (-44, 46, 27)], []),
]


def tube(pts, r):
    s = None
    for a, b in zip(pts[:-1], pts[1:]):
        d = b - a
        c = Part.makeCylinder(r, d.Length, a, d)
        s = c if s is None else s.fuse(c)
    for p in pts:
        s = s.fuse(Part.makeSphere(r, p))
    return s


def formes(forme, pts):
    """Un faisceau rond, ou autant de fils que de cases de la nappe."""
    if not isinstance(forme, tuple):
        return [tube([V(*p) for p in pts], forme)]
    nc, nr, d = (forme + (FIL,))[:3]
    out = []
    for i in range(nc):
        for j in range(nr):
            a, b = (i - (nc - 1) / 2.0) * d, (j - (nr - 1) / 2.0) * d
            out.append(tube([V(*p) + V(*u).normalize() * a + V(*w).normalize() * b for p, u, w in pts], d / 2.0 - 0.01))
    return out


def controle():
    bilan = []
    for nom, fr, forme, pts, ok in ROUTES:
        touche, ou = {}, {}
        for t in formes(forme, pts):
            t.Placement = fr.multiply(t.Placement)
            bb = t.BoundBox
            for b, s in SH.items():
                if b in ok or not bb.intersect(s.BoundBox):
                    continue
                c = t.common(s)
                if c.Volume > 0.05:
                    touche[b] = touche.get(b, 0.0) + c.Volume
                    p = fr.inverse().multVec(c.BoundBox.Center)            # endroit du contact, dans le repère de la liaison
                    ou[b] = "(%.1f, %.1f, %.1f)" % (p.x, p.y, p.z)
        q = ["%s (%.1f mm3 en %s)" % (b, v, ou[b]) for b, v in touche.items()]
        bilan.append(dict(trajet=nom, forme=forme, libre=not q, touche=q))
        print("%-55s %s" % (nom, "libre" if not q else "BLOQUÉ par " + ", ".join(q)))
    json.dump(bilan, open(LOTS + "cables.json", "w"), ensure_ascii=False, indent=1)
    print("trajets libres : %d / %d" % (sum(b["libre"] for b in bilan), len(bilan)))
    return bilan


SEUL = globals().get("SEUL")                               # essai d'une partie des liaisons : liste de débuts de noms
if SEUL:
    ROUTES = [r for r in ROUTES if r[0].startswith(tuple(SEUL))]
controle()
