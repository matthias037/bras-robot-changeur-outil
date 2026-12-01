# -*- coding: utf-8 -*-
"""Contrôle d'interférences en mouvement dans FreeCAD, avant la reconstruction NØDE CAD de la V1.3.
Chaque composant mobile est déplacé selon la cinématique (mêmes poses que les études de mouvement) et l'on cherche
les volumes communs entre corps de composants différents. Lancer : PAS=2 freecadcmd balayage_v13.py"""
import sys, os, json, math, importlib, time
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
STEP = int(os.environ.get("PAS", "2"))
LOTS = HERE + "/lots_v13/"
_asm = os.path.join(HERE, "gen_assemblage_v13.py")
ns = {"__name__": "__assemblage__", "__file__": _asm}
exec(open(_asm, encoding="utf-8").read(), ns)
G, N = ns["G"], ns["N"]
comp = Part.Shape()
comp.read(LOTS + "reference.brep")
names = json.load(open(LOTS + "ordre_corps.json", encoding="utf-8"))
SH = dict(zip(names, comp.childShapes()))
owner = {b: c for c, bs in G.items() for b in bs}
for b in names:
    owner.setdefault(b, "Cellule")
EXCL = {frozenset(("Tourelle", "Pignon J1")), frozenset(("Pignon de verrou", "Disque à cames"))}

I = Placement()
T = lambda v: Placement(v, Rotation())
inv = lambda p: p.inverse()


def about(c, axis, deg):
    """Rotation de `deg` autour de l'axe (point c, direction axis), règle de la main droite."""
    return T(c).multiply(Placement(V(), Rotation(axis, deg))).multiply(T(-c))


H = K.chain([0, 0, 0, 0, 0])
MP = Placement(K.M_POS, Rotation())
MH = K.chain([0, 0, 0, 0, 0], base=MP, zs=K.M_ZS, l1=K.M_L1, l2=K.M_L2, d5=K.M_D5)
FC = K.coupling([0, 0, 0, 0, 0])
W0 = H[3].Base
A_C, B_C0 = V(0, 20, 80), V(0, 20, K.ZS - 32)
LOCK_DEG = ns["LOCK_DEG"]


def dock_tool_frame(k):
    return K.rz(K.DOCK_ANGLES[k]).multiply(Placement(V(K.R_DOCK, 0, K.Z_COUPLE_DOCK), K.ry(90.0)))


def gripper_moves(prefix, M_tool, F_home, g):
    """Placements du pignon et des mors d'une pince (repère outil d'origine F_home, déplacement global M_tool)."""
    op = ns["OPEN_MM"] * g
    ax_y, ax_z = F_home.Rotation.multVec(V(0, 1, 0)), F_home.Rotation.multVec(V(0, 0, 1))
    c = F_home.multVec(V(25, 20, 10))
    return {prefix + "Pignon": M_tool.multiply(about(c, ax_y, -math.degrees(op / 6.0))),
            prefix + "Mors A": M_tool.multiply(T(ax_z * op)), prefix + "Mors B": M_tool.multiply(T(ax_z * -op))}


def placements(s, state):
    q, g = s["q"], s["grip"]
    ch = K.chain(q)
    M = {"Tourelle": ch[0].multiply(inv(H[0])), "Bras": ch[1].multiply(inv(H[1])), "Avant-bras": ch[2].multiply(inv(H[2])),
         "Poignet": ch[3].multiply(inv(H[3])), "Rotor J5": ch[4].multiply(inv(H[4]))}
    M["Pignon J1"] = about(V(40, 0, 0), V(0, 0, 1), -q[0])
    # compensateur : pivot A (tourelle), pivot B (maneton du bras)
    Bq = V(0, 0, K.ZS) + Rotation(V(0, 1, 0), q[1]).multVec(B_C0 - V(0, 0, K.ZS))
    d0, d1 = (B_C0 - A_C), (Bq - A_C)
    ang = math.degrees(math.atan2(d1.x, d1.z) - math.atan2(d0.x, d0.z))
    Rc = about(A_C, V(0, 1, 0), ang)
    M["Compensateur - corps"] = M["Tourelle"].multiply(Rc)
    M["Compensateur - tige"] = M["Tourelle"].multiply(T(d1 * ((d1.Length - d0.Length) / d1.Length))).multiply(Rc)
    lk = state["lock"]
    xf = W0.x + K.D5 + K.XM
    M["Pignon de verrou"] = M["Rotor J5"].multiply(about(V(xf - 25.0, 0, W0.z + 26.0), V(0, 0, 1), LOCK_DEG * lk))
    M["Disque à cames"] = M["Rotor J5"].multiply(about(V(xf, 0, W0.z), V(1, 0, 0), ns["DISC_DEG"] * lk))
    for kk, aa in enumerate(ns["JAWS"], 1):
        u = V(0, math.cos(math.radians(aa)), math.sin(math.radians(aa)))
        M["Mors de verrou %d" % kk] = M["Rotor J5"].multiply(T(u * (ns["LOCK_MM"] * lk)))
    for k in (1, 2, 3):
        n = "T%d " % k
        if state["on_rotor"] == k:
            Mt = M["Rotor J5"].multiply(state["grab"][k])
        else:
            Mt = state["parked"][k]
        M[n + "Outil"] = Mt
        if k in (1, 2):
            F_home = FC if k == 1 else dock_tool_frame(2)
            M.update(gripper_moves(n, Mt, F_home, g if state["on_rotor"] == k else state["grip_parked"][k]))
    # pièce
    if state["piece_held"]:
        M["Pièce cycle"] = M["T1 Mors A"].multiply(state["piece_grab"])
    else:
        M["Pièce cycle"] = state["piece_rest"]
    # bras maître (mêmes angles), gâchette
    mc = K.chain(q, base=MP, zs=K.M_ZS, l1=K.M_L1, l2=K.M_L2, d5=K.M_D5)
    for i, nm in enumerate(("Maître - tourelle", "Maître - bras", "Maître - avant-bras", "Maître - poignet", "Maître - poignée")):
        M[nm] = mc[i].multiply(inv(MH[i]))
    tc = MH[4].multVec(V(K.M_D5 + 18, 0, 20))
    M["Maître - gâchette"] = M["Maître - poignée"].multiply(about(tc, V(0, 1, 0), ns["TRIG_MAX"] * (1.0 - g)))
    return M


def moved(b, M):
    c = owner[b]
    s = SH[b]
    if c in M:
        s = s.copy()
        s.Placement = M[c].multiply(s.Placement)
    return s


def check(phase, samples, state, report, update=None):
    for i, s in enumerate(samples):
        if update:
            update(i, s, state)
        if i % STEP and i != len(samples) - 1:
            continue
        M = placements(s, state)
        shapes = {b: moved(b, M) for b in names}
        bbs = {b: shapes[b].BoundBox for b in names}
        mov = [b for b in names if owner[b] in M]
        for a in mov:
            for b in names:
                ca, cb = owner[a], owner[b]
                if ca == cb or frozenset((ca, cb)) in EXCL or (b in mov and names.index(b) < names.index(a)):
                    continue
                if not bbs[a].intersect(bbs[b]):
                    continue
                v = shapes[a].common(shapes[b]).Volume
                if v > 0.2:
                    key = (phase, a, b)
                    r = report.setdefault(key, [0.0, []])
                    r[0] = max(r[0], v)
                    r[1].append(i)


t0 = time.time()
tri = ns["tri"]
dep, lib, pri = ns["dep"], ns["lib"], ns["pri"]
pick = K.station(K.PHI_PICK)
state = dict(lock=0.0, on_rotor=1, grab={1: I}, parked={2: I, 3: I}, grip_parked={1: 0.0, 2: 0.0},
             piece_held=False, piece_grab=I, piece_rest=I)
report = {}


def upd_tri(i, s, st):
    if s["held"] and not st["piece_held"]:
        M = placements(s, st)
        st["piece_grab"] = inv(M["T1 Mors A"]).multiply(st["piece_rest"])
        st["piece_held"] = True
    elif not s["held"] and st["piece_held"]:
        M = placements(s, st)
        st["piece_rest"] = M["Pièce cycle"]
        st["piece_held"] = False


check("1-3 tri", tri, state, report, upd_tri)
print("tri contrôlé (%d poses) en %.0f s" % (len(tri), time.time() - t0), flush=True)
L = len(dep) - 1
check("4 rangement", dep, state, report, lambda i, s, st: st.update(lock=max(0.0, (i - (L - N)) / float(N))))
Mend = placements(dep[-1], state)
state["parked"][1] = Mend["T1 Outil"]
state["on_rotor"] = None
check("5 transfert", lib, state, report, lambda i, s, st: st.update(lock=1.0))
Mend = placements(lib[-1], state)
state["grab"][2] = inv(Mend["Rotor J5"])
state["on_rotor"] = 2
check("6 départ", pri, state, report, lambda i, s, st: st.update(lock=max(0.0, 1.0 - i / float(N))))
print("durée totale %.0f s" % (time.time() - t0))
for (ph, a, b), (v, ii) in sorted(report.items(), key=lambda t: -t[1][0]):
    print("%-12s %-34s %-34s %8.2f mm3  poses %s..%s" % (ph, a, b, v, ii[0], ii[-1]))
print("paires en interférence :", len(report))
