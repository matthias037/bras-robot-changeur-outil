# -*- coding: utf-8 -*-
"""
Cinématique de la cellule V3 - Projet ISC3 - Groupe CPD 4.
Robot suiveur 5 axes + pince à changeur d'outil, bras maître "mimic" à la même structure articulaire.
Module partagé par la macro de CAO, les contrôles et l'animation.

Axes du suiveur : J1 lacet (Z), J2 épaule, J3 coude, J4 tangage du poignet, J5 roulis du poignet, J6 pince.
Repère de la base tournante : X radial, Y latéral, Z vertical. Angles en degrés.
q2 = angle absolu du bras / horizontale, a3 = angle absolu de l'avant-bras, a4 = angle absolu de l'axe d'outil.
"""
import math
from FreeCAD import Vector as V, Placement, Rotation

# ---------------------------------------------------------------- suiveur
ZS = 104.0            # hauteur de l'axe J2
L2 = 150.0            # J2 - J3
L3 = 160.0            # J3 - J4
D5 = 92.0             # J4 - face du palonnier de J5 (plan d'origine de la tête)
X_IF = 35.0           # plan d'interface tête / outil, depuis l'origine de la tête
X_PIN = 28.0          # axe du pignon de commande dans la tête
X_GEAR = 44.0         # axes des secteurs dentés dans l'outil
GEAR_Z = 8.0
LINK_Z = 22.0
FINGER = 32.0
ALPHA_OPEN = 24.0
X_SLOT = 38.1         # plan des rainures de râtelier dans la platine d'outil
MAG = [(9.0, 22.0), (-9.0, 22.0), (9.0, -22.0), (-9.0, -22.0)]   # aimants Ø6x3 de l'interface (y, z)
PINS = [(0.0, 22.0), (0.0, -22.0)]                                 # pions de centrage coniques (y, z)
TRIG = (27.0, 0.0, 17.0)  # axe de la gâchette dans la poignée du bras maître
TRIG_RATIO = 0.5          # angle de gâchette = TRIG_RATIO x ouverture de pince
TOOLS = {             # distance origine de tête -> centre de prise, demi-ouverture nominale
    1: dict(nom="Pince parallèle", tcp=99.0, demi=15.0),
    2: dict(nom="Pince de précision", tcp=120.0, demi=3.0),
    3: dict(nom="Pince à griffes large", tcp=102.0, demi=30.0),
}
LIM = dict(q2=(15.0, 165.0), rel3=(-150.0, -15.0), rel4=(-120.0, 120.0))

# ---------------------------------------------------------------- implantation
R_ST = 190.0
PHI_PICK = 170.0
BIN_ANGLES = (100.0, 60.0, 20.0)
R_DOCK = 200.0
DOCK_ANGLES = {1: -25.0, 2: -50.0, 3: -75.0}
Z_FORK = 100.0        # hauteur des fourches du râtelier
Z_BELT = 55.0
PIECE = (30.0, 30.0, 25.0)
Z_PICK = Z_BELT + PIECE[2] / 2
Z_DROP = 3 + PIECE[2] / 2 + 25
R_SAFE, Z_SAFE = 160.0, 125.0

# ---------------------------------------------------------------- bras maître (mimic)
M_POS = V(-200.0, -330.0, 0.0)
M_ZS, M_L2, M_L3, M_D5 = 64.0, 93.0, 99.0, 50.0


def vec(l, ang):
    a = math.radians(ang)
    return V(l * math.cos(a), 0, l * math.sin(a))


def ry(ang):
    return Rotation(V(0, 1, 0), -ang)


def rz(ang):
    return Placement(V(0, 0, 0), Rotation(V(0, 0, 1), ang))


S = V(0, 0, ZS)


def ik(r, z, tool=1, a4=-90.0):
    """Centre de prise (rayon, hauteur), axe d'outil incliné de a4 -> (q2, a3). None si hors d'atteinte."""
    lt = D5 + TOOLS[tool]["tcp"]
    w = V(r, 0, z) - vec(lt, a4)
    return ik_wrist(w.x, w.z)


def ik_wrist(wx, wz):
    dx, dz = wx, wz - ZS
    d = math.hypot(dx, dz)
    c = (d * d - L2 * L2 - L3 * L3) / (2 * L2 * L3)
    if abs(c) > 1:
        return None
    t3 = -math.acos(c)
    t2 = math.atan2(dz, dx) - math.atan2(L3 * math.sin(t3), L2 + L3 * math.cos(t3))
    return math.degrees(t2), math.degrees(t2 + t3)


def ik_head(r, z, a4=-90.0):
    """Origine de la tête (face du palonnier J5) en (r, z) -> (q2, a3)."""
    w = V(r, 0, z) - vec(D5, a4)
    return ik_wrist(w.x, w.z)


def in_limits(q2, a3, a4):
    return (LIM["q2"][0] <= q2 <= LIM["q2"][1] and LIM["rel3"][0] <= a3 - q2 <= LIM["rel3"][1]
            and LIM["rel4"][0] <= a4 - a3 <= LIM["rel4"][1])


def head_frame(phi, q2, a3, a4, roll):
    """Placement global de la tête porte-outil (origine : face du palonnier J5, X = axe d'outil)."""
    w = S + vec(L2, q2) + vec(L3, a3)
    return rz(phi).multiply(Placement(w + vec(D5, a4), ry(a4).multiply(Rotation(V(1, 0, 0), roll))))


def dock_frame(k):
    """Placement global d'un outil rangé sur son râtelier (axe d'outil vertical, roulis nul)."""
    return rz(DOCK_ANGLES[k]).multiply(Placement(V(R_DOCK, 0, Z_FORK + X_SLOT), ry(-90.0)))


def tool_placements(k, frame, alpha):
    """Placements des 7 corps d'un outil à partir du repère d'outil."""
    P = lambda v, rot=Rotation(): frame.multiply(Placement(v, rot))
    rA, rB = Rotation(V(0, 1, 0), -alpha), Rotation(V(0, 1, 0), alpha)
    dx = -FINGER * (1 - math.cos(math.radians(alpha)))
    dz = FINGER * math.sin(math.radians(alpha))
    n = "T%d " % k
    return {n + "Corps": P(V(0, 0, 0)),
            n + "Doigt A": P(V(X_GEAR, 0, GEAR_Z), rA), n + "Doigt B": P(V(X_GEAR, 0, -GEAR_Z), rB),
            n + "Biellette A": P(V(X_GEAR, 0, LINK_Z), rA), n + "Biellette B": P(V(X_GEAR, 0, -LINK_Z), rB),
            n + "Mors A": P(V(dx, 0, dz)), n + "Mors B": P(V(dx, 0, -dz))}


def placements(phi, q2, a3, a4, roll, alpha, tool):
    """Placement global de tous les sous-ensembles mobiles. tool = outil monté (1..3) ou None."""
    e = S + vec(L2, q2)
    w = e + vec(L3, a3)
    z = rz(phi)
    head = head_frame(phi, q2, a3, a4, roll)
    out = {"Base tournante": z,
           "Bras": z.multiply(Placement(S, ry(q2))),
           "Avant-bras": z.multiply(Placement(e, ry(a3))),
           "Poignet": z.multiply(Placement(w, ry(a4))),
           "Tête porte-outil": head,
           "Pignon de commande": head.multiply(Placement(V(X_PIN, 0, GEAR_Z), Rotation(V(0, 1, 0), alpha)))}
    for k in TOOLS:
        out.update(tool_placements(k, head, alpha) if k == tool else tool_placements(k, dock_frame(k), 0.0))
    # bras maître : mêmes angles articulaires, longueurs réduites
    m = Placement(M_POS, Rotation(V(0, 0, 1), phi))
    ms = V(0, 0, M_ZS)
    me = ms + vec(M_L2, q2)
    mw = me + vec(M_L3, a3)
    out.update({"M Base tournante": m,
                "M Bras": m.multiply(Placement(ms, ry(q2))),
                "M Avant-bras": m.multiply(Placement(me, ry(a3))),
                "M Poignet": m.multiply(Placement(mw, ry(a4))),
                "M Poignée": m.multiply(Placement(mw + vec(M_D5, a4), ry(a4).multiply(Rotation(V(1, 0, 0), roll)))),
                "M Gâchette": m.multiply(Placement(mw + vec(M_D5, a4), ry(a4).multiply(Rotation(V(1, 0, 0), roll))))
                .multiply(Placement(V(*TRIG), Rotation(V(0, 1, 0), alpha * TRIG_RATIO)))})
    return out


def tcp_world(phi, q2, a3, a4, tool):
    w = S + vec(L2, q2) + vec(L3, a3) + vec(D5 + TOOLS[tool]["tcp"], a4)
    return rz(phi).multVec(w)


def station(angle, r=R_ST):
    a = math.radians(angle)
    return Placement(V(r * math.cos(a), r * math.sin(a), 0), Rotation(V(0, 0, 1), angle))


def _smooth(t):
    return 3 * t * t - 2 * t * t * t


def _interp(keys, n):
    """keys : liste de dict(phi, r, z, roll, alpha, tool, held, mode). Interpole en cartésien dans le plan du bras."""
    out = []
    for k0, k1 in zip(keys[:-1], keys[1:]):
        for i in range(n):
            t = _smooth(i / float(n))
            f = lambda key: k0[key] + (k1[key] - k0[key]) * t
            out.append(_solve(dict(phi=f("phi"), r=f("r"), z=f("z"), roll=f("roll"), alpha=f("alpha"),
                                   tool=k0["tool"], held=k0["held"] and k1["held"], mode=k0["mode"])))
    out.append(_solve(keys[-1]))
    return out


def _solve(k):
    """Résout une étape. mode 'tcp' : (r, z) = centre de prise ; mode 'head' : (r, z) = origine de la tête."""
    sol = ik(k["r"], k["z"], k["tool"]) if k["mode"] == "tcp" else ik_head(k["r"], k["z"])
    q2, a3 = sol
    return dict(phi=k["phi"], q2=q2, a3=a3, a4=-90.0, roll=k["roll"], alpha=k["alpha"], tool=k["tool"], held=k["held"])


def K_(phi, r, z, roll, alpha, tool, held=False, mode="tcp"):
    return dict(phi=phi, r=r, z=z, roll=roll, alpha=alpha, tool=tool, held=held, mode=mode)


def cycle_tri(bin_index=1, tool=1, n=10):
    """Prise sur le convoyeur puis dépose dans un bac. Le roulis de 90° aligne les mors sur le sens de la bande."""
    pb, o = BIN_ANGLES[bin_index], ALPHA_OPEN
    keys = [K_(PHI_PICK, R_SAFE, Z_SAFE, 90, o, tool), K_(PHI_PICK, R_ST, Z_PICK + 45, 90, o, tool), K_(PHI_PICK, R_ST, Z_PICK, 90, o, tool),
            K_(PHI_PICK, R_ST, Z_PICK, 90, 0, tool, True), K_(PHI_PICK, R_ST, Z_PICK + 45, 90, 0, tool, True),
            K_(PHI_PICK, R_SAFE, Z_SAFE, 90, 0, tool, True), K_(pb, R_SAFE, Z_SAFE, 90, 0, tool, True),
            K_(pb, R_ST, Z_DROP, 90, 0, tool, True), K_(pb, R_ST, Z_DROP, 90, o, tool), K_(pb, R_SAFE, Z_SAFE, 90, o, tool)]
    return _interp(keys, n)


def changement_outil(k_from, k_to, phi_start, n=10):
    """Dépose de l'outil k_from sur son râtelier puis prise de l'outil k_to. Positions données à l'origine de la tête."""
    zh = Z_FORK + X_SLOT                     # hauteur de l'origine de la tête quand l'outil est dans sa fourche
    a, b = DOCK_ANGLES[k_from], DOCK_ANGLES[k_to]
    rin = R_DOCK - 100                       # approche et transit à l'intérieur des râteliers : l'outil porté ne passe jamais au-dessus d'un outil rangé
    H = lambda phi, r, z, tool: K_(phi, r, z, 0, 0, tool, False, "head")
    dep = [K_(phi_start, R_SAFE, Z_SAFE + TOOLS[k_from]["tcp"], 90, ALPHA_OPEN, k_from, False, "head"),
           H(a, rin, zh + 45, k_from), H(a, rin, zh, k_from), H(a, R_DOCK, zh, k_from)]
    lib = [H(a, R_DOCK, zh, None), H(a, R_DOCK, zh + 45, None), H(b, R_DOCK, zh + 45, None), H(b, R_DOCK, zh, None)]
    pri = [H(b, R_DOCK, zh, k_to), H(b, rin, zh, k_to), H(b, rin, zh + 45, k_to), K_(BIN_ANGLES[2], R_SAFE, Z_SAFE + TOOLS[k_to]["tcp"], 90, ALPHA_OPEN, k_to, False, "head")]
    return _interp(dep, n)[:-1] + _interp(lib, n)[:-1] + _interp(pri, n)


def demonstration(n=10):
    """Séquence complète : tri d'une pièce avec la pince 1, changement pour la pince 3, retour."""
    seq = cycle_tri(1, 1, n)
    seq += changement_outil(1, 3, BIN_ANGLES[1], n)
    return seq
