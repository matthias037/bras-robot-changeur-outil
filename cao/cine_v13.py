# -*- coding: utf-8 -*-
"""
Cinématique de la V1.3 - robot 5 axes à carters, 8 servos MG996R, changeur d'outil
électrique, bras maître passif.
Projet ISC3 - BUT GMP Alençon - groupe CPD 4. Unités : mm, degrés.

Pose de référence (tous les axes à 0) : bras vertical, avant-bras horizontal vers +X, outil horizontal vers +X
(la pose d'origine des robots ABB). Sens positifs :
  J1 autour de +Z ; J2, J3, J4 autour de +Y (positif = vers l'avant / vers le bas) ; J5 autour de +X (axe d'outil).
"""
import math
from FreeCAD import Vector as V, Placement, Rotation

# ---------------------------------------------------------------- géométrie du suiveur (rapport : LR Mate 200iD x 0,55)
ZS = 180.0          # hauteur de l'axe J2 au-dessus du plateau
L1 = 180.0          # J2 -> J3 (bras)
L2 = 180.0          # J3 -> J4 (avant-bras)
D5 = 74.0           # J4 -> face arrière du boîtier maître (servo J5 dans l'axe du roulis)
XM = 40.0           # longueur du boîtier maître du changeur (verrou à 3 mors et son servo à l'intérieur)
GAP = 0.0           # la plaque outil est plaquée sur la face du changeur par les 3 mors
Y_UA = (40.0, 96.0)       # bras : flanc intérieur, flanc extérieur (carter de courroie compris)
Y_FA = 21.5               # demi-épaisseur de l'avant-bras
TOOLS = {1: dict(nom="Pince parallèle", tcp=61.5), 2: dict(nom="Pince à mors larges", tcp=68.0),
         3: dict(nom="Poussoir passif", tcp=77.0)}
# butées = course réelle des servos : MG996R 180° (J1, J4 et J5 en prise directe, J2 et J3 derrière une courroie 3:1)
LIM = {"J1": (-85, 85), "J2": (-15, 45), "J3": (-15, 45), "J4": (-60, 120), "J5": (-90, 90)}

# ---------------------------------------------------------------- compensateur d'épaule (voir calculs_v13.py)
# Ressort de traction tendu entre une broche du corps (pivot A sur la tourelle) et une broche de la tige (pivot B sur le
# maneton de l'arbre J2). Géométrie optimisée pour annuler le couple de gravité au joint J2 sur le cycle de tri.
COMP_A = (16.0, 15.5, 84.5)       # pivot A (x, y, z) ; y = plan du ressort
COMP_RB, COMP_PHI = 36.0, 63.5    # maneton : rayon et décalage (degrés) vers l'arrière sous l'axe J2
COMP_PIN_A, COMP_PIN_B = 18.0, 10.0   # broches du ressort : à 18 mm de A et à 10 mm de B
COMP_REGLAGE = (-5.0, 0.0, 5.0)       # trous de réglage de la précharge dans le corps (13 / 18 / 23 mm de A)
RESSORT = dict(fil=1.4, dm=9.5, spires=29, fi=6.0, r_broche=1.5)   # ressort de traction (mm, N) et rayon des broches M3


def comp_b(q2):
    """Pivot B (repère monde, tourelle à J1 = 0) pour l'angle J2 q2 (degrés)."""
    a = math.radians(q2 + COMP_PHI)
    return V(-COMP_RB * math.sin(a), COMP_A[1], ZS - COMP_RB * math.cos(a))

# ---------------------------------------------------------------- implantation de la cellule
PHI_PICK = 82.0          # cellule resserrée : tous les postes entre -82° et +82° (J1 en prise directe)
R_ST = 235.0
BIN_ANGLES = (44.0, 19.0, -6.0)
DOCK_ANGLES = {1: -32.0, 2: -57.0, 3: -82.0}
R_DOCK = 240.0
Z_COUPLE_DOCK = 130.0     # hauteur du plan de couplage d'un outil rangé (outil pendu, axe vers le bas)
Z_FLOAT = 1.3             # jeu vertical de la lèvre de la plaque outil au-dessus de la fourche (moitié du flottement)
Z_BELT = 55.0
PIECE = (30.0, 30.0, 25.0)
Z_PICK = Z_BELT + PIECE[2] / 2
Z_DROP = 3 + PIECE[2] / 2 + 25
R_SAFE, Z_SAFE = 190.0, 150.0

# ---------------------------------------------------------------- bras maître (échelle 0,6)
SC_M = 0.6
M_POS = V(-290.0, -300.0, 0.0)
M_ZS, M_L1, M_L2, M_D5 = ZS * SC_M, L1 * SC_M, L2 * SC_M, 30.0
M_TRIG = V(M_D5 + 29.0, 0.0, 25.0)  # pivot de la gâchette dans le repère de la poignée (axe Y), au milieu de son AS5600


def rz(a):
    return Placement(V(0, 0, 0), Rotation(V(0, 0, 1), a))


def ry(a):
    return Rotation(V(0, 1, 0), a)


def rx(a):
    return Rotation(V(1, 0, 0), a)


def station(angle, r=R_ST):
    a = math.radians(angle)
    return Placement(V(r * math.cos(a), r * math.sin(a), 0), Rotation(V(0, 0, 1), angle))


def chain(q, base=Placement(), zs=ZS, l1=L1, l2=L2, d5=D5):
    """Repères des corps de la chaîne (q = [J1..J5]) : tourelle, bras, avant-bras, poignet, rotor J5."""
    q1, q2, q3, q4, q5 = q
    t = base.multiply(rz(q1))
    b = t.multiply(Placement(V(0, 0, zs), ry(q2)))
    f = b.multiply(Placement(V(0, 0, l1), ry(q3)))
    w = f.multiply(Placement(V(l2, 0, 0), ry(q4)))
    r = w.multiply(Placement(V(0, 0, 0), rx(q5)))
    return t, b, f, w, r


def coupling(q):
    """Repère du plan de couplage outil (origine au plan de la plaque outil, X = axe d'outil)."""
    return chain(q)[4].multiply(Placement(V(D5 + XM + GAP, 0, 0), Rotation()))


def tcp(q, tool):
    return coupling(q).multVec(V(TOOLS[tool]["tcp"], 0, 0))


def ik(r, z, lt, pitch=90.0):
    """Point (r, z) de l'axe d'outil à la distance lt de J4, outil incliné de `pitch` vers le bas (90 = vertical).
    Renvoie (q2, q3, q4) coude en haut, ou None."""
    a = math.radians(pitch)
    wx, wz = r - lt * math.cos(a), z + lt * math.sin(a)
    dx, dz = wx, wz - ZS
    d = math.hypot(dx, dz)
    if d > L1 + L2 - 1e-6 or d < abs(L1 - L2) + 1e-6:
        return None
    g = math.atan2(dz, dx)
    b = math.acos((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d))
    p1 = g + b
    ex, ez = L1 * math.cos(p1), L1 * math.sin(p1)
    p2 = math.atan2(dz - ez, dx - ex)
    q2 = 90.0 - math.degrees(p1)
    q3 = -math.degrees(p2) - q2
    q4 = pitch - q2 - q3
    return q2, q3, q4


def lt_tool(tool):
    return D5 + XM + GAP + TOOLS[tool]["tcp"]


def lt_couple():
    return D5 + XM + GAP


def in_limits(q):
    return all(LIM["J%d" % (i + 1)][0] - 1e-6 <= q[i] <= LIM["J%d" % (i + 1)][1] + 1e-6 for i in range(5))


# ---------------------------------------------------------------- trajectoires (interpolation cartésienne lissée)
def _smooth(t):
    return 3 * t * t - 2 * t * t * t


def pose(phi, r, z, roll, grip, tool, held=False, mode="tcp"):
    """Une pose clé : mode 'tcp' -> (r, z) = centre de prise de l'outil ; mode 'couple' -> (r, z) = plan de couplage."""
    return dict(phi=phi, r=r, z=z, roll=roll, grip=grip, tool=tool, held=held, mode=mode)


def solve(k):
    lt = lt_tool(k["tool"]) if k["mode"] == "tcp" else lt_couple()
    s = ik(k["r"], k["z"], lt)
    if s is None:
        raise ValueError("hors d'atteinte : %s" % k)
    q2, q3, q4 = s
    return dict(q=[k["phi"], q2, q3, q4, k["roll"]], grip=k["grip"], tool=k["tool"], held=k["held"])


def interp(keys, n):
    out = []
    for k0, k1 in zip(keys[:-1], keys[1:]):
        for i in range(n):
            t = _smooth(i / float(n))
            f = lambda key: k0[key] + (k1[key] - k0[key]) * t
            out.append(solve(dict(k0, phi=f("phi"), r=f("r"), z=f("z"), roll=f("roll"), grip=f("grip"),
                                  held=k0["held"] and k1["held"])))
    out.append(solve(keys[-1]))
    return out


GRIP_OPEN = 1.0     # ouverture relative des mors (0 = fermés sur la pièce, 1 = ouverts)


def cycle_tri(bin_index=1, n=10):
    pb, o = BIN_ANGLES[bin_index], GRIP_OPEN
    P = lambda phi, r, z, g, held=False: pose(phi, r, z, 90.0, g, 1, held)
    keys = [P(PHI_PICK, R_SAFE, Z_SAFE, o), P(PHI_PICK, R_ST, Z_PICK + 45, o), P(PHI_PICK, R_ST, Z_PICK, o),
            P(PHI_PICK, R_ST, Z_PICK, 0, True), P(PHI_PICK, R_ST, Z_PICK + 45, 0, True), P(PHI_PICK, R_SAFE, Z_SAFE, 0, True),
            P(pb, R_SAFE, Z_SAFE, 0, True), P(pb, R_ST, Z_DROP, 0, True), P(pb, R_ST, Z_DROP, o), P(pb, R_SAFE, Z_SAFE, o)]
    return interp(keys, n)


def changement_outil_phases(k_from, k_to, phi_start, n=10):
    """Rangement de l'outil k_from puis prise de k_to, en trois phases (dépose, transfert à vide, prise).
    Les poses sont données au plan de couplage (outil vertical). La plaque outil flotte sur la fourche du râtelier :
    le bras l'engage à Z_FLOAT au-dessus de sa hauteur de repos, la pose, puis la soulève de Z_FLOAT avant de sortir."""
    zc, a, b = Z_COUPLE_DOCK, DOCK_ANGLES[k_from], DOCK_ANGLES[k_to]
    rin = R_DOCK - 100.0         # approche par l'intérieur : l'outil porté (pince haute de 86 mm) reste loin des outils rangés
    up, fl = 40.0, Z_FLOAT
    C = lambda phi, r, z, tool, g=0.0: pose(phi, r, z, 0.0, g, tool, False, "couple")
    dep = [pose(phi_start, R_SAFE, Z_SAFE + lt_tool(k_from) - lt_couple(), 90.0, GRIP_OPEN, k_from, False, "couple"),
           C(a, rin, zc + up, k_from), C(a, rin, zc + fl, k_from), C(a, R_DOCK, zc + fl, k_from), C(a, R_DOCK, zc, k_from),
           C(a, R_DOCK, zc, k_from)]                                            # dernier segment : déverrouillage à l'arrêt
    lib = [C(a, R_DOCK, zc, k_from), C(a, R_DOCK, zc + up, k_from), C(b, R_DOCK, zc + up, k_from), C(b, R_DOCK, zc, k_from)]
    pri = [C(b, R_DOCK, zc, k_to), C(b, R_DOCK, zc, k_to),                       # premier segment : verrouillage à l'arrêt
           C(b, R_DOCK, zc + fl, k_to), C(b, rin, zc + fl, k_to), C(b, rin, zc + up, k_to),
           C(BIN_ANGLES[2], rin, zc + up, k_to),                                # rotation à rayon intérieur constant
           pose(BIN_ANGLES[2], R_SAFE, Z_SAFE + lt_tool(k_to) - lt_couple(), 90.0, GRIP_OPEN, k_to, False, "couple")]
    return interp(dep, n), interp(lib, n), interp(pri, n)


def changement_outil(k_from, k_to, phi_start, n=10):
    d, l, p = changement_outil_phases(k_from, k_to, phi_start, n)
    return d[:-1] + l[:-1] + p
