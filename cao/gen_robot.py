# -*- coding: utf-8 -*-
"""
Générateur de la CAO NØDE CAD - Cellule V3 : robot 5 axes à changeur d'outil piloté par bras maître "mimic".
Dans ce dépôt, la V1.3 (gen_v13.py) n'en reprend que la cellule : convoyeur, bacs et pupitre.
Projet ISC3 - BUT GMP Alençon - groupe CPD 4.

Lancer avec freecadcmd : écrit les lots de commandes NØDE CAD (un fichier JSON par sous-ensemble) dans
OUT, avec pour chacun le volume total, le nombre de corps et l'encombrement attendus.
Tout est construit dans la pose de référence : tous les angles articulaires à 0 (bras tendu selon +X),
outil 1 monté, outils 2 et 3 sur leurs râteliers.
"""
import sys, math, os, json, importlib
# Dossier cao/ du dépôt (celui de ce script). Si le code est lancé par exec() sans __file__,
# on prend la variable d'environnement CAO_DIR, sinon le dossier courant.
_f = globals().get("__file__")
HERE = os.path.dirname(os.path.abspath(_f)) if _f else os.path.abspath(os.environ.get("CAO_DIR", os.getcwd()))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import FreeCAD as App
import Part
from FreeCAD import Vector as V, Placement, Rotation, Matrix
import cinematique as K
import gen_lib as G
importlib.reload(K)
importlib.reload(G)
from gen_lib import Piece, face, face_union, face_common, w_rect, w_rect_top, w_circle, w_poly, w_link, w_tri_round, w_gear

OUT = globals().get("OUT", HERE + "/lots_v3")

LOOK = dict(
    pla={"color": "#EDEEF1"}, teal={"color": "#00B5AA"}, dark={"color": "#24262B"}, servo={"color": "#15181D"},
    alu={"color": "#C9CED6", "pbr": {"metallic": 1.0, "roughness": 0.35, "dielectric_ior": 1.5}},
    steel={"color": "#A3A8B0", "pbr": {"metallic": 1.0, "roughness": 0.25, "dielectric_ior": 1.5}},
    rubber={"color": "#111113"}, pcb={"color": "#0D5A99"}, pcbg={"color": "#0F7A3A"},
    red={"color": "#E01F26"}, yellow={"color": "#F5C400"}, blue={"color": "#1E5BF0"}, green={"color": "#1DBF52"},
    white={"color": "#F4F4F4"}, led={"color": "#22F0DA"}, plateau={"color": "#2B2D33"},
    smoke={"color": "#3E4752", "opacity": 0.55}, mdf={"color": "#C9A574"}, box={"color": "#22252B", "opacity": 0.6},
    pmma_yellow={"color": "#F5C400", "opacity": 0.45}, pmma_red={"color": "#E01F26", "opacity": 0.45},
    pmma_blue={"color": "#1E5BF0", "opacity": 0.45},
)
ZS, L2, L3, D5 = K.ZS, K.L2, K.L3, K.D5
XI, XP, XG, GZ, LZ, FL = K.X_IF, K.X_PIN, K.X_GEAR, K.GEAR_Z, K.LINK_Z, K.FINGER
X_, Y_, Z_ = (1, 0, 0), (0, 1, 0), (0, 0, 1)
HOME = K.placements(0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1)


def fr(o, xd, yd, zd):
    o, xd, yd, zd = V(*o), V(*xd), V(*yd), V(*zd)
    return Placement(Matrix(xd.x, yd.x, zd.x, o.x, xd.y, yd.y, zd.y, o.y, xd.z, yd.z, zd.z, o.z, 0, 0, 0, 1))


def tr(x=0.0, y=0.0, z=0.0):
    return Placement(V(x, y, z), Rotation())


def rz(a):
    return Placement(V(0, 0, 0), Rotation(V(0, 0, 1), a))


def ring_pts(r, n=4, a0=45.0):
    return [(r * math.cos(math.radians(a0 + 360.0 * k / n)), r * math.sin(math.radians(a0 + 360.0 * k / n))) for k in range(n)]


# ================================================================== composants du commerce
STS = dict(L=45.2, W=24.7, H=35.0, a=11.35)


def servo_sts(name, frame):
    """Servo bus STS3215 : axe de sortie +Z local, face du palonnier en z = 0, corps vers -X."""
    L, W, H, a = STS["L"], STS["W"], STS["H"], STS["a"]
    p = Piece(name, frame, LOOK["servo"], "COM", "Servomoteur bus STS3215 (7,4 V, 19,5 kg.cm)", 55.0)
    p.prism_xy(face(w_rect(a - L, a, -W / 2, W / 2, 2.0)), -5 - H, H)
    p.cyl(11, (0, 0, -5), Z_, 5)
    p.cyl(5, (0, 0, -7 - H), Z_, 2)
    return p


MG = dict(L=22.8, W=12.2, Hb=22.7, ear_z=15.9, ear_t=2.5, ear_L=32.3, tip=31.0, a=6.0, boss=5.9, shaft=2.4)


def servo_micro(name, frame):
    d = MG
    p = Piece(name, frame, LOOK["servo"], "COM", "Micro-servo bus SCS0009", 13.4)
    xc, ze, zb = d["a"] - d["L"] / 2, -d["tip"] + d["ear_z"], -d["tip"] + d["Hb"]
    p.prism_xy(face(w_rect(d["a"] - d["L"], d["a"], -d["W"] / 2, d["W"] / 2, 1.0)), -d["tip"], d["Hb"])
    p.box(xc - d["ear_L"] / 2, xc + d["ear_L"] / 2, -d["W"] / 2, d["W"] / 2, ze, ze + d["ear_t"])
    for sx in (-1, 1):
        p.cyl(1.0, (xc + sx * (d["ear_L"] / 2 - 2.6), 0, ze - 1), Z_, 4.5, op="cut")
    p.cyl(d["boss"], (0, 0, zb), Z_, -5 - zb)
    p.cyl(d["shaft"], (0, 0, -5), Z_, 5)
    return p


# ================================================================== 01 plateau et embase du robot
def lot_socle():
    out = []
    pl = Piece("Plateau support", tr(), LOOK["plateau"], "MDF", "Plateau MDF 10 laqué anthracite")
    pl.prism_xy(face(w_rect(-330, 350, -410, 310, 12)), -10, 10)
    out.append(pl)
    for i, (x, y) in enumerate([(-305, -385), (325, -385), (-305, 285), (325, 285)]):
        out.append(Piece("Patin antidérapant %d" % (i + 1), tr(), LOOK["rubber"], "COM", "Patin antidérapant Ø20", 2.0)
                   .cyl(10, (x, y, -14), Z_, 4))
    e = Piece("Embase du robot", tr(), LOOK["pla"], "PLA", "1.1 Embase du robot")
    e.prism_xy(face(w_rect(-48, 32, -36, 36, 8)), 0, 58)
    e.prism_xy(face(w_rect(-60, 44, -46, 46, 10)), 0, 5)
    e.box(-34.3, 11.8, -12.7, 12.7, 19, 58.1, op="cut")
    e.box(-61, -34, -6, 6, 5, 19, op="cut")
    e.cyl(6, (0, 0, 15), Z_, 4.1, op="cut")
    for (x, y) in [(-53, 39), (-53, -39), (37, 39), (37, -39)]:
        e.cyl(2.25, (x, y, -1), Z_, 7, op="cut")
    e.prism_xy(face(w_circle(0, 0, 27.5), [w_circle(0, 0, 12.5)]), 58, 3.6)
    out.append(e)
    out.append(Piece("Anneau LED d'état", tr(), LOOK["led"], "COM", "Anneau LED WS2812 (24 LED)", 6.0)
               .prism_xy(face(w_circle(0, 0, 31.5), [w_circle(0, 0, 28)]), 58, 3))
    out.append(servo_sts("Servo J1 - lacet", tr(0, 0, 62)))
    return out


# ================================================================== 02 robot suiveur
def etrier(p):
    """Étrier commun aux segments : deux flasques autour de l'axe amont (axe Y local) et une traverse."""
    holes = [w_circle(0, 0, 4.2)]
    p.prism_xz(face(w_link((0, 0), 14, (41, 0), 13), holes + [w_circle(x, y, 1.6) for x, y in ring_pts(7)]), 21, 4)
    p.prism_xz(face(w_link((0, 0), 14, (41, 0), 13), holes), -25, 4)
    p.box(38, 44, -25, 25, -13, 13)


def segment(name, L, frame, ref):
    p = Piece(name, frame, LOOK["pla"], "PLA", ref)
    etrier(p)
    p.prism_yz(face(w_rect(-11, 11, -13, 13, 4)), 44, L - 36 - 44)
    p.prism_yz(face(w_rect(-19, 19, -15.5, 15.5, 3)), L - 38, 50)
    p.box(L - 34.1, L + 13, -30, 30, -12.6, 12.6, op="cut")
    n = int((L - 106) // 22) + 1
    for i in range(n):
        p.cyl(6.5, (56 + i * (L - 106) / float(max(1, n - 1)), -12, 0), Y_, 24, op="cut")
    return p


def lot_robot():
    out = []
    H = HOME
    b = Piece("Base tournante", H["Base tournante"], LOOK["pla"], "PLA", "1.2 Base tournante")
    b.cyl(30, (0, 0, 62), Z_, 4)
    b.prism_xy(face(w_rect(-15.5, 15.5, -19, 19, 3)), 66, ZS + 12 - 66)
    b.box(-12.6, 12.6, -30, 30, ZS - 34.1, ZS + 13, op="cut")
    for x, y in ring_pts(7):
        b.cyl(1.6, (x, y, 61), Z_, 10, op="cut")
    out += [b, servo_sts("Servo J2 - épaule", H["Base tournante"].multiply(fr((0, 21, ZS), Z_, X_, Y_)))]
    PITCH = lambda L: fr((L, 21, 0), X_, (0, 0, -1), Y_)
    out += [segment("Bras", L2, H["Bras"], "1.3 Bras"), servo_sts("Servo J3 - coude", H["Bras"].multiply(PITCH(L2)))]
    out += [segment("Avant-bras", L3, H["Avant-bras"], "1.4 Avant-bras"),
            servo_sts("Servo J4 - tangage poignet", H["Avant-bras"].multiply(PITCH(L3)))]
    w = Piece("Poignet", H["Poignet"], LOOK["pla"], "PLA", "1.5 Poignet")
    etrier(w)
    w.prism_yz(face(w_rect(-15.5, 15.5, -37, 14.5, 3)), 44, D5 - 3.5 - 44)
    w.box(49.5, D5 + 3, -12.6, 12.6, -34.1, 11.6, op="cut")
    out += [w, servo_sts("Servo J5 - roulis poignet", H["Poignet"].multiply(fr((D5, 0, 0), Z_, (0, -1, 0), X_)))]
    # tête porte-outil
    HF = H["Tête porte-outil"]
    t = Piece("Tête porte-outil", HF, LOOK["teal"], "PLA", "1.6 Tête porte-outil")
    t.cyl(20, (0, 0, 0), X_, 4)
    t.prism_yz(face(w_rect(-30, 16, -26, 26, 4)), 4, XI - 4)
    t.box(XP - 6.3, XP + 6.3, -30.1, -9.5, -14, 18.9, op="cut")
    t.box(XP - 6.3, XP + 6.3, -9.5, -5.2, -9, 14.2, op="cut")
    t.cyl(6.2, (XP, -5.3, GZ), Y_, 21.4, op="cut")
    t.cyl(9.8, (XP, -3.5, GZ), Y_, 19.6, op="cut")
    t.box(XP, XI + 0.1, -3.5, 3.5, -2, 18, op="cut")
    for (y, z) in K.MAG:
        t.cyl(3.05, (XI - 3, y, z), X_, 3.1, op="cut")
    for (y, z) in ring_pts(7):
        t.cyl(1.6, (-1, y, z), X_, 9, op="cut")
    out.append(t)
    for i, (y, z) in enumerate(K.MAG):
        out.append(Piece("Aimant tête %d" % (i + 1), HF, LOOK["steel"], "COM", "Aimant néodyme Ø6x3", 0.6).cyl(3, (XI - 3, y, z), X_, 3))
    for i, (y, z) in enumerate(K.PINS):
        out.append(Piece("Pion de centrage %d" % (i + 1), HF, LOOK["steel"], "ACIER", "Pion de centrage conique Ø5")
                   .cone(2.5, 1.4, (XI, y, z), X_, 5))
    out.append(servo_micro("Micro-servo J6 - pince", HF.multiply(fr((XP, 3, GZ), Z_, X_, Y_))))
    out.append(Piece("Pignon de commande", H["Pignon de commande"], LOOK["dark"], "PLA", "1.7 Pignon de commande 16 dents m1")
               .prism_xz(face(w_gear(16, 1.0, phase=math.pi / 16), [w_circle(0, 0, MG["shaft"])]), -2, 5))
    return out


# ================================================================== 03 outils
TCOL = {1: LOOK["teal"], 2: LOOK["yellow"], 3: LOOK["red"]}


def tool(k, base, place=None):
    """Les corps d'un outil. base : repère de la tête (outil monté) ou du râtelier ; place : rotation finale."""
    TP = K.tool_placements(k, base, 0.0)
    n = "T%d " % k
    out = []

    def mk(name, key, look, mat, ref, mass=None):
        p = Piece(n + name, TP[n + key], look, mat, ref, mass)
        out.append(p)
        return p
    c = mk("Corps", "Corps", LOOK["pla"], "PLA", "3.1 Platine d'outil")
    c.prism_yz(face(w_rect(-16, 16, -26, 26, 3), [w_rect(-4, 4, -18, 18)] + [w_circle(y, z, 2.6) for y, z in K.PINS]), XI, 6)
    c.box(37, 39.2, 13, 16.1, -27, 27, op="cut")
    c.box(37, 39.2, -16.1, -13, -27, 27, op="cut")
    c.box(XI + 6, 62, -9, -6, -27, 27)
    for z in (GZ, -GZ, LZ, -LZ):
        c.cyl(1.6, (XG, -10, z), Y_, 5, op="cut")
    for (y, z) in K.MAG:
        c.cyl(3.05, (XI - 0.1, y, z), X_, 3.1, op="cut")
    mk("Repère", "Corps", TCOL[k], "COM", "Repère de couleur d'outil", 0.1).box(XI + 0.5, XI + 5.5, -10, 10, -26.4, -26)
    for i, (y, z) in enumerate(K.MAG):
        mk("Aimant %d" % (i + 1), "Corps", LOOK["steel"], "COM", "Aimant néodyme Ø6x3", 0.6).cyl(3, (XI, y, z), X_, 3)
    holes = [w_circle(0, 0, 1.6), w_circle(FL, 0, 1.6)]
    mk("Doigt A", "Doigt A", LOOK["teal"], "PLA", "3.2 Doigt menant (roue 16 dents)").prism_xz(
        face_union(w_gear(16, 1.0), w_link((0, 0), 5.5, (FL, 0), 4.5), holes=holes), -3, 6)
    mk("Doigt B", "Doigt B", LOOK["teal"], "PLA", "3.3 Doigt mené (secteur denté)").prism_xz(
        face_union(face_common(w_gear(16, 1.0, phase=math.pi / 16), w_rect(-9.5, 9.5, -3, 10)).OuterWire, w_circle(0, 0, 5.5),
                   w_link((0, 0), 5.5, (FL, 0), 4.5), holes=holes), -3, 6)
    for key in ("Biellette A", "Biellette B"):
        mk(key, key, LOOK["dark"], "PLA", "3.4 Biellette de pince").prism_xz(face(w_link((0, 0), 3, (FL, 0), 3), holes), -3, 6)
    xc = XG + FL
    for s, key in ((1, "Mors A"), (-1, "Mors B")):
        wide = 35 if k == 3 else 27
        m = mk(key, key, LOOK["dark"], "PLA", "3.%d Mors - %s" % (4 + k, K.TOOLS[k]["nom"].lower()))
        m.box(xc - 5, xc + 5, 3.5, 7.5, s * 3, s * wide)
        if k == 1:
            m.box(xc + 5, xc + 33, -10, 7.5, s * 15.6, s * 19.6)
        elif k == 2:
            m.prism_xz(face(w_poly([(xc + 5, s * 4), (xc + 5, s * 24), (xc + 51, s * 6.5), (xc + 51, s * 3), (xc + 24, s * 3)])), -4, 11.5)
        else:
            m.box(xc + 5, xc + 46, -10, 7.5, s * 30.6, s * 34.6)
            m.box(xc + 41, xc + 46, -10, 7.5, s * 26, s * 30.6)
        for z in (GZ, LZ):
            m.cyl(1.6, (xc, 3, s * z), Y_, 5, op="cut")
        if k == 1:
            mk("Patin " + key[-1], key, LOOK["rubber"], "CAOUT", "Patin caoutchouc 20x17,5x0,6").box(xc + 13, xc + 33, -10, 7.5, s * 15, s * 15.6)
    if place is not None:
        for p in out:
            p.place(place)
    return out


def dock(k):
    ang = K.DOCK_ANGLES[k]
    ZF = K.Z_FORK
    f = Piece("Fourche râtelier %d" % k, tr(K.R_DOCK), LOOK["alu"], "ALU", "3.8 Fourche de râtelier (alu 2)")
    f.prism_xy(face(w_rect(-32, 50, -28, 28, 4)), ZF - 1, 2)
    f.box(-33, 26.3, -13.3, 13.3, ZF - 2, ZF + 2, op="cut")
    po = Piece("Potence râtelier %d" % k, tr(K.R_DOCK), LOOK["pla"], "PLA", "3.9 Potence de râtelier")
    po.prism_xy(face(w_rect(38, 50, -28, 28, 3)), 0, ZF - 1)
    po.prism_xy(face(w_rect(30, 64, -30, 30, 6)), 0, 4)
    po.box(37, 51, -18, 18, 14, ZF - 16, op="cut")
    for y in (22, -22):
        po.cyl(2.25, (57, y, -1), Z_, 6, op="cut")
    mkr = Piece("Repère râtelier %d" % k, tr(K.R_DOCK), TCOL[k], "COM", "Repère de couleur d'outil", 0.1).box(38, 50, -10, 10, ZF + 1, ZF + 1.6)
    out = [f, po, mkr]
    for p in out:
        p.place(rz(ang))
    return out


def lot_outil(k):
    if k == 1:
        return tool(1, HOME["Tête porte-outil"]) + dock(1)
    base = Placement(V(K.R_DOCK, 0, K.Z_FORK + K.X_SLOT), K.ry(-90.0))
    return tool(k, base, rz(K.DOCK_ANGLES[k])) + dock(k)


# ================================================================== 04 bras maître (mimic)
def lot_mimic():
    H, MP = HOME, Placement(K.M_POS, Rotation())
    ML2, ML3, MZS, MD5 = K.M_L2, K.M_L3, K.M_ZS, K.M_D5
    out = []
    e = Piece("Maître - embase", MP, LOOK["dark"], "PLA", "4.1 Embase du bras maître")
    e.prism_xy(face(w_rect(-38, 38, -38, 38, 8)), 0, 6)
    e.cyl(24, (0, 0, 6), Z_, 30)
    e.cyl(4, (0, 0, 20), Z_, 16.1, op="cut")
    out.append(e)
    ENC = (LOOK["teal"], "COM", "Capteur angulaire magnétique AS5600 + aimant diamétral", 1.5)
    out.append(Piece("Maître - capteur J1", MP, *ENC).prism_xy(face(w_circle(0, 0, 27), [w_circle(0, 0, 24)]), 28, 2.5))
    c = Piece("Maître - chape d'épaule", H["M Base tournante"], LOOK["dark"], "PLA", "4.2 Chape d'épaule")
    c.cyl(22, (0, 0, 37), Z_, 9)
    for y0 in (11.5, -14.5):
        c.box(-10, 10, y0, y0 + 3, 46, MZS)
        c.cyl(11, (0, y0, MZS), Y_, 3)
    c.cyl(3, (0, -15, MZS), Y_, 30, op="cut")
    out += [c, Piece("Maître - capteur J2", H["M Base tournante"], *ENC).box(-8, 8, 14.5, 16.5, MZS - 8, MZS + 8)]

    def mlink(name, key, L, ref, enc):
        p = Piece(name, H[key], LOOK["dark"], "PLA", ref)
        p.cyl(13, (0, -11, 0), Y_, 22)
        p.prism_yz(face(w_rect(-5, 5, -7, 7, 2)), 8, L - 22)
        for y0 in (11.5, -14.5):
            p.prism_xz(face(w_link((L - 26, 0), 7, (L, 0), 11)), y0, 3)
        p.box(L - 32, L - 17, -14.5, 14.5, -7, 7)
        p.cyl(3, (0, -15, 0), Y_, 30, op="cut")
        p.cyl(3, (L, -15, 0), Y_, 30, op="cut")
        return [p, Piece(name + " - axe", H[key], LOOK["steel"], "ACIER", "Axe d'articulation Ø6 L29").cyl(3, (0, -14.5, 0), Y_, 29),
                Piece("Maître - capteur " + enc, H[key], *ENC).box(L - 8, L + 8, 14.5, 16.5, -8, 8)]
    out += mlink("Maître - bras", "M Bras", ML2, "4.3 Bras du maître", "J3")
    out += mlink("Maître - avant-bras", "M Avant-bras", ML3, "4.4 Avant-bras du maître", "J4")
    w = Piece("Maître - poignet", H["M Poignet"], LOOK["dark"], "PLA", "4.5 Poignet du maître")
    w.cyl(13, (0, -11, 0), Y_, 22)
    w.prism_yz(face(w_rect(-7, 7, -7, 7, 2)), 8, 22)
    w.cyl(12, (28, 0, 0), X_, MD5 - 28)
    w.cyl(3, (0, -15, 0), Y_, 30, op="cut")
    w.cyl(4, (30, 0, 0), X_, MD5 - 29.9, op="cut")
    out += [w, Piece("Maître - poignet - axe", H["M Poignet"], LOOK["steel"], "ACIER", "Axe d'articulation Ø6 L29").cyl(3, (0, -14.5, 0), Y_, 29),
            Piece("Maître - capteur J5", H["M Poignet"], *ENC).prism_yz(face(w_circle(0, 0, 13), [w_circle(0, 0, 12)]), MD5 - 6, 2.5)]
    h = Piece("Maître - poignée", H["M Poignée"], LOOK["dark"], "PLA", "4.6 Poignée de pilotage")
    h.cyl(13, (0, 0, 0), X_, 4)
    h.cyl(10, (4, 0, 0), X_, 74)
    tx, ty, tz = K.TRIG
    for y0 in (3.5, -6.5):
        h.box(tx - 5, tx + 5, y0, y0 + 3, 8, tz + 4)
    h.cyl(1.6, (tx, -7, tz), Y_, 14, op="cut")
    h.edges("fillet", [(78, 7.0710678, -7.0710678)], 4.0)
    out += [h, Piece("Maître - potentiomètre de gâchette", H["M Poignée"], LOOK["teal"], "COM", "Potentiomètre rotatif 10 kOhm", 4.0)
            .box(tx - 4, tx + 4, 6.5, 10.5, tz - 4, tz + 4)]
    out.append(Piece("Maître - gâchette", H["M Gâchette"], LOOK["teal"], "PLA", "4.7 Gâchette")
               .prism_xz(face(w_link((0, 0), 4, (28, 3), 3), [w_circle(0, 0, 1.6)]), -3, 6))
    return out


# ================================================================== 05 convoyeur
Y_DRV, Y_UP, Z_AX, R_ROL, T_BELT = -60.0, 220.0, 34.0, 19.0, 2.0
SIDE_POS, SIDE_NEG = "côté robot", "extérieur"     # nom des flancs +X / -X du convoyeur
C_PL = K.station(K.PHI_PICK).multiply(rz(180))


def lot_convoyeur():
    out = []
    P0 = tr()

    def mk(name, look, mat, ref, mass=None):
        p = Piece(name, P0, look, mat, ref, mass)
        out.append(p)
        return p
    for s, nm in ((1, SIDE_POS), (-1, SIDE_NEG)):
        holes = [w_link((212.2, Z_AX), 4.2, (231.8, Z_AX), 4.2), w_circle(Y_DRV, Z_AX, 5.0 if s > 0 else 4.2)]
        holes += [w_circle(y, z, 1.6) for y, z in ((-22, 46), (90, 34), (175, 34))]
        holes += [w_circle(y, 24, 9) for y in (-10, 36, 128)]
        mk("Flasque convoyeur %s" % nm, LOOK["smoke"], "PMMA", "2.5 Flasque de convoyeur (PMMA fumé 6)").prism_yz(
            face(w_rect_top(-85, 245, 0, 60, 10), holes), min(s * 30, s * 36), 6)
        g = mk("Guide de centrage %s" % nm, LOOK["pla"], "PLA", "2.6 Guide de centrage")
        g.prism_xy(face(w_poly([(s * 30, -30), (s * 16.5, -30), (s * 16.5, 150), (s * 28, 200), (s * 30, 200)])), 56, 7)
        g.box(s * 30, s * 36, -30, 200, 60, 63)
        for yc in (10, 180):
            q = mk("Équerre %s y%d" % (nm, yc), LOOK["pla"], "PLA", "2.7 Équerre de fixation")
            q.box(s * 36, s * 52, yc - 10, yc + 10, 0, 4)
            q.box(s * 36, s * 40, yc - 10, yc + 10, 0, 25)
            q.cyl(2.25, (s * 46, yc, -1), Z_, 6, op="cut")
            q.cyl(1.6, (min(s * 35, s * 41), yc, 15), X_, 6, op="cut")
        bt = mk("Butée de tendeur %s" % nm, LOOK["pla"], "PLA", "2.8 Butée de tendeur")
        bt.box(s * 36, s * 44, 238, 250, Z_AX - 8, Z_AX + 8)
        bt.cyl(1.6, (s * 40, 237, Z_AX), Y_, 14, op="cut")
    for y, drive, nm, look in ((Y_DRV, True, "Rouleau d'entraînement", LOOK["teal"]), (Y_UP, False, "Rouleau tendeur", LOOK["pla"])):
        r = mk(nm, look, "PLA", "2.1 " + nm if drive else "2.2 " + nm)
        r.cyl(R_ROL, (-27, y, Z_AX), X_, 54)
        r.cyl(22, (-27, y, Z_AX), X_, 2)
        r.cyl(22, (25, y, Z_AX), X_, 2)
        if drive:
            r.cyl(11, (-27, y, Z_AX), X_, 7, op="cut")
            r.cyl(4.5, (-21, y, Z_AX), X_, 16, op="cut")
            r.cyl(2.5, (12, y, Z_AX), X_, 16, op="cut")
        else:
            r.cyl(4.5, (-27, y, Z_AX), X_, 54, op="cut")
            r.cyl(11, (-27, y, Z_AX), X_, 7, op="cut")
            r.cyl(11, (20, y, Z_AX), X_, 7, op="cut")
    for i, (x, y) in enumerate(((-27, Y_DRV), (-27, Y_UP), (20, Y_UP))):
        mk("Roulement 608 n°%d" % (i + 1), LOOK["steel"], "COM", "Roulement 608ZZ (8x22x7)", 12.0).prism_yz(
            face(w_circle(y, Z_AX, 11), [w_circle(y, Z_AX, 4)]), x, 7)
    mk("Axe d'entraînement", LOOK["steel"], "ACIER", "2.3 Axe fixe M8 L36").cyl(4, (-44, Y_DRV, Z_AX), X_, 36)
    mk("Axe tendeur", LOOK["steel"], "ACIER", "2.4 Tige filetée M8 L96").cyl(4, (-48, Y_UP, Z_AX), X_, 96)
    mk("Bande de convoyeur", LOOK["rubber"], "CAOUT", "Bande 50 mm, développé 680").prism_yz(
        face(w_link((Y_DRV, Z_AX), R_ROL + T_BELT, (Y_UP, Z_AX), R_ROL + T_BELT), [w_link((Y_DRV, Z_AX), R_ROL, (Y_UP, Z_AX), R_ROL)]), -25, 50)
    mk("Sole de glissement", LOOK["mdf"], "MDF", "2.9 Sole de glissement (MDF 3)").box(-30, 30, -36, 196, 50, 53)
    for yc in (90, 175):
        t = mk("Traverse y%d" % yc, LOOK["pla"], "PLA", "2.10 Traverse")
        t.box(-30, 30, yc - 8, yc + 8, 18, 50)
        t.cyl(1.3, (-31, yc, 34), X_, 62, op="cut")
    sr = mk("Support lecteur RFID", LOOK["pla"], "PLA", "2.11 Support lecteur RFID")
    sr.box(-30, 30, -34, 34, 44, 50)
    sr.box(-20.25, 20.25, -30.5, 30.5, 47.4, 50.1, op="cut")
    sr.cyl(1.3, (-31, -22, 46), X_, 62, op="cut")
    rf = mk("Lecteur RFID RC522", LOOK["pcb"], "COM", "Module RFID RC522", 9.0)
    rf.box(-19.75, 19.75, -30, 30, 47.4, 49)
    rf.box(-6, 6, -26, -14, 49, 49.8)
    mo = mk("Moteur pas-à-pas", LOOK["steel"], "COM", "Moteur pas-à-pas 28BYJ-48", 32.0)
    mo.cyl(14, (36, Y_DRV, Z_AX - 8), X_, 19)
    mo.box(36, 37, Y_DRV - 21, Y_DRV + 21, Z_AX - 11.5, Z_AX - 4.5)
    mo.cyl(4.5, (34.5, Y_DRV, Z_AX), X_, 1.5)
    mo.cyl(2.5, (12, Y_DRV, Z_AX), X_, 24)
    mo.box(40, 55, Y_DRV - 8.5, Y_DRV + 8.5, Z_AX - 25, Z_AX - 20)
    si = mk("Support capteur IR", LOOK["pla"], "PLA", "2.12 Support capteur IR")
    si.box(30, 46, -25, -5, 63, 78)
    si.box(36, 46, -25, -5, 40, 63)
    ir = mk("Capteur IR", LOOK["pcb"], "COM", "Capteur infrarouge d'obstacle", 4.0)
    ir.box(28, 30, -22, -8, 64, 77)
    ir.cyl(2.5, (22, -18, 70), X_, 6)
    ir.cyl(2.5, (22, -12, 70), X_, 6)
    for p in out:
        p.place(C_PL)
    return out


# ================================================================== 06 bacs et pièces
def piece_bodies(name, look, pl):
    p = Piece(name, tr(), look, "PLA", "4.2 Pièce à trier avec tag RFID")
    p.box(-15, 15, -15, 15, 0, 25)
    p.edges("chamfer", [(0, 15, 25), (0, -15, 25), (15, 0, 25), (-15, 0, 25)], 1.5)
    p.cyl(13, (0, 0, -0.1), Z_, 1.1, op="cut")
    t = Piece(name + " - tag", tr(), LOOK["white"], "COM", "Tag RFID autocollant Ø25 (13,56 MHz)", 0.5).cyl(12.5, (0, 0, 0.1), Z_, 0.9)   # NTAG215 : 0,9 mm d'épaisseur
    return [p.place(pl), t.place(pl)]


def lot_bacs():
    out = []
    fam = [("jaune", "yellow"), ("rouge", "red"), ("bleu", "blue")]
    for (nm, c), ang in zip(fam, K.BIN_ANGLES):
        S_ = K.station(ang)
        b = Piece("Bac %s" % nm, tr(), LOOK["pmma_" + c], "PMMA", "4.1 Bac de tri (PMMA teinté 3)")
        b.box(-42, 42, -42, 42, 0, 40)
        b.box(-39, 39, -39, 39, 3, 40.1, op="cut")
        for sx in (-1, 1):                                   # créneaux d'assemblage en haut des parois (aspect découpe laser)
            for yy in (-24, 0, 24):
                b.box(sx * 39, sx * 42, yy - 5, yy + 5, 37, 40.1, op="cut")
        out.append(b.place(S_))
        out.append(Piece("Étiquette bac %s" % nm, tr(), LOOK[c], "COM", "Étiquette de couleur", 0.5).box(42, 42.3, -30, 30, 12, 28).place(S_))
        for i, (dx, dy, a) in enumerate([(-18, 14, 12), (17, -16, -25)]):
            out += piece_bodies("Pièce %s %d" % (nm, i + 1), LOOK[c], S_.multiply(Placement(V(dx, dy, 3), Rotation(V(0, 0, 1), a))))
    for yy, c, nm in ((0, "red", "Pièce cycle"), (95, "blue", "Pièce en attente 1"), (170, "yellow", "Pièce en attente 2")):
        out += piece_bodies(nm, LOOK[c], C_PL.multiply(tr(0, yy, K.Z_BELT)))
    return out


# ================================================================== 07 pupitre
def lot_pupitre():
    out = []
    U = tr(130, -400, 0)
    W, D, H0, H1, tw = 200.0, 100.0, 30.0, 60.0, 3.0
    cs, sn = D / math.hypot(D, H1 - H0), (H1 - H0) / math.hypot(D, H1 - H0)
    FO, FX, FY, FN = V(0, 0, H0), V(1, 0, 0), V(0, cs, sn), V(0, -sn, cs)
    onf = lambda u, v, w: FO + FX * u + FY * v + FN * w

    def on_face_prism(p, rect, u, v, w0, dist, op=None):
        p.prism(face(rect), onf(u, v, w0), FX, FY, dist, op)
    s = Piece("Boîtier de pupitre", U, LOOK["box"], "PLA", "5.1 Boîtier de pupitre")
    s.prism_yz(face(w_poly([(0, 0), (D, 0), (D, H1), (0, H0)])), 0, W)
    s.prism_yz(face(w_poly([(tw, tw), (D - tw, tw), (D - tw, H0 + (D - tw) * sn / cs - tw / cs), (tw, H0 + tw * sn / cs - tw / cs)])), tw, W - 2 * tw, op="cut")
    BOARDS = [("Arduino Mega 2560", 8, 109.6, 20, 73.3, "pcb", 37), ("Adaptateur bus servo", 118, 143.4, 20, 82, "pcb", 9),
              ("Driver ULN2003", 152, 187, 20, 52, "pcbg", 7)]
    for _, x0, x1, y0, y1, _c, _m in BOARDS:
        for x in (x0 + 3.5, x1 - 3.5):
            for y in (y0 + 3.5, y1 - 3.5):
                s.cyl(3, (x, y, tw - 0.2), Z_, 8 - tw + 0.2)
    U_LCD, U_AU = (55, 62), (150, 62)
    U_BP = [(110, 20, "green", "Marche"), (140, 20, "blue", "Réarmement")]
    U_LED = [(20, "yellow"), (35, "red"), (50, "blue")]
    on_face_prism(s, w_rect(-36, 36, -12.5, 12.5), U_LCD[0], U_LCD[1], -6, 8, op="cut")
    s.cyl(11.2, onf(U_AU[0], U_AU[1], -6), FN, 8, op="cut")
    for u, v, _c, _n in U_BP:
        s.cyl(8.1, onf(u, v, -6), FN, 8, op="cut")
    for u, _c in U_LED:
        s.cyl(2.6, onf(u, 20, -6), FN, 8, op="cut")
    s.cyl(4, (170, D - 4, 20), Y_, 6, op="cut")
    s.box(90, 130, D - 4, D + 1, tw, 15, op="cut")
    s.box(-1, 4, 28, 42, 9, 22, op="cut")
    out.append(s)
    for nm, x0, x1, y0, y1, c, m in BOARDS:
        b = Piece(nm, U, LOOK[c], "COM", nm, m)
        b.box(x0, x1, y0, y1, 8, 9.6)
        if nm.startswith("Arduino"):
            for bx in [(x0 - 6, x0 + 10, y0 + 8.5, y0 + 21.5, 9.6, 20.5), (x0 - 2, x0 + 12, y0 + 35, y0 + 44, 9.6, 20.5),
                       (x0 + 18, x1 - 8, y0 + 1, y0 + 3.5, 9.6, 18), (x0 + 26, x1 - 8, y1 - 3.5, y1 - 1, 9.6, 18), (x1 - 6, x1 - 1, y0 + 3, y1 - 3, 9.6, 18)]:
                b.box(*bx)
        out.append(b)
    l = Piece("Écran LCD 16x2", U, LOOK["green"], "COM", "Écran LCD 16x2 I2C", 35.0)
    on_face_prism(l, w_rect(-35.5, 35.5, -12, 12), U_LCD[0], U_LCD[1], -6, 6.5)
    on_face_prism(l, w_rect(-40, 40, -18, 18), U_LCD[0], U_LCD[1], -8, 2)
    out.append(l)
    a = Piece("Arrêt d'urgence - corps", U, LOOK["yellow"], "COM", "Bouton d'arrêt d'urgence Ø22", 30.0)
    a.cyl(11, onf(U_AU[0], U_AU[1], -25), FN, 25)
    a.cyl(14.5, onf(U_AU[0], U_AU[1], 0), FN, 3)
    out += [a, Piece("Arrêt d'urgence - coup de poing", U, LOOK["red"], "COM", "Bouton d'arrêt d'urgence Ø22", 10.0).cyl(20, onf(U_AU[0], U_AU[1], 3), FN, 15)]
    for u, v, c, nm in U_BP:
        b = Piece("Bouton %s" % nm, U, LOOK[c], "COM", "Bouton poussoir Ø16", 8.0)
        b.cyl(8, onf(u, v, -15), FN, 21)
        b.cyl(9.5, onf(u, v, 0), FN, 1.5)
        out.append(b)
    for u, c in U_LED:
        out.append(Piece("LED %s" % c, U, LOOK[c], "COM", "LED 5 mm", 0.3).cyl(2.5, onf(u, 20, -4), FN, 7))
    se = Piece("Sélecteur AUTO / MIMIC", U, LOOK["teal"], "COM", "Commutateur rotatif 2 positions", 12.0)
    se.cyl(9, onf(80, 20, 0), FN, 9)
    on_face_prism(se, w_rect(-1.2, 1.2, 0, 9), 80, 20, 9, 1.5)
    out.append(se)
    return out


LOTS = [("01_socle", lot_socle), ("02_robot", lot_robot), ("03_outil1", lambda: lot_outil(1)), ("04_outil2", lambda: lot_outil(2)),
        ("05_outil3", lambda: lot_outil(3)), ("06_maitre", lot_mimic), ("07_convoyeur", lot_convoyeur), ("08_bacs", lot_bacs),
        ("09_pupitre", lot_pupitre)]

if __name__ == "__main__":
    G.BODIES.clear(); G.COLORS.clear(); G.META.clear()
    groups = [(n, f()) for n, f in LOTS]
    summary = G.write_batches(OUT, groups)
    bad = [n for n, s in G.BODIES.items() if not s.isValid() or len(s.Solids) == 0]
    print("Corps invalides :", bad)
    for s in summary:
        print("%-14s %4d commandes, %3d corps cumulés, volume cumulé %.1f mm3" % (s["lot"], s["commandes"], s["corps"], s["volume_total"]))
    json.dump({n: dict(G.META[n], volume=round(G.BODIES[n].Volume, 3), solides=len(G.BODIES[n].Solids)) for n in G.BODIES},
              open(os.path.join(OUT, "corps.json"), "w"), ensure_ascii=False, indent=1)
    # formes FreeCAD de référence pour les contrôles
    comp = Part.makeCompound([G.BODIES[n] for n in G.BODIES])
    comp.exportBrep(os.path.join(OUT, "reference.brep"))
    json.dump(list(G.BODIES.keys()), open(os.path.join(OUT, "ordre_corps.json"), "w"), ensure_ascii=False)
