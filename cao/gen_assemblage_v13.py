# -*- coding: utf-8 -*-
"""
Assemblage et études de mouvement NØDE CAD de la V1.3.
Écrit lots_v13/11_assemblage.json (composants, liaisons, couplages) et lots_v13/12_mouvements.json
(tri d'une pièce puis échange de la pince 1 contre la pince à mors larges, pilotés par le seul bras maître).
"""
import os, sys, json, math, importlib
# Dossier cao/ du dépôt (celui de ce script). Si le code est lancé par exec() sans __file__,
# on prend la variable d'environnement CAO_DIR, sinon le dossier courant.
_f = globals().get("__file__")
HERE = os.path.dirname(os.path.abspath(_f)) if _f else os.path.abspath(os.environ.get("CAO_DIR", os.getcwd()))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import FreeCAD as App
from FreeCAD import Vector as V, Placement, Rotation
import cine_v13 as K
importlib.reload(K)

D = globals().get("LOTS", HERE + "/lots_v13/")
ordre = json.load(open(D + "ordre_corps.json", encoding="utf-8"))
N = globals().get("NSEG", 10)
ANIM = globals().get("ANIM")
CAM = globals().get("CAM")
SIZE = globals().get("SIZE", (1280, 800))
pt = lambda v: [round(v.x, 6), round(v.y, 6), round(v.z, 6)]

# ---------------------------------------------------------------- composants
G = {}
def g(name, pred):
    G[name] = [b for b in ordre if pred(b)]
    assert G[name], name

st = lambda *p: (lambda b: b.startswith(p))
eq = lambda *n: (lambda b: b in n)
g("Tourelle", lambda b: b.startswith(("Tourelle - ", "Roulement J2", "Servo J2", "Poulie J2", "Courroie J2", "Carter de courroie J2", "Régulateur A", "Carte A")))
g("Compensateur - corps", eq("Compensateur - corps"))
g("Compensateur - tige", eq("Compensateur - tige"))
g("Bras", lambda b: b.startswith(("Bras - ", "Roulement J3", "Servo J3", "Poulie J3", "Courroie J3", "Carter de courroie J3", "Capot d'axe J2")))
g("Avant-bras", lambda b: b.startswith(("Avant-bras - ", "Servo J4", "Régulateur B", "Carte B")))
g("Poignet", lambda b: b.startswith(("Poignet - ", "Roulement J4", "Roulement J5", "Servo J5", "Boucle de câbles J5")))
g("Pignon J1", eq("Pignon J1 (40 dents)"))
g("Rotor J5", lambda b: b.startswith(("Rotor J5", "Servo de verrou", "Fin de course", "Connecteur magnétique mâle")))
g("Pignon de verrou", eq("Pignon de verrou"))
g("Disque à cames", eq("Disque à cames"))
for _k in (1, 2, 3):
    g("Mors de verrou %d" % _k, eq("Mors de verrou %d" % _k))
for k in (1, 2, 3):
    n = "T%d " % k
    mv = (n + "Pignon de pince", n + "Mors A", n + "Patin A", n + "Mors B", n + "Rallonge du mors B", n + "Patin B")
    g(n + "Outil", lambda b, n=n, mv=mv: b.startswith(n) and b not in mv)
    if k in (1, 2):
        g(n + "Pignon", eq(n + "Pignon de pince"))
        g(n + "Mors A", eq(n + "Mors A", n + "Patin A"))
        g(n + "Mors B", eq(n + "Mors B", n + "Rallonge du mors B", n + "Patin B"))
g("Pièce cycle", eq("Pièce cycle", "Pièce cycle - tag"))
# bras maître : le porteur d'une articulation garde son 608, son support de capteur et l'AS5600 ; l'enfant emporte le
# porte-aimant, le joint torique et l'aimant (ceux de J1 restent avec l'embase, fixe). L'élastique, dessiné droit, suit la
# tourelle : il est dans un plan à part (Y < 21) et le bras tourne sans le toucher.
MJ_P = lambda *j: sum((("Maître - support de capteur " + x, "Maître - capteur " + x, "Maître - roulement " + x) for x in j), ())
MJ_E = lambda *j: sum((("Maître - porte-aimant " + x, "Maître - joint torique " + x, "Maître - aimant " + x) for x in j), ())
g("Maître - tourelle", eq("Maître - tourelle", "Maître - élastique de compensation", *MJ_P("J1", "J2")))   # élastique accroché au poteau
g("Maître - bras", eq("Maître - bras", *MJ_E("J2", "J3")))
g("Maître - avant-bras", eq("Maître - avant-bras", *MJ_P("J3", "J4")))
g("Maître - poignet", eq("Maître - poignet", "Maître - palier J5", *(MJ_E("J4") + MJ_P("J5"))))
g("Maître - poignée", eq("Maître - poignée", "Maître - support de capteur de gâchette", "Maître - bouton de couplage", "Maître - capuchon de couplage",
                        "Maître - capteur de gâchette", *MJ_E("J5")))
g("Maître - gâchette", eq("Maître - gâchette", "Maître - aimant de gâchette"))
moving = set(b for v in G.values() for b in v)
cellule = [b for b in ordre if b not in moving]

cmds = []
C = lambda c, **p: cmds.append({"command": c, "params": p})
C("component.create", name="Cellule", parent="root", activate=False)
C("component.move_bodies", bodies=cellule, component="Cellule")
for name, bodies in G.items():
    C("component.create", name=name, parent="root", activate=False)
    C("component.move_bodies", bodies=bodies, component=name)
C("occurrence.ground", occurrence="Cellule:1", grounded=True)


def rev(name, a, b, p, z, lim):
    C("joint.create", type="revolute", name=name, flip=True, limits=[list(lim)], quiet=True,
      a={"occurrence": a, "point": pt(p), "z": pt(z)}, b={"occurrence": b, "point": pt(p), "z": pt(z)})


def sld(name, a, b, p, z, lim):
    C("joint.create", type="slider", name=name, flip=True, limits=[list(lim)], quiet=True,
      a={"occurrence": a, "point": pt(p), "z": pt(z)}, b={"occurrence": b, "point": pt(p), "z": pt(z)})


def rigid(name, a, b, p):
    C("joint.as_built", type="rigid", a=a, b=b, at={"occurrence": a, "point": pt(p), "z": [0, 0, 1]}, name=name)


Xv, Yv, Zv = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
S = V(0, 0, K.ZS)
E = S + V(0, 0, K.L1)
W = E + V(K.L2, 0, 0)
L = K.LIM
rev("J1", "Cellule", "Tourelle", V(0, 0, 66), Zv, L["J1"])
rev("J2", "Tourelle", "Bras", S, Yv, L["J2"])
rev("J3", "Bras", "Avant-bras", E, Yv, L["J3"])
rev("J4", "Avant-bras", "Poignet", W, Yv, L["J4"])
rev("J5", "Poignet", "Rotor J5", W, Xv, L["J5"])
# verrou : pignon du servo (axe Z) et pêne coulissant selon +Y (0 = verrouillé, 6 = ouvert), pilotés ensemble
# verrou à 3 mors : pignon du servo (axe Z) -> couronne frontale du disque à cames (axe X) -> 3 mors radiaux
XF = K.D5 + K.XM
X_LK, Z_LK = XF - 25.0, 24.8                      # bout d'arbre du servo de verrou (gen_v13.py)
JAWS = [90.0, 210.0, 330.0]
LOCK_MM = 3.0                                     # course radiale des mors
DISC_DEG = -54.0                                  # rotation du disque pour ouvrir
LOCK_DEG = -DISC_DEG * 28.0 / 12.0                # rotation du pignon (24 dents) pour ouvrir (126°)
rev("Verrou pignon", "Rotor J5", "Pignon de verrou", W + V(X_LK, 0, Z_LK), Zv, (-5, LOCK_DEG + 5))
rev("Disque à cames", "Rotor J5", "Disque à cames", W + V(XF - 10.5, 0, 0), Xv, (DISC_DEG - 5, 5))
for _k, _a in enumerate(JAWS, 1):
    _u = V(0, math.cos(math.radians(_a)), math.sin(math.radians(_a)))
    sld("Mors de verrou %d" % _k, "Rotor J5", "Mors de verrou %d" % _k, W + V(XF - 6.5, 0, 0) + _u * 15.0, _u, (-0.5, LOCK_MM + 0.5))
# pignon du servo J1 : il tourne avec la couronne de tourelle (engrenage 1:1, rayon primitif 20 mm)
rev("Pignon J1 axe", "Cellule", "Pignon J1", V(40, 0, 51), Zv, (-400, 400))
C("joint.gear", a="J1", b="Pignon J1 axe", ra=20, rb=20, quiet=True)
# compensateur d'épaule : boucle fermée pivot A - glissière - pivot B
A = V(*K.COMP_A)
B = K.comp_b(0.0)
Uc = (B - A).normalize()
rev("Compensateur pivot A", "Tourelle", "Compensateur - corps", A, Yv, (-90, 90))
sld("Compensateur course", "Compensateur - corps", "Compensateur - tige", A, Uc, (-12, 28))
rev("Compensateur pivot B", "Compensateur - tige", "Bras", B, Yv, (-120, 120))
# outils : pince 1 sur le rotor, pinces 2 et 3 sur leurs râteliers
FCp = K.coupling([0, 0, 0, 0, 0])
rigid("T1 sur le rotor", "Rotor J5", "T1 Outil", FCp.Base)
for k in (2, 3):
    F = K.rz(K.DOCK_ANGLES[k]).multiply(Placement(V(K.R_DOCK, 0, K.Z_COUPLE_DOCK), K.ry(90.0)))
    rigid("T%d sur râtelier" % k, "Cellule", "T%d Outil" % k, F.Base)
OPEN_MM = 15.0                                   # course des mors (pinces sur tubes, V1.3)
RP = 6.0
for k in (1, 2):
    F = FCp if k == 1 else K.rz(K.DOCK_ANGLES[k]).multiply(Placement(V(K.R_DOCK, 0, K.Z_COUPLE_DOCK), K.ry(90.0)))
    n = "T%d " % k
    y, z = F.Rotation.multVec(Yv), F.Rotation.multVec(Zv)
    rev(n + "pignon", n + "Outil", n + "Pignon", F.multVec(V(25, 20, 10)), y, (-150, 10))
    sld(n + "mors A", n + "Outil", n + "Mors A", F.multVec(V(44, 7, 18)), z, (-1, OPEN_MM + 1))
    sld(n + "mors B", n + "Outil", n + "Mors B", F.multVec(V(44, 7, -18)), z, (-(OPEN_MM + 1), 1))
    # mors A sur le côté +X du pignon : il monte (ouverture) quand le pignon tourne en négatif autour de +Y
    C("joint.rack_pinion", a=n + "pignon", b=n + "mors A", radius=RP, reverse=True, quiet=True)
    C("joint.motion_link", a=n + "mors A", b=n + "mors B", ratio=-1, quiet=True)
rigid("Pièce sur le convoyeur", "Cellule", "Pièce cycle", K.station(K.PHI_PICK).multVec(V(0, 0, K.Z_BELT)))
# bras maître
MP = K.M_POS
MS = MP + V(0, 0, K.M_ZS)
ME = MS + V(0, 0, K.M_L1)
MW = ME + V(K.M_L2, 0, 0)
rev("Maître J1", "Cellule", "Maître - tourelle", MP + V(0, 0, 42), Zv, L["J1"])
rev("Maître J2", "Maître - tourelle", "Maître - bras", MS, Yv, L["J2"])
rev("Maître J3", "Maître - bras", "Maître - avant-bras", ME, Yv, L["J3"])
rev("Maître J4", "Maître - avant-bras", "Maître - poignet", MW, Yv, L["J4"])
rev("Maître J5", "Maître - poignet", "Maître - poignée", MW, Xv, L["J5"])
TRIG_MAX = 12.0
rev("Maître gâchette", "Maître - poignée", "Maître - gâchette", MW + K.M_TRIG, Yv, (-1, TRIG_MAX + 1))
for m, f in (("Maître J1", "J1"), ("Maître J2", "J2"), ("Maître J3", "J3"), ("Maître J4", "J4"), ("Maître J5", "J5")):
    C("joint.motion_link", a=m, b=f, ratio=1, quiet=True)
PIN_OPEN = -math.degrees(OPEN_MM / RP)            # rotation du pignon (négative) pour 8 mm d'ouverture par mors
TRIG_RATIO = -PIN_OPEN / TRIG_MAX                 # gâchette relâchée = pince ouverte, pressée à fond = pince fermée
C("joint.motion_link", a="Maître gâchette", b="T1 pignon", ratio=round(TRIG_RATIO, 6), offset=round(PIN_OPEN, 6), quiet=True)
C("joint.list", moving_only=True)
C("joint.drive", joint="Verrou pignon", value=round(LOCK_DEG, 4))
C("joint.drive", joint="Disque à cames", value=DISC_DEG)
for _k in (1, 2, 3):
    C("joint.drive", joint="Mors de verrou %d" % _k, value=LOCK_MM)
C("joint.drive", joint="Maître J2", value=30)
C("joint.drive", joint="Maître gâchette", value=6)
C("joint.list", moving_only=True)
C("joint.drive", joint="Maître J2", value=0)
C("joint.drive", joint="Maître gâchette", value=0)
C("joint.drive", joint="Verrou pignon", value=0)
C("joint.drive", joint="Disque à cames", value=0)
for _k in (1, 2, 3):
    C("joint.drive", joint="Mors de verrou %d" % _k, value=0)
C("inspect.measure", summary=True)
json.dump({"commands": cmds}, open(D + "11_assemblage.json", "w"), ensure_ascii=False)
print("assemblage :", len(cmds), "commandes,", len(G) + 1, "composants, cellule :", len(cellule), "corps")

# ---------------------------------------------------------------- études de mouvement
M = ["Maître J1", "Maître J2", "Maître J3", "Maître J4", "Maître J5", "Maître gâchette"]
mc = []
C2 = lambda c, **p: mc.append({"command": c, "params": p})


def vals(s):
    return list(s["q"]) + [TRIG_MAX * (1.0 - s["grip"])]


def study(name, samples, budget=900, lock=None):
    keys = [{"joint": jn, "points": [[i, round(vals(s)[j], 4)] for i, s in enumerate(samples)]} for j, jn in enumerate(M)]
    if lock:
        keys.append({"joint": "Verrou pignon", "points": [[i, round(v * LOCK_DEG, 4)] for i, v in lock]})
        keys.append({"joint": "Disque à cames", "points": [[i, round(v * DISC_DEG, 4)] for i, v in lock]})
        for _k in (1, 2, 3):
            keys.append({"joint": "Mors de verrou %d" % _k, "points": [[i, round(v * LOCK_MM, 4)] for i, v in lock]})
    C2("motion.study", name=name, steps=len(samples) - 1, keys=keys)
    C2("motion.interference", study=name, budget_s=budget,
       exclude_pairs=[["Tourelle", "Pignon J1"], ["Pignon de verrou", "Disque à cames"]])   # dents en prise : contact voulu
    if ANIM:
        p = dict(study=name, path="%s/phase%s" % (ANIM, name.split()[0]), width=SIZE[0], height=SIZE[1], grid=False, axes=False)
        if CAM:
            p["camera"] = CAM
        C2("motion.export_animation", **p)
    C2("motion.play", study=name, step=len(samples) - 1, quiet=True)


tri = K.cycle_tri(1, N)
dep, lib, pri = K.changement_outil_phases(1, 2, K.BIN_ANGLES[1], N)
chg = dep[:-1] + lib[:-1] + pri
study("1 Prise de la pièce", tri[0:3 * N + 1])
C2("joint.delete", joint="Pièce sur le convoyeur")
C2("joint.as_built", type="rigid", a="T1 Mors A", b="Pièce cycle", name="Pièce dans la pince")
study("2 Transport vers le bac", tri[3 * N:7 * N + 1])
C2("joint.delete", joint="Pièce dans la pince")
C2("joint.as_built", type="rigid", a="Cellule", b="Pièce cycle", name="Pièce dans le bac rouge")
study("3 Dépose et dégagement", tri[7 * N:])
study("4 Rangement de la pince 1", dep, lock=[[0, 0], [len(dep) - 1 - N, 0], [len(dep) - 1, 1]])
C2("joint.delete", joint="T1 sur le rotor")
C2("joint.as_built", type="rigid", a="Cellule", b="T1 Outil", name="T1 sur râtelier")
study("5 Vers la pince à mors larges", lib, lock=[[0, 1], [len(lib) - 1, 1]])
C2("joint.delete", joint="T2 sur râtelier")
C2("joint.as_built", type="rigid", a="Rotor J5", b="T2 Outil", name="T2 sur le rotor")
C2("joint.delete", link=globals().get("LINK_TRIG", 10))          # liens : 0 J1, 1-4 pinces, 5-9 maître, 10 gâchette
C2("joint.motion_link", a="Maître gâchette", b="T2 pignon", ratio=round(TRIG_RATIO, 6), offset=round(PIN_OPEN, 6), quiet=True)
study("6 Départ avec la pince à mors larges", pri, lock=[[0, 1], [N, 0], [len(pri) - 1, 0]])
C2("joint.list", moving_only=True, summary=True)
C2("inspect.measure", summary=True)
json.dump({"commands": mc}, open(D + "12_mouvements.json", "w"), ensure_ascii=False)
print("mouvements :", len(mc), "commandes,", len(tri) + len(chg), "poses")
