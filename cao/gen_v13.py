# -*- coding: utf-8 -*-
"""
Générateur de la CAO NØDE CAD de la V1.3 : robot 5 axes à carters (gabarit LR Mate 200iD x 0,55) animé par les seuls
servos de l'IUT (MG996R sur les 5 axes, le verrou et les pinces ; une seule Arduino Mega), transmissions par courroies GT2,
compensateur d'épaule, câblage interne, changeur d'outil à 3 mors et connecteur magnétique, outils, râteliers, bras maître.
V1.3 (inspirée du SO-ARM102) : tourelle sur roulement 6812, pinces parallèles guidées sur tubes Ø6, pièces porteuses en PET-CF. Architecture issue d'une étude préalable « Bras robot 5 axes imprimé 3D » (non publiée).

Lancer avec freecadcmd : écrit les lots de commandes NØDE CAD dans OUT, avec le volume, le nombre de corps et
l'encombrement attendus de chaque lot. Pose de référence : tous les axes à 0 (bras vertical, avant-bras et outil
horizontaux vers +X), outil 1 monté, outils 2 et 3 sur leurs râteliers.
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
import cine_v13 as K
importlib.reload(K)
import gen_lib as G
import gen_robot as V3          # cellule de la V3 (convoyeur, bacs, pupitre) ; son import recharge gen_lib
importlib.reload(G)
from gen_lib import Piece, face, face_union, face_common, w_rect, w_rect_top, w_circle, w_poly, w_link, w_gear

OUT = globals().get("OUT", HERE + "/lots_v13")
MET = lambda c, r=0.3: {"color": c, "pbr": {"metallic": 1.0, "roughness": r, "dielectric_ior": 1.5}}
LOOK = dict(
    coque={"color": "#D5D7DA"},          # PETG gris clair (proche RAL 7035)
    carter={"color": "#E4E5E7"},         # PLA mat gris clair, un ton au-dessus
    socle={"color": "#2E3035"},          # embase anthracite
    accent={"color": "#00A99D"},         # turquoise GMP
    noir={"color": "#15181D"}, courroie={"color": "#101012"}, pcb={"color": "#0D5A99"}, pcbv={"color": "#0F6B35"},
    acier=MET("#A8ADB5", 0.25), alu=MET("#C9CED6", 0.35), laiton=MET("#C8A24A", 0.3), or_=MET("#D4AF37", 0.2),
    plateau={"color": "#2B2D33"}, mdf={"color": "#C9A574"}, rouge={"color": "#E01F26"}, jaune={"color": "#F5C400"},
    bleu={"color": "#1E5BF0"}, vert={"color": "#1DBF52"}, blanc={"color": "#F4F4F4"}, gris={"color": "#5A5E66"},
    pcf={"color": "#2B2D31"},             # PET-CF (fibre de carbone), pièces porteuses internes
)
X_, Y_, Z_ = (1, 0, 0), (0, 1, 0), (0, 0, 1)
ZS, L1, L2, D5, XM, GAP = K.ZS, K.L1, K.L2, K.D5, K.XM, K.GAP
FT, FB, FF, FW, FR = K.chain([0, 0, 0, 0, 0])
FC = K.coupling([0, 0, 0, 0, 0])


def fr(o, xd, yd, zd):
    o, xd, yd, zd = V(*o), V(*xd), V(*yd), V(*zd)
    assert abs(xd.cross(yd).dot(zd) - 1) < 1e-9, "repère indirect"
    return Placement(Matrix(xd.x, yd.x, zd.x, o.x, xd.y, yd.y, zd.y, o.y, xd.z, yd.z, zd.z, o.z, 0, 0, 0, 1))


def T(x=0.0, y=0.0, z=0.0):
    return Placement(V(x, y, z), Rotation())


def ring_pts(r, n, a0):
    return [(r * math.cos(math.radians(a0 + 360.0 * k / n)), r * math.sin(math.radians(a0 + 360.0 * k / n))) for k in range(n)]


def P(name, frame, look, mat="PLA", ref=None, mass=None):
    return Piece(name, frame, LOOK[look] if isinstance(look, str) else look, mat, ref, mass)


# ================================================================== composants du commerce
STD = dict(L=40.5, W=20.0, Hb=37.0, ear_z=27.0, ear_t=2.5, ear_L=54.5, tip=44.5, a=10.25, boss=6.5, shaft=3.0, holes=2)
MICRO = dict(L=22.8, W=12.2, Hb=22.7, ear_z=15.9, ear_t=2.5, ear_L=32.3, tip=31.0, a=6.0, boss=5.9, shaft=2.4, holes=1)


def servo(name, frame, d, ref, mass):
    """Servo de modélisme : axe de sortie +Z local, bout d'arbre en z = 0, corps vers -X local."""
    p = P(name, frame, "noir", "COM", ref, mass)
    xc, ze, zb = d["a"] - d["L"] / 2, -d["tip"] + d["ear_z"], -d["tip"] + d["Hb"]
    p.prism_xy(face(w_rect(d["a"] - d["L"], d["a"], -d["W"] / 2, d["W"] / 2, 1.5)), -d["tip"], d["Hb"])
    p.box(xc - d["ear_L"] / 2, xc + d["ear_L"] / 2, -d["W"] / 2, d["W"] / 2, ze, ze + d["ear_t"])
    ys = (-5.0, 5.0) if d["holes"] == 2 else (0.0,)
    for sx in (-1, 1):
        for yy in ys:
            p.cyl(1.6 if d["holes"] == 2 else 1.0, (xc + sx * (d["ear_L"] / 2 - 2.6), yy, ze - 1), Z_, d["ear_t"] + 2, op="cut")
    p.cyl(d["boss"], (0, 0, zb), Z_, -5 - zb)
    p.cyl(d["shaft"], (0, 0, -5), Z_, 5)
    return p


def ds3218(name, frame):
    return servo(name, frame, STD, "Servomoteur DS3218 (fourni par l'IUT)", 60.0)


def mg996r(name, frame):
    return servo(name, frame, STD, "Servomoteur MG996R (fourni par l'IUT)", 55.0)


def parallax(name, frame):
    return servo(name, frame, STD, "Servomoteur Parallax Standard digital #900-00005 (fourni par l'IUT)", 42.0)


def mg90s(name, frame):
    return servo(name, frame, MICRO, "Micro-servomoteur MG90S (fourni par l'IUT)", 13.4)


def bearing(name, frame, ro, ri, w, ref, axis_pt, axis):
    """Roulement : anneau de rayon ri..ro, largeur w, depuis axis_pt selon axis (repère local)."""
    p = P(name, frame, "acier", "COM", ref, None)
    p.cyl(ro, axis_pt, axis, w)
    p.cyl(ri, tuple(c - 0.1 * a for c, a in zip(axis_pt, axis)), axis, w + 0.2, op="cut")
    return p


B6806 = (21.0, 15.0, 7.0, "Roulement 6806-2RS (30x42x7)")
B6803 = (13.0, 8.5, 5.0, "Roulement 6803-2RS (17x26x5)")
B6802 = (12.0, 7.5, 5.0, "Roulement 6802-2RS (15x24x5)")


def pulley_y(p, c, rp, y0, y1, op=None, bore=None):
    """Poulie GT2 d'axe Y (dans le plan XZ) : rayon primitif rp, flasques de chaque côté, alésage éventuel."""
    x, z = c
    p.cyl(rp + 2.0, (x, y0, z), Y_, 0.8, op)
    p.cyl(rp, (x, y0 + 0.8, z), Y_, y1 - y0 - 1.6)
    p.cyl(rp + 2.0, (x, y1 - 0.8, z), Y_, 0.8)
    if bore:
        p.cyl(bore, (x, y0 - 0.1, z), Y_, y1 - y0 + 0.2, op="cut")


def belt(name, frame, c0, r0, c1, r1, y0, y1):
    p = P(name, frame, "courroie", "COM", "Courroie GT2 fermée 6 mm", None)
    p.prism_xz(face(w_link(c0, r0 + 1.4, c1, r1 + 1.4), [w_link(c0, r0, c1, r1)]), y0, y1 - y0)
    return p


GT2 = lambda z: z * 2.0 / (2 * math.pi)   # rayon primitif d'une poulie GT2 à z dents


# ================================================================== 01 plateau, embase et axe J1
def lot_embase():
    out = []
    pl = P("Plateau support", T(), "plateau", "MDF", "Plateau MDF 10 laqué anthracite")
    pl.prism_xy(face(w_rect(-470, 400, -480, 410, 14)), -10, 10)
    out.append(pl)
    for i, (x, y) in enumerate([(-440, -450), (370, -450), (-440, 380), (370, 380)]):
        out.append(P("Patin %d" % (i + 1), T(), "courroie", "TPU", "1.9 Patin antidérapant Ø20 (TPU 95A)").cyl(10, (x, y, -14), Z_, 4))
    f = P("Embase - fond", T(), "socle", "PETG", "1.1 Fond d'embase")
    f.prism_xy(face(w_rect(-70, 70, -70, 70, 16), [w_circle(x, y, 1.7) for x in (-60, 60) for y in (-60, 60)]), 0, 3)
    out.append(f)
    e = P("Embase - capot", T(), "socle", "PETG", "1.2 Capot d'embase")
    e.prism_xy(face(w_rect(-70, 70, -70, 70, 16)), 3, 61)
    e.edges("fillet", [(0, -70, 64)], 8.0)
    e.shell([(0, 0, 3)], 3.0)
    e.cyl(43, (0, 0, 54.5), Z_, 6.6)                           # couronne porte-roulement sous le dessus
    e.cyl(39, (0, 0, 56), Z_, 8.2, op="cut")                   # logement du 6812 (dépasse de 2 mm sous le plateau)
    e.cyl(34, (0, 0, 50), Z_, 6.1, op="cut")                   # passage de la collerette de tourelle
    e.box(-71, -66, -12, 12, 18, 32, op="cut")                 # prises USB et alimentation à l'arrière
    for x, y in [(-60, -60), (60, -60), (-60, 60), (60, 60)]:
        e.cyl(5, (x, y, 3), Z_, 8)
        e.cyl(1.6, (x, y, 2.9), Z_, 7, op="cut")
    e.box(68.9, 70.1, -22, 22, 44, 48, op="cut")
    out.append(e)
    out.append(P("Embase - voyant d'état", T(), "accent", "COM", "Barrette LED d'état", 2.0).box(69.0, 70.0, -21.8, 21.8, 44.2, 47.8))
    out.append(bearing("Roulement J1 (6812)", T(), 39.0, 30.0, 10.0, "Roulement 6812-2RS (60x78x10)", (0, 0, 56), Z_))
    out.append(mg996r("Servo J1 (MG996R)", fr((40, 0, 48), (0, -1, 0), (1, 0, 0), (0, 0, 1))))
    g = P("Pignon J1 (40 dents)", T(), "gris", "PETG", "1.3 Pignon de servo J1 m1 40 dents")
    g.prism_xy(face(w_gear(40, 1.0, 40, 0, phase=math.pi / 40), [w_circle(40, 0, 3)]), 48, 6)
    out.append(g)
    m = P("Arduino Mega 2560", T(), "pcb", "COM", "Arduino Mega 2560 (fournie par l'IUT)", 37.0)
    m.box(-66, -64.4, -50.8, 50.8, 4, 57.3)
    for bx in [(-64.4, -54, -48, -36, 6, 18), (-64.4, -57, -32, -22, 6, 16), (-64.4, -56.5, -10, 46, 50, 54), (-64.4, -56.5, -10, 46, 6, 10)]:
        m.box(*bx)
    out.append(m)
    # spirale de câbles (ruban plat) entre l'arbre creux et le capot : ±380° de capacité, ±135° utilisés
    pts_o, pts_i = [], []
    n, turns, r0, r1 = 160, 2.5, 16.0, 29.0
    for k in range(n + 1):
        t = k / float(n)
        a = 2 * math.pi * turns * t
        r = r0 + (r1 - r0) * t
        pts_o.append((r * math.cos(a), r * math.sin(a)))
        pts_i.append(((r - 0.8) * math.cos(a), (r - 0.8) * math.sin(a)))
    # nappe 16 conducteurs au pas de 1,27 mm (20,3 mm de large) : une seule Mega dans l'embase pilote tout le bras
    out.append(P("Spirale de câbles J1", T(), "gris", "COM", "Ruban souple 16 conducteurs (spirale J1)", 6.0)
               .prism_xy(face(w_poly(pts_o + list(reversed(pts_i)))), 6, 21))
    return out


# ================================================================== 02 tourelle (axe J1) et compensateur
TOWER = lambda: face_union(w_rect(-50, 50, 72, 180), w_circle(0, 180, 50))
XS2 = -9.0                         # axe du servo J2 (poulie 20 dents)
A_COMP = V(0, 20, 80)              # ancrage du compensateur (tourelle)
B_COMP = 32.0                      # rayon du maneton sous J2 (bras)


def lot_tourelle():
    out = []
    a = P("Tourelle - arbre creux", FT, "gris", "PETG", "2.1 Plateau de tourelle, collerette du 6812, arbre creux et couronne 40 dents")
    a.cyl(62, (0, 0, 66), Z_, 6)
    a.cyl(30, (0, 0, 56), Z_, 10.1)                                               # collerette dans la bague intérieure du 6812
    a.cyl(15, (0, 0, 6), Z_, 60)
    a.prism_xy(face(w_gear(40, 1.0)), 48, 6)
    a.prism_xy(face(w_circle(0, 0, 40.5), [w_circle(0, 0, 30.5)]), 65.9, 1.1, op="cut")   # dégagement de la bague extérieure
    a.cyl(11, (0, 0, 5), Z_, 68, op="cut")
    out.append(a)
    sides = (("Tourelle - demi-coque côté courroie", -38, 0, -1), ("Tourelle - demi-coque côté bras", 0, 38, 1))
    for nm, y0, y1, s in sides:
        h = P(nm, FT, "coque", "PETG", "2.2 Demi-coque de tourelle")
        h.prism_xz(TOWER(), y0, 38)
        h.edges("fillet", [(0, s * 38, 230)], 8.0)
        h.shell([(0, 0, 120)], 3.0)
        h.cyl(26, (0, s * 29 if s > 0 else -38, ZS), Y_, 9)                      # bossage de palier J2
        h.cyl(21, (0, 31 if s > 0 else -38, ZS), Y_, 7.0, op="cut")
        h.cyl(16, (0, -39 if s < 0 else 28, ZS), Y_, 11, op="cut")
        h.cyl(12, (0, 0, 71), Z_, 5, op="cut")                                   # passage des câbles vers l'arbre creux
        if s < 0:
            h.cyl(7, (XS2, -39, 120), Y_, 5, op="cut")                            # arbre du servo J2
            for x in (XS2 - 34.9, XS2 + 14.4):
                h.box(x - 3, x + 3, -35.5, -25, 112, 128)                         # piliers des oreilles du servo
        else:
            h.box(-9, 9, 12, 28, 72, 86)                                          # chape d'ancrage du compensateur
            h.box(-9, 9, 15, 25, 74, 87, op="cut")
            h.cyl(1.6, (0, 11, A_COMP.z), Y_, 18, op="cut")
        out.append(h)
    out.append(bearing("Roulement J2 côté courroie", FT, B6806[0], B6806[1], 7.0, B6806[3], (0, -38, ZS), Y_))
    out.append(bearing("Roulement J2 côté bras", FT, B6806[0], B6806[1], 7.0, B6806[3], (0, 31, ZS), Y_))
    out.append(mg996r("Servo J2 (MG996R)", fr((XS2, -40, 120), X_, Z_, (0, -1, 0))))
    pu = P("Poulie J2 20 dents", FT, "gris", "PETG", "2.4 Poulie GT2 20 dents imprimée (moyeu sur le palonnier)")
    pulley_y(pu, (XS2, 120), GT2(20), -46.5, -39.5, bore=3.0)
    out.append(pu)
    out.append(belt("Courroie J2", FT, (XS2, 120), GT2(20), (0, ZS), GT2(60), -45.7, -40.3))
    c = P("Carter de courroie J2", FT, "carter", "PLA", "2.3 Carter de courroie J2 (PLA mat)")
    c.prism_xz(face(w_link((XS2, 120), 14, (0, ZS), 27)), -51, 12)
    c.edges("fillet", [(0, -51, ZS + 27)], 4.0)
    c.shell([(0, -39, 150)], 2.0)
    out.append(c)
    n = P("Module d'alimentation A (UBEC 6 V 10 A)", FT, "pcbv", "COM", "Module d'alimentation A : UBEC 6 V 10 A (J2, J3), bornier", 25.0)
    n.box(14, 44, 8, 26, 86, 88)
    n.box(18, 36, 10, 24, 88, 96)
    out.append(n)
    # compensateur d'épaule : corps (pivot A sur la tourelle) et tige (pivot B sur le maneton du bras)
    b = P("Compensateur - corps", FT, "noir", "PETG", "2.5 Compensateur d'épaule - corps (ressort de traction du commerce logé dedans)")
    b.cyl(7, (0, 20, A_COMP.z + 8), Z_, 38)
    b.cyl(4, (0, 20, A_COMP.z - 4), Z_, 12)
    b.cyl(3.2, (0, 20, 100), Z_, 26.1, op="cut")
    b.cyl(1.6, (0, 14, A_COMP.z), Y_, 12, op="cut")
    out.append(b)
    r = P("Compensateur - tige", FT, "gris", "PETG", "2.6 Compensateur d'épaule - tige")
    zb = ZS - B_COMP
    r.cyl(3, (0, 20, zb - 30), Z_, 20)
    r.box(-5, 5, 13, 27, zb - 10, zb - 8)
    for y0 in (13, 24):
        r.box(-5, 5, y0, y0 + 3, zb - 8, zb + 5)
    r.cyl(1.6, (0, 12, zb), Y_, 16, op="cut")
    out.append(r)
    return out


# ================================================================== 03 bras (axe J2)
UA = lambda: face(w_link((0, 0), 44, (0, L1), 36))
Z_S3 = 65.0          # servo J3 dans le bras, au-dessus de J2


def lot_bras():
    out = []
    s = P("Bras - arbre J2", FB, "gris", "PETG", "3.1 Arbre creux J2, poulie 60 dents et maneton")
    s.cyl(15, (0, -46.5, 0), Y_, 93.5)
    pulley_y(s, (0, 0), GT2(60), -46.5, -39.5, op="join")
    s.prism_xz(face(w_link((0, 0), 16, (0, -B_COMP), 7)), 17, 6)                 # maneton du compensateur
    s.cyl(26, (0, 43, 0), Y_, 4)                                                   # bride de fixation du bras
    s.cyl(11, (0, -47, 0), Y_, 95, op="cut")
    s.cyl(1.6, (0, 16, -B_COMP), Y_, 8, op="cut")
    out.append(s)
    halves = (("Bras - demi-coque intérieure", 40, -1), ("Bras - demi-coque extérieure", 62, 1))
    for nm, y0, s_ in halves:
        h = P(nm, FB, "coque", "PETG", "3.2 Demi-coque de bras")
        h.prism_xz(UA(), y0, 22)
        yo = y0 if s_ < 0 else y0 + 22
        h.edges("fillet", [(0, yo, -44)], 6.0)
        h.shell([(0, 62, 90)], 3.0)
        if s_ < 0:
            h.cyl(16, (0, 39, 0), Y_, 5, op="cut")                                 # passage de l'arbre J2
            h.cyl(26, (0, 40, L1), Y_, 9)                                           # palier J3 intérieur
            h.cyl(21, (0, 39.9, L1), Y_, 7.1, op="cut")
            h.cyl(16, (0, 39, L1), Y_, 11, op="cut")
            for z in (Z_S3 - 10.25 - 24.65, Z_S3 - 10.25 + 24.65):
                h.box(-9, 9, 43, 70.5, z - 3, z + 3)                                # piliers des oreilles du servo J3
        else:
            h.cyl(26, (0, 75, L1), Y_, 9)                                           # palier J3 extérieur
            h.cyl(21, (0, 77, L1), Y_, 7.1, op="cut")
            h.cyl(16, (0, 74, L1), Y_, 11, op="cut")
            h.cyl(7, (0, 80, Z_S3), Y_, 5, op="cut")                                # arbre du servo J3
        out.append(h)
    out.append(bearing("Roulement J3 intérieur", FB, B6806[0], B6806[1], 7.0, B6806[3], (0, 40, L1), Y_))
    out.append(bearing("Roulement J3 extérieur", FB, B6806[0], B6806[1], 7.0, B6806[3], (0, 77, L1), Y_))
    out.append(mg996r("Servo J3 (MG996R)", FB.multiply(fr((0, 88, Z_S3), Z_, X_, Y_))))
    pu = P("Poulie J3 20 dents", FB, "gris", "PETG", "3.5 Poulie GT2 20 dents imprimée (moyeu sur le palonnier)")
    pulley_y(pu, (0, Z_S3), GT2(20), 88.0, 95.0, bore=3.0)
    out.append(pu)
    out.append(belt("Courroie J3", FB, (0, Z_S3), GT2(20), (0, L1), GT2(60), 88.8, 94.2))      # 3:1 avec un MG996R
    c = P("Carter de courroie J3", FB, "carter", "PLA", "3.3 Carter de courroie J3 (PLA mat)")
    c.prism_xz(face(w_link((0, Z_S3), 14, (0, L1), 24.5)), 84, 14)
    c.edges("fillet", [(0, 98, L1 + 24.5)], 4.0)
    c.shell([(0, 84, 120)], 2.0)
    out.append(c)
    cap = P("Capot d'axe J2", FB, "accent", "PLA", "3.4 Capot d'axe J2 (PLA mat)")
    cap.cyl(30, (0, 84, 0), Y_, 4)
    cap.edges("fillet", [(21.2132, 88, 21.2132)], 2.0)
    out.append(cap)
    return out


# ================================================================== 04 avant-bras (axe J3)
FA = lambda: face(w_link((0, 0), 34, (L2, 0), 24))
YF = K.Y_FA


def lot_avant_bras():
    out = []
    a = P("Avant-bras - arbre J3", FF, "coque", "PETG", "4.1 Arbre creux J3, tambour de coude et poulie 60 dents")
    a.cyl(26, (0, YF, 0), Y_, 38.5 - YF)                                            # tambour de coude visible
    a.cyl(15, (0, 38.5, 0), Y_, 49.5)
    pulley_y(a, (0, 0), GT2(60), 88.0, 95.0, op="join")
    a.cyl(11, (0, YF - 0.5, 0), Y_, 74.5, op="cut")
    out.append(a)
    for nm, y0, s in (("Avant-bras - demi-coque gauche", -YF, -1), ("Avant-bras - demi-coque droite", 0.0, 1)):
        h = P(nm, FF, "coque", "PETG", "4.2 Demi-coque d'avant-bras")
        h.prism_xz(FA(), y0, YF)
        h.edges("fillet", [(-34, s * YF, 0)], 6.0)
        h.shell([(90, 0, 0)], 3.0)
        if s < 0:
            h.cyl(7, (L2, -YF - 1, 0), Y_, 5, op="cut")                              # sortie de l'arbre du servo J4
        else:
            h.cyl(12, (0, YF - 4, 0), Y_, 5, op="cut")                               # passage des câbles depuis le coude
            h.cyl(8.5, (L2, YF - 3, 0), Y_, 16)                                      # axe creux du palier J4
            h.cyl(5, (L2, 0, 0), Y_, 36, op="cut")
        out.append(h)
    out.append(mg996r("Servo J4 (MG996R)", FF.multiply(fr((L2, -26, 0), X_, Z_, (0, -1, 0)))))
    n = P("Module d'alimentation B (UBEC 6 V 5 A + MOSFET outil)", FF, "pcbv", "COM", "Module d'alimentation B : UBEC 6 V 5 A (J4, J5, verrou, pince), MOSFET outil", 20.0)
    n.box(45, 95, -9, 9, -12, -10.4)
    n.box(50, 80, -7, 7, -10.4, -2)
    out.append(n)
    return out


# ================================================================== 05 poignet (axe J4) : servo J5 MG996R dans l'axe du roulis
XB0 = 25.5                 # début du bloc de poignet (devant le bout d'avant-bras, r 24)
XN0 = D5 - 16.0            # début du nez cylindrique
ZB0, ZB1 = -42.0, 22.0     # bas et haut du bloc
YC = 26.5                  # flanc intérieur des joues
RN = 36.0                  # rayon du nez du poignet et du boîtier maître
X_T5 = D5 - 1.0            # bout d'arbre du servo J5 (cannelure engagée dans le moyeu du rotor)
C45 = math.sqrt(0.5)


def spiral_body(name, frame, look, ref, mass, r0, r1, turns, x0, h, axis="x"):
    """Ruban plat enroulé en spirale (passage de câbles d'un axe tournant), d'épaisseur h selon l'axe."""
    pts_o, pts_i = [], []
    n = 160
    for k in range(n + 1):
        t = k / float(n)
        a = 2 * math.pi * turns * t
        r = r0 + (r1 - r0) * t
        pts_o.append((r * math.cos(a), r * math.sin(a)))
        pts_i.append(((r - 0.8) * math.cos(a), (r - 0.8) * math.sin(a)))
    p = P(name, frame, look, "COM", ref, mass)
    f = face(w_poly(pts_o + list(reversed(pts_i))))
    if axis == "x":
        p.prism_yz(f, x0, h)
    else:
        p.prism_xy(f, x0, h)
    return p


def lot_poignet():
    out = []
    w = P("Poignet - corps", FW, "coque", "PETG", "5.1 Corps de poignet")
    cheek = face_union(w_circle(0, 0, 26), w_rect(0, XN0, ZB0, ZB1, 6))
    for s in (-1, 1):
        w.prism_xz(cheek, YC if s > 0 else -YC - 6, 6)
    w.prism_xz(face(w_rect(XB0, XN0 + 1, ZB0, ZB1, 6)), -YC, 2 * YC)                # bloc central
    w.cyl(RN, (XN0, 0, 0), X_, X_T5 + 0.5 - XN0)                                     # nez cylindrique (bride du rotor)
    w.edges("fillet", [(X_T5 + 0.5, RN * C45, RN * C45)], 2.0)
    w.cyl(12.5, (0, -YC - 3.0, 0), Y_, 2.6, op="cut")                                # palonnier du servo J4
    w.cyl(3.5, (0, -YC - 6.5, 0), Y_, 3.6, op="cut")
    w.cyl(13, (0, YC - 0.5, 0), Y_, 7, op="cut")                                     # palier J4 (6803)
    w.box(X_T5 - 45.0, X_T5 - 7.0, -10.5, 10.5, -30.75, 10.75, op="cut")            # logement du servo J5 (MG996R)
    w.box(X_T5 - 18.0, X_T5 - 14.5, -10.5, 10.5, -37.75, 17.75, op="cut")           # rainure des oreilles
    w.box(X_T5 - 45.0, XN0 + 0.5, -10.5, 10.5, ZB0 - 1, -30.5, op="cut")            # puits de montage (fermé par la trappe)
    w.cyl(33, (D5 - 7.0, 0, 0), X_, 7.1, op="cut")                                   # couronne de la spirale de câbles
    w.cyl(23, (D5 - 7.0, 0, 0), X_, 6.5)                                             # moyeu porte-roulement
    w.cyl(21, (D5 - 8.0, 0, 0), X_, 8.1, op="cut")                                   # logement du 6806 du rotor
    w.cyl(7.5, (X_T5 - 7.5, 0, 0), X_, 8, op="cut")                                  # bossage et cannelure du servo
    w.box(4, D5 - 6.5, YC + 1.0, YC + 4.0, -3, 3, op="cut")                         # canal des câbles dans la joue +Y
    out.append(w)
    cv = P("Poignet - trappe", FW, "carter", "PLA", "5.2 Trappe de poignet (PLA mat)")
    cv.box(X_T5 - 44.8, XN0 + 0.3, -10.3, 10.3, ZB0, ZB0 + 4.0)
    out.append(cv)
    out.append(bearing("Roulement J4", FW, B6803[0], B6803[1], 5.0, B6803[3], (0, YC + 0.5, 0), Y_))
    out.append(bearing("Roulement J5", FW, B6806[0], B6806[1], 7.0, B6806[3], (D5 - 8.0, 0, 0), X_))
    out.append(mg996r("Servo J5 (MG996R)", FW.multiply(fr((X_T5, 0, 0), (0, 0, 1), (0, -1, 0), X_))))
    out.append(spiral_body("Spirale de câbles J5", FW, "gris", "Ruban souple 8 conducteurs (spirale J5, ±90°)", 2.0,
                           24.0, 32.4, 1.6, D5 - 6.5, 5.0))
    return out


# ================================================================== 05 suite : rotor J5 et changeur à 3 mors (V1.2)
XF = D5 + XM         # face du changeur dans le repère du poignet (la plaque outil s'y appuie : GAP = 0)
XN = XF + GAP
RM, RMI = 42.5, 39.5                         # rayon extérieur du boîtier du changeur, rayon de la chambre
JAWS = [90.0, 210.0, 330.0]                  # angles des 3 mors dans le plan (Y, Z), depuis +Y vers +Z
J_IN, J_OUT, J_W = 7.0, 23.0, 5.9            # mors verrouillé : bout à r 7 (3 mm dans la queue Ø20), talon à r 23, largeur
J_TRAVEL = 3.0                               # course radiale des mors
R_PIN = 20.0                                 # rayon du téton de came (verrouillé)
DISC_ROT = 54.0                              # rotation du disque à cames pour ouvrir (en négatif autour de +X)
X_LK, Z_LK = XF - 25.0, 26.0                 # axe du pignon de verrou (selon +Z, y = 0) et bout d'arbre du servo
Z_PIN = 5.5                                  # largeur du pignon de verrou
RC_IN, RC_OUT, ZC = 26.5, 29.5, 56           # couronne à denture frontale du disque (pas m1 au rayon 28)
LOCK_PIN_DEG = DISC_ROT * 28.0 / 12.0        # rotation du pignon de verrou (24 dents) pour ouvrir
CON = (-10.0, 10.0, -28.0, -22.0)            # connecteur magnétique 5 points : y0, y1, z0, z1 (sous l'axe)
ZP = -25.0


def jaw_dirs(a):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return (0.0, c, s), (0.0, -s, c)


def jaw_profile():
    """Profil du mors dans le plan (u radial, x axial) ; pointe chanfreinée à 45° qui tire l'outil vers le changeur."""
    return w_poly([(J_IN, XF - 4.0), (J_OUT, XF - 4.0), (J_OUT, XF - 9.0), (J_IN + 3.0, XF - 9.0), (J_IN, XF - 6.0)])


def jaw_prism(p, a, op=None, dx=0.0, w=J_W):
    """Prisme du profil de mors orienté à l'angle a (dx : décalage axial pour une pièce du repère outil)."""
    ud, nd = jaw_dirs(a)
    f = face(w_poly([(u, x + dx) for u, x in [(J_IN, XF - 4.0), (J_OUT, XF - 4.0), (J_OUT, XF - 9.0), (J_IN + 3.0, XF - 9.0),
                                                 (J_IN, XF - 6.0)]]))
    o = (0.0, w / 2.0 * nd[1], w / 2.0 * nd[2])                                    # extrusion de -w/2 à +w/2
    p.prism(f, o, ud, (1, 0, 0), w, op)
    return p


def slot_poly(a, n=18):
    """Rainure de came du disque pour le mors à l'angle a : r de R_PIN à R_PIN + course sur DISC_ROT degrés."""
    rr = 1.55
    pts_o, pts_i = [], []
    for k in range(n + 1):
        t = k / float(n)
        phi = math.radians(a + DISC_ROT * t)
        r = R_PIN + J_TRAVEL * t
        pts_o.append(((r + rr) * math.cos(phi), (r + rr) * math.sin(phi)))
        pts_i.append(((r - rr) * math.cos(phi), (r - rr) * math.sin(phi)))
    end, start = [], []
    pe, ps = math.radians(a + DISC_ROT), math.radians(a)
    ce = ((R_PIN + J_TRAVEL) * math.cos(pe), (R_PIN + J_TRAVEL) * math.sin(pe))
    cs = (R_PIN * math.cos(ps), R_PIN * math.sin(ps))
    for k in range(1, 8):                              # bouts arrondis
        g = math.pi * k / 8.0
        end.append((ce[0] + rr * math.cos(pe + g), ce[1] + rr * math.sin(pe + g)))
        start.append((cs[0] + rr * math.cos(ps + math.pi + g), cs[1] + rr * math.sin(ps + math.pi + g)))
    return w_poly(pts_o + end + list(reversed(pts_i)) + start)


def crown_face():
    """Denture frontale du disque : 56 secteurs radiaux (un creux centré en haut, face au pignon)."""
    fs = []
    pitch = 360.0 / ZC
    for i in range(ZC):
        a0 = math.radians(90.0 + (i + 0.25) * pitch)
        a1 = math.radians(90.0 + (i + 0.75) * pitch)
        pts = [(RC_IN * math.cos(a0), RC_IN * math.sin(a0)), (RC_OUT * math.cos(a0), RC_OUT * math.sin(a0)),
               (RC_OUT * math.cos(a1), RC_OUT * math.sin(a1)), (RC_IN * math.cos(a1), RC_IN * math.sin(a1))]
        fs.append(face(w_poly(pts)))
    return Part.makeCompound(fs)


def rack_profile(x_pitch, z0, z1, side):
    """Crémaillère m1 (pas pi) dont la ligne primitive est x = x_pitch, dents tournées vers -side·X.
    Le profil est dessiné en (x, z) ; la dent i occupe [z0 + i·pi, z0 + i·pi + pi/2], le creux le reste du pas."""
    pts = [(x_pitch + side * 3.0, z0)]
    z = z0
    while z + math.pi <= z1 + 1e-9:
        pts += [(x_pitch + side * 1.25, z), (x_pitch - side * 1.0, z + 0.5), (x_pitch - side * 1.0, z + 1.07), (x_pitch + side * 1.25, z + 1.57)]
        z += math.pi
    pts += [(x_pitch + side * 1.25, z1), (x_pitch + side * 3.0, z1)]
    return pts


def rack_start(center, lo):
    """Début de denture tel qu'un creux soit centré sur `center` (pignon à dent pointée vers la crémaillère)."""
    z0 = center - 3 * math.pi / 4
    while z0 - math.pi >= lo - 1e-9:
        z0 -= math.pi
    return z0


def lot_rotor():
    out = []
    r = P("Rotor J5 - boîtier du changeur", FR, "accent", "PETG", "5.4 Rotor J5 et boîtier du changeur à 3 mors")
    r.cyl(RM, (D5, 0, 0), X_, XM)
    r.edges("fillet", [(XF, RM * C45, RM * C45)], 3.0)
    r.edges("fillet", [(D5, RM * C45, RM * C45)], 2.0)
    r.cyl(15, (D5 - 8.0, 0, 0), X_, 8.2)                                             # manchon porté par le 6806
    r.cyl(10, (D5 - 8.1, 0, 0), X_, 8.1, op="cut")
    r.cyl(8, (X_T5 - 4.9, 0, 0), X_, 6.0)                                            # moyeu cannelé sur le servo J5
    r.cyl(3.05, (X_T5 - 5.0, 0, 0), X_, 5.1, op="cut")
    r.cyl(RMI, (D5 + 3.0, 0, 0), X_, XF - 9.0 - (D5 + 3.0), op="cut")               # chambre (servo de verrou, disque)
    r.cyl(3, (D5 - 0.1, 0, 27.5), X_, 3.2, op="cut")                                 # passage des câbles de la spirale
    for y0, y1, z0 in ((12.0, 17.0, -37.0), (-36.0, -31.0, -20.0)):                  # supports des oreilles du servo de verrou
        r.box(X_LK - 8.0, X_LK + 8.0, y0, y1, z0, Z_LK - 17.5)
    r.box(D5 + 1.5, D5 + 3.1, -14.0, 14.0, Z_LK, Z_LK + 7.0, op="cut")             # dégagement du pignon dans le fond
    r.cyl(10.3, (XF - 9.2, 0, 0), X_, 9.3, op="cut")                                 # passage de la queue d'outil
    r.cone(10.3, 13.5, (XF - 3.2, 0, 0), X_, 3.3, op="cut")                          # entonnoir (capture ±3 mm)
    for a in JAWS:                                                                    # glissières des mors
        ud, nd = jaw_dirs(a)
        pts = [(u * ud[1] + w * nd[1], u * ud[2] + w * nd[2]) for u, w in
               ((9.0, -J_W / 2), (J_OUT + J_TRAVEL + 0.05, -J_W / 2), (J_OUT + J_TRAVEL + 0.05, J_W / 2), (9.0, J_W / 2))]
        r.prism_yz(face(w_poly(pts)), XF - 9.2, 5.2, op="cut")
    r.box(XF - 5.0, XF + 0.1, CON[0], CON[1], CON[2], CON[3], op="cut")             # logement du connecteur magnétique
    out.append(r)
    out.append(mg996r("Servo de verrou (MG996R)", FR.multiply(fr((X_LK, 0.0, Z_LK), Y_, (-1, 0, 0), Z_))))
    g = P("Pignon de verrou", FR, "gris", "PETG", "5.6 Pignon de verrou m1 24 dents")
    g.prism_xy(face(w_gear(24, 1.0, X_LK, 0.0), [w_circle(X_LK, 0.0, 1.6)]), Z_LK + 0.5, Z_PIN)
    out.append(g)
    d = P("Disque à cames", FR, "gris", "PETG", "5.7 Disque à cames et couronne frontale 56 dents (PA-CF ou PETG)")
    d.prism_yz(face(w_circle(0, 0, 31.5), [w_circle(0, 0, 12.0)]), XF - 12.0, 3.0)
    for a in JAWS:
        d.prism_yz(face(slot_poly(a)), XF - 12.1, 3.2, op="cut")
    d.prism_yz(crown_face(), XF - 14.0, 2.0)
    out.append(d)
    for i, a in enumerate(JAWS):
        m = P("Mors de verrou %d" % (i + 1), FR, "noir", "PETG", "5.8 Mors de verrou à pointe 45° (PA-CF ou PETG)")
        jaw_prism(m, a)
        ud, _ = jaw_dirs(a)
        m.cyl(1.5, (XF - 8.5, R_PIN * ud[1], R_PIN * ud[2]), (-1, 0, 0), 3.5)       # téton engagé dans la came
        out.append(m)
    cm = P("Connecteur magnétique mâle", FR, "noir", "COM", "Connecteur magnétique 5 points, côté robot (contacts à ressort, 2 A)", 2.0)
    cm.box(XF - 5.0, XF + 1.0, CON[0], CON[1], CON[2], CON[3])
    out.append(cm)
    out.append(P("Fin de course du verrou", FR, "noir", "COM", "Micro-interrupteur du verrou (en série avec l'identification)", 1.0)
               .box(XF - 12.0, XF - 9.0, -37.0, -32.05, -3.0, 3.0))
    return out


def _radial(c, s):
    return (0.0, c, s)


# ================================================================== 06 outils (servo MG996R dans le corps de pince)
TOOL_LOOK = {1: "accent", 2: "jaune", 3: "rouge"}
PL = 30.0            # demi-côté de la plaque outil
PT = 11.0            # épaisseur de la plaque outil
YG = 26.0            # fond des rainures latérales de la plaque (la fourche s'y engage, 2,6 mm de flottement)
XP, YP, ZPN = 22.0, 20.0, 10.0      # axe du pignon de pince (selon Y) et bout d'arbre du servo, dans le repère du corps
XBF = 35.0           # face avant du corps de pince, dans le repère du corps
OPEN_MM = 15.0       # course de chaque mors (ouverture 60 mm)
DXB = PT - 8.0       # décalage du corps par rapport au repère outil


def tool_plate(k, frame):
    n = "T%d " % k
    out = []
    p = P(n + "Plaque outil", frame, "coque", "PETG", "6.1 Plaque outil (queue à 3 encoches, rainures de râtelier, connecteur)")
    p.prism_yz(face(w_rect(-PL, PL, -PL, PL, 5)), 0, PT)
    for sy in (-1, 1):
        p.box(3, 8, sy * YG, sy * (PL + 0.1), -PL - 1, PL + 1, op="cut")             # rainures fermées : la fourche retient l'outil
    p.cyl(10, (-8.5, 0, 0), X_, 8.6)                                               # queue de verrouillage Ø20
    p.cone(8.5, 10, (-10, 0, 0), X_, 1.5)                                          # pointe d'entrée
    for a in JAWS:
        jaw_prism(p, a, op="cut", dx=-XF)                                          # encoches des 3 mors (pente de 45°)
    p.box(-0.1, 1.0, CON[0] - 0.2, CON[1] + 0.2, CON[2] - 0.2, CON[3] + 0.2, op="cut")   # guidage du connecteur mâle
    p.box(1.0, 4.0, CON[0], CON[1], CON[2], CON[3], op="cut")
    out.append(p)
    out.append(P(n + "Connecteur magnétique femelle", frame, "or_", "COM",
                 "Connecteur magnétique 5 points, côté outil (pastilles + aimants)", 1.5).box(1.0, 4.0, CON[0], CON[1], CON[2], CON[3]))
    return out


ROD_Y = (-20.0, 24.0)                # tubes de guidage des mors (selon Z), de part et d'autre de la pièce saisie
ROD_X = 41.0
HUB = (37.0, 45.0)                   # moyeu des mors autour des tubes


def gripper(k, frame, wide=False):
    """Pince parallèle : servo MG996R couché, pignon 12 dents, 2 crémaillères ; les mors coulissent sur 2 tubes Ø6
    tenus par deux joues à l'avant du corps (principe de la pince du SO-ARM102). Course 15 mm par mors."""
    n = "T%d " % k
    out = tool_plate(k, frame)
    fb = frame.multiply(T(DXB))
    b = P(n + "Corps de pince", fb, TOOL_LOOK[k], "PETG", "6.2 Corps de pince et joues de guidage (servo MG996R)")
    b.prism_yz(face(w_rect(-27.5, 28.5, -38, 38, 6)), 8, XBF - 8)
    b.edges("fillet", [(XBF, 0, 38)], 3.0)
    b.box(7.9, XBF - 3.0, -25.0, 26.0, -36.0, 36.0, op="cut")                      # chambre ouverte côté plaque (montage)
    for sz in (-1, 1):
        b.box(XBF - 3.1, XBF + 0.1, 12.5, 26.0, sz * 14.8, sz * 35.6, op="cut")    # lumières de sortie des bras de mors
        b.box(XBF - 2.0, HUB[1] + 1.0, -24.0, 28.0, sz * 37.0, sz * 43.0)           # joue portant les tubes
    for y in ROD_Y:
        b.cyl(3.0, (ROD_X, y, -43.1), Z_, 86.2, op="cut")
    out.append(b)
    for i, y in enumerate(ROD_Y):
        t = P(n + "Tube de guidage %d" % (i + 1), fb, "alu", "ALU", "Tube aluminium Ø6 × 4, longueur 86 (guidage des mors)")
        t.cyl(3.0, (ROD_X, y, -43.0), Z_, 86.0)
        t.cyl(2.0, (ROD_X, y, -43.1), Z_, 86.2, op="cut")
        out.append(t)
    out.append(mg996r(n + "Servo de pince (MG996R)", fb.multiply(fr((XP, YP, ZPN), Z_, X_, Y_))))
    pn = P(n + "Pignon de pince", fb, "gris", "PETG", "6.3 Pignon de pince m1 12 dents (plein)")
    pn.prism_xz(face(w_gear(12, 1.0, XP, ZPN), [w_circle(XP, ZPN, 1.6)]), YP + 0.5, 5)
    out.append(pn)
    L = 40.0 if wide else 30.0
    for s, key in ((1, "Mors A"), (-1, "Mors B")):
        m = P(n + key, fb, "noir", "PETG", "6.4 Mors coulissant à crémaillère%s" % (" (larges)" if wide else ""))
        xp = XP + s * 6.0                                                          # mors A côté +X : il monte quand le pignon tourne en négatif
        zj = s * 15.8                                                              # face intérieure (patin compris : pièce de 30)
        zt = zj + s * 4.0
        if s > 0:
            z0 = rack_start(ZPN, -8.5)                                             # denture couvrant toute la course (+15)
            m.prism_xz(face(w_poly(rack_profile(xp, z0, ZPN + 2.5, s))), YP + 0.5, 5)
            m.box(xp + 1.25, xp + 3.0, YP + 0.5, YP + 5.5, ZPN + 2.5, zt)          # montant jusqu'au bras
            m.box(xp + 1.25, HUB[0] + 1.0, 13.0, YP + 5.5, zj, zt)                # bras du mors A, au-dessus du pignon
        else:
            z0 = rack_start(ZPN, 6.5)                                              # denture couvrant toute la course (-15)
            m.prism_xz(face(w_poly(rack_profile(xp, z0, ZPN + 17.5, s))), YP + 0.5, 5)
            m.box(xp - 3.0, xp - 1.25, YP + 0.5, YP + 5.5, zt, z0)                 # jambe du mors B, derrière la denture
            m.box(xp - 3.0, HUB[0] + 1.0, 13.0, YP + 5.5, zt, zj)                 # bras du mors B, sous le pignon
        m.box(HUB[0], HUB[1], -23.0, 27.0, min(zj, zj + s * 5.0), max(zj, zj + s * 5.0))  # moyeu coulissant sur les tubes
        for y in ROD_Y:
            m.cyl(3.05, (ROD_X, y, zj - s * 0.1 if s > 0 else zj + 0.1), (0, 0, s), 5.2, op="cut")
        m.box(HUB[1] - 0.5, XBF + L, -12.0, 14.0, min(zj, zt), max(zj, zt))       # doigt de mors
        if wide:
            m.box(XBF + L - 12, XBF + L, -20.0, 14.0, min(zj, zt), max(zj, zt))
        out.append(m)
        out.append(P(n + "Patin " + key[-1], fb, "courroie", "TPU", "6.6 Patin de mors (TPU 95A)")
                   .box(XBF + L - 20, XBF + L, -8, 8, s * 15.0, s * 15.8))
    return out


def pusher(k, frame):
    n = "T%d " % k
    out = tool_plate(k, frame)
    fb = frame.multiply(T(DXB))
    b = P(n + "Poussoir", fb, TOOL_LOOK[k], "PETG", "6.5 Poussoir passif")
    b.cone(16, 7, (8, 0, 0), X_, 20)
    b.cyl(7, (28, 0, 0), X_, 36)
    b.cyl(10, (64, 0, 0), X_, 6)
    b.edges("fillet", [(70, 7.0711, 7.0711)], 3.0)
    out.append(b)
    out.append(P(n + "Embout", fb, "courroie", "TPU", "6.7 Embout de poussoir (TPU 95A)").cyl(6.9, (70, 0, 0), X_, 4))
    return out


def dock_frame_local(k):
    """Repère d'un outil rangé avant la rotation autour de Z : outil pendu (X outil vers -Z)."""
    return Placement(V(K.R_DOCK, 0, K.Z_COUPLE_DOCK), K.ry(90.0))


def tool(k, frame):
    return gripper(k, frame, wide=(k == 2)) if k in (1, 2) else pusher(k, frame)


def lot_outil(k):
    if k == 1:
        bodies = tool(1, FC)
    else:
        bodies = tool(k, dock_frame_local(k))
        for b in bodies:
            b.place(K.rz(K.DOCK_ANGLES[k]))
    return bodies + dock(k)


def dock(k):
    zc = K.Z_COUPLE_DOCK
    zf = zc - 3.05                        # dessus de la fourche, sous les lèvres de la plaque outil
    out = []
    f = P("Fourche râtelier %d" % k, T(K.R_DOCK), "coque", "PETG", "7.1 Fourche de râtelier à entonnoir")
    f.prism_xy(face(w_poly([(-44, -41), (-20, -46), (66, -46), (66, 46), (-20, 46), (-44, 41), (-44, 38), (-30, YG + 1.2),
                            (PL + 0.5, YG + 1.2), (PL + 0.5, -YG - 1.2), (-30, -YG - 1.2), (-44, -38)])), zf - 2.4, 2.4)
    for sy in (-1, 1):
        f.edges("chamfer", [(-37, sy * (38 + YG + 1.2) / 2.0, zf)], 1.2)          # entonnoir d'entrée
    out.append(f)
    po = P("Potence râtelier %d" % k, T(K.R_DOCK), "socle", "PETG", "7.2 Potence de râtelier à base frangible")
    po.prism_xy(face(w_rect(46, 66, -40, 40, 4)), 4, zf - 2.4 - 4)
    po.prism_xy(face(w_rect(38, 84, -46, 46, 8)), 0, 4)
    po.box(49, 67, -24, 24, 20, zf - 22, op="cut")
    out.append(po)
    out.append(P("Capteur Hall râtelier %d" % k, T(K.R_DOCK), "pcbv", "COM", "Capteur à effet Hall + aimant < 2 N", 1.0)
               .box(32.2, 36.0, -6, 6, zf - 2.4 - 1.6, zf - 2.4))
    out.append(P("Repère râtelier %d" % k, T(K.R_DOCK), TOOL_LOOK[k], "PLA", "Repère de couleur d'outil (PLA)", None)
               .box(38, 54, -12, 12, zf, zf + 0.6))
    for p in out:
        p.place(K.rz(K.DOCK_ANGLES[k]))
    return out


# ================================================================== 07 bras maître passif (échelle 0,6)
def lot_maitre():
    out = []
    MP = Placement(K.M_POS, Rotation())
    sc = K.SC_M
    q0 = [0, 0, 0, 0, 0]
    mt, mb, mf, mw, mr = K.chain(q0, base=MP, zs=K.M_ZS, l1=K.M_L1, l2=K.M_L2, d5=K.M_D5)
    e = P("Maître - embase", MP, "socle", "PETG", "8.1 Embase du bras maître")
    e.prism_xy(face(w_rect(-45, 45, -45, 45, 10)), 0, 40)
    e.edges("fillet", [(0, -45, 40)], 5.0)
    e.cyl(10, (0, 0, 34), Z_, 7, op="cut")
    out.append(e)
    ENC = ("pcbv", "COM", "Capteur AS5600 (sortie analogique) + aimant diamétral", 1.5)
    out.append(P("Maître - capteur J1", MP, *ENC).box(-11.5, 11.5, -11.5, 11.5, 40, 41.6))
    t = P("Maître - tourelle", mt, "gris", "PETG", "8.2 Tourelle du maître")
    t.cyl(36, (0, 0, 42), Z_, 4)
    t.prism_xz(face_union(w_rect(-28, 28, 46, K.M_ZS), w_circle(0, K.M_ZS, 28)), -22, 44)
    t.edges("fillet", [(0, 22, K.M_ZS + 28)], 4.0)
    t.edges("fillet", [(0, -22, K.M_ZS + 28)], 4.0)
    out.append(t)
    out.append(P("Maître - capteur J2", mt, *ENC).box(-11.5, 11.5, 22, 23.6, K.M_ZS - 11.5, K.M_ZS + 11.5))
    b = P("Maître - bras", mb, "gris", "PETG", "8.3 Bras du maître")
    b.prism_xz(face(w_link((0, 0), 26, (0, K.M_L1), 22)), 24, 20)
    b.edges("fillet", [(0, 44, -26)], 4.0)
    b.edges("fillet", [(0, 24, -26)], 4.0)
    out.append(b)
    out.append(P("Maître - capteur J3", mb, *ENC).box(-11.5, 11.5, 44, 45.6, K.M_L1 - 11.5, K.M_L1 + 11.5))
    out.append(P("Maître - élastique de compensation", mb, "accent", "COM", "Élastique de compensation de gravité", 1.0)
               .cyl(1.5, (14, 46, 10), Z_, K.M_L1 - 30))
    f = P("Maître - avant-bras", mf, "gris", "PETG", "8.4 Avant-bras du maître")
    f.prism_xz(face(w_link((0, 0), 21, (K.M_L2, 0), 15)), -13, 26)
    f.edges("fillet", [(-21, 13, 0)], 4.0)
    f.edges("fillet", [(-21, -13, 0)], 4.0)
    f.cyl(18, (0, 13, 0), Y_, 11)
    out.append(f)
    out.append(P("Maître - capteur J4", mf, *ENC).box(K.M_L2 - 11.5, K.M_L2 + 11.5, 13, 14.6, -11.5, 11.5))
    w = P("Maître - poignet", mw, "gris", "PETG", "8.5 Poignet du maître")
    w.prism_xz(face_union(w_circle(0, 0, 15), w_rect(0, K.M_D5, -13, 13, 4)), 14.6, 6)
    w.prism_xz(face_union(w_circle(0, 0, 15), w_rect(0, K.M_D5, -13, 13, 4)), -20.6, 6)
    w.prism_xz(face(w_rect(17, K.M_D5, -13, 13, 4)), -14.6, 29.2)
    w.box(K.M_D5 - 1.7, K.M_D5 + 0.1, -11.6, 11.6, -11.6, 11.6, op="cut")
    out.append(w)
    out.append(P("Maître - capteur J5", mw, *ENC).box(K.M_D5 - 1.6, K.M_D5, -11.5, 11.5, -11.5, 11.5))
    h = P("Maître - poignée", mr, "noir", "PETG", "8.6 Poignée de pilotage")
    h.cyl(14, (K.M_D5, 0, 0), X_, 6)
    h.cyl(11, (K.M_D5 + 6, 0, 0), X_, 50)
    h.edges("fillet", [(K.M_D5 + 56, 7.7782, 7.7782)], 5.0)
    for y0 in (3.5, -6.5):
        h.box(K.M_D5 + 13, K.M_D5 + 23, y0, y0 + 3, 8, 24)
    h.cyl(1.6, (K.M_D5 + 18, -7, 20), Y_, 14, op="cut")
    h.cyl(5.2, (K.M_D5 + 42, 0, 8), Z_, 4, op="cut")
    out.append(h)
    out.append(P("Maître - bouton de couplage", mr, "vert", "COM", "Bouton de couplage (homme mort)", 2.0)
               .cyl(5, (K.M_D5 + 42, 0, 8.5), Z_, 4.5))
    out.append(P("Maître - capteur de gâchette", mr, "pcbv", "COM", "AS5600 de gâchette", 1.5)
               .box(K.M_D5 + 14, K.M_D5 + 22, 6.5, 8.1, 16, 24))
    g = P("Maître - gâchette", mr.multiply(Placement(V(K.M_D5 + 18, 0, 20), Rotation())), "accent", "PETG", "8.7 Gâchette")
    g.prism_xz(face(w_link((0, 0), 4, (26, 3), 3), [w_circle(0, 0, 1.6)]), -3, 6)
    out.append(g)
    return out


# ================================================================== 08 cellule : convoyeur, bacs, pupitre (repris de la V3)
def lot_cellule():
    V3.K = K
    V3.C_PL = K.station(K.PHI_PICK)
    V3.SIDE_POS, V3.SIDE_NEG = "extérieur", "côté robot"
    V3.LOOK.update({k: v for k, v in LOOK.items() if k in ()})
    out = V3.lot_convoyeur() + V3.lot_bacs()
    pup = [p for p in V3.lot_pupitre() if p.name not in ("Arduino Mega 2560", "Adaptateur bus servo")]   # la Mega est dans l'embase
    for p in pup:
        p.place(T(20, -70, 0))
    for p in out + pup:                     # impression 3D prioritaire : pièces de la V3 passées en impression
        m = G.META[p.name]
        if m["ref"].startswith("2.5 Flasque"):
            m.update(mat="PETG", ref="2.5 Flasque de convoyeur (PETG fumé, 2 moitiés à queue d'aronde)", mass=None)
        elif m["ref"].startswith("4.1 Bac"):
            m.update(mat="PETG", ref="4.1 Bac de tri (PETG translucide teinté)", mass=None)
        elif m["ref"].startswith("2.9 Sole"):
            m.update(mat="PETG", ref="2.9 Sole de glissement (PETG)", mass=None)
        elif m["ref"] in ("Étiquette de couleur", "Repère de couleur d'outil"):
            m.update(mat="PLA", ref=m["ref"] + " (PLA)", mass=None)
    return out + pup


LOTS = [("01_embase", lot_embase), ("02_tourelle", lot_tourelle), ("03_bras", lot_bras), ("04_avant_bras", lot_avant_bras),
        ("05_poignet", lambda: lot_poignet() + lot_rotor()), ("06_outil1", lambda: lot_outil(1)), ("07_outil2", lambda: lot_outil(2)),
        ("08_outil3", lambda: lot_outil(3)), ("09_maitre", lot_maitre), ("10_cellule", lot_cellule)]

if __name__ == "__main__":
    G.BODIES.clear(); G.COLORS.clear(); G.META.clear()
    only = globals().get("ONLY")
    groups = [(n, f()) for n, f in LOTS if not only or n in only]
    # V1.3 : matières reprises du SO-ARM102. PET-CF (fibre de carbone) pour les pièces porteuses internes et les dentures
    # (imprimées pleines), PLA pour le bras maître qui ne porte rien ; les coques visibles restent en PETG gris clair.
    PCF = ("Tourelle - arbre creux", "Bras - arbre J2", "Avant-bras - arbre J3", "Pignon J1", "Poulie J2", "Poulie J3",
           "Compensateur - ", "Disque à cames", "Mors de verrou", "Pignon de verrou", "Fourche râtelier")
    PCF_T = ("Plaque outil", "Pignon de pince", "Mors A", "Mors B")
    for nm in list(G.META):
        m = G.META[nm]
        if m["mat"] not in ("PETG", "PLA"):
            continue
        if nm.startswith(PCF) or (nm[:3] in ("T1 ", "T2 ", "T3 ") and nm[3:].startswith(PCF_T)):
            m["mat"] = "PETCF"
            if not nm.startswith(("Mors de verrou",)) and "Mors" not in nm:
                G.COLORS[nm] = LOOK["pcf"]
        elif nm.startswith("Maître - ") and m["mat"] == "PETG":
            m["mat"] = "PLA"
    summary = G.write_batches(OUT, groups)
    bad = [n for n, s in G.BODIES.items() if not s.isValid() or len(s.Solids) == 0]
    multi = [n for n, s in G.BODIES.items() if len(s.Solids) > 1]
    print("Corps invalides :", bad, "| corps en plusieurs solides :", multi)
    for s in summary:
        print("%-14s %4d commandes, %3d corps cumulés, volume cumulé %.1f mm3" % (s["lot"], s["commandes"], s["corps"], s["volume_total"]))
    json.dump({n: dict(G.META[n], volume=round(G.BODIES[n].Volume, 3), solides=len(G.BODIES[n].Solids)) for n in G.BODIES},
              open(os.path.join(OUT, "corps.json"), "w"), ensure_ascii=False, indent=1)
    Part.makeCompound([G.BODIES[n] for n in G.BODIES]).exportBrep(os.path.join(OUT, "reference.brep"))
    json.dump(list(G.BODIES.keys()), open(os.path.join(OUT, "ordre_corps.json"), "w"), ensure_ascii=False)
