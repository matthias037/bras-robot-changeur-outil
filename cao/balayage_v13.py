# -*- coding: utf-8 -*-
"""Contrôle d'interférences en mouvement dans FreeCAD, avant la reconstruction NØDE CAD de la V1.3.
Chaque composant mobile est déplacé selon la cinématique (mêmes poses que les études de mouvement) et l'on cherche
les volumes communs entre corps de composants différents, dentures en prise comprises (elles ont du jeu dans la CAO).
Lancer : PAS=2 SCRIPT=balayage_v13.py freecadcmd lancer_fc.py. GLOBALS : LOTS (dossier des lots), PART et NPART pour
répartir les couples de corps entre plusieurs processus (balayage.sh en lance 8 et réunit les résultats). Un couple déjà vu
dans la même position relative n'est pas recalculé. DECAL (degrés) : erreur volontaire sur les pignons, pour vérifier que le
contrôle la voit."""
import os, sys, json, math, importlib, time, zlib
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
LOTS = globals().get("LOTS", HERE + "/lots_v13/")
PART, NPART = globals().get("PART", 0), globals().get("NPART", 1)
ns = {"__name__": "__assemblage__", "__file__": HERE + "/gen_assemblage_v13.py", "LOTS": LOTS}
exec(open(HERE + "/gen_assemblage_v13.py", encoding="utf-8").read(), ns)
G, N = ns["G"], ns["N"]
comp = Part.Shape()
comp.read(LOTS + "reference.brep")
names = json.load(open(LOTS + "ordre_corps.json", encoding="utf-8"))
SH = dict(zip(names, comp.childShapes()))
owner = {b: c for c, bs in G.items() for b in bs}
for b in names:
    owner.setdefault(b, "Cellule")
DECAL = globals().get("DECAL", 0.0)
BB0 = {b: SH[b].BoundBox for b in names}
COINS = {b: [V(x, y, z) for x in (q.XMin, q.XMax) for y in (q.YMin, q.YMax) for z in (q.ZMin, q.ZMax)] for b, q in BB0.items()}
RANG = {b: i for i, b in enumerate(names)}
VU = {}                                  # (a, b, position relative) -> volume commun


def part(a, b):
    return zlib.crc32((a + "|" + b).encode("utf-8")) % NPART == PART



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
A_C, B_C0 = V(*K.COMP_A), K.comp_b(0.0)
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
    M["Pignon J1"] = about(V(40, 0, 0), V(0, 0, 1), -q[0] + DECAL)
    # compensateur : pivot A (tourelle), pivot B (maneton du bras)
    Bq = V(0, 0, K.ZS) + Rotation(V(0, 1, 0), q[1]).multVec(B_C0 - V(0, 0, K.ZS))
    d0, d1 = (B_C0 - A_C), (Bq - A_C)
    ang = math.degrees(math.atan2(d1.x, d1.z) - math.atan2(d0.x, d0.z))
    Rc = about(A_C, V(0, 1, 0), ang)
    M["Compensateur - corps"] = M["Tourelle"].multiply(Rc)
    M["Compensateur - tige"] = M["Tourelle"].multiply(T(d1 * ((d1.Length - d0.Length) / d1.Length))).multiply(Rc)
    lk = state["lock"]
    xf = W0.x + K.D5 + K.XM
    M["Pignon de verrou"] = M["Rotor J5"].multiply(about(V(xf - 25.0, 0, W0.z + 24.8), V(0, 0, 1), LOCK_DEG * lk + DECAL))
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
    tc = MH[4].multVec(K.M_TRIG)
    M["Maître - gâchette"] = M["Maître - poignée"].multiply(about(tc, V(0, 1, 0), ns["TRIG_MAX"] * (1.0 - g)))
    return M


def boite(b, M):
    """Boîte englobante (large) du corps déplacé."""
    c = owner[b]
    if c not in M:
        q = BB0[b]
        return q.XMin, q.XMax, q.YMin, q.YMax, q.ZMin, q.ZMax
    p = [M[c].multVec(v) for v in COINS[b]]
    x, y, z = [v.x for v in p], [v.y for v in p], [v.z for v in p]
    return min(x), max(x), min(y), max(y), min(z), max(z)


def commun(a, b, M):
    """Volume commun, calculé dans le repère de a ; mémorisé par position relative (1/1000 mm)."""
    rel = inv(M.get(owner[a], I)).multiply(M.get(owner[b], I))
    cle = (a, b) + tuple(round(v, 3 if i % 4 == 3 else 5) for i, v in enumerate(rel.toMatrix().A[:12]))
    if cle not in VU:
        t = SH[b].copy()
        t.Placement = rel.multiply(t.Placement)
        VU[cle] = SH[a].common(t).Volume if BB0[a].intersect(t.BoundBox) else 0.0
    return VU[cle]


def check(phase, samples, state, report, update=None):
    for i, s in enumerate(samples):
        if update:
            update(i, s, state)
        if i % STEP and i != len(samples) - 1:
            continue
        M = placements(s, state)
        B = {b: boite(b, M) for b in names}
        for a in names:
            if owner[a] not in M:
                continue
            p = B[a]
            for b in names:
                if owner[a] == owner[b] or (owner[b] in M and RANG[b] < RANG[a]):
                    continue
                q = B[b]
                if p[0] > q[1] or q[0] > p[1] or p[2] > q[3] or q[2] > p[3] or p[4] > q[5] or q[4] > p[5] or not part(a, b):
                    continue
                v = commun(a, b, M)
                if v > 0.2:
                    r = report.setdefault((phase, a, b), [0.0, []])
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
print("durée totale %.0f s, %d positions relatives calculées" % (time.time() - t0, len(VU)))
for (ph, a, b), (v, ii) in sorted(report.items(), key=lambda t: -t[1][0]):
    print("%-12s %-34s %-34s %8.2f mm3  poses %s..%s" % (ph, a, b, v, ii[0], ii[-1]))
print("paires en interférence :", len(report))
if NPART > 1:
    json.dump([[k[0], k[1], k[2], v, ii] for k, (v, ii) in report.items()], open(LOTS + "balayage_%d.json" % PART, "w"), ensure_ascii=False)
