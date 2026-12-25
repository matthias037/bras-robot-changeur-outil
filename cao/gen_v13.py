# -*- coding: utf-8 -*-
"""
Générateur de la CAO NØDE CAD de la V1.3 : robot 5 axes à carters (gabarit LR Mate 200iD x 0,55) animé par les seuls
servos de l'IUT (MG996R sur les 5 axes, le verrou et les pinces ; une seule Arduino Mega), transmissions par courroies GT2,
compensateur d'épaule, câblage interne, changeur d'outil à 3 mors et connecteur magnétique, outils, râteliers, bras maître.
V1.3 (idées reprises du SO-ARM102) : tourelle sur roulement 6812, pinces parallèles guidées sur tubes Ø6, dentures pleines.
Tout s'imprime en PLA. Les matières « PETCF », « PETG » et « PLA » du code ne sont plus que des familles de réglage : 6 parois,
4 parois, 3 parois (fabrication_v13.py). « TPU » : patins à découper dans du caoutchouc.

Lancer : SCRIPT=gen_v13.py freecadcmd lancer_fc.py. Écrit les lots de commandes NØDE CAD dans OUT, avec le volume, le nombre de corps et
l'encombrement attendus de chaque lot. Pose de référence : tous les axes à 0 (bras vertical, avant-bras et outil
horizontaux vers +X), outil 1 monté, outils 2 et 3 sur leurs râteliers.
"""
import sys, math, os, json, importlib, collections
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
    coque={"color": "#D5D7DA"},          # coques : gris clair dans les vues
    carter={"color": "#E4E5E7"},         # carters : un ton au-dessus
    socle={"color": "#2E3035"},          # embase anthracite
    accent={"color": "#00A99D"},         # turquoise GMP
    noir={"color": "#15181D"}, courroie={"color": "#101012"}, pcb={"color": "#0D5A99"}, pcbv={"color": "#0F6B35"},
    acier=MET("#A8ADB5", 0.25), alu=MET("#C9CED6", 0.35), laiton=MET("#C8A24A", 0.3), or_=MET("#D4AF37", 0.2),
    plateau={"color": "#2B2D33"}, mdf={"color": "#C9A574"}, rouge={"color": "#E01F26"}, jaune={"color": "#F5C400"},
    bleu={"color": "#1E5BF0"}, vert={"color": "#1DBF52"}, blanc={"color": "#F4F4F4"}, gris={"color": "#5A5E66"},
    pcf={"color": "#2B2D31"},             # pièces porteuses internes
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
# MG996R, cotes de la fiche TowerPro : boîtier 40,3 × 20 × 36,6, dessous des oreilles à 26,6, oreilles de 2,65 avec une nervure
# de 0,9 au milieu, dessus biseauté du côté opposé à l'arbre. tip : hauteur totale avec l'arbre, 42,9 mm sur les catalogues (la
# CAO avait 44,5 : pignons et poulies auraient été décalés de 1,2 mm) ; à mesurer sur les servos du projet, avec
# ear_z : les moyeux suivent (S1 convient pour tip - ear_z de 16,0 à 16,7), mais pas le fond des logements, qui laisse 0,7 mm sous
# le servo J4 et 0,9 mm sous J1 (pièce 1.1, déjà imprimée), J3 et les pinces : au-delà de ear_z = 27,2, les creuser aussi. can : longueur de la cannelure ; shaft : son noyau
# dessiné (Ø5,7 à 5,95 sur les dents selon les servos, les moyeux imprimés s'y enfoncent serrés).
STD = dict(L=40.5, W=20.0, Hb=36.6, ear_z=26.6, ear_t=2.65, ear_L=54.5, tip=42.9, a=10.25, boss=6.5, can=4.2, shaft=2.8, holes=2,
           nerv=0.9, biseau=(4.7, 3.9))
H_OR = STD["tip"] - STD["ear_z"]                    # du dessous des oreilles au bout d'arbre
H_OR2 = H_OR - STD["ear_t"]                         # du dessus des oreilles au bout d'arbre
# embout moulé du câble : il dépasse de 6 à 7 mm de la petite face côté arbre, de 2 à 7 mm au-dessus du fond (fiche TowerPro) ;
# largeur 7 mm d'après un modèle publié, à vérifier sur les servos du projet
PF_L, PF_W, PF_Z0, PF_Z1 = 6.5, 7.0, 2.0, 7.0
MICRO = dict(L=22.8, W=12.2, Hb=22.7, ear_z=15.9, ear_t=2.5, ear_L=32.3, tip=31.0, a=6.0, boss=5.9, can=5.0, shaft=2.4, holes=1)


def servo(name, frame, d, ref, mass, pf=0.0):
    """Servo de modélisme : axe de sortie +Z local, bout d'arbre en z = 0, corps vers -X local ; pf : largeur de l'embout de câble."""
    p = P(name, frame, "noir", "COM", ref, mass)
    xc, ze, zb = d["a"] - d["L"] / 2, -d["tip"] + d["ear_z"], -d["tip"] + d["Hb"]
    p.prism_xy(face(w_rect(d["a"] - d["L"], d["a"], -d["W"] / 2, d["W"] / 2, 1.5)), -d["tip"], d["Hb"])
    p.box(xc - d["ear_L"] / 2, xc + d["ear_L"] / 2, -d["W"] / 2, d["W"] / 2, ze, ze + d["ear_t"])
    ys = (-5.0, 5.0) if d["holes"] == 2 else (0.0,)
    for sx in (-1, 1):
        for yy in ys:
            p.cyl(2.2 if d["holes"] == 2 else 1.0, (xc + sx * (d["ear_L"] / 2 - 2.6), yy, ze - 1), Z_, d["ear_t"] + 2, op="cut")
    p.cyl(d["boss"], (0, 0, zb), Z_, -d["can"] - zb)
    p.cyl(d["shaft"], (0, 0, -d["can"]), Z_, d["can"])
    if d.get("nerv"):
        for x0, x1 in ((d["a"] - 0.5, d["a"] + 5.0), (d["a"] - d["L"] - 5.0, d["a"] - d["L"] + 0.5)):
            p.box(x0, x1, -0.75, 0.75, ze + d["ear_t"] - 0.1, ze + d["ear_t"] + d["nerv"])
    if d.get("biseau"):
        lx, lz = d["biseau"]
        xb = d["a"] - d["L"]
        p.prism(face(w_poly([(xb - 1.0, zb - lz * (1 + 1.0 / lx)), (xb + lx * (1 + 1.0 / lz), zb + 1.0), (xb - 1.0, zb + 1.0)])),
                (0, d["W"] / 2 + 1.0, 0), X_, Z_, d["W"] + 2.0, op="cut")
    if pf:
        p.box(d["a"] - 0.5, d["a"] + PF_L, -pf / 2, pf / 2, -d["tip"] + PF_Z0, -d["tip"] + PF_Z1)
    return p


def ds3218(name, frame):
    return servo(name, frame, STD, "Servomoteur DS3218 (fourni par l'IUT)", 60.0)


def mg996r(name, frame, pf=PF_W):
    return servo(name, frame, STD, "Servomoteur MG996R (fourni par l'IUT)", 55.0, pf)


def parallax(name, frame):
    return servo(name, frame, STD, "Servomoteur Parallax Standard digital #900-00005 (fourni par l'IUT)", 42.0)


def mg90s(name, frame):
    return servo(name, frame, MICRO, "Micro-servomoteur MG90S (fourni par l'IUT)", 13.4)


MASSE_RLT = {"6812": 110.0, "6806": 27.0, "6803": 8.0, "608ZZ": 12.0}     # g, ordre de grandeur des catalogues : comptées dans les efforts


def bearing(name, frame, ro, ri, w, ref, axis_pt, axis, ch=0.0):
    """Roulement : anneau de rayon ri..ro, largeur w, depuis axis_pt selon axis (repère local) ; ch : chanfrein extérieur."""
    p = P(name, frame, "acier", "COM", ref, next(m for k, m in MASSE_RLT.items() if k in ref))
    p.cyl(ro, axis_pt, axis, w)
    if ch:
        o, a = V(*axis_pt), V(*axis)
        e = next(V(*b) for b in (X_, Y_, Z_) if abs(V(*b).dot(a)) < 0.5)
        p.edges("chamfer", [o + e * ro, o + a * w + e * ro], ch)
    p.cyl(ri, tuple(c - 0.1 * a for c, a in zip(axis_pt, axis)), axis, w + 0.2, op="cut")
    return p


B6806 = (21.0, 15.0, 7.0, "Roulement 6806-2RS (30x42x7)")
B6803 = (13.0, 8.5, 5.0, "Roulement 6803-2RS (17x26x5)")
B6802 = (12.0, 7.5, 5.0, "Roulement 6802-2RS (15x24x5)")


R_B6806, R_B6803, R_B6812 = 21.05, 13.05, 39.05       # logements : 0,1 mm au diamètre, pour monter la bague extérieure à la main
R_AX30 = 14.95                                        # portée imprimée d'une bague intérieure de 6806 (Ø29,9)
R_EP_INT, R_EP_EXT = 16.5, 18.3                       # épaulement sur la seule bague intérieure / dégagement devant elle (6806)

# denture GT2 (pas de 2 mm) : demi-profil du creux (demi-largeur, profondeur) élargi de 0,1 mm par flanc pour l'impression ;
# le sommet des dents est à 0,254 mm sous le rayon primitif
GT2_CREUX = [(0.847, 0.0), (0.735, 0.037), (0.678, 0.131), (0.620, 0.343), (0.512, 0.540), (0.282, 0.707), (0.0, 0.764)]
GT2_PLD = 0.254


def gt2_points(z, phase=0.0):
    """Contour d'une poulie GT2 de z dents, centré sur l'origine (creux centré à l'angle `phase`)."""
    ro = z / math.pi - GT2_PLD
    y0 = math.sqrt(ro * ro - GT2_CREUX[0][0] ** 2)
    demi = [(-t, h) for t, h in GT2_CREUX] + [(t, h) for t, h in reversed(GT2_CREUX[:-1])]
    pts = []
    for i in range(z):
        a = phase + 2 * math.pi * i / z
        c, s = math.cos(a), math.sin(a)
        pts += [((y0 - h) * c - t * s, (y0 - h) * s + t * c) for t, h in demi]
    return pts


def poulie_20(p, c, y_i, y_e):
    """Petite poulie GT2 de 20 dents, d'axe Y, sur la cannelure du servo : flasque plate côté extérieur (y_e, posée sur le
    plateau), 6,4 mm de denture, flasque conique à 45° côté servo (y_i), donc sans support. Elle guide seule la courroie :
    la grande poulie, plus large, accepte 1 mm d'écart sur la hauteur de l'arbre du servo."""
    x, zc = c
    s = 1.0 if y_e > y_i else -1.0
    ro = GT2(20) - GT2_PLD
    a, b = min(y_e - s * 0.4, y_i + s * 1.3), max(y_e - s * 0.4, y_i + s * 1.3)
    p.prism_xz(face(w_poly([(x + u, zc + v) for u, v in gt2_points(20)])), a, b - a)
    p.cyl(GT2(20) + 2.0, (x, y_e, zc), (0, -s, 0), 0.8)
    p.cone(ro, ro + 1.5, (x, y_i + s * 1.5, zc), (0, -s, 0), 1.5)
    p.cyl(R_PAS, (x, y_e + s * 0.1, zc), (0, -s, 0), abs(y_e - y_i) + 0.2, op="cut")


def poulie_60(p, c, y_r, y_i, y_e, hex_prof):
    """Grande poulie de 60 dents rapportée au bout d'un arbre d'articulation (démontable : sans elle le roulement passe).
    Elle s'appuie par son moyeu sur la bague intérieure du roulement (y_r) ; denture de y_i à y_e (face extérieure, posée sur
    le plateau à l'impression), sans flasque et plus large que la courroie ; logement à 6 pans de profondeur hex_prof depuis
    y_r, 4 vis FHC M3 dans le bout plein de l'arbre."""
    x, zc = c
    s = 1.0 if y_e > y_r else -1.0
    p.prism_xz(face(w_poly([(x + u, zc + v) for u, v in gt2_points(60)])), min(y_i, y_e), abs(y_e - y_i))
    p.cyl(R_EP_INT, (x, y_r, zc), (0, s, 0), abs(y_i - y_r) + 0.5)                # moyeu, sur la seule bague intérieure
    p.prism_xz(face(w_poly([(x + u, zc + v) for u, v in ring_pts(R_HEX + 0.12, 6, 30.0)])), *((y_r - 0.1, hex_prof + 0.1) if s > 0
               else (y_r - hex_prof, hex_prof + 0.1)), op="cut")
    for u, v in VIS_60:
        passage_m3(p, (x + u, y_e, zc + v), (0, -s, 0), abs(y_e - y_r) - hex_prof, tete="FHC", vis="Vis FHC M3 × 12")


def lumiere_ogive(b, y0, y1, haut):
    """Lumière de demi-largeur b entre y0 et y1, fermée en haut à l'impression (haut = +1 : côté y1) par deux pans à 45°
    et un petit pont : sur une paroi ronde, un linteau droit pendait dans le vide."""
    f = 0.32 * b
    y0, y1 = (y0, y1) if haut > 0 else (y1, y0)
    return w_poly([(-b, y0), (b, y0), (b, y1 - haut * (b - f)), (f, y1), (-f, y1), (-b, y1 - haut * (b - f))])


def logement_6806(h, zc, s, y_ext, y_fond):
    """Logement d'un 6806 ouvert sur la face extérieure (y_ext, côté s) : l'épaulement est un cône à 45° où vient le chanfrein
    de la bague extérieure, à 7 mm de profondeur. Il s'imprime sans support, alors qu'un épaulement plat en demandait un,
    justement sur la portée du roulement."""
    p1 = 6.67
    h.cyl(R_B6806, (0, y_ext + 0.1 * s, zc), (0, -s, 0), p1 + 0.1, op="cut")
    h.cone(R_B6806, R_EP_EXT, (0, y_ext - p1 * s, zc), (0, -s, 0), R_B6806 - R_EP_EXT, op="cut")
    h.cyl(R_EP_EXT, (0, y_ext + 0.1 * s, zc), (0, -s, 0), abs(y_ext - y_fond) + 0.1, op="cut")


def entretoise(p, y0, y1, yl0, yl1, clavettes, haut, dl=V(0, 0, -1)):
    """Tube Ø34 entre les bagues intérieures de deux 6806, lumière des câbles côté dl de yl0 à yl1 (haut : côté fermé en ogive à
    l'impression) ; clavettes (sens X, demi-largeur)."""
    p.cyl(17.0, (0, y0, 0), Y_, y1 - y0)
    p.cyl(15.15, (0, y0 - 0.1, 0), Y_, y1 - y0 + 0.2, op="cut")
    for sx, w in clavettes:
        p.box(sx * 13.6, sx * 16.0, y0, y1, -w, w)
    p.prism(face(lumiere_ogive(6.0, yl0, yl1, haut)), dl * 9.0, V(0, 1, 0).cross(dl), Y_, 9.0, op="cut")


J_AX = 0.2                                             # jeu axial des arbres J2 et J3 entre leurs deux 6806
R_HEX = 14.95                                          # 6 pans du bout d'arbre (sur les angles) : 25,9 mm sur plats
VIS_60 = [(9.0 * math.cos(math.radians(a)), 9.0 * math.sin(math.radians(a))) for a in (45, 135, 225, 315)]


def denture(z, m, cx=0.0, cy=0.0, phase=0.0, jeu=0.012, ra=None):
    """Contour d'une roue droite à développante ; jeu (rad par flanc) : amincit la dent, ou l'épaissit s'il est négatif ;
    ra : rayon de tête réduit."""
    pts = G.gear_points(z, m, backlash=jeu, phase=phase)
    if ra:
        pts = [(x * min(1.0, ra / math.hypot(x, y)), y * min(1.0, ra / math.hypot(x, y))) for x, y in pts]
    return w_poly([(cx + x, cy + y) for x, y in pts])


def belt(name, frame, c0, r0, c1, r1, y0, y1):
    p = P(name, frame, "courroie", "COM", "Courroie GT2 fermée 6 mm", 2.0)
    p.prism_xz(face(w_link(c0, r0 + 1.4, c1, r1 + 1.4), [w_link(c0, r0, c1, r1)]), y0, y1 - y0)
    return p


GT2 = lambda z: z * 2.0 / (2 * math.pi)   # rayon primitif d'une poulie GT2 à z dents


def long_gt2(c, z0, z1):
    """Longueur primitive d'une courroie fermée sur deux poulies GT2 (z0, z1 dents) à l'entraxe c."""
    r0, r1 = sorted((GT2(z0), GT2(z1)))
    return 2 * math.sqrt(c * c - (r1 - r0) ** 2) + math.pi * (r0 + r1) + 2 * (r1 - r0) * math.asin((r1 - r0) / c)


def entraxe_gt2(lb, z0, z1):
    """Entraxe donnant une courroie fermée du commerce de longueur lb (mm, pas de 2 mm)."""
    lo, hi = abs(GT2(z1) - GT2(z0)) + 1e-6, lb
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if long_gt2(mid, z0, z1) < lb else (lo, mid)
    return (lo + hi) / 2


C_J2, C_J3 = entraxe_gt2(200.0, 20, 60), entraxe_gt2(300.0, 20, 60)    # courroies GT2 fermées 200 mm et 300 mm (6 mm)


# ================================================================== fixations (tâche T07)
# Visserie M3 sans insert à chaud : écrous M3 prisonniers glissés dans une fente latérale quand la pièce a la place, sinon vis
# taraudées directement dans un avant-trou Ø2,5. Passages Ø3,4 avec lamage Ø6,6 (tête CHC) ou fraisure à 90° (tête FHC). La
# longueur de chaque vis est choisie d'après l'écrou ou l'avant-trou d'en face. Oreilles de servo : vis autotaraudeuses M3 × 10.
# Les modules d'alimentation (sans trous) sont posés dans un berceau et tenus par un collier de serrage.
R_INS, P_INS = 2.0, 6.0            # insert M3 : perçage et profondeur
R_PAS, R_LAM, R_FR = 1.7, 3.3, 3.4  # passage M3, lamage de tête CHC, fraisure de tête FHC (Ø6,8)
R_PIL = 1.25                       # avant-trou Ø2,5
FIX = collections.Counter()        # visserie posée dans la CAO
FIXD = collections.defaultdict(collections.Counter)   # visserie par pièce : désignation -> {pièce: quantité}
SERRAGE = collections.defaultdict(collections.Counter)  # vis : désignation -> {« écrou » ou « taraudé » : quantité}


def fix(nom, ou, n=1):
    FIX[nom] += n
    FIXD[nom][ou] += n
ALERTES = []                       # trous sans assez de matière autour (contrôle FreeCAD)
# ---------------------------------------------------------------- pose d'impression
# Face posée sur le plateau (direction, repère local de la pièce). La forme est dessinée pour cette pose : plafonds en ogive ou
# à 45°, trous étagés. La pose est écrite dans corps.json, et le guide d'impression la reprend telle quelle.
POSES = {"Embase - capot": Z_, "Embase - platine d'alimentation": Y_, "Embase - guide central": Z_,
         "Rotor J5 - fourreau": (-1, 0, 0), "Maître - capuchon": (0, 0, -1), "Tourelle - demi-coque côté courroie": (0, -1, 0), "Tourelle - demi-coque côté bras": Y_,
         "Bras - arbre J2": Y_, "Bras - entretoise d'arbre J2": Y_, "Bras - demi-coque intérieure": (0, -1, 0),
         "Bras - demi-coque extérieure": Y_, "Avant-bras - arbre J3": (0, -1, 0), "Avant-bras - entretoise d'arbre J3": (0, -1, 0),
         "Avant-bras - demi-coque gauche": (0, -1, 0), "Avant-bras - demi-coque droite": Y_, "Avant-bras - axe creux J4": (0, -1, 0),
         "Poignet - corps": X_, "Poignet - nez": (-1, 0, 0), "Plaque outil": X_, "Corps de pince": (-1, 0, 0), "T1 Mors A": Y_,
         "T2 Mors A": Y_, "T2 Mors B": Y_, "Poussoir": (-1, 0, 0), "Potence râtelier": (0, 0, -1)}
COUCHE = 0.2                       # hauteur de couche
VOILES = collections.defaultdict(list)   # voiles de 0,9 mm à casser après impression : dans le STL seulement, pas dans la pièce


def bas_de(p):
    """Direction locale de la face posée sur le plateau, ou None (pose laissée à la simulation, ou pièce déjà imprimée)."""
    return next((V(*d) for k, d in POSES.items() if k in p.name), None)


def cale_couche(p, c, n):
    """Distance de c (sur un plafond de normale n vers la matière) à la prochaine limite de couche."""
    bb, w = p.shape.BoundBox, p.D(n)
    bas = min(V(x, y, z).dot(w) for x in (bb.XMin, bb.XMax) for y in (bb.YMin, bb.YMax) for z in (bb.ZMin, bb.ZMax))
    h = (p.P(c).dot(w) - bas) / COUCHE
    return (math.ceil(h - 1e-3) - h) * COUCHE


def trou_etage(p, c, n, u, demi, prolonge=None):
    """Plafond percé d'un trou M3 (logement d'écrou ou de tête) : c sur le plafond, n vers la matière, u sens du pont.
    Autour d'un trou rond, les lignes du pont n'ont rien pour s'accrocher : une première couche laisse une bande ouverte, la
    suivante un carré, la troisième le trou rond. Chaque ligne est tenue aux deux bouts, donc aucun support dans le logement.
    Rien n'est taillé si ce plafond n'est pas tourné vers le plateau. prolonge(dh) remonte le logement jusqu'à une limite de couche."""
    bas = bas_de(p)
    if bas is None or V(*_u(n)).dot(bas) > -0.99:
        return
    n, u, c = _u(n), _u(u), _v3(c)
    dh = max(0.0, cale_couche(p, c, n))
    dh = 0.0 if dh < 1e-3 else dh
    if dh and prolonge:
        prolonge(dh)
    v = n.cross(u)
    uvn(p, c, u, v, n, -demi, demi, -R_PAS, R_PAS, -0.05, dh + COUCHE, op="cut")
    uvn(p, c, u, v, n, -R_PAS, R_PAS, -R_PAS, R_PAS, -0.05, dh + 2 * COUCHE, op="cut")


def arrondi_pose(p, pt, r, paroi):
    """Arrondi de rayon r d'une arête posée sur le plateau (pt : un point de l'arête ; paroi : direction qui remonte la paroi).
    Un arrondi qui part à plat fait dépasser la deuxième couche de 0,7 à 1,8 mm dans le vide : Bambu le signale (« floating
    cantilever ») et la face reste rugueuse. Le départ est donc une facette à 45°, tangente à l'arrondi."""
    c = r * (2.0 - math.sqrt(2.0))
    p.edges("chamfer", [pt], c)
    p.edges("fillet", [V(*pt) + V(*paroi) * c], r)


REC_INS, REC_PAS = [], []          # inserts et passages (repère monde) pour vérifier qu'ils sont en face


def _v3(p):
    return V(p) if isinstance(p, V) else V(*p)


def _u(d):
    d = _v3(d)
    return d * (1.0 / d.Length)


def _plein(p, base, d, r, h, quoi):
    """Contrôle FreeCAD seul : le cylindre (base, d, r, h), dans le repère local de p, doit être plein de matière."""
    c = Part.makeCylinder(r, h, base, d)
    c.Placement = p.F.multiply(c.Placement)
    v = p.shape.common(c).Volume
    if v < 0.97 * c.Volume:
        ALERTES.append("%s : %s en %s, matière %.0f %%" % (p.name, quoi, tuple(round(x, 1) for x in base), 100.0 * v / c.Volume))


E_AF, E_EP, E_T0 = 5.7, 2.6, 3.0   # logement d'écrou M3 (DIN 934 : 5,5 sur plats, 2,4 d'épaisseur, jeu compris), matière devant l'écrou
VIS_STD = [6, 8, 10, 12, 14, 16, 18, 20, 25, 30]
VIS_ISO = (6, 8, 10, 12, 16, 20, 25, 30)


def _boite_uvn(o, ud, vd, nd, u0, u1, v0, v1, n0, n1):
    q = [o + ud * u + vd * v + nd * n for u in (u0, u1) for v in (v0, v1) for n in (n0, n1)]
    lo = V(min(a.x for a in q), min(a.y for a in q), min(a.z for a in q))
    hi = V(max(a.x for a in q), max(a.y for a in q), max(a.z for a in q))
    return Part.makeBox(hi.x - lo.x, hi.y - lo.y, hi.z - lo.z, lo)


def _part_matiere(p, sh):
    """Part de la forme sh (repère local de p) occupée par la matière de p."""
    sh = sh.copy()
    sh.Placement = p.F.multiply(sh.Placement)
    return p.shape.common(sh).Volume / sh.Volume


def _dans_matiere(p, q):
    return p.shape.isInside(p.F.multVec(q), 1e-6, True)


def _profondeur(p, pt, d, maxi):
    """Épaisseur de matière disponible depuis pt selon d (au pas de 0,5 mm), plafonnée à maxi."""
    k = 0.5
    while k <= maxi and _dans_matiere(p, pt + d * k):
        k += 0.5
    return min(maxi, k - 0.5)


def insert_m3(p, pt, d, prof=P_INS, ecrou=True, maxi=9.0):
    """Point de vissage M3 sans insert à chaud, depuis pt (face d'appui de la pièce vissée) selon d :
    - écrou M3 prisonnier glissé dans une fente latérale, à 3 mm sous la face, si la pièce a la place (1,2 mm de matière
      autour de la moitié fermée de la fente) ; la fente débouche dans le vide par le chemin le plus court ;
    - sinon vis taraudée directement dans un avant-trou Ø2,5 (comme sur le SO-ARM101), de maxi mm au plus.
    ecrou=False impose la vis taraudée (pièces du bras maître : une fente déboucherait dans le logement du roulement)."""
    d, pt = _u(d), _v3(pt)
    best = None
    axes = [V(*a) for a in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))] if ecrou else []
    for sd in axes:
        if abs(sd.dot(d)) > 0.5:
            continue
        ad = d.cross(sd)
        ferme = _boite_uvn(pt, sd, ad, d, -(3.1 + 1.2), 0.0, -(E_AF / 2 + 1.2), E_AF / 2 + 1.2, 0.0, E_T0 + E_EP + 0.8)
        appui = _boite_uvn(pt, sd, ad, d, 0.0, 3.1 + 1.2, -(E_AF / 2 + 1.2), E_AF / 2 + 1.2, 0.0, E_T0)
        if _part_matiere(p, ferme) < 0.97 or _part_matiere(p, appui) < 0.97:
            continue
        k = 3.0
        while k <= 20.0:
            if not any(_dans_matiere(p, pt + d * (E_T0 + E_EP / 2) + sd * k + ad * t) for t in (-E_AF / 2, 0.0, E_AF / 2)):
                break
            k += 0.5
        else:
            continue
        if best is None or k < best[0]:
            best = (k, sd, ad)
    if best:
        k, sd, ad = best
        fond = E_T0 + E_EP + max(1.0, _profondeur(p, pt + d * (E_T0 + E_EP), d, 6.0))
        uvn(p, pt, sd, ad, d, -3.1, k + 0.5, -E_AF / 2, E_AF / 2, E_T0, E_T0 + E_EP, op="cut")
        p.cyl(R_PAS, pt - d * 0.1, d, fond + 0.1, op="cut")
        for t, n in ((E_T0 + E_EP, d), (E_T0, d * -1.0)):                      # plafond du logement d'écrou, dessus ou dessous
            bas = bas_de(p)
            if bas is not None and V(*_u(n)).dot(bas) < -0.99:                   # bride ronde : la fente sort de biais, un flanc
                flancs = []                                                      # s'arrête avant l'autre et le plafond n'est plus
                for s in (1, -1):                                                # un pont : ce bout-là remonte à 45°
                    kf = 3.2
                    while kf < k and _dans_matiere(p, pt + d * (E_T0 + E_EP / 2) + sd * kf + ad * (s * (E_AF / 2 + 0.1))):
                        kf += 0.1
                    flancs.append(kf)
                kc = min(flancs)
                if max(flancs) - kc > 0.9:
                    nx = sd.cross(n)
                    p.prism(face(w_poly([(kc - 0.05, -0.05), (k + 0.6, -0.05), (k + 0.6, k + 0.6 - kc)])),
                            pt + d * t - nx * (E_AF / 2), sd, n, E_AF, op="cut")
                    print("   biais    %-40s %s : flancs de %.1f et %.1f mm" % (p.name, tuple(round(x, 1) for x in pt), flancs[0], flancs[1]))
            trou_etage(p, pt + d * t, n, ad, E_AF / 2,
                       lambda dh, c=pt + d * t, n=n: uvn(p, c, sd, ad, n, -3.1, k + 0.5, -E_AF / 2, E_AF / 2, -0.05, dh, op="cut"))
        REC_INS.append((p.name, p.P(pt), p.D(d), "écrou", fond))
        print("   écrou    %-40s %s" % (p.name, tuple(round(x, 1) for x in pt)))
        fix("Écrou M3 (DIN 934), glissé dans sa fente", p.name)
    else:
        fond = _profondeur(p, pt, d, maxi)
        if fond < 5.0:
            ALERTES.append("%s : pas assez de matière pour visser en %s (%.1f mm)" % (p.name, tuple(round(x, 1) for x in pt), fond))
        _plein(p, pt, d, R_PIL + 1.0, fond, "avant-trou taraudé")
        p.cyl(R_PIL, pt - d * 0.1, d, fond + 0.1, op="cut")
        REC_INS.append((p.name, p.P(pt), p.D(d), "taraudé", fond))
        print("   taraudé  %-40s %s  (%.1f mm)" % (p.name, tuple(round(x, 1) for x in pt), fond))


def passage_m3(p, pt, d, long, tete=None, prof_tete=3.4, vis=None, qual=""):
    """Trou de passage M3 depuis la face d'appui de la tête (pt) selon d ; tete = 'CHC' (lamage) ou 'FHC' (fraisure).
    La longueur de la vis est choisie à la fin, d'après l'écrou ou l'avant-trou d'en face ; qual complète la désignation."""
    d, pt = _u(d), _v3(pt)
    if tete == "CHC":
        p.cyl(R_LAM, pt - d * 0.1, d, prof_tete + 0.1, op="cut")
    elif tete == "FHC":
        p.cone(R_FR + 0.1, R_PAS, pt - d * 0.1, d, R_FR + 0.1 - R_PAS, op="cut")
    p.cyl(R_PAS, pt - d * 0.1, d, long + 0.2, op="cut")
    if tete == "CHC":
        c = pt + d * prof_tete
        e = next(V(*a) for a in (X_, Z_, Y_) if abs(V(*a).dot(d)) < 0.5)
        trou_etage(p, c, d, e, 2.85, lambda dh: p.cyl(R_LAM, c - d * 0.05, d, dh + 0.05, op="cut"))
    REC_PAS.append(dict(piece=p.name, pt=p.P(pt), d=p.D(d), long=long, tete=tete or "CHC",
                        siege=prof_tete if tete == "CHC" else 0.0, vis=vis, qual=qual))


def longueurs_vis():
    """Associe chaque passage à l'écrou ou à l'avant-trou d'en face et choisit la longueur de vis normalisée."""
    seuls = []
    pris = set()
    for ps in REC_PAS:
        trouve = None
        for i, (n_i, q_i, d_i, genre, fond) in enumerate(REC_INS):
            t = (q_i - ps["pt"]).dot(ps["d"])
            if i not in pris and n_i != ps["piece"] and ps["d"].dot(d_i) > 0.999 and (q_i - ps["pt"] - ps["d"] * t).Length < 0.05 \
                    and -0.05 <= t <= ps["long"] + 1.5:
                trouve = (i, t, genre, fond)
                break
        if not trouve:
            if ps["vis"]:
                fix(ps["vis"], ps["piece"])
            continue
        i, t, genre, fond = trouve
        pris.add(i)
        serrage = t - ps["siege"]
        lo, hi = (serrage + E_T0 + 2.4 + 0.5, serrage + fond - 0.2) if genre == "écrou" else (serrage + 4.5, serrage + fond - 0.3)
        ok = [l for l in VIS_STD if lo - 1e-6 <= l <= hi + 1e-6]
        ok = [l for l in ok if l in VIS_ISO] or ok                    # longueurs courantes d'abord (ISO 4762)
        if not ok:
            ALERTES.append("%s : aucune longueur de vis normalisée entre %.1f et %.1f mm" % (ps["piece"], lo, hi))
            ok = [max([l for l in VIS_STD if l <= hi] or [VIS_STD[0]])]
        nom_vis = "Vis %s M3 × %d%s" % (ps["tete"], ok[-1], ps["qual"])
        fix(nom_vis, ps["piece"])
        SERRAGE[nom_vis][genre] += 1
    for i, (n_i, q_i, d_i, genre, fond) in enumerate(REC_INS):
        if i not in pris:
            seuls.append("%s en %s (%s)" % (n_i, tuple(round(c, 1) for c in q_i), genre))
    return seuls


def avant_trou(p, pt, d, prof, r=R_PIL, quoi="avant-trou Ø2,5"):
    d, pt = _u(d), _v3(pt)
    _plein(p, pt, d, r + 1.0, prof, quoi)
    p.cyl(r, pt - d * 0.1, d, prof + 0.1, op="cut")


def vis_bois(p, pt, d, long):
    """Trou de vis à bois Ø4 à tête fraisée (fixation sur le plateau MDF de 10 mm posé sur des patins) : la vis la plus
    longue dont la pointe reste 1,5 mm dans le bois (une vis de 20 traversait le plateau sous une bride de 4 à 6 mm)."""
    d, pt = _u(d), _v3(pt)
    p.cone(4.6, 2.25, pt - d * 0.1, d, 2.45, op="cut")
    p.cyl(2.25, pt - d * 0.1, d, long + 0.2, op="cut")
    lv = max(l for l in (10, 12, 16, 20) if l <= long + 8.5)
    fix("Vis à bois Ø4 × %d à tête fraisée (plateau MDF)" % lv, p.name)


def _dans(p, pl):
    """Placement pl (repère monde) exprimé dans le repère local de la pièce p."""
    return p.F.inverse().multiply(pl)


def boite(p, L, x0, x1, y0, y1, z0, z1, op=None):
    """Boîte donnée dans le repère L (lui-même exprimé dans le repère local de p, quarts de tour seulement)."""
    q = [L.multVec(V(x, y, z)) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    return p.box(min(a.x for a in q), max(a.x for a in q), min(a.y for a in q), max(a.y for a in q),
                 min(a.z for a in q), max(a.z for a in q), op=op)


def uvn(p, o, ud, vd, nd, u0, u1, v0, v1, n0, n1, op=None):
    """Boîte donnée dans le repère (o, ud, vd, nd) d'une paroi (directions alignées sur les axes locaux de p)."""
    o, ud, vd, nd = _v3(o), _v3(ud), _v3(vd), _v3(nd)
    q = [o + ud * u + vd * v + nd * n for u in (u0, u1) for v in (v0, v1) for n in (n0, n1)]
    return p.box(min(a.x for a in q), max(a.x for a in q), min(a.y for a in q), max(a.y for a in q),
                 min(a.z for a in q), max(a.z for a in q), op=op)


def oreilles_servo(d=STD):
    """Trous d'oreilles d'un servo (repère du servo) : abscisses, ordonnées et cote du dessous de l'oreille."""
    xc, ze = d["a"] - d["L"] / 2, -d["tip"] + d["ear_z"]
    return [xc - (d["ear_L"] / 2 - 2.6), xc + (d["ear_L"] / 2 - 2.6)], (-5.0, 5.0), ze


def piliers_servo(p, servo_pl, cote, z_mur, d=STD, renfort=0.0):
    """Deux piliers d'appui des oreilles du servo, de l'oreille jusqu'à z_mur (cote dans le repère du servo).
    cote = +1 : piliers du côté de l'arbre de sortie, -1 : du côté du corps du servo. renfort : surépaisseur vers
    l'extérieur du pilier côté arbre, quand une lumière de câble est taillée à son pied."""
    L = _dans(p, servo_pl)
    xs, _, ze = oreilles_servo(d)
    z0 = ze + d["ear_t"] if cote > 0 else ze
    for x in xs:
        boite(p, L, x - 3.5, x + 3.5 + (renfort if x > 0 else 0.0), -8.5, 8.5, min(z0, z_mur), max(z0, z_mur))
        if cote > 0 and d.get("nerv"):                                          # rainure pour la nervure du dessus de l'oreille
            boite(p, L, x - 3.6, x + 3.6, -1.5, 1.5, z0 - 0.1, z0 + d["nerv"] + 0.4, op="cut")


def lumiere_cable(p, servo_pl, x1, y0, y1, z0, z1, toit=None, d=STD):
    """Lumière pour le câble d'un servo MG996R : il sort de la petite face côté arbre (x = a dans le repère du servo),
    entre 1 et 11 mm au-dessus du fond (fond en z = -tip). Prisme taillé de x = a - 0,5 à x1, de section y0..y1 × z0..z1,
    coiffé d'un toit à 45° vers +z (toit="z") ou vers +y (toit="y") pour s'imprimer sans support quand ce côté est
    en haut sur le plateau. La fiche du servo y passe avant la pose (12 × 10 mm au moins)."""
    L = _dans(p, servo_pl)
    ym, zm = (y0 + y1) / 2.0, (z0 + z1) / 2.0
    if toit == "z":
        pts = [(y0, z0), (y1, z0), (y1, z1), (ym, z1 + (y1 - y0) / 2.0), (y0, z1)]
    elif toit == "y":
        pts = [(y0, z0), (y1, z0), (y1 + (z1 - z0) / 2.0, zm), (y1, z1), (y0, z1)]
    else:
        pts = [(y0, z0), (y1, z0), (y1, z1), (y0, z1)]
    xa = d["a"] - 0.5
    p.prism(face(w_poly(pts)), L.multVec(V(xa, 0, 0)), L.Rotation.multVec(V(0, 1, 0)), L.Rotation.multVec(V(0, 0, 1)),
            x1 - xa, op="cut")


def vis_oreilles(p, servo_pl, cote, prof, d=STD, bas=False):
    """4 avant-trous sous les trous d'oreilles du servo (vis autotaraudeuses M3 × 10, avec une rondelle : les trous des
    oreilles du MG996R font 4,5 mm et sont ouverts sur le bord, une tête de vis M3 seule les traverse presque).
    bas=True : 2 vis seulement, dans l'oreille opposée à l'arbre (l'autre est au-dessus du couloir de l'embout de câble)."""
    L = _dans(p, servo_pl)
    xs, ys, ze = oreilles_servo(d)
    xs = xs[:1] if bas else xs
    z0 = ze + d["ear_t"] if cote > 0 else ze
    dz = L.Rotation.multVec(V(0, 0, cote))
    for x in xs:
        for y in ys:
            avant_trou(p, L.multVec(V(x, y, z0)), dz, prof, quoi="avant-trou d'oreille de servo")
    fix("Vis autotaraudeuse M3 × 10 (oreilles de servo)", p.name, 2 * len(xs))
    fix("Rondelle M3 (DIN 125, Ø7) sous les vis d'oreilles de servo", p.name, 2 * len(xs))


# moyeu de servo : rayon extérieur, logement de cannelure, longueur engagée. Le logement est à Ø5,6 : les dents de la cannelure
# (Ø5,7 à 5,95 sur les dents selon les servos) y taillent leur empreinte ; à Ø6,0 le moyeu tournait fou.
R_MOY, R_CAN, L_CAN = 5.5, 2.8, STD["can"] - 0.4
MOYEUX = []                            # contrôle : pièce, matière au-delà du bout d'arbre, vis, lamage


def moyeu_servo(p, servo_pl, r_moy=R_MOY, vis=None, prise=3.0, r_lam=R_LAM):
    """Moyeu de la pièce entraînée, emmanché sur la cannelure 25 dents du servo (repère servo_pl : bout d'arbre à l'origine,
    axe +Z) : moyeu qui descend jusqu'à 0,4 mm du bossage du servo, logement Ø5,6 sur 3,8 mm avec une entrée chanfreinée,
    enfoncé à force, puis une vis CHC M3 traversante vissée dans le taraudage de l'arbre, avec `prise` mm de filet en prise
    (lamage si la pièce est plus épaisse que la vis). vis : longueur imposée, pour noyer la tête quand une paroi est proche."""
    L = _dans(p, servo_pl)
    o, d = L.Base, L.Rotation.multVec(V(0, 0, 1))
    e = next(V(*a) for a in (X_, Y_, Z_) if abs(V(*a).dot(d)) < 0.5)
    p.cyl(r_moy, o - d * L_CAN, d, L_CAN + 1.0)
    t = 0.0                                         # matière au-delà du bout d'arbre (hors alésage déjà percé)
    while t < 30.0 and _dans_matiere(p, o + d * (t + 0.25) + e * 2.4):
        t += 0.25
    h = 0.125
    while h > 0.004:                                # au centième : un pas de 0,25 laissait une pellicule de 0,1 mm au fond du lamage
        t += h if _dans_matiere(p, o + d * (t + h) + e * 2.4) else 0.0
        h /= 2.0
    p.cyl(R_CAN, o - d * (L_CAN + 0.1), d, L_CAN + 0.1, op="cut")
    p.cone(R_CAN + 0.45, R_CAN, o - d * (L_CAN + 0.1), d, 0.9, op="cut")            # entrée chanfreinée : guide la cannelure
    p.cyl(R_PAS, o - d * 0.1, d, t + 0.2, op="cut")
    lv = vis or max([l for l in (6, 8, 10, 12, 16) if l - prise <= t + 1e-6] or [6])
    lam = t - (lv - prise)
    if lam > 0.25:
        p.cyl(r_lam, o + d * (t - lam), d, lam + 0.1, op="cut")
    MOYEUX.append(dict(piece=p.name, matiere=round(t, 2), vis=lv, lamage=round(max(lam, 0.0), 2),
                       en_prise=round(prise if lam > -1e-6 else lv - t, 2)))
    print("   moyeu    %-40s matière %.1f mm, vis M3 × %d, lamage %.1f" % (p.name, t, lv, max(lam, 0.0)))
    fix("Vis CHC M3 × %d (moyeu de servo, vissée dans l'arbre cannelé)" % lv, p.name)


def berceau(p, o, ud, vd, nd, L, W):
    """Logement d'un module sans trous de fixation (régulateur, carte MOSFET) sur la paroi (o, ud, vd), normale nd :
    deux butées en bout et deux passants de collier de serrage de 2,5 mm de part et d'autre du module."""
    for u0, u1 in ((-2.5, -0.3), (L + 0.3, L + 2.5)):
        uvn(p, o, ud, vd, nd, u0, u1, 2.0, W - 2.0, -0.6, 4.0)
    for v0, v1 in ((-5.0, -0.4), (W + 0.4, W + 5.0)):
        uvn(p, o, ud, vd, nd, L / 2 - 4.0, L / 2 + 4.0, v0, v1, -0.6, 4.5)
        uvn(p, o, ud, vd, nd, L / 2 - 1.75, L / 2 + 1.75, v0 - 0.1, v1 + 0.1, 0.0, 2.0, op="cut")
    fix("Collier de serrage 2,5 mm (modules d'alimentation, câbles)", p.name)


# Modules du commerce, cotes des fiches des articles choisis le 23/12/2026 (feuille « Achats ») : longueur, largeur, hauteur
UBEC4, UBEC6 = (35.0, 20.0, 5.8), (39.0, 21.0, 6.0)       # régulateurs YSIDO « 4A » et « 6A » (cavalier 5 / 6 / 7,4 V)
LEVIER = (29.5, 18.2, 8.0)                                 # connecteur à leviers 5 voies KV415
RELAIS = (72.0, 40.0, 22.0)                                # module relais 30 A, bobine 12 V
ULN = (35.0, 32.0, 11.0)                                   # driver ULN2003 du 28BYJ-48
J_RAIL, E_RAIL, E_MIL, J_BOUT, E_BOUT = 0.4, 2.0, 2.4, 0.5, 1.5


def logement(p, o, ud, vd, nd, dims, colliers=None, n=1, lev=2.0, appui=4.0):
    """Logement d'un module sans trou de fixation, sans jeu une fois son collier serré (o : coin du module sur la paroi) :
    - deux appuis en travers, aux bouts : le collier passe dessous, le module ne peut donc pas basculer dessus (l'ancien berceau
      posait le module à même la paroi, par-dessus le collier) ;
    - des rails à 0,4 mm, avec des nervures de 0,4 mm que le module écrase en entrant ; le collier serre aussi les rails contre lui ;
    - deux butées basses en bout, 1,2 mm au-dessus des appuis : les fils et le cavalier sortent par-dessus, sur toute la largeur.
    n : nombre de modules côte à côte selon vd, sous les mêmes colliers ; appui et lev : largeur et hauteur des appuis (circuits
    nus : soudures à passer). Renvoie l'origine de chaque module posé."""
    L, W, H = dims
    cs = colliers if colliers is not None else (L / 2,)
    h, pas, vf = lev + min(H - 0.8, 4.5), W + 2 * J_RAIL + E_MIL, n * W + (n - 1) * (2 * J_RAIL + E_MIL)
    ua, ub, va, vb = -J_BOUT - E_BOUT, L + J_BOUT + E_BOUT, -J_RAIL - E_RAIL, vf + J_RAIL + E_RAIL
    for u0, u1 in ((ua, appui), (L - appui, ub)):
        uvn(p, o, ud, vd, nd, u0, u1, va, vb, -0.6, lev)
    rails = [(va, -J_RAIL)] + [(k * pas - J_RAIL - E_MIL, k * pas - J_RAIL) for k in range(1, n)] + [(vf + J_RAIL, vb)]
    for v0, v1 in rails:
        uvn(p, o, ud, vd, nd, ua, ub, v0, v1, -0.6, h)
    for u0, u1 in ((ua, -J_BOUT), (L + J_BOUT, ub)):
        uvn(p, o, ud, vd, nd, u0, u1, va, vb, -0.6, lev + 1.2)
    for k in range(n):
        for u in (7.0, L - 7.0):
            uvn(p, o, ud, vd, nd, u - 0.4, u + 0.4, k * pas - J_RAIL - 0.1, k * pas, -0.6, h)
            uvn(p, o, ud, vd, nd, u - 0.4, u + 0.4, k * pas + W, k * pas + W + J_RAIL + 0.1, -0.6, h)
    for v0, v1 in rails:
        for u in cs:
            uvn(p, o, ud, vd, nd, u - 1.9, u + 1.9, v0 - 0.1, v1 + 0.1, 0.0, lev, op="cut")
    fix("Collier de serrage 2,5 mm (modules d'alimentation, câbles)", p.name, len(cs))
    return [_v3(o) + _v3(vd) * (k * pas) + _v3(nd) * lev for k in range(n)]


def logement_leviers(p, o, ud, vd, nd, lev=2.0):
    """Connecteur à leviers 5 voies : entrées des fils en v = 0 (ud le long des entrées). Les leviers se couchent vers les entrées ;
    le collier passe donc à l'arrière, entre deux appuis. Une lèvre de 1,5 mm devant retient le bornier quand on tire sur un fil."""
    L, W, H = LEVIER
    h = lev + 4.5
    uvn(p, o, ud, vd, nd, -2.4, L + 2.4, -2.3, 10.9, -0.6, lev)
    uvn(p, o, ud, vd, nd, -2.4, L + 2.4, 16.3, W + 2.0, -0.6, lev)
    uvn(p, o, ud, vd, nd, -2.4, L + 2.4, -2.3, -0.3, -0.6, lev + 1.5)
    uvn(p, o, ud, vd, nd, -2.4, L + 2.4, W + 0.3, W + 2.0, -0.6, h)
    for u0, u1, n0, n1 in ((-2.4, -0.4, -0.5, 0.0), (L + 0.4, L + 2.4, L, L + 0.5)):
        uvn(p, o, ud, vd, nd, u0, u1, 3.0, W + 2.0, -0.6, h)
        uvn(p, o, ud, vd, nd, n0, n1, 7.0, 7.8, -0.6, h)
        uvn(p, o, ud, vd, nd, u0 - 0.1, u1 + 0.1, 11.7, 15.5, 0.0, lev, op="cut")
    fix("Collier de serrage 2,5 mm (modules d'alimentation, câbles)", p.name)
    return _v3(o) + _v3(nd) * lev


def plots_carte(p, c, ud, vd, nd, nu, nv, h=5.0, maxi=7.0):
    """4 plots pour une carte à pastilles de nu × nv trous au pas de 2,54 (c : centre de la carte, sur la paroi) : vis M3 dans les
    trous de la 2e rangée, repercés à 3,2. Renvoie les axes des plots, sur la face d'appui de la carte."""
    c, ud, vd, nd = _v3(c), _v3(ud), _v3(vd), _v3(nd)
    pts = [c + ud * (su * (nu - 3) * 1.27) + vd * (sv * (nv - 3) * 1.27) + nd * h for su in (-1, 1) for sv in (-1, 1)]
    for q in pts:
        p.cyl(3.25, q - nd * (h + 0.6), nd, h + 0.6)
        insert_m3(p, q, nd * -1.0, ecrou=False, maxi=maxi)
    fix("Vis CHC M3 × 8 (carte à pastilles, taraudée dans le plot)", p.name, 4)
    return pts


def carte_pastilles(nom, frame, ref, masse, c, ud, vd, nd, nu, nv, blocs, h=5.0):
    """Carte à pastilles posée sur ses plots ; blocs (u0, u1, v0, v1, hauteur) : encombrement des composants et des fiches."""
    c, ud, vd, nd = _v3(c), _v3(ud), _v3(vd), _v3(nd)
    m = P(nom, frame, "pcbv", "COM", ref, masse)
    a, b = nu * 1.27, nv * 1.27
    uvn(m, c, ud, vd, nd, -a, a, -b, b, h, h + 1.6)
    for u0, u1, v0, v1, z in blocs:
        uvn(m, c, ud, vd, nd, u0, u1, v0, v1, h + 1.5, h + 1.6 + z)
    for su in (-1, 1):
        for sv in (-1, 1):
            m.cyl(1.6, c + ud * (su * (nu - 3) * 1.27) + vd * (sv * (nv - 3) * 1.27) + nd * (h - 0.1), nd, 1.8, op="cut")
    return m


def passant(p, c, ud, vd, nd):
    """Passant de collier de serrage (arrêt de traction d'un faisceau) centré en c sur la paroi : le faisceau suit ud."""
    uvn(p, c, ud, vd, nd, -4.0, 4.0, -4.6, 4.6, -0.6, 4.5)
    uvn(p, c, ud, vd, nd, -1.75, 1.75, -4.7, 4.7, 0.0, 2.0, op="cut")
    fix("Collier de serrage 2,5 mm (modules d'alimentation, câbles)", p.name)


def module(nom, frame, ref, mass, o, ud, vd, nd, blocs):
    """Module électronique du commerce posé dans son berceau : blocs (u0, u1, v0, v1, n0, n1) dans le repère de la paroi."""
    m = P(nom, frame, "pcbv", "COM", ref, mass)
    for b in blocs:
        uvn(m, o, ud, vd, nd, *b)
    return m


# ================================================================== 01 plateau, embase et axe J1
Z_S1 = 30.5 + H_OR                               # bout d'arbre du servo J1, posé sur les piliers (z = 30,5) du fond imprimé
SERVO_J1 = fr((40, 0, Z_S1), (0, -1, 0), (1, 0, 0), (0, 0, 1))
Z_6812 = 55.8                                    # dessous du roulement J1 : la bague intérieure porte sur la cale de 1,2 mm de la tourelle
X_MEGA, Z_MEGA = -63.0, 5.0                      # Mega debout contre la paroi -X du capot : dos du circuit, bas de la carte
# Trous Ø3,2 de la carte (mm, coin des prises en bas à gauche), relevés sur la vue de dessus de la fiche Arduino A000067. Les deux trous du
# haut sont à 2,1 mm d'un connecteur et à 3,3 mm de soudures : pas la place d'une tête de vis M3 ni d'une entretoise de 8 mm (défaut
# trouvé le 24/12, capot pas encore imprimé). Ils reçoivent un picot ; trois vis tiennent la carte par les trous dégagés.
MEGA_VIS = [(13.97, 2.54), (96.52, 2.54), (66.04, 35.56)]
MEGA_PICOTS = [(15.24, 50.8), (90.17, 50.8)]
MEGA_TROUS = MEGA_VIS + MEGA_PICOTS + [(66.04, 7.62)]
R_PICOT, R_APPUI = 1.4, 2.2                       # picot dans un trou de carte Ø3,0 à 3,2 ; appui qui évite les soudures voisines
mega_yz = lambda u, v: (-50.8 + u, Z_MEGA + v)
UBEC_J1 = ((-23, 41, 3),)                        # ancien berceau du fond 1.1 (imprimé) : trop étroit pour un régulateur de 20 mm, ne sert plus
Y_PLAT = 60.6                                    # face avant de la platine d'alimentation 1.5 (dos à y = 63, contre 4 bossages du capot)
PLAT_VIS = [(-49.6, 13.0), (-49.6, 51.4), (26.35, 11.9), (26.35, 53.0)]      # vis de la platine (x, z)
Z_TUBE = 30.0                                    # bas de l'arbre creux 2.1, scié à 24 mm du bout
Z_GUIDE = 28.0                                   # dessus du guide central 1.6, 2 mm sous l'arbre creux


# Câbles posés sur la table, chacun à sa place : (nom, largeur, hauteur, points du trajet, colliers). Un collier passe dans deux trous
# Ø4,2 du plateau, de part et d'autre du câble ; (i, f) : segment i du trajet, à la fraction f. Dessinés dans la CAO pour que tous les
# contrôles de mouvement les prennent en compte. Rien ne croise rien, sauf au bord de l'embase où tout sort par la même ouverture.
TABLE = [
    ("pupitre", 22.0, 5.0, [(40, -104), (62, -128), (203, -201), (229, -233), (257, -300), (260, -358)], [(1, 0.12), (1, 0.62), (3, 0.45), (4, 0.6)],
     "Nappe 16 et 3 fils 20 AWG de l'embase au pupitre, 5 fils du moteur"),
    ("convoyeur", 14.0, 4.0, [(-21, -102.5), (-92, -97), (-102, -84), (-102, 92), (-58, 152), (-16, 184)], [(0, 0.55), (2, 0.2), (2, 0.8), (3, 0.6)],
     "Nappe 10 du lecteur RFID et du capteur infrarouge, 5 fils du moteur"),
    ("bras maître", 22.0, 3.0, [(4, -116), (-40, -141), (-200, -222), (-290, -231), (-334, -246)], [(1, 0.2), (1, 0.8), (3, 0.5)],
     "Nappe 16 de l'embase au bras maître et à l'écran tactile, fendue juste avant : 10 fils et 6 fils"),
    ("capteurs du bras maître", 14.0, 3.0, [(-349, -265), (-351, -296)], [], "10 fils de la nappe 16 : capteurs et bouton du bras maître"),
    ("écran tactile", 8.5, 3.0, [(-353, -243), (-366, -262), (-368, -300), (-381, -340), (-381, -366)], [(2, 0.5)],
     "6 fils de la nappe 16 : alimentation 7,4 V et liaison série de l'écran tactile"),
    ("capteur Hall 1", 5.0, 3.0, [(270.4, -186.2), (252.4, -215.4), (244, -225)], [(1, 0.5)], "3 fils du capteur Hall, de la potence 1 à la nappe du pupitre"),
    ("capteur Hall 2", 5.0, 3.0, [(166, -285), (208, -262), (218, -249)], [(0, 0.6)], "3 fils du capteur Hall, de la potence 2 à la nappe du pupitre"),
    ("capteur Hall 3", 5.0, 3.0, [(30.8, -329), (-14, -333), (-21, -300), (-17, -260), (14, -180), (28, -118)], [(1, 0.5), (3, 0.7)],
     "3 fils du capteur Hall, de la potence 3 à l'embase"),
    ("alimentation", 6.0, 4.0, [(-180, 349.5), (150, 345), (345, 262), (345, -335), (331, -366)], [(0, 0.3), (0, 0.8), (2, 0.15), (2, 0.5), (2, 0.9)],
     "2 fils 20 AWG du bloc 12 V au pupitre, fusible 5 A près du bloc"),
]
BLOC_12V = (-446.0, -247.0, 290.0, 388.0)              # emprise du bloc secteur prêté : à l'arrière gauche, hors de portée du robot (J1 s'arrête à 85°)


def ruban(pts, r):
    """Contour d'un câble plat de demi-largeur r le long d'une ligne brisée : un seul polygone (onglets aux coudes, bouts prolongés de r)."""
    q = [V(x, y, 0) for x, y in pts]
    d = [(b - a).normalize() for a, b in zip(q[:-1], q[1:])]
    q[0], q[-1] = q[0] - d[0] * r * 0.95, q[-1] + d[-1] * r * 0.95
    g, h = [], []
    for i, p in enumerate(q):
        u, v = d[max(i - 1, 0)], d[min(i, len(d) - 1)]
        n = V(-(u + v).y, (u + v).x, 0).normalize()
        n = n * (r / n.dot(V(-u.y, u.x, 0)))
        g.append((p + n)[:2]); h.append((p - n)[:2])
    return w_poly([tuple(p) for p in g + h[::-1]])


def cables_table(plateau):
    out = []
    for nom, larg, haut, pts, colliers, ref in TABLE:
        c = P("Câbles de table - " + nom, T(), "gris", "COM", ref, 15.0)
        c.prism_xy(face(ruban(pts, larg / 2)), 0.05, haut)
        for i, f_ in colliers:
            (xa, ya), (xb, yb) = pts[i], pts[i + 1]
            l = math.hypot(xb - xa, yb - ya)
            for s_ in (-1, 1):
                plateau.cyl(2.1, (xa + f_ * (xb - xa) - s_ * (yb - ya) / l * (larg / 2 + 3.0), ya + f_ * (yb - ya) + s_ * (xb - xa) / l * (larg / 2 + 3.0), -10.1),
                            Z_, 10.2, op="cut")
            fix("Collier de serrage 2,5 mm (modules d'alimentation, câbles)", plateau.name)
        out.append(c)
    x0, x1, y0, y1 = BLOC_12V
    out.append(P("Alimentation 12 V 10 A", T(), "acier", "COM", "Bloc secteur 12 V 10 A (prêté ; cotes courantes 199 × 98 × 42, à mesurer)", 600.0)
               .box(x0, x1, y0, y1, 0.05, 42))
    fu = P("Porte-fusible 5 A", T(), "noir", "COM", "Porte-fusible en ligne étanche avec fusible à lame de 5 A, sur le + à la sortie du bloc secteur", 10.0)
    fu.box(-230, -184, 336.5, 362.5, 0.05, 18)              # modèle étanche pour fusible à lame standard (19 mm de large), capuchon fermé
    fu.box(x1 + 0.1, -229, 346.5, 352.5, 0.05, 4)
    out.append(fu)
    for s_ in (-1, 1):
        plateau.cyl(2.1, (-207, 349.5 + s_ * 16.5, -10.1), Z_, 10.2, op="cut")
    fix("Collier de serrage 2,5 mm (modules d'alimentation, câbles)", plateau.name)
    return out


def calage_alimentation():
    """Quatre coins imprimés, poussés contre le bloc secteur puis vissés : il est tenu sans jeu quelles que soient ses cotes exactes."""
    x0, x1, y0, y1 = BLOC_12V
    out = []
    for i, (x, sx, y, sy) in enumerate(((x0, -1, y0, -1), (x1, 1, y0, -1), (x0, -1, y1, 1), (x1, 1, y1, 1)), 1):
        c = P("Coin de calage de l'alimentation %d" % i, T(x, y, 0), "coque", "PLA", "10.16 Coin de calage de l'alimentation")
        b = lambda u0, u1, v0, v1, z: c.box(min(sx * u0, sx * u1), max(sx * u0, sx * u1), min(sy * v0, sy * v1), max(sy * v0, sy * v1), 0, z)
        b(0, 14, -24, 14, 4)
        b(-24, 0.5, 0, 14, 4)
        b(0, 3, -24, 3, 16)
        b(-24, 0.5, 0, 3, 16)
        vis_bois(c, (sx * 8.5, sy * 8.5, 4), (0, 0, -1), 4)
        out.append(c)
    return out


def lot_embase():
    out = []
    pl = P("Plateau support", T(), "plateau", "MDF", "Plateau MDF 10 laqué anthracite")
    pl.prism_xy(face(w_rect(-470, 400, -480, 410, 14)), -10, 10)
    out.append(pl)
    out += cables_table(pl)
    for i, (x, y) in enumerate([(-440, -450), (370, -450), (-440, 380), (370, 380)]):
        out.append(P("Patin %d" % (i + 1), T(), "courroie", "TPU", "1.9 Patin antidérapant Ø20 (TPU 95A)").cyl(10, (x, y, -14), Z_, 4))
    CORNERS = [(-60, -60), (60, -60), (-60, 60), (60, 60)]
    f = P("Embase - fond", T(), "socle", "PETG", "1.1 Fond d'embase à bride (vissé sur le plateau)")
    f.prism_xy(face(w_rect(-85, 85, -85, 85, 20)), 0, 3)
    f.prism_xy(face(w_rect(-85, 85, -85, 85, 20), [w_rect(-70.4, 70.4, -70.4, 70.4, 16.4)]), 3, 3)   # bride autour du capot
    # Pièce imprimée le 11/12/2026, retouchée à la main : le servo descend entre deux piliers et l'embout de son câble dépasse
    # de 6,5 mm du boîtier. Une fente de 5 mm, ouverte en haut, est taillée entre les deux trous de vis du pilier côté arbre.
    piliers_servo(f, SERVO_J1, -1, 3.0 - Z_S1 - 0.5)                         # servo J1 debout sur deux piliers
    vis_oreilles(f, SERVO_J1, -1, 10.0)
    boite(f, _dans(f, SERVO_J1), 10.5, 18.7, -2.5, 2.5, 5.0 - Z_S1, 30.6 - Z_S1, op="cut")
    berceau(f, UBEC_J1[0], X_, Y_, Z_, 36, 19)                                # imprimé, ne sert plus (voir la platine 1.5)
    passant(f, (22, -56, 3), Y_, X_, Z_)                                      # arrêt de traction des câbles sortants
    for x, y in CORNERS:
        passage_m3(f, (x, y, 0), Z_, 3, tete="FHC", vis="Vis FHC M3 × 8")       # capot vissé par en dessous
    for x, y in [(-72, -72), (72, -72), (-72, 72), (72, 72)]:
        vis_bois(f, (x, y, 6), (0, 0, -1), 6)                                 # bride vissée sur le plateau
    out.append(f)
    e = P("Embase - capot", T(), "socle", "PETG", "1.2 Capot d'embase")
    e.prism_xy(face(w_rect(-70, 70, -70, 70, 16)), 3, 61)
    arrondi_pose(e, (0, -70, 64), 8.0, (0, 0, -1))
    e.shell([(0, 0, 3)], 3.0)
    e.cyl(46, (0, 0, 54.5), Z_, 6.6)                           # couronne porte-roulement sous le dessus
    e.cyl(R_B6812, (0, 0, Z_6812), Z_, 8.4, op="cut")          # logement du 6812 (dépasse de 1,8 mm sous le plateau)
    e.cyl(34, (0, 0, 50), Z_, 6.1, op="cut")                   # passage de la collerette de tourelle
    # 4 vis radiales tiennent la bague extérieure quand le bras penche (elle serait soulevée de 15 à 27 N), avec un point de colle
    for a in (45, 135, 225, 315):
        c_, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
        avant_trou(e, (46.0 * c_, 46.0 * s_, 58.0), (-c_, -s_, 0), 7.0)
    fix("Vis CHC M3 × 8 (maintien radial du 6812, serrée au contact)", "Embase - capot", 4)
    for x, y in CORNERS:                                       # coins pleins portés par deux goussets à 45° (dessus sur le plateau)
        sx, sy = math.copysign(1, x), math.copysign(1, y)
        e.prism_xy(face_common(w_circle(54 * sx, 54 * sy, 15), w_rect(53.5 * sx, 69.5 * sx, 53.5 * sy, 69.5 * sy)), 3, 8)
        gous = [(67.5, 10.8), (53.5, 10.8), (53.5, 11.0), (67.5, 25.0)]
        e.prism_xz(face(w_poly([(u * sx, z) for u, z in gous])), min(53.5 * sy, 60 * sy), 6.5)
        e.prism_yz(face(w_poly([(u * sy, z) for u, z in gous])), min(53.5 * sx, 60 * sx), 6.5)
        insert_m3(e, (x, y, 3), Z_)
    # la prise jack de la Mega dépasse de 3,2 mm (fiche A000067) : dégagement à 45° dans le coin, qui la touchait de 0,5 mm
    e.prism_yz(face(w_poly([(-53.4, 19.0), (-55.0, 17.4), (-55.0, 7.0), (-53.4, 5.4)])), -62.6, 14.0, op="cut")
    for s_ in (-1, 1):                                         # deux poteaux sous la couronne : ils portent le guide central 1.6
        e.cyl(4.5, (0, 40.0 * s_, Z_GUIDE), Z_, 54.6 - Z_GUIDE)
        insert_m3(e, (0, 40.0 * s_, Z_GUIDE), Z_, ecrou=False, maxi=9.0)
    e.box(-47.0, -44.2, -14.0, 14.0, 54.4, 61.0, op="cut")     # méplat : soudures de la carte d'extension à 2,6 mm de la couronne
    # voyant : barrette de 8 LED du commerce (57 × 10,5 mm), collée affleurante sur une portée de 1,5 mm ; ses fils, soudés au dos
    # du bout, passent par une fenêtre. Bords tournés vers le bas de la pièce à 45° : la pièce s'imprime dessus sur le plateau.
    e.prism_xz(face(w_poly([(67.1, 49.1), (65.2, 47.2), (65.2, 31.6), (67.1, 29.7)])), -31.0, 62.0)
    e.prism_xz(face(w_poly([(66.7, 44.5), (70.1, 44.5), (70.1, 30.1), (66.7, 33.5)])), -28.9, 57.8, op="cut")
    e.prism_yz(face(w_poly([(20.9, 44.4), (28.5, 44.4), (28.5, 37.2), (25.7, 34.4), (23.7, 34.4), (20.9, 37.2)])), 65.0, 2.0, op="cut")
    for x, z in PLAT_VIS:                                      # 4 bossages de 4 mm pour la platine d'alimentation, sur la paroi +Y
        e.cyl(4, (x, 63.0, z), Y_, 4.5)
        h_ = min(z + 8.0, 61.2)
        e.prism_yz(face(w_poly([(67.5, z), (63.6, z), (63.6, z + 3.6)]
                               + ([(63.6 + (h_ - z - 3.6) * 3.9 / 4.4, h_)] if h_ < z + 8.0 else []) + [(67.5, h_)])), x - 3.0, 6.0)
        insert_m3(e, (x, 63.0, z), Y_, ecrou=False, maxi=6.0)
    for u, v in MEGA_VIS + MEGA_PICOTS:                        # 3 entretoises et 2 appuis à picot de 4 mm pour la Mega, sur la paroi arrière
        y, z = mega_yz(u, v)
        r_, b_ = (3.6, 3.0) if (u, v) in MEGA_VIS else (R_APPUI, 1.9)
        e.cyl(r_, (-67.5, y, z), X_, 67.5 + X_MEGA)
        h_ = min(z + 8.0, 61.2)                                # gousset à 45°, arrêté dans le dessus : plus haut, il perçait l'arrondi
        e.prism_xz(face(w_poly([(-67.5, z), (X_MEGA - 0.6, z), (X_MEGA - 0.6, z + 3.6)]
                               + ([(X_MEGA - 0.6 - (h_ - z - 3.6) * 3.9 / 4.4, h_)] if h_ < z + 8.0 else []) + [(-67.5, h_)])), y - b_, 2 * b_)
        if (u, v) in MEGA_VIS:
            insert_m3(e, (X_MEGA, y, z), (-1, 0, 0), 5.5)
        else:
            e.cyl(R_PICOT, (X_MEGA - 0.5, y, z), X_, 1.9)
    e.prism_xz(face(w_poly([(-63.5, 50.5), (-48.5, 50.5), (-48.5, 38.0), (-51.5, 35.0), (-60.5, 35.0), (-63.5, 38.0)])), -71, 11,
               op="cut")                                       # passage de la prise USB de la Mega (paroi -Y)
    e.box(8.0, 36.0, -71.0, -66.0, 2.9, 13.0, op="cut")        # sortie des câbles vers la cellule, le bras maître et le pupitre (face -Y)
    out.append(e)
    vo = P("Embase - voyant d'état", T(), "noir", "COM", "Barrette de 8 LED WS2812 (57 × 10,5 mm), collée", 4.0)
    vo.box(66.7, 68.3, -28.5, 28.5, 33.8, 44.3)
    vo.box(68.2, 69.9, -27.0, 27.0, 36.6, 41.6)
    out.append(vo)
    # 1.5 platine d'alimentation, imprimée à plat : régulateurs du servo J1 (6 V, dessous) et de la Mega (7,4 V, dessus) sous deux
    # colliers communs, borniers à leviers de la masse et du 12 V de puissance. L'interrupteur et la prise 12 V de la façade ont
    # disparu : la prise ne supportait que 0,5 A ; le 12 V arrive du pupitre par la sortie de câbles.
    pa = P("Embase - platine d'alimentation", T(), "gris", "PLA", "1.5 Platine d'alimentation (2 régulateurs, 2 borniers à leviers)")
    pa.prism_xz(face(w_rect(-53.3, 53.0, 8.2, 56.2, 3.0)), Y_PLAT, 2.4)
    mur = lambda x, z: V(x, Y_PLAT, z)
    ny = (0, -1, 0)
    o1, o2 = logement(pa, mur(-44.3, 10.6), X_, Z_, ny, UBEC4, colliers=(9.5, 25.5), n=2)
    gnd = logement_leviers(pa, mur(7.0, 18.2), Z_, X_, ny)                        # fils par la gauche
    pui = logement_leviers(pa, mur(45.7, 18.2), Z_, (-1, 0, 0), ny)               # fils par la droite
    for x, z in PLAT_VIS:
        passage_m3(pa, (x, Y_PLAT, z), Y_, 2.4)
    for x0, x1, z0 in ((48.0, 49.6, 12.6), (51.8, 53.1, 12.6), (-4.9, -3.3, 47.0), (2.2, 3.8, 47.0)):   # arrêts de traction des fils
        pa.box(x0, x1, Y_PLAT - 0.1, Y_PLAT + 2.5, z0, z0 + 3.4, op="cut")
    fix("Collier de serrage 2,5 mm (modules d'alimentation, câbles)", pa.name, 2)
    out.append(pa)
    for nm, ref, o_ in (("Régulateur J1 (UBEC 4A, 6 V)", "Régulateur UBEC 4A, cavalier sur 6,0 V (servo J1, moteur du convoyeur)", o1),
                        ("Régulateur Mega (UBEC 4A, 7,4 V)", "Régulateur UBEC 4A, cavalier sur 7,4 V (abaisseur de la Mega)", o2)):
        out.append(module(nm, T(), ref, 14.0, o_, X_, Z_, ny, [(0, UBEC4[0], 0, UBEC4[1], 0, UBEC4[2])]))
    for nm, o_, v_ in (("Bornier à leviers - masse", gnd, X_), ("Bornier à leviers - 12 V puissance", pui, (-1, 0, 0))):
        out.append(module(nm, T(), "Connecteur à leviers 5 voies (KV415)", 4.0, o_, Z_, v_, ny, [(0, LEVIER[0], 0, LEVIER[1], 0, LEVIER[2])]))
    # 1.6 guide central, vissé par en dessous sous la couronne du capot : il tient le faisceau du bras dans l'axe de J1, juste sous
    # l'arbre creux, où il se tord de ±85° sans frotter sur rien. Il est porté par le capot et non par le fond : capot retourné,
    # tout le câblage reste à portée de main jusqu'à la fermeture. Le faisceau entre par le côté : pas de fiche à faire passer.
    gc = P("Embase - guide central", T(), "gris", "PLA", "1.6 Guide central du faisceau J1 (2 vis dans le capot)")
    gc.prism_xy(face_union(w_link((0, -40.0), 5.5, (0, 40.0), 5.5), w_rect(-6.0, 9.6, -11.0, 11.0, 2.0)), Z_GUIDE - 4.0, 4.0)
    gc.cyl(3.9, (0, 0, Z_GUIDE - 4.1), Z_, 4.2, op="cut")
    gc.box(-12.0, 0.0, -3.9, 3.9, Z_GUIDE - 4.1, Z_GUIDE + 0.1, op="cut")
    gc.box(3.4, 6.6, -7.0, 7.0, 10.0, Z_GUIDE - 3.9)                                # dossier : deux colliers y serrent le faisceau
    gc.prism_xz(face(w_poly([(6.5, Z_GUIDE - 3.9), (9.6, Z_GUIDE - 3.9), (6.5, 12.0)])), -2.0, 4.0)
    for z0 in (12.0, 18.5):
        for sy in (-1, 1):
            gc.box(3.3, 6.7, sy * 4.0, sy * 5.6, z0, z0 + 3.4, op="cut")
    for s_ in (-1, 1):
        passage_m3(gc, (0, 40.0 * s_, Z_GUIDE - 4.0), Z_, 4.0)
    fix("Collier de serrage 2,5 mm (modules d'alimentation, câbles)", gc.name, 2)
    out.append(gc)
    out.append(bearing("Roulement J1 (6812)", T(), 39.0, 30.0, 10.0, "Roulement 6812-2RS (60x78x10)", (0, 0, Z_6812), Z_))
    out.append(mg996r("Servo J1 (MG996R)", SERVO_J1, pf=4.6))                 # embout affiné au cutter pour passer dans la fente
    g = P("Pignon J1 (40 dents)", T(), "gris", "PETG", "1.3 Pignon de servo J1 m1 40 dents")
    # dents épaissies : la couronne imprimée le 11/12 a des dents de 1,11 mm au lieu de 1,57 (2,75° de jeu avec un pignon normal) ;
    # tête de vis noyée : elle toucherait la couronne porte-roulement du capot ; 0,7 mm sous la bague d'arrêt
    g.prism_xy(face(denture(40, 1.0, 40, 0, phase=math.pi / 40, jeu=-0.0078), [w_circle(40, 0, R_PAS)]), 47.6, 5.2)
    moyeu_servo(g, SERVO_J1, vis=6)
    out.append(g)
    m = P("Arduino Mega 2560", T(), "pcb", "COM", "Arduino Mega 2560 (prêtée par l'IUT), 3 vis M3 × 8 et 2 picots", 37.0)
    m.box(X_MEGA, X_MEGA + 1.6, -50.8, 50.8, Z_MEGA, Z_MEGA + 53.3)
    for u, v in MEGA_TROUS:
        y, z = mega_yz(u, v)
        m.cyl(1.6, (X_MEGA - 0.1, y, z), X_, 1.8, op="cut")
    fix("Vis CHC M3 × 8 (carte Mega, taraudée dans l'entretoise)", "Arduino Mega 2560", 3)
    xf = X_MEGA + 1.6                                          # prise USB-B, jack, connecteurs femelles (côté composants)
    for u0, u1, v0, v1, hh in [(-6.3, 10.2, 32.0, 44.0, 10.9), (-3.2, 11.1, 2.9, 11.9, 11.0), (17.35, 88.0, 49.65, 52.3, 8.5),
                               (26.5, 93.0, 1.4, 4.0, 8.5), (92.9, 98.1, 5.9, 52.4, 8.5)]:
        y0, z0 = mega_yz(u0, v0)
        y1, z1 = mega_yz(u1, v1)
        m.box(xf, xf + hh, y0, y1, z0, z1)
    out.append(m)
    # carte d'extension : circuit nu au format de la Mega sur barrettes mâles, connecteurs soudés dessus (encombrement fiches comprises).
    # Elle ne peut pas s'enficher sur la Mega déjà vissée : il lui faut 6 mm de recul et la couronne du 6812 l'arrête à 5 (trouvé le 24/12).
    # Les deux cartes entrent donc ensemble, inclinées, et les 3 vis de la Mega passent par 3 trous Ø6,5 percés dans la carte d'extension.
    xs = xf + 8.5 + 2.54
    ce = P("Carte d'extension de la Mega", T(), "pcbv", "COM", "Carte d'extension à souder pour Mega (102 × 53,3 mm), barrettes et connecteurs", 45.0)
    ce.box(xs, xs + 1.6, -50.8, 50.8, Z_MEGA, Z_MEGA + 53.3)
    for y0, y1, z0, z1, hh in ((-46.0, -18.0, 11.5, 20.5, 18.0), (-46.0, -18.0, 24.5, 33.5, 18.0), (-46.0, -18.0, 37.5, 46.5, 18.0),   # 3 embases 2 × 8 des nappes
                               (12.0, 25.0, 9.0, 35.0, 14.0), (-13.0, 9.0, 30.0, 50.0, 12.0), (32.0, 42.0, 12.0, 45.0, 12.0)):      # J1, servo, 12 V
        ce.box(xs + 1.5, xs + 1.6 + hh, y0, y1, z0, z1)
    for u0, u1, v0, v1 in ((17.35, 88.0, 49.65, 52.3), (26.5, 93.0, 1.4, 4.0), (92.9, 98.1, 5.9, 52.4)):      # soudures des barrettes, recoupées à 1 mm
        ya, za = mega_yz(u0, v0)
        yb, zb = mega_yz(u1, v1)
        ce.box(xs + 1.5, xs + 2.6, ya, yb, za, zb)
    for u, v in MEGA_TROUS:
        y, z = mega_yz(u, v)
        ce.cyl(3.25 if (u, v) in MEGA_VIS else 1.6, (xs - 0.1, y, z), X_, 3.0, op="cut")      # Ø6,5 : passage des vis de la Mega et de leur clé
    out.append(ce)
    # faisceau du bras : 10 fils silicone souples, Ø6 environ, du guide central à la tourelle
    fa_ = P("Faisceau J1 (10 fils silicone)", T(), "rouge", "COM", "Faisceau de l'axe J1 : 2 fils 20 AWG et 8 fils 28 AWG, silicone", 12.0)
    fa_.cyl(3.1, (0.2, 0, 10.0), Z_, 75.0)
    fa_.sphere(3.1, (0.2, 0, 10.0))
    fa_.cyl(3.1, (0.2, 0, 10.0), (-1, 0, 0), 30.0)
    out.append(fa_)
    return out


# ================================================================== 02 tourelle (axe J1) et compensateur
TOWER = lambda: face_union(w_rect(-50, 50, 72, 180), w_circle(0, 180, 50))
XS2 = -9.0                         # axe du servo J2 (poulie 20 dents)
ZS2 = ZS - math.sqrt(C_J2 ** 2 - XS2 ** 2)   # hauteur du servo J2 (courroie de 200 mm)
A_COMP = V(*K.COMP_A)              # pivot A du compensateur (tourelle)
B_COMP = K.comp_b(0.0)             # pivot B (maneton de l'arbre J2), pose de référence
U_COMP = (B_COMP - A_COMP).normalize()         # axe du ressort à la pose de référence (plan XZ)
V_COMP = V(U_COMP.z, 0, -U_COMP.x)             # U × V = +Y
SERVO_J2 = fr((XS2, -25.0 - H_OR2, ZS2), X_, Z_, (0, -1, 0))      # dessus des oreilles contre les piliers (y = -25)
JOINT_T = [(-40, 85), (40, 85), (-43, 150), (38, 160)]          # vis des demi-coques de tourelle (x, z), (-43, 150) hors du maneton
CARTER_J2 = [(-7, 138), (-4.5, 154)]                              # vis du carter J2, dans la boucle de courroie
UBEC_A = (-37.0, 35.0, 94.5)                                      # coin du régulateur A, debout sur la paroi côté bras, à côté des accès au servo J2
CARTE_A = (31.1, 35.0, 122.4)                                     # centre de la carte A (20 × 12 trous)
BAGUE_J1 = [(26 * math.cos(math.radians(a)), 26 * math.sin(math.radians(a))) for a in (90, 210, 330)]


def lot_tourelle():
    out = []
    a = P("Tourelle - arbre creux", FT, "gris", "PETG", "2.1 Plateau de tourelle, collerette du 6812, arbre creux et couronne 40 dents")
    a.cyl(62, (0, 0, 66), Z_, 6)
    a.cyl(30, (0, 0, 56), Z_, 10.1)                                               # collerette dans la bague intérieure du 6812
    a.cyl(15, (0, 0, Z_TUBE), Z_, 66.0 - Z_TUBE)            # pièce imprimée le 11/12 : tube scié à 24 mm du bout, bord intérieur arrondi
    a.prism_xy(face(w_gear(40, 1.0)), 48, 6)
    a.prism_xy(face(w_circle(0, 0, 40.5), [w_circle(0, 0, 30.5)]), 65.9, 1.1, op="cut")   # dégagement de la bague extérieure
    a.cyl(11, (0, 0, Z_TUBE - 1.0), Z_, 74.0 - Z_TUBE, op="cut")
    for x, y in BAGUE_J1:                                                        # inserts de la bague d'arrêt du 6812
        insert_m3(a, (x, y, 56.0), Z_)
    for sx in (-1, 1):                                                            # 4 vis FHC sous le plateau
        for sy in (-1, 1):
            passage_m3(a, (32 * sx, 28 * sy, 66), Z_, 6, tete="FHC", vis="Vis FHC M3 × 10")
    out.append(a)
    # cale : le dégagement du plateau commence à r 30,5, la bague intérieure du 6812 n'y portait que sur 0,5 mm
    ca = P("Tourelle - cale du roulement J1", FT, "gris", "PETG", "2.8 Cale de la bague intérieure du 6812 (anneau de 1,2 mm)")
    ca.prism_xy(face(w_circle(0, 0, 32.6), [w_circle(0, 0, 30.6)]), Z_6812 + 10.0, 1.2)
    out.append(ca)
    # bague d'arrêt : serre la bague intérieure du 6812 contre la cale, pour que la tourelle ne bascule pas
    bg = P("Tourelle - bague d'arrêt du roulement J1", FT, "gris", "PETG", "2.7 Bague d'arrêt du roulement J1 (3 vis FHC par en dessous)")
    bg.prism_xy(face(w_circle(0, 0, 33.5), [w_circle(0, 0, 22.0)]), 53.5, Z_6812 - 53.5)
    for x, y in BAGUE_J1:
        passage_m3(bg, (x, y, 53.5), Z_, Z_6812 - 53.5, tete="FHC", vis="Vis FHC M3 × 6")
    out.append(bg)
    fix("Vis CHC M3 × 30 noire (axe A du compensateur)", "Compensateur d'épaule")
    fix("Vis CHC M3 × 20 noire (axe B du compensateur)", "Compensateur d'épaule")
    fix("Vis CHC M3 × 25 noire (broche basse du ressort)", "Compensateur d'épaule")
    fix("Vis CHC M3 × 8 (broche haute du ressort, taraudée dans la tige)", "Compensateur d'épaule")
    fix("Écrou frein M3 (Nylstop)", "Compensateur d'épaule", 3)
    sides = (("Tourelle - demi-coque côté courroie", -38, 0, -1), ("Tourelle - demi-coque côté bras", 0, 38, 1))
    for nm, y0, y1, s in sides:
        h = P(nm, FT, "coque", "PETG", "2.2 Demi-coque de tourelle")
        h.prism_xz(TOWER(), y0, 38)
        arrondi_pose(h, (0, s * 38, 230), 8.0, (0, -s, 0))
        h.shell([(0, 0, 120)], 3.0)
        h.cyl(26, (0, s * 29 if s > 0 else -38, ZS), Y_, 9)                      # bossage de palier J2
        logement_6806(h, ZS, s, 38.0 * s, 28.0 * s)
        h.cyl(12, (0, 0, 71), Z_, 5, op="cut")                                   # passage des câbles vers l'arbre creux
        for sx in (-1, 1):                                                        # pieds vissés sur le plateau de tourelle
            h.cyl(6.5, (32 * sx, 28 * s, 74.5), Z_, 6.5)
            h.box(32 * sx - 6.5, 32 * sx + 6.5, 28 * s, 35.2 * s, 74.5, 81.0)     # plein jusqu'à la paroi (il restait 0,5 mm de vide)
            insert_m3(h, (32 * sx, 28 * s, 72), Z_)
        for x, z in JOINT_T:                                                      # 4 vis d'assemblage des demi-coques
            h.cyl(5 if s < 0 else 6.5, (x, 0, z), (0, s, 0), 35.1 if s < 0 else 32.6)   # Ø13 côté écrou
            if s > 0:                                                             # pied conique : Ø13 dépassait du congé extérieur
                h.cone(6.5, 3.9, (x, 32.6, z), Y_, 2.6)
            if s < 0:
                passage_m3(h, (x, -38, z), Y_, 38, tete="CHC", prof_tete=30, vis="Vis CHC M3 × 12")
            else:
                insert_m3(h, (x, 0, z), Y_)
        if s < 0:
            h.cyl(8, (XS2, -39, ZS2), Y_, 5, op="cut")                            # arbre et moyeu du servo J2 (jeu de tension)
            for x in (XS2 - 34.9, XS2 + 14.4):
                h.box(x - 3, x + 3, -35.5, -25, ZS2 - 8, ZS2 + 8)                 # piliers des oreilles du servo
                h.box(x - 3.1, x + 3.1, -26.3, -24.9, ZS2 - 1.5, ZS2 + 1.5, op="cut")   # rainure pour la nervure de l'oreille
            vis_oreilles(h, SERVO_J2, +1, 9.0)
            for x, z in CARTER_J2:                                                # inserts du carter de courroie
                h.cyl(4.5, (x, -35.5, z), Y_, 6.5)
                insert_m3(h, (x, -38, z), Y_)
        else:
            # chape du pivot A : joue fine côté ouvert, joue épaisse côté paroi avec l'écrou frein dans une empreinte
            joue = face_union(w_rect(A_COMP.x - 3, A_COMP.x + 7, 72, A_COMP.z), w_circle(A_COMP.x, A_COMP.z, 7))
            h.prism_xz(joue, A_COMP.y - 11.5, 3.0)
            h.box(A_COMP.x - 7, A_COMP.x + 7, A_COMP.y + 8.4, A_COMP.y + 14.1, 72, A_COMP.z + 7)
            for x0 in (A_COMP.x - 7, A_COMP.x + 3.35):                             # posée sur deux nervures : un pont de 6,7 mm,
                h.box(x0, x0 + 3.65, A_COMP.y + 14.0, 35.1, 72, A_COMP.z + 7)      # l'écrou frein se glisse entre elles par le haut
            h.cyl(R_PAS, (A_COMP.x, A_COMP.y - 11.6, A_COMP.z), Y_, 25.7, op="cut")
            h.prism(face(w_poly([(A_COMP.x + x, A_COMP.z + z) for x, z in ring_pts(3.3, 6, 0)])), (0, A_COMP.y + 14.2, 0),
                    X_, Z_, 4.3, op="cut")                                          # empreinte de l'écrou frein (6 pans 5,7)
            trou_etage(h, (A_COMP.x, A_COMP.y + 9.9, A_COMP.z), (0, -1, 0), Z_, 2.85)
            for x in (XS2 - 34.65, XS2 + 14.65):                                   # accès aux vis du servo J2 : tension de la courroie
                for z in (ZS2 - 5.0, ZS2 + 5.0):
                    h.cyl(3.5, (x, 34.0, z), Y_, 5.0, op="cut")
            ua_ = logement(h, UBEC_A, Z_, X_, (0, -1, 0), UBEC6)[0]                # régulateur A
            plots_carte(h, CARTE_A, Z_, X_, (0, -1, 0), 20, 12)                   # carte A
            passant(h, (28.3, 35.0, 85.0), Z_, X_, (0, -1, 0))                    # faisceau venant de l'embase
            passant(h, (-3.0, 35.0, 91.5), X_, Z_, (0, -1, 0))                    # fils du régulateur, plaqués sous le compensateur
            for xb, zb in (JOINT_T[1], JOINT_T[3]):                                 # gorges de deux colliers : faisceau de l'embase, à 3 mm du
                h.prism_xz(face(w_circle(xb, zb, 7.0), [w_circle(xb, zb, 5.8)]), 12.0, 3.2, op="cut")   # compensateur ; faisceau du bras, face
                fix("Collier de serrage 2,5 mm (modules d'alimentation, câbles)", h.name)               # à la lumière de l'arbre J2
        out.append(h)
    out.append(bearing("Roulement J2 côté courroie", FT, B6806[0], B6806[1], 7.0, B6806[3], (0, -38.0 - J_AX, ZS), Y_, ch=0.3))
    out.append(bearing("Roulement J2 côté bras", FT, B6806[0], B6806[1], 7.0, B6806[3], (0, 31, ZS), Y_, ch=0.3))
    out.append(mg996r("Servo J2 (MG996R)", SERVO_J2))
    pu = P("Poulie J2 20 dents", FT, "gris", "PETG", "2.4 Poulie GT2 20 dents imprimée (sur la cannelure du servo)")
    poulie_20(pu, (XS2, ZS2), -39.2, -47.9)
    moyeu_servo(pu, SERVO_J2, r_moy=5.3, vis=10)                                    # moyeu sous le fond des dents
    out.append(pu)
    out.append(belt("Courroie J2", FT, (XS2, ZS2), GT2(20), (0, ZS), GT2(60), -46.9, -40.9))   # GT2 de 6 mm entre les flasques de la petite poulie
    c = P("Carter de courroie J2", FT, "carter", "PLA", "2.3 Carter de courroie J2 (PLA mat)")
    c.prism_xz(face(w_link((XS2, ZS2), 14, (0, ZS), 27)), -51, 12)
    c.edges("fillet", [(0, -51, ZS + 27)], 4.0)
    c.shell([(0, -39, 150)], 2.0)
    for x, z in CARTER_J2:
        c.cyl(4, (x, -49.5, z), Y_, 10.3)
        passage_m3(c, (x, -51, z), Y_, 12, tete="CHC", prof_tete=2.0, vis="Vis CHC M3 × 16")
    c.cyl(4, (XS2, -51.1, ZS2), Y_, 2.2, op="cut")                               # accès à la vis du moyeu J2
    out.append(c)
    out.append(module("Régulateur A (UBEC 6A, 6 V)", FT, "Régulateur UBEC 6A, cavalier sur 6,0 V", 16.0, ua_, Z_, X_, (0, -1, 0),
                      [(0, UBEC6[0], 0, UBEC6[1], 0, UBEC6[2])]))
    out.append(carte_pastilles("Carte A (tourelle)", FT, "Carte à pastilles 51 × 31 mm (à découper et à souder)", 22.0, CARTE_A, Z_, X_, (0, -1, 0), 20, 12,
                               [(-8.0, 14.0, -13.0, -2.0, 11.0), (-19.0, -10.0, -6.0, 6.0, 12.0), (-6.0, 12.0, 3.0, 11.0, 24.0)]))
    # compensateur d'épaule (note de calcul) : ressort de traction du commerce logé dans le corps, accroché à une broche du
    # corps (3 trous de réglage de la précharge) et à une broche de la tige ; la tige pivote sur le maneton de l'arbre J2.
    ua, va = U_COMP, V_COMP
    b = P("Compensateur - corps", FT, "noir", "PETG", "2.5 Compensateur d'épaule - corps (ressort de traction du commerce logé dedans)")
    b.sphere(8.0, A_COMP)
    b.cyl(8.0, A_COMP, ua, 66.0)
    b.cyl(6.2, A_COMP + ua * 6.0, ua, 60.1, op="cut")
    # Impression : couché sur un méplat de 1 mm côté -V (contact sur toute la longueur au lieu d'une ligne ; côté libre,
    # les joues de l'axe A sont en ±Y) ; alésage du ressort en goutte, pointe vers +V écrêtée à 6,8 mm : il se referme à
    # 45° puis par un pont de 3,8 mm, sans aucun support dans le tube.
    b.prism(face(w_rect(-10.0, 76.0, -10.0, 10.0)), A_COMP - va * 7.0, ua, Y_, 3.0, op="cut")
    b.prism(face(w_poly([(0.0, 0.0), (4.35, -4.35), (6.8, -1.9), (6.8, 1.9), (4.35, 4.35)])),   # pans sécants (pas tangents : maillage fermé)
            A_COMP + ua * 6.0, va, Y_, 60.1, op="cut")
    b.cyl(R_PAS, A_COMP - V(0, 8.1, 0), Y_, 16.2, op="cut")                         # axe A
    for k in K.COMP_REGLAGE:                                                          # broche basse du ressort : 3 trous dans l'axe
        b.cyl(R_PAS, A_COMP + ua * (K.COMP_PIN_A + k) - V(0, 8.1, 0), Y_, 16.2, op="cut")   # (le corps s'aligne sur le ressort)
    out.append(b)
    r = P("Compensateur - tige", FT, "gris", "PETG", "2.6 Compensateur d'épaule - tige")
    r.prism(face(w_link((0, 0), 5.0, (-14.0, 0), 5.0)), V(B_COMP.x, A_COMP.y - 3.5, B_COMP.z), ua, va, 9.6)
    r.cyl(R_PAS, B_COMP - V(0, 3.6, 0), Y_, 9.8, op="cut")                           # axe B
    r.prism(face(w_rect(-20.0, -7.0, -6.0, 6.0)), V(B_COMP.x, A_COMP.y - 1.4, B_COMP.z), ua, va, 2.8, op="cut")   # fente de l'anneau
    pb = B_COMP - ua * K.COMP_PIN_B
    r.cyl(R_PAS, V(pb.x, A_COMP.y - 3.6, pb.z), Y_, 2.3, op="cut")                   # broche haute : passage puis avant-trou
    avant_trou(r, V(pb.x, A_COMP.y + 1.4, pb.z), Y_, 4.6)
    out.append(r)
    return out


# ================================================================== 03 bras (axe J2)
UA = lambda: face(w_link((0, 0), 44, (0, L1), 36))
Z_S3 = L1 - C_J3     # servo J3 dans le bras, au-dessus de J2 (courroie de 300 mm)
SERVO_J3 = FB.multiply(fr((0, 70.5 + H_OR, Z_S3), Z_, X_, Y_))     # oreilles posées sur les piliers (y = 70,5)
BRIDE_J2 = [(22 * math.cos(math.radians(a)), 22 * math.sin(math.radians(a))) for a in (0, 90, 180, 270)]
# Lumière des câbles de l'arbre J2 : à 55° du bas vers l'avant, elle fait face au collier du bossage (38, 160) de la tourelle au
# milieu de la course de J2 (-12 à 45°). Tournée vers le bas, le faisceau devait avoir 12 mm de mou, à côté du compensateur ; ici 4 mm.
D_LUM = V(math.sin(math.radians(55.0)), 0, -math.cos(math.radians(55.0)))
JOINT_B = [(-30, -18), (30, -18), (-30, 110), (30, 110), (-27, 145), (27, 145)]      # vis des demi-coques de bras (x, z)
CARTER_J3 = [(0, 100), (0, 140)]
CAPOT_J2 = [(22 * math.cos(math.radians(a)), 22 * math.sin(math.radians(a))) for a in (90, 210, 330)]


def lot_bras():
    out = []
    # Arbre J2 en 4 pièces : d'un seul tenant, la poulie, le maneton et la bride empêchaient d'enfiler les deux 6806. L'arbre
    # entre par le côté bras ; la manivelle du compensateur et l'entretoise l'attendent dans la tourelle, la poulie se visse au bout.
    # Empilage serré par les 4 vis de la poulie : épaulement, 6806, manivelle, entretoise, 6806, poulie (0,2 mm de jeu axial).
    s = P("Bras - arbre J2", FB, "gris", "PETG", "3.1 Arbre creux J2 (bride, deux rainures, bout à 6 pans)")
    s.cyl(26, (0, 47, 0), Y_, 4)                                                   # bride vissée dans la demi-coque intérieure
    s.cyl(R_EP_INT, (0, 38, 0), Y_, 9.1)                                           # épaulement du 6806 et centrage dans le bras
    s.cyl(R_AX30, (0, -38.0 - J_AX, 0), Y_, 76.3 + J_AX)
    s.prism_xz(face(w_poly(ring_pts(R_HEX, 6, 30.0))), -44.4, 6.4)                 # bout à 6 pans : entraînement par la poulie
    s.cyl(11, (0, -24, 0), Y_, 75.1, op="cut")                                     # alésage des câbles, fond conique (sans support)
    s.cone(0.5, 11, (0, -34.5, 0), Y_, 10.5, op="cut")
    s.box(13.45, 15.5, -38.5, 30.0, -1.5, 1.5, op="cut")                           # deux rainures de largeurs différentes : un seul
    s.box(-15.5, -13.45, -38.5, 30.0, -2.0, 2.0, op="cut")                         # calage possible de la manivelle
    for x, z in BRIDE_J2:
        passage_m3(s, (x, 51, z), (0, -1, 0), 4, vis="Vis CHC M3 × 8")
    for x, z in VIS_60:
        insert_m3(s, (x, -44.4, z), Y_, ecrou=False, maxi=9.0)
    s.prism(face(lumiere_ogive(5.0, -22, -10, -1)), D_LUM * 9.0, V(0, 1, 0).cross(D_LUM), Y_, 7.0, op="cut")   # entrée des câbles (tourelle)
    out.append(s)
    bl = B_COMP - V(0, 0, ZS)                                                      # pivot B dans le repère du bras
    mn = P("Bras - manivelle du compensateur", FB, "gris", "PETG", "3.6 Manivelle du compensateur (clavetée sur l'arbre J2)")
    mn.prism_xz(face(w_link((0, 0), 20, (bl.x, bl.z), 7)), A_COMP.y + 6.5, 6)
    mn.cyl(R_EP_INT, (0, 27.9, 0), Y_, 3.1)                                        # collerette contre la bague intérieure du 6806
    mn.cyl(R_AX30 + 0.1, (0, 21.9, 0), Y_, 9.2, op="cut")
    mn.box(13.6, 16.5, 22.0, 29.5, -1.4, 1.4)                                      # deux clavettes
    mn.box(-16.5, -13.6, 22.0, 29.5, -1.9, 1.9)
    mn.cyl(R_PAS, (bl.x, A_COMP.y + 6.4, bl.z), Y_, 6.2, op="cut")                 # axe B, écrou frein dans une empreinte
    mn.prism(face(w_poly([(bl.x + x, bl.z + z) for x, z in ring_pts(3.3, 6, 0)])), (0, A_COMP.y + 12.6, 0), X_, Z_, 4.1, op="cut")
    out.append(mn)
    en = P("Bras - entretoise d'arbre J2", FB, "gris", "PETG", "3.7 Entretoise des roulements J2 (entre la manivelle et le 6806)")
    entretoise(en, -31.0 - J_AX, 22.0, -23.0, -9.0, ((1, 1.4), (-1, 1.9)), -1, D_LUM)
    out.append(en)
    p60 = P("Bras - poulie J2 60 dents", FB, "gris", "PETG", "3.8 Poulie GT2 60 dents de l'épaule (6 pans, 4 vis FHC)")
    poulie_60(p60, (0, 0), -38.0 - J_AX, -39.6, -48.2, 6.4)
    out.append(p60)
    halves = (("Bras - demi-coque intérieure", 40, -1), ("Bras - demi-coque extérieure", 62, 1))
    for nm, y0, s_ in halves:
        h = P(nm, FB, "coque", "PETG", "3.2 Demi-coque de bras")
        h.prism_xz(UA(), y0, 22)
        yo = y0 if s_ < 0 else y0 + 22
        arrondi_pose(h, (0, yo, -44), 6.0, (0, -s_, 0))
        h.shell([(0, 62, 90)], 3.0)
        if s_ < 0:
            h.cyl(30, (0, 42.5, 0), Y_, 4.5)                                        # appui de la bride de l'arbre J2
            h.cyl(R_EP_INT + 0.1, (0, 39, 0), Y_, 9, op="cut")                     # passage de l'arbre J2, centré sur son épaulement
            h.cyl(26, (0, 40, L1), Y_, 9)                                           # palier J3 intérieur
            logement_6806(h, L1, -1, 40.0, 50.0)
            z = Z_S3 - 34.9
            h.box(-9, 9, 42.5, 70.5, z - 3, z + 3)                                  # piliers des oreilles du servo J3
            # pilier côté arbre : pied décalé vers +X et dessous à 45°, pour l'embout du câble ; le servo se pose à 13 mm vers -X
            # puis se glisse à sa place ; 14 mm d'épaisseur, car il porte la tension de la courroie
            h.prism_xy(face(w_poly([(20.0, 42.5), (20.0, 70.5), (-9.0, 70.5), (-9.0, 64.0), (8.5, 46.5), (8.5, 42.5)])), z + 46.3, 14.0)
            vis_oreilles(h, SERVO_J3, -1, 8.0)
            for x, z in BRIDE_J2:
                insert_m3(h, (x, 47, z), (0, -1, 0))
            for z in (45.0, 92.0):                                                  # faisceau de l'arbre J2 à l'arbre J3, à côté du servo
                passant(h, (-22.0, 43.0, z), Z_, X_, Y_)
            for x, z in JOINT_B:
                h.cyl(6.5, (x, 42.5, z), Y_, 19.5)                                  # Ø13 côté écrou
                insert_m3(h, (x, 62, z), (0, -1, 0))
        else:
            h.cyl(26, (0, 75, L1), Y_, 9)                                           # palier J3 extérieur
            logement_6806(h, L1, 1, 84.0, 74.0)
            for x in (-5.0, 5.0):                                                   # accès aux vis du servo J3 : tension de la courroie
                for z in (Z_S3 - 34.65, Z_S3 + 14.65):
                    h.cyl(3.5, (x, 80, z), Y_, 5.0, op="cut")
            h.cyl(8, (0, 80, Z_S3), Y_, 5, op="cut")                                # arbre et moyeu du servo J3 (jeu de tension)
            for x, z in JOINT_B:                                                    # vis d'assemblage, têtes noyées côté extérieur
                h.cyl(5, (x, 62, z), Y_, 19.5)
                passage_m3(h, (x, 84, z), (0, -1, 0), 22, tete="CHC", prof_tete=14, vis="Vis CHC M3 × 12")
            for x, z in CARTER_J3 + CAPOT_J2:                                       # inserts du carter J3 et du capot d'axe
                h.cyl(4.5, (x, 74.5, z), Y_, 7)
                insert_m3(h, (x, 84, z), (0, -1, 0))
        out.append(h)
    out.append(bearing("Roulement J3 intérieur", FB, B6806[0], B6806[1], 7.0, B6806[3], (0, 40, L1), Y_, ch=0.3))
    out.append(bearing("Roulement J3 extérieur", FB, B6806[0], B6806[1], 7.0, B6806[3], (0, 77.0 + J_AX, L1), Y_, ch=0.3))
    out.append(mg996r("Servo J3 (MG996R)", SERVO_J3))
    pu = P("Poulie J3 20 dents", FB, "gris", "PETG", "3.5 Poulie GT2 20 dents imprimée (sur la cannelure du servo)")
    poulie_20(pu, (0, Z_S3), 85.6, 94.3)
    moyeu_servo(pu, SERVO_J3, r_moy=5.3, vis=10)
    out.append(pu)
    out.append(belt("Courroie J3", FB, (0, Z_S3), GT2(20), (0, L1), GT2(60), 87.3, 93.3))      # 3:1 avec un MG996R, GT2 de 6 mm entre les flasques de la petite poulie
    c = P("Carter de courroie J3", FB, "carter", "PLA", "3.3 Carter de courroie J3 (PLA mat)")
    c.prism_xz(face(w_link((0, Z_S3), 14, (0, L1), 24.5)), 84, 14)
    c.edges("fillet", [(0, 98, L1 + 24.5)], 4.0)
    c.shell([(0, 84, 120)], 2.0)
    for x, z in CARTER_J3:
        c.cyl(4, (x, 84.2, z), Y_, 12.3)
        passage_m3(c, (x, 98, z), (0, -1, 0), 14, tete="CHC", prof_tete=2.0, vis="Vis CHC M3 × 16")
    c.cyl(4, (0, 95.9, Z_S3), Y_, 2.2, op="cut")                                  # accès à la vis du moyeu J3
    out.append(c)
    cap = P("Capot d'axe J2", FB, "accent", "PLA", "3.4 Capot d'axe J2 (PLA mat)")
    cap.cyl(30, (0, 84, 0), Y_, 4)
    cap.edges("fillet", [(21.2132, 88, 21.2132)], 2.0)
    for x, z in CAPOT_J2:
        passage_m3(cap, (x, 88, z), (0, -1, 0), 4, tete="FHC", vis="Vis FHC M3 × 8")
    out.append(cap)
    return out


# ================================================================== 04 avant-bras (axe J3)
FA = lambda: face(w_link((0, 0), 34, (L2, 0), 24))
YF = K.Y_FA
Y_T4 = -10.85 - H_OR2                                            # bout d'arbre du servo J4 : dessus du boîtier à 0,3 mm de la paroi
SERVO_J4 = FF.multiply(fr((L2, Y_T4, 0), X_, Z_, (0, -1, 0)))
TAMBOUR_J3 = [(18 * math.cos(math.radians(a)), 18 * math.sin(math.radians(a))) for a in (45, 135, 225, 315)]
JOINT_F = [(52, 23.5), (52, -23.5), (120, 21), (120, -19)]       # vis des demi-coques d'avant-bras (x, z) ; la 3e laisse passer les fils
# Régulateur et carte B sur la demi-coque droite : elle reste vissée au coude, tout s'y soude avant de fermer la gauche. Rien ne doit
# dépasser x = 97 : la demi-coque gauche entre dans la fourche en glissant de 50 mm, et le servo J4 balaie la place au-delà.
UBEC_B = (18.9, YF - 3.0, -19.5)                                  # coin du régulateur B, debout
CARTE_B = (70.4, YF - 3.0, 0.0)                                   # centre de la carte B (20 × 12 trous)


def lot_avant_bras():
    out = []
    # Même principe que l'arbre J2 : tambour, épaulement, 6806, entretoise, 6806, puis la poulie rapportée sur le 6 pans.
    a = P("Avant-bras - arbre J3", FF, "coque", "PETG", "4.1 Arbre creux J3 et tambour de coude (bout à 6 pans)")
    a.cyl(26, (0, YF, 0), Y_, 38.5 - YF)                                            # tambour de coude visible
    a.cyl(R_EP_INT, (0, 38.4, 0), Y_, 1.6)
    a.cyl(R_AX30, (0, 39.9, 0), Y_, 44.1 + J_AX)
    a.prism_xz(face(w_poly(ring_pts(R_HEX, 6, 30.0))), 84.0, 7.2)
    a.cyl(11, (0, YF - 0.5, 0), Y_, 66.0 - YF + 0.5, op="cut")                      # alésage des câbles, fond conique
    a.cone(11, 0.5, (0, 66.0, 0), Y_, 10.5, op="cut")
    a.box(13.45, 15.5, 47.0, 84.5, -1.5, 1.5, op="cut")                             # rainure : l'entretoise garde sa lumière en face
    for x, z in TAMBOUR_J3:                                                         # avant-bras vissé sur le tambour
        insert_m3(a, (x, YF, z), Y_)
    for x, z in VIS_60:
        insert_m3(a, (x, 91.2, z), (0, -1, 0), ecrou=False, maxi=9.0)
    dJ2 = FF.Rotation.inverted().multVec(FB.Rotation.multVec(V(0, 0, -1)))          # vers l'épaule, dans le repère du coude
    dJ2 = V(*[round(c) for c in dJ2])
    a.prism(face(lumiere_ogive(5.0, 0.0, 12.1, 1)), V(0, 52, 0) + dJ2 * 9, V(0, 1, 0).cross(dJ2), Y_, 8.0, op="cut")   # entrée des câbles
    out.append(a)
    en = P("Avant-bras - entretoise d'arbre J3", FF, "gris", "PETG", "4.3 Entretoise des roulements J3")
    entretoise(en, 47.0, 77.0 + J_AX, 51.0, 65.0, ((1, 1.4),), 1)
    out.append(en)
    p60 = P("Avant-bras - poulie J3 60 dents", FF, "gris", "PETG", "4.4 Poulie GT2 60 dents du coude (6 pans, 4 vis FHC)")
    poulie_60(p60, (0, 0), 84.0 + J_AX, 86.0, 94.8, 7.2)
    out.append(p60)
    for nm, y0, s in (("Avant-bras - demi-coque gauche", -YF, -1), ("Avant-bras - demi-coque droite", 0.0, 1)):
        h = P(nm, FF, "coque", "PETG", "4.2 Demi-coque d'avant-bras")
        h.prism_xz(FA(), y0, YF)
        arrondi_pose(h, (-34, s * YF, 0), 6.0, (0, -s, 0))
        h.shell([(90, 0, 0)], 3.0)
        for x, z in JOINT_F:                                                          # 4 vis d'assemblage des demi-coques
            fin = s > 0 and (x, z) == JOINT_F[2]                                      # vis taraudée dans un bossage de Ø8 : 7 mm pour les fils
            h.cyl(5 if s < 0 else 4.0 if fin else 6.5, (x, 0, z), (0, s, 0), YF - 2.6)   # Ø13 côté écrou
            if s < 0:
                passage_m3(h, (x, -YF, z), Y_, YF, tete="CHC", prof_tete=YF - 8, vis="Vis CHC M3 × 12")
            else:
                insert_m3(h, (x, 0, z), Y_, ecrou=not fin)
        if s < 0:
            h.cyl(7, (L2, -YF - 1, 0), Y_, 5, op="cut")                              # sortie de l'arbre du servo J4
            piliers_servo(h, SERVO_J4, +1, Y_T4 + YF - 3 + 0.6)                     # piliers des oreilles du servo J4
            vis_oreilles(h, SERVO_J4, +1, 7.5)
        else:
            h.cyl(12, (0, YF - 4, 0), Y_, 5, op="cut")                               # passage des câbles depuis le coude
            h.box(L2 - 30.8, L2 + 10.8, YF - 3.1, YF - 2.4, -10.5, 10.5, op="cut")  # 0,7 mm de place derrière le fond du servo J4
            # sortie des 11 fils vers l'axe J4, au-dessus du servo : l'ancien trou Ø5 n'en laissait passer que la moitié
            h.box(L2 - 4.5, L2 + 4.5, YF - 3.1, YF + 0.1, 10.5, 17.0, op="cut")
            h.prism_yz(face(w_poly([(YF + 0.1, 9.6), (YF + 0.1, 10.6), (YF - 0.9, 10.6)])), L2 - 4.5, 9.0, op="cut")   # arête cassée
            h.cyl(8.6, (L2, YF - 2.5, 0), Y_, 2.7, op="cut")                        # passage de l'axe creux J4, glissé de l'intérieur
            # sa collerette : le logement s'ouvre jusqu'à l'intérieur de la coque. Partant de YF - 2,5, il gardait deux lèvres de
            # 0,5 mm hors du dégagement du servo : l'axe ne s'enfilait pas, et ces lèvres s'imprimaient dans le vide
            h.prism_xz(face_common(w_circle(L2, 0, 11.7), w_rect(L2 - 13, L2 + 13, -13, 10.6)), YF - 3.1, 1.9, op="cut")
            for x, z in TAMBOUR_J3:                                                  # têtes de vis à l'intérieur
                passage_m3(h, (x, YF - 3, z), Y_, 3, vis="Vis CHC M3 × 8")
            ub_ = logement(h, UBEC_B, Z_, X_, (0, -1, 0), UBEC6)[0]                  # régulateur B
            plots_carte(h, CARTE_B, X_, Z_, (0, -1, 0), 20, 12)                     # carte B
            passant(h, (0.0, YF - 3.0, 21.5), Z_, X_, (0, -1, 0))                   # faisceau venant du coude
            for x, z in ((106.0, 15.8), (139.0, 16.5)):                              # fils du poignet, tenus au-dessus du servo J4
                passant(h, (x, YF - 3.0, z), X_, Z_, (0, -1, 0))
        out.append(h)
    # Axe creux du palier J4 rapporté : d'un seul tenant, il dépassait de 13 mm de la face de la demi-coque, qui s'imprimait alors
    # ouverture en bas sur 55 g de supports. Il se glisse de l'intérieur et se colle ; le fond du servo J4 garde sa collerette en
    # place. Rien ne dépasse entre la coque et la joue du poignet : il faut ces 5 mm pour écarter la coque au montage de la fourche.
    ax = P("Avant-bras - axe creux J4", FF, "coque", "PETG", "4.5 Axe creux du palier J4 (glissé de l'intérieur et collé)")
    ax.prism_xz(face_common(w_circle(L2, 0, 11.5), w_rect(L2 - 13, L2 + 13, -13, 10.4)), YF - 2.4, 1.2)    # méplat : lumière en haut
    ax.cyl(8.45, (L2, YF - 2.4, 0), Y_, 13.9)                                        # Ø16,9 dans le 6803 ; 4,5 mm libres sous le capot 5.3
    ax.cyl(5, (L2, YF - 2.5, 0), Y_, 14.1, op="cut")
    ax.cone(5.0, 6.4, (L2, YF + 10.1, 0), Y_, 1.5, op="cut")                         # sortie évasée : les fils y tournent à chaque mouvement de J4
    ax.prism_xy(face(w_poly([(L2 + u, y) for u, y in ((-5.0, YF + 0.2), (5.0, YF + 0.2), (5.0, YC - 3.0), (1.6, YC + 0.4),
                                                     (-1.6, YC + 0.4), (-5.0, YC - 3.0))])), 0.0, 9.0, op="cut")   # entrée des câbles (40 mm²)
    out.append(ax)
    out.append(mg996r("Servo J4 (MG996R)", SERVO_J4))
    out.append(module("Régulateur B (UBEC 6A, 6 V)", FF, "Régulateur UBEC 6A, cavalier sur 6,0 V", 16.0, ub_, Z_, X_, (0, -1, 0),
                      [(0, UBEC6[0], 0, UBEC6[1], 0, UBEC6[2])]))
    out.append(carte_pastilles("Carte B (avant-bras)", FF, "Carte à pastilles 51 × 31 mm (à découper et à souder)", 25.0, CARTE_B, X_, Z_, (0, -1, 0), 20, 12,
                               [(-24.0, -14.0, -6.5, 6.5, 15.0), (-11.0, 11.0, -13.0, -2.0, 11.0), (-11.0, 11.0, 2.0, 13.0, 6.0), (14.0, 24.0, -6.5, 6.5, 8.0)]))
    return out


# ================================================================== 05 poignet (axe J4) : servo J5 MG996R dans l'axe du roulis
XB0 = 25.5                 # début du bloc de poignet (devant le bout d'avant-bras, r 24)
ZB0, ZB1 = -42.0, 22.0     # bas et haut du bloc
YC = 26.5                  # flanc intérieur des joues
RN = 36.0                  # rayon du nez du poignet et du boîtier maître
X_M5 = D5 - 0.9            # fond du logement de cannelure du rotor J5 (pièce 5.4 imprimée le 11/12)
E_C5 = 1.3                 # cale au fond de ce logement : sans elle, le moyeu du rotor frotterait sur le bossage du servo
X_T5 = X_M5 - E_C5         # bout d'arbre du servo J5
XJ = X_T5 - H_OR2          # plan de joint corps / nez : le dessus des oreilles du servo J5, pincées entre les deux
SERVO_J5 = FW.multiply(fr((X_T5, 0, 0), (0, 0, 1), (0, -1, 0), X_))
C45 = math.sqrt(0.5)
TRAPPE = [(31.0, -15.5), (31.0, 15.5), (54.0, -15.5), (54.0, 15.5)]   # vis de la trappe de poignet (x, y)
CAPOT_J4 = [(-14.72, -8.5), (-14.72, 8.5)]                           # vis du capot de passage J4 (x, z)
RC45 = 27.5 * C45                                                     # trou des câbles de la spirale J5 (45°, loin du pignon de verrou)


def boucle_j5():
    """Passage des câbles de l'axe J5 : 8 fils silicone 28 AWG d'un seul tenant, en nappe de 2 × 4 fils (2,4 × 4,8 mm), posés en
    boucle dans la couronne du nez. Un brin s'appuie sur la paroi extérieure, l'autre sur le moyeu, et le retournement avance de la
    moitié de l'angle de J5. Longueur dans la couronne : 105 à 110 mm (il en faut 103 en bout de course). Dessinée à J5 = 0.
    L'ancienne spirale en nappe au pas de 1,27 mesurait 10,2 mm de large pour 6,5 mm de place."""
    re0, re1, ri0, ri1, a_ret = 30.2, 32.6, 23.2, 25.6, -50.0
    pol = lambda q, a: (q * math.cos(math.radians(a)), q * math.sin(math.radians(a)))
    rc = 0.5 * (re1 + ri0)
    c, er = pol(rc, a_ret), pol(1.0, a_ret)
    et = (-er[1], er[0])
    tour = lambda q, phi: tuple(c[i] + q * (math.cos(phi) * er[i] - math.sin(phi) * et[i]) for i in (0, 1))
    arc = lambda q, a0, a1, n: [pol(q, a0 + (a1 - a0) * k / n) for k in range(n + 1)]
    demi = lambda q, p0, p1: [tour(q, p0 + (p1 - p0) * k / 24.0) for k in range(1, 24)]
    pts = (arc(re1, 6.0, a_ret, 24) + demi(0.5 * (re1 - ri0), 0.0, math.pi) + arc(ri0, a_ret, 42.0, 36)
           + arc(ri1, 42.0, a_ret, 36) + demi(0.5 * (re0 - ri1), math.pi, 0.0) + arc(re0, a_ret, 6.0, 24))
    p = P("Boucle de câbles J5", FW, "gris", "COM", "Boucle de l'axe J5 : 8 fils silicone 28 AWG (sans coupure du module B au changeur)", 2.0)
    p.prism_yz(face(w_poly(pts)), D5 - 6.4, 4.8)
    return p


def lot_poignet():
    out = []
    # Corps et nez séparés au plan du dessus des oreilles : en une seule pièce, le servo J5 (oreilles et embout de câble) ne
    # pouvait pas entrer. Le servo se pose par l'avant, 2 vis dans l'oreille du bas, puis le nez le pince avec 4 vis FHC.
    w = P("Poignet - corps", FW, "coque", "PETG", "5.1 Corps de poignet (imprimé debout, face du nez sur le plateau)")
    cheek = face_union(w_circle(0, 0, 26), w_rect(0, XJ + 10, ZB0, ZB1, 6))
    for s in (-1, 1):
        w.prism_xz(cheek, YC if s > 0 else -YC - 6, 6)
    w.prism_xz(face(w_rect(XB0, XJ + 10, ZB0, ZB1, 6)), -YC, 2 * YC)                # bloc central
    w.box(XJ, XJ + 11, -YC - 7, YC + 7, ZB0 - 1, ZB1 + 1, op="cut")                  # face de joint avec le nez
    # palonnier du servo J4 (en croix recoupé à Ø24, ou rond) : posé sur la face intérieure de la joue, centré par une couronne
    w.cone(17.0, 14.3, (0, -YC - 0.5, 0), Y_, 2.7)
    w.cyl(12.2, (0, -YC, 0), Y_, 2.3, op="cut")
    w.cyl(3.5, (0, -YC - 6.1, 0), Y_, 6.3, op="cut")                                 # accès à la vis centrale
    for k in range(4):                                                                # 4 fentes radiales pour des vis Ø2,2, têtes noyées
        c, n = math.cos(math.radians(45 + 90 * k)), math.sin(math.radians(45 + 90 * k))
        w.prism_xz(face(w_link((6.5 * c, 6.5 * n), 1.1, (10 * c, 10 * n), 1.1)), -YC - 6.1, 6.3, op="cut")
        w.prism_xz(face(w_link((6.5 * c, 6.5 * n), 2.4, (10 * c, 10 * n), 2.4)), -YC - 6.1, 3.1, op="cut")
    fix("Vis autotaraudeuse Ø2,2 × 6 (palonnier J4 sur le poignet)", "Poignet - corps", 4)
    fix("Vis de palonnier M3 (livrée avec le servo)", "Poignet - corps")
    w.cyl(11.8, (0, YC - 0.5, 0), Y_, 7, op="cut")                                   # palier J4 (6803) monté par l'extérieur...
    w.cyl(R_B6803, (0, YC + 0.9, 0), Y_, 6, op="cut")                                # ...contre une lèvre de 0,9 mm
    for r, y0, dy in ((11.8, YC - 0.5, 1.6), (R_B6803, YC + 0.9, 6.0)):              # voûte en goutte (en haut à l'impression)
        a, b = r * C45, r * 2 * C45 - 4.0
        w.prism_xz(face(w_poly([(-a, -a), (-a, a), (-b, 4.0), (-b, -4.0)])), y0, dy, op="cut")
    w.box(XB0 - 0.1, XJ + 0.1, -10.2, 10.2, -30.6, 10.6, op="cut")                  # logement du servo J5, ouvert à l'arrière
    w.box(XJ - STD["ear_t"], XJ + 0.1, -10.5, 10.5, -37.75, 17.75, op="cut")        # oreilles
    w.box(XB0 - 0.1, XJ + 0.1, -4.5, 4.5, 10.5, 19.6, op="cut")                     # couloir de l'embout de câble
    for y0, z0, z1 in ((-0.45, -37.9, -30.6), (-5.4, 10.6, 17.9), (4.5, 10.6, 17.9)):   # le plafond des oreilles est à 2,6 mm du plateau :
        VOILES[w.name].append((XJ - STD["ear_t"] - 0.1, XJ, y0, y0 + 0.9, z0, z1))      # un support y serait indécollable
    w.box(XB0 - 0.1, X_T5 - 31.3, -4.5, 13.0, 10.5, 19.6, op="cut")                 # le câble tourne vers la joue +Y...
    w.box(XB0 - 0.1, 34.0, -13.0, 13.0, -31.0, 11.0, op="cut")                      # ...descend le long du servo...
    w.box(29.0, 35.0, 12.9, YC + 1.1, -3.0, 3.0, op="cut")                           # ...et rejoint le canal
    vis_oreilles(w, SERVO_J5, -1, 9.0, bas=True)
    w.box(14.0, XJ + 0.1, YC + 0.9, YC + 4.9, -4, 4, op="cut")                      # canal des câbles dans la joue +Y : 8 fils, et les 3
    w.box(14.0, 20.8, YC + 4.8, YC + 6.1, -3.5, 3.5, op="cut")                       # du servo J5 ; son entrée, sous le capot de passage J4
    for yz in CAPOT_J4:
        insert_m3(w, (yz[0], YC + 6.0, yz[1]), (0, -1, 0), 5.0)
    w.box(28.0, XJ + 0.1, -10.5, 10.5, ZB0 - 1, -38.0, op="cut")                    # logement du bossage de la trappe
    w.prism_xz(face(w_poly([(28.1, -38.0), (28.0, -38.0), (27.0, -39.5), (27.0, -39.6), (28.1, -39.6)])), -10.5, 21.0, op="cut")   # bord à 45°
    w.box(26.8, XJ + 0.1, -20.2, 20.2, ZB0 - 1, ZB0 + 2.5, op="cut")                # lamage de la bride de trappe
    for x, y in TRAPPE:
        insert_m3(w, (x, y, ZB0 + 2.5), Z_)
    for y, z in VIS_NEZ:
        insert_m3(w, (XJ, y, z), (-1, 0, 0))
    out.append(w)
    nz = P("Poignet - nez", FW, "coque", "PETG", "5.5 Nez de poignet (porte le roulement 6806, 4 vis FHC)")
    nz.cyl(RN, (XJ, 0, 0), X_, D5 - 0.5 - XJ)
    nz.edges("fillet", [(D5 - 0.5, RN * C45, RN * C45)], 2.0)
    nz.box(XJ, XJ + 5.5, -YC - 6.0, YC + 6.0, ZB0, ZB1)                              # semelle : couvre toute la face avant du corps
    nz.box(XJ - 0.1, D5 - 8.2, -10.5, 10.5, -30.75, 10.75, op="cut")                # haut du servo J5
    for z0, z1 in ((-36.0, -30.0), (10.0, 16.0)):
        nz.box(XJ - 0.1, XJ + STD["nerv"] + 0.5, -1.5, 1.5, z0, z1, op="cut")       # nervures des oreilles
    for y in (-5.0, 5.0):
        nz.cyl(4.2, (XJ - 0.1, y, -34.65), X_, 4.1, op="cut")                        # têtes des 2 vis d'oreille
    nz.box(XJ - 0.1, XJ + 0.5, -10.8, 10.8, -40.3, -37.7, op="cut")                 # bout du bossage de la trappe
    nz.cyl(33, (D5 - 7.0, 0, 0), X_, 7.1, op="cut")                                  # couronne où roule la boucle de câbles
    nz.cyl(23, (D5 - 7.5, 0, 0), X_, 7.0)                                            # moyeu porte-roulement
    nz.cyl(R_B6806, (D5 - 8.0, 0, 0), X_, 8.1, op="cut")                             # logement du 6806 du rotor
    nz.cyl(18.5, (D5 - 8.6, 0, 0), X_, 0.8, op="cut")                                # rien ne touche la bague intérieure ni le manchon
    nz.box(XJ - 0.1, D5 - 8.2, -10.5, 10.5, -30.75, 10.75, op="cut")
    nz.box(XJ - 0.1, D5 - 6.5, YC + 0.9, YC + 4.9, -4, 4, op="cut")                 # canal, jusqu'à la couronne des câbles
    for y, z in VIS_NEZ:
        passage_m3(nz, (D5 - 7.0, y, z), (-1, 0, 0), D5 - 7.0 - XJ, tete="FHC", vis="Vis FHC M3 × 16")
    out.append(nz)
    pj = P("Poignet - palonnier du servo J4", FW, "noir", "COM", "Palonnier livré avec le MG996R (rond, ou en croix recoupé à Ø24)", 1.5)
    pj.cyl(10.4, (0, -YC, 0), Y_, 2.3)
    pj.cyl(4.6, (0, -YC, 0), Y_, 5.3)
    pj.cyl(STD["shaft"], (0, Y_T4, 0), Y_, 8.0, op="cut")
    pj.cyl(1.6, (0, -YC - 0.1, 0), Y_, 3.0, op="cut")
    out.append(pj)
    cv = P("Poignet - trappe", FW, "carter", "PLA", "5.2 Trappe de poignet (PLA mat), 4 vis FHC")
    cv.box(27.0, 57.5, -20.0, 20.0, ZB0, ZB0 + 2.5)
    cv.box(28.2, 58.3, -10.3, 10.3, ZB0 + 2.0, ZB0 + 4.0)
    for x, y in TRAPPE:
        passage_m3(cv, (x, y, ZB0), Z_, 2.5, tete="FHC", vis="Vis FHC M3 × 8")
    out.append(cv)
    cp = P("Poignet - capot de passage J4", FW, "carter", "PLA", "5.3 Capot de passage des câbles J4 (PLA mat), 2 vis FHC")
    cp.cyl(21, (0, YC + 6.0, 0), Y_, 7.0)
    cp.box(0, 24, YC + 6.0, YC + 13.0, -6, 6)
    cp.cyl(10, (0, YC + 5.9, 0), Y_, 5.1, op="cut")                                  # au-dessus du bout de l'axe creux
    cp.box(0, 21, YC + 5.9, YC + 11.0, -3.5, 3.5, op="cut")                         # vers l'entrée du canal
    for yz in CAPOT_J4:
        passage_m3(cp, (yz[0], YC + 13.0, yz[1]), (0, -1, 0), 7.0, tete="FHC", vis="Vis FHC M3 × 10")
    out.append(cp)
    out.append(bearing("Roulement J4", FW, B6803[0], B6803[1], 5.0, B6803[3], (0, YC + 0.9, 0), Y_))
    out.append(bearing("Roulement J5", FW, B6806[0], B6806[1], 7.0, B6806[3], (D5 - 8.0, 0, 0), X_))
    out.append(mg996r("Servo J5 (MG996R)", SERVO_J5))
    out.append(boucle_j5())
    return out


# ================================================================== 05 suite : rotor J5 et changeur à 3 mors (V1.2)
XF = D5 + XM         # face du changeur dans le repère du poignet (la plaque outil s'y appuie : GAP = 0)
XN = XF + GAP
RM, RMI = 42.5, 39.5                         # rayon extérieur du boîtier du changeur, rayon de la chambre
JAWS = [90.0, 210.0, 330.0]                  # angles des 3 mors dans le plan (Y, Z), depuis +Y vers +Z
J_OUT, J_SL = 23.0, 5.9                      # glissières des mors dans la flasque 5.9 (déjà imprimée) : talon à r 23, largeur 5,9
# mors verrouillé (rayon, x depuis la face du changeur) : bout à r 7,4 (2,6 mm dans la queue Ø20), 0,3 mm de jeu en largeur
# dans les glissières ; la pente à 45° touche celle de l'encoche de la queue, dont le reste est dégagé
J_W, MORS = 5.6, [(7.4, -4.0), (22.8, -4.0), (22.8, -8.8), (9.8, -8.8), (7.4, -6.4)]
W_ENC, ENCOCHE = 6.2, [(6.0, -3.5), (12.0, -3.5), (12.0, -11.05), (6.0, -5.05)]
J_TRAVEL = 3.0                               # course radiale des mors
R_PIN = 20.0                                 # rayon du téton de came (verrouillé)
DISC_ROT = 54.0                              # rotation du disque à cames pour ouvrir (en négatif autour de +X)
DISC_SER = 12.6                              # rotation au-delà de la position verrouillée : le servo garde les mors serrés
X_LK, Z_OR = XF - 25.0, 8.5                  # axe du pignon de verrou (selon +Z, y = 0) et dessus des supports d'oreilles imprimés
Z_LK = Z_OR + H_OR                           # bout d'arbre du servo de verrou
Z_PIN0, Z_PIN = 26.5, 5.5                    # pignon de verrou : début (dans le dégagement du boîtier imprimé, z 26 à 33) et largeur
RC_IN, RC_OUT, ZC = 26.5, 29.5, 56           # couronne à denture frontale du disque (pas m1 au rayon 28)
LOCK_PIN_DEG = DISC_ROT * 28.0 / 12.0        # rotation du pignon de verrou (24 dents) pour ouvrir
CON = (-10.0, 10.0, -28.0, -22.0)            # logement du connecteur magnétique dans le flasque imprimé : y0, y1, z0, z1 (sous l'axe)
# Connecteur du commerce à 4 contacts (fiche : 17,98 × 4,0 × 4,0 mm, contacts sortis de 1,0 mm, queues de 1,75 mm, 2 A) :
# 1 masse, 2 : +6 V, 3 : signal de la pince, 4 : identification. Le 5 contacts (20,08 mm) n'entrait pas dans le logement imprimé.
CMAG_L, CMAG_H, CMAG_P, CMAG_Q, CMAG_C = 8.99, 2.0, 4.0, 1.75, (-3.81, -1.27, 1.27, 3.81)
ZP = -25.0
SERVO_VERROU = FR.multiply(fr((X_LK, 0.0, Z_LK), Y_, (-1, 0, 0), Z_))
VIS_NEZ = [(22.0, 17.3), (-22.0, 17.3), (-22.0, -17.3), (22.0, -17.3)]   # vis du nez sur le corps de poignet (y, z)
VIS_CH = [(36.5 * math.cos(math.radians(a)), 36.5 * math.sin(math.radians(a))) for a in (30, 150, 250)]   # vis de flasque (y, z)


def jaw_dirs(a):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return (0.0, c, s), (0.0, -s, c)


def jaw_prism(p, a, op=None, dx=0.0, w=J_W, prof=None):
    """Prisme d'un profil (rayon, x depuis la face du changeur) orienté à l'angle a ; dx : cote de cette face dans le repère."""
    ud, nd = jaw_dirs(a)
    f = face(w_poly([(u, dx + x) for u, x in (prof or MORS)]))
    o = (0.0, w / 2.0 * nd[1], w / 2.0 * nd[2])                                    # extrusion de -w/2 à +w/2
    p.prism(f, o, ud, (1, 0, 0), w, op)
    return p


def slot_poly(a, n=18):
    """Rainure de came du disque pour le mors à l'angle a : r de R_PIN à R_PIN + course sur DISC_ROT degrés, prolongée de
    DISC_SER degrés au-delà du verrouillage (le servo pousse encore les mors, sans venir en bout de rainure)."""
    rr = 1.7
    t0 = -DISC_SER / DISC_ROT
    pts_o, pts_i = [], []
    for k in range(n + 1):
        t = t0 + (1.0 - t0) * k / float(n)
        phi = math.radians(a + DISC_ROT * t)
        r = R_PIN + J_TRAVEL * t
        pts_o.append(((r + rr) * math.cos(phi), (r + rr) * math.sin(phi)))
        pts_i.append(((r - rr) * math.cos(phi), (r - rr) * math.sin(phi)))
    end, start = [], []
    pe, ps = math.radians(a + DISC_ROT), math.radians(a - DISC_SER)
    ce = ((R_PIN + J_TRAVEL) * math.cos(pe), (R_PIN + J_TRAVEL) * math.sin(pe))
    cs = ((R_PIN + J_TRAVEL * t0) * math.cos(ps), (R_PIN + J_TRAVEL * t0) * math.sin(ps))
    for k in range(1, 8):                              # bouts arrondis
        g = math.pi * k / 8.0
        end.append((ce[0] + rr * math.cos(pe + g), ce[1] + rr * math.sin(pe + g)))
        start.append((cs[0] + rr * math.cos(ps + math.pi + g), cs[1] + rr * math.sin(ps + math.pi + g)))
    return w_poly(pts_o + end + list(reversed(pts_i)) + start)


CROWN = [0.591, 0.498, 0.404, 0.311, 0.2175]     # part du pas occupée par la dent, du pied à la tête (5 marches de 0,4 mm)


def crown_face(part=0.5):
    """Denture frontale du disque : 56 secteurs radiaux occupant `part` du pas (un creux centré en haut, face au pignon)."""
    fs = []
    pitch = 360.0 / ZC
    for i in range(ZC):
        a0 = math.radians(90.0 + (i + 0.5 - part / 2.0) * pitch)
        a1 = math.radians(90.0 + (i + 0.5 + part / 2.0) * pitch)
        pts = [(RC_IN * math.cos(a0), RC_IN * math.sin(a0)), (RC_OUT * math.cos(a0), RC_OUT * math.sin(a0)),
               (RC_OUT * math.cos(a1), RC_OUT * math.sin(a1)), (RC_IN * math.cos(a1), RC_IN * math.sin(a1))]
        fs.append(face(w_poly(pts)))
    return Part.makeCompound(fs)


def bord_disque():
    """Bord du disque à cames : r 31,3 devant le fin de course quand c'est verrouillé, r 30,3 quand c'est ouvert (rampes de 4°)."""
    pts = []
    for k in range(180):
        a = 2.0 * k
        t = min(1.0, max(0.0, min((a - 204.0) / 4.0, (250.0 - a) / 4.0)))
        r = 31.3 - t
        pts.append((r * math.cos(math.radians(a)), r * math.sin(math.radians(a))))
    return w_poly(pts)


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
    # boîtier ouvert à l'avant (servo de verrou, disque et mors montés par l'avant), fermé par une flasque vissée
    r = P("Rotor J5 - boîtier du changeur", FR, "accent", "PETG", "5.4 Rotor J5 et boîtier du changeur à 3 mors")
    r.cyl(RM, (D5, 0, 0), X_, XM - 9.0)
    r.edges("fillet", [(D5, RM * C45, RM * C45)], 2.0)
    r.cyl(15, (D5 - 8.0, 0, 0), X_, 8.2)                                             # manchon porté par le 6806
    r.cyl(10, (D5 - 8.1, 0, 0), X_, 8.1, op="cut")
    r.cyl(8, (X_M5 - 5.0, 0, 0), X_, 6.0)                                            # moyeu sur le servo J5
    r.cyl(3.05, (X_M5 - 5.1, 0, 0), X_, 5.1, op="cut")                               # cannelure moulée à l'époxy (logement Ø6,1)
    r.cyl(R_PAS, (X_M5 - 0.1, 0, 0), X_, D5 + 3.2 - X_M5, op="cut")                  # vis J5, à tête fraisée : le servo de verrou
    r.cone(R_FR + 0.1, R_PAS, (D5 + 3.1, 0, 0), (-1, 0, 0), R_FR + 0.1 - R_PAS, op="cut")   # passe à 2 mm du fond de la chambre
    fix("Vis FHC M3 × 10 (rotor J5, vissée dans l'arbre cannelé)", "Rotor J5 - boîtier du changeur")
    r.cyl(RMI, (D5 + 3.0, 0, 0), X_, XF - 9.0 - (D5 + 3.0) + 0.1, op="cut")         # chambre (servo de verrou, disque)
    r.cyl(3, (D5 - 0.1, RC45, RC45), X_, 3.2, op="cut")                              # passage des câbles de la spirale (hors du pignon)
    # pièce imprimée le 11/12 et gardée : à la main, une encoche pour l'embout de câble, 4 trous Ø7 d'accès aux vis des deux oreilles
    # (les 2 du côté +Y ajoutés le 24/12 : 24 mm sous la paroi, aucun tournevis ne passait), et la fraisure de la vis J5
    for y0, y1, z0 in ((12.0, 17.0, -37.0), (-37.5, -31.0, -20.0)):                  # supports des oreilles du servo de verrou
        r.box(X_LK - 8.0, X_LK + 8.0, y0, y1, z0, Z_OR)
    r.box(X_LK - 4.5, X_LK + 8.1, 11.9, 17.1, -18.0, -8.0, op="cut")                # encoche ouverte vers l'avant (sens de pose)
    vis_oreilles(r, SERVO_VERROU, -1, 8.0)
    for x in (X_LK - 5.0, X_LK + 5.0):
        r.cyl(3.5, (x, -34.65, 11.2), Z_, 23.0, op="cut")                            # accès aux vis, de l'oreille jusqu'au dehors
        r.cyl(3.5, (x, 14.65, 11.2), Z_, 30.0, op="cut")
    r.box(D5 + 1.5, D5 + 3.1, -14.0, 14.0, 26.0, 33.0, op="cut")                    # dégagement du pignon dans le fond
    for yc, zc in VIS_CH:                                                             # 3 bossages à insert pour la flasque
        r.cyl(4, (XF - 15.0, yc, zc), X_, 6.0)
        insert_m3(r, (XF - 9.0, yc, zc), (-1, 0, 0), 5.5)
    out.append(r)
    fl = P("Rotor J5 - flasque avant du changeur", FR, "accent", "PETG", "5.9 Flasque avant du changeur (glissières des mors, 3 vis FHC)")
    fl.cyl(RM, (XF - 9.0, 0, 0), X_, 9.0)
    fl.edges("fillet", [(XF, RM * C45, RM * C45)], 3.0)
    fl.cyl(10.3, (XF - 9.2, 0, 0), X_, 9.3, op="cut")                                # passage de la queue d'outil
    fl.cone(10.3, 13.5, (XF - 3.2, 0, 0), X_, 3.3, op="cut")                         # entonnoir (capture ±3 mm)
    for a in JAWS:                                                                    # glissières des mors
        ud, nd = jaw_dirs(a)
        pts = [(u * ud[1] + w * nd[1], u * ud[2] + w * nd[2]) for u, w in
               ((9.0, -J_SL / 2), (J_OUT + J_TRAVEL + 0.05, -J_SL / 2), (J_OUT + J_TRAVEL + 0.05, J_SL / 2), (9.0, J_SL / 2))]
        fl.prism_yz(face(w_poly(pts)), XF - 9.2, 5.2, op="cut")
    fl.box(XF - 5.0, XF + 0.1, CON[0], CON[1], CON[2], CON[3], op="cut")            # logement du connecteur magnétique
    fl.box(XF - 6.6, XF - 4.9, -2.5, 2.5, -27.5, -24.0, op="cut")                   # sortie des fils du connecteur...
    fl.box(XF - 9.1, XF - 6.5, -2.5, 2.5, -38.0, -24.0, op="cut")                   # ...dans une rainure, au-delà du disque
    fl.box(XF - 13.0, XF - 8.9, -38.6, -32.6, -4.6, 4.6)                            # logement du fin de course (collé)
    fl.box(XF - 12.2, XF - 8.95, -37.15, -31.9, -3.15, 3.15, op="cut")
    for yc, zc in VIS_CH:
        passage_m3(fl, (XF, yc, zc), (-1, 0, 0), 9.0, tete="FHC", vis="Vis FHC M3 × 12")
    out.append(fl)
    out.append(mg996r("Servo de verrou (MG996R)", SERVO_VERROU))
    g = P("Pignon de verrou", FR, "gris", "PETG", "5.6 Pignon de verrou m1 24 dents")
    g.prism_xy(face(denture(24, 1.0, X_LK, 0.0, ra=12.75), [w_circle(X_LK, 0.0, R_PAS)]), Z_PIN0, Z_PIN)
    g.cyl(R_MOY, (X_LK, 0, Z_LK), Z_, Z_PIN0 - Z_LK + 0.5)                          # moyeu jusqu'au bout d'arbre
    moyeu_servo(g, SERVO_VERROU)
    out.append(g)
    d = P("Disque à cames", FR, "gris", "PETG", "5.7 Disque à cames et couronne frontale 56 dents (PA-CF ou PETG)")
    d.prism_yz(face(bord_disque(), [w_circle(0, 0, 12.0)]), XF - 12.0, 3.0)
    for a in JAWS:
        d.prism_yz(face(slot_poly(a)), XF - 12.1, 3.2, op="cut")
    for k, part in enumerate(CROWN):
        d.prism_yz(crown_face(part), XF - 12.0 - 0.4 * (k + 1), 0.4)
    out.append(d)
    for i, a in enumerate(JAWS):
        m = P("Mors de verrou %d" % (i + 1), FR, "noir", "PETG", "5.8 Mors de verrou à pointe 45° (PA-CF ou PETG)")
        jaw_prism(m, a, dx=XF)
        ud, _ = jaw_dirs(a)
        m.cyl(1.45, (XF - 8.5, R_PIN * ud[1], R_PIN * ud[2]), (-1, 0, 0), 3.5)       # téton engagé dans la came
        out.append(m)
    cl = P("Rotor J5 - cale de cannelure", FR, "gris", "PETG", "5.10 Cale de 1,3 mm au fond du moyeu du rotor J5")
    cl.cyl(2.95, (X_T5, 0, 0), X_, E_C5)
    cl.cyl(R_PAS, (X_T5 - 0.1, 0, 0), X_, E_C5 + 0.2, op="cut")
    out.append(cl)
    # fourreau collé dans le logement imprimé (20 × 6 × 5) : il cale le connecteur à 4 contacts, dont les bouts portent sur un fond
    fo = P("Rotor J5 - fourreau du connecteur", FR, "noir", "PLA", "5.12 Fourreau du connecteur magnétique (collé dans le flasque 5.9)")
    fo.box(XF - 5.0, XF - 0.05, -9.85, 9.85, ZP - 2.85, ZP + 2.85)
    fo.box(XF - 3.1, XF, -9.1, 9.1, ZP - 2.1, ZP + 2.1, op="cut")
    fo.box(XF - 5.1, XF - 3.0, -5.2, 5.2, ZP - 2.1, ZP + 2.1, op="cut")
    out.append(fo)
    cm = P("Connecteur magnétique mâle", FR, "noir", "COM", "Connecteur magnétique 4 contacts, côté robot (contacts à ressort, 2 A)", 2.0)
    cm.box(XF - 3.1, XF - 3.1 + CMAG_P, -CMAG_L, CMAG_L, ZP - CMAG_H, ZP + CMAG_H)
    for y in CMAG_C:
        cm.cyl(0.45, (XF + 0.8, y, ZP), X_, 0.3)                                     # contacts enfoncés de 0,8 mm, outil en place
        cm.cyl(0.4, (XF - 3.1 - CMAG_Q, y, ZP), X_, CMAG_Q + 0.1)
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
XP, YP, ZPN = 22.0, 20.0, 10.0      # axe du pignon de pince (selon Y) ; pignon et crémaillères de YP + 0,5 à YP + 5,5 (repère du corps)
Y_OP = 2.5                          # dessous des oreilles du servo de pince : dessus de son boîtier à 0,5 mm sous les bras des mors
Y_TP = Y_OP + H_OR                  # bout d'arbre du servo de pince
XBF = 35.0           # face avant du corps de pince, dans le repère du corps
OPEN_MM = 15.0       # course de chaque mors (ouverture 60 mm)
DXB = PT - 8.0       # décalage du corps par rapport au repère outil


VIS_PINCE = [(-15.0, -24.65), (-9.5, 24.65), (14.0, 24.0)]       # vis FHC plaque -> corps de pince (y, z)
VIS_POUSSOIR = [(17 * math.cos(math.radians(a)), 17 * math.sin(math.radians(a))) for a in (30, 150, 270)]


def tool_plate(k, frame, vis_pts):
    n = "T%d " % k
    out = []
    p = P(n + "Plaque outil", frame, "coque", "PETG", "6.1 Plaque outil (queue à 3 encoches, rainures de râtelier, connecteur)")
    p.prism_yz(face(w_rect(-PL, PL, -PL, PL, 5)), 0, PT)
    for sy in (-1, 1):
        p.box(3, 8, sy * YG, sy * (PL + 0.1), -PL - 1, PL + 1, op="cut")             # rainures fermées : la fourche retient l'outil
    p.cyl(10, (-8.5, 0, 0), X_, 8.6)                                               # queue de verrouillage Ø20
    p.cone(8.5, 10, (-10, 0, 0), X_, 1.5)                                          # pointe d'entrée
    for a in JAWS:
        jaw_prism(p, a, op="cut", w=W_ENC, prof=ENCOCHE)                          # encoches des 3 mors (pente de 45°)
    p.box(-0.1, 1.0, CON[0] - 0.2, CON[1] + 0.2, CON[2] - 0.2, CON[3] + 0.2, op="cut")   # guidage du connecteur mâle
    # connecteur femelle : logement à sa taille, fosse pour les queues et les soudures ; il porte par ses bouts sur 2,9 mm de matière
    p.box(1.0, 5.1, -9.15, 9.15, ZP - 2.15, ZP + 2.15, op="cut")
    p.box(5.0, 8.0, -5.2, 5.2, ZP - 2.0, ZP + 2.0, op="cut")
    if k == 3:                                                                     # poussoir : la résistance d'identification loge derrière
        p.box(7.9, 10.0, -5.2, 5.2, ZP - 2.0, ZP + 2.0, op="cut")
    else:
        p.cyl(2.5, (6.6, 5.6, ZP), X_, 4.5, op="cut")                              # sortie des fils du connecteur (hors des piliers)
    p.cyl(3.1, (5.5, 0, PL + 0.1), (0, 0, -1), 2.3, op="cut")                      # aimant face au capteur Hall du râtelier
    for y, z in vis_pts:                                                           # vis FHC noyées dans la face d'appui
        passage_m3(p, (0, y, z), X_, PT, tete="FHC", vis="Vis FHC M3 × 16")
    out.append(p)
    cf = P(n + "Connecteur magnétique femelle", frame, "or_", "COM", "Connecteur magnétique 4 contacts, côté outil (pastilles et aimants)", 1.5)
    cf.box(1.1, 1.1 + CMAG_P, -CMAG_L, CMAG_L, ZP - CMAG_H, ZP + CMAG_H)
    for y in CMAG_C:
        cf.cyl(0.4, (1.0 + CMAG_P, y, ZP), X_, CMAG_Q + 0.1)
    out.append(cf)
    out.append(P(n + "Aimant de présence", frame, "acier", "COM", "Aimant néodyme Ø6 × 2 (présence de l'outil sur le râtelier), collé", 0.4)
               .cyl(3.0, (5.5, 0, PL - 2.0), Z_, 2.0))
    return out


ROD_Y = (-20.0, 24.0)                # tubes de guidage des mors (selon Z), de part et d'autre de la pièce saisie
ROD_X = 41.0
HUB = (37.0, 45.0)                   # moyeu des mors autour des tubes


def moyeu_mors(m, z0, z1, y_lit, z_ext=None):
    """Guidage d'un mors sur les 2 tubes, de z0 à z1 (20 mm : sur 5 mm, le mors se coinçait) : deux fourreaux reliés par un
    voile qui passe derrière la pièce saisie ; z_ext : côté du bras, où le moyeu est plein sur 5 mm pour porter le doigt."""
    m.box(36.4, 45.6, -26.0, -15.5, z0, z1)
    m.prism(face(w_poly([(41.0, -15.6), (45.6, -15.6), (41.0, -11.0)])), (0, 0, z0), X_, Y_, z1 - z0)   # dessous à 45°
    m.box(36.4, 45.6, 17.5, y_lit, z0, z1)
    m.box(36.4, 41.5, -15.6, 17.6, z0, z1)
    if z_ext is not None:
        m.box(36.4, 45.6, -15.6, 17.6, min(z_ext, z_ext - 5.0 * (1 if z_ext > 0 else -1)), max(z_ext, z_ext - 5.0 * (1 if z_ext > 0 else -1)))
    for y in ROD_Y:
        m.cyl(3.15, (ROD_X, y, z0 - 0.1), Z_, z1 - z0 + 0.2, op="cut")
        if bas_de(m) is not None:                                                  # mors imprimé couché : voûte en goutte, qui ne
            m.prism_xy(face(w_poly([(ROD_X - 2.22, y - 2.22), (ROD_X + 2.22, y - 2.22), (ROD_X + 0.95, y - 3.5),   # s'affaisse pas
                                    (ROD_X - 0.95, y - 3.5)])), z0 - 0.1, z1 - z0 + 0.2, op="cut")                 # sur le tube


def gripper(k, frame, wide=False):
    """Pince parallèle : servo MG996R couché, pignon 12 dents, 2 crémaillères ; les mors coulissent sur 2 tubes Ø6
    tenus par deux joues à l'avant du corps (principe de la pince du SO-ARM102). Course 15 mm par mors."""
    n = "T%d " % k
    out = tool_plate(k, frame, VIS_PINCE)
    fb = frame.multiply(T(DXB))
    sp = fb.multiply(fr((XP, Y_TP, ZPN), Z_, X_, Y_))                            # servo de pince
    b = P(n + "Corps de pince", fb, TOOL_LOOK[k], "PETG", "6.2 Corps de pince et joues de guidage (servo MG996R)")
    b.prism_yz(face(w_rect(-27.5, 28.5, -38, 38, 6)), 8, XBF - 8)
    b.edges("fillet", [(XBF, 0, 38)], 3.0)
    b.box(7.9, XBF - 3.0, -25.0, 26.0, -36.0, 36.0, op="cut")                      # chambre ouverte côté plaque (montage)
    for sz in (-1, 1):
        b.box(XBF - 3.1, XBF + 0.1, 12.5, 26.0, sz * 14.8, sz * 35.6, op="cut")    # lumières de sortie des bras de mors
        # joue portant les tubes, raccordée au flanc par un gousset à 45° : elle ne tenait que par 1 mm, au congé de l'arête avant
        b.prism_xz(face(w_poly([(XBF - 7.0, sz * 37.0), (XBF - 7.0, sz * 38.0), (XBF - 2.0, sz * 43.0), (HUB[1] + 1.0, sz * 43.0),
                                (HUB[1] + 1.0, sz * 37.0)])), -24.0, 52.0)
    for y in ROD_Y:
        b.cyl(3.05, (ROD_X, y, -43.1), Z_, 86.2, op="cut")
    # Le servo entre par l'arrière, câble compris : le pilier côté arbre est accroché à la paroi avant et encoché au pied pour
    # l'embout de câble, le 3e bossage de vis passe au-dessus de l'oreille, hors de l'axe de ses vis.
    yo = Y_OP                                                                      # dessous des oreilles = dessus des piliers
    piliers_servo(b, sp, -1, -25.5 - Y_TP)                                         # piliers des oreilles, debout sur le fond
    b.box(30.4, XBF - 2.9, -25.5, yo, 24.65 - 3.5, 24.65 + 3.5)
    b.box(13.4, XBF - 3.0, -25.0, -15.8, 21.0, 28.3, op="cut")
    vis_oreilles(b, sp, -1, 10.0)
    b.box(8.0, 14.0, -25.5, yo, -24.65 - 3.5, -24.65 + 3.5)                        # prolongés jusqu'à la plaque : 2 points de vissage
    b.box(8.0, 14.0, -15.8, yo, 24.65 - 3.5, 24.65 + 3.5)
    b.box(8.0, 13.8, 10.4, 17.6, 20.8, 36.5)                                       # troisième bossage, porté par la paroi +Z
    for x in (XP - 5.0, XP + 5.0):
        for z in (-24.65, 24.65):
            b.cyl(3.5, (x, 25.9, z), Y_, 2.8, op="cut")                            # accès du tournevis aux vis d'oreilles
    for y, z in VIS_PINCE:
        insert_m3(b, (8.0, y, z), X_)
    out.append(b)
    for i, y in enumerate(ROD_Y):
        t = P(n + "Tube de guidage %d" % (i + 1), fb, "alu", "ALU", "Tube aluminium Ø6 × 4, longueur 86 (guidage des mors)")
        t.cyl(3.0, (ROD_X, y, -43.0), Z_, 86.0)
        t.cyl(2.0, (ROD_X, y, -43.1), Z_, 86.2, op="cut")
        out.append(t)
    out.append(mg996r(n + "Servo de pince (MG996R)", sp))
    pn = P(n + "Pignon de pince", fb, "gris", "PETG", "6.3 Pignon de pince m1 12 dents (plein)")
    pn.prism_xz(face(w_gear(12, 1.0, XP, ZPN), [w_circle(XP, ZPN, R_PAS)]), YP + 0.5, 5)
    pn.cyl(4.6, (XP, Y_TP, ZPN), Y_, YP + 1.0 - Y_TP)                              # Ø9,2 : sous le pied des crémaillères
    moyeu_servo(pn, sp, r_moy=4.6, vis=8, prise=4.3, r_lam=3.05)                    # tête noyée : la paroi est à 0,5 mm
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
        # Le mors s'imprime couché sur le plan Y = YP + 5,5 (face arrière de la crémaillère) : denture à plat, trous des
        # tubes ronds, moyeu et bras montent du plateau. Le moyeu s'arrête à ce plan (il dépassait de 1,5 mm et faisait
        # flotter tout le reste) : le tube du haut passe dans un trou ouvert de 5,3 mm, qui le tient encore. Seule la
        # tranche du doigt (Y = 14, face non fonctionnelle) demande un support à l'impression : prolonger le doigt
        # jusqu'au plateau le ferait toucher le guide du convoyeur (balayage du 10/12/2026).
        y_lit = YP + 5.5
        if s < 0 and not wide:                                                     # mors B du T1, imprimé le 11/12 : moyeu de 5 mm,
            m.box(HUB[0], HUB[1], -23.0, y_lit, zj - 5.0, zj)                      # trous à aléser à Ø6,3 et rallonge 6.8 collée
            for y in ROD_Y:
                m.cyl(3.05, (ROD_X, y, zj + 0.1), (0, 0, s), 5.2, op="cut")
            ra = P(n + "Rallonge du mors B", fb, "noir", "PETG", "6.8 Rallonge de guidage du mors B, collée")
            moyeu_mors(ra, zj, -0.5, y_lit)
            out.append(ra)
        else:
            moyeu_mors(m, min(s * 0.5, zj + s * 5.0), max(s * 0.5, zj + s * 5.0), y_lit, zj + s * 5.0)
        m.box(HUB[1] - 0.5, XBF + L, -12.0, 14.0, min(zj, zt), max(zj, zt))       # doigt de mors
        if wide:
            m.box(XBF + L - 12, XBF + L, -20.0, 14.0, min(zj, zt), max(zj, zt))
        out.append(m)
        out.append(P(n + "Patin " + key[-1], fb, "courroie", "TPU", "6.6 Patin de mors (TPU 95A)")
                   .box(XBF + L - 20, XBF + L, -8, 8, s * 15.0, s * 15.8))
    return out


def pusher(k, frame):
    n = "T%d " % k
    out = tool_plate(k, frame, VIS_POUSSOIR)
    fb = frame.multiply(T(DXB))
    b = P(n + "Poussoir", fb, TOOL_LOOK[k], "PETG", "6.5 Poussoir passif")
    b.cone(16, 7, (8, 0, 0), X_, 20)
    b.cyl(7, (28, 0, 0), X_, 36)
    b.cone(7, 10, (61.1, 0, 0), X_, 3.0)                                           # dessous à 45° : pas de support
    b.cyl(10, (64, 0, 0), X_, 6)
    b.edges("fillet", [(70, 7.0711, 7.0711)], 3.0)
    b.cyl(22, (8, 0, 0), X_, 6.5)                                                  # bride vissée sur la plaque outil
    for y, z in VIS_POUSSOIR:
        insert_m3(b, (8.0, y, z), X_, 5.5)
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
    for y in (-32.0, 32.0):                                                        # 2 vis FHC dans la potence
        passage_m3(f, (56.0, y, zf), (0, 0, -1), 2.4, tete="FHC", vis="Vis FHC M3 × 6")
    # logement du capteur Hall A3144 (4,1 × 3,0 × 1,5 mm), posé à plat et collé face à l'aimant : ses trois pattes suivent la rainure
    f.box(31.2, 37.2, -7.2, 3.0, zf - 5.6, zf - 2.3)
    f.box(32.05, 36.35, -1.6, 1.6, zf - 5.7, zf - 2.35, op="cut")
    f.box(32.6, 35.8, -7.3, -1.5, zf - 5.7, zf - 2.35, op="cut")
    # ses fils : dessous, le corps de pince passe à 2,3 mm de la fourche et à 3 mm de la potence. Ils remontent donc par une fenêtre et
    # filent à fleur dans une rainure du dessus (le changeur passe à 3 mm), puis descendent derrière la potence, liés à un montant.
    f.box(32.3, 36.1, -16.9, -7.1, zf - 2.5, zf + 0.1, op="cut")
    f.box(36.0, 66.1, -16.9, -13.1, zf - 1.3, zf + 0.1, op="cut")
    fix("Collier de serrage 2,5 mm (modules d'alimentation, câbles)", "Potence râtelier %d" % k, 2)
    out.append(f)
    po = P("Potence râtelier %d" % k, T(K.R_DOCK), "socle", "PETG", "7.2 Potence de râtelier à base frangible")
    po.prism_xy(face(w_rect(46, 66, -40, 40, 4)), 4, zf - 2.4 - 4)
    po.prism_xy(face(w_rect(38, 84, -46, 46, 8)), 0, 4)
    zo = zf - 22.0                                                                 # fenêtre en ogive : le linteau droit de 48 mm
    po.prism_yz(face(w_poly([(-24, 20), (24, 20), (24, zo - 21), (3, zo), (-3, zo), (-24, zo - 21)])), 49, 18, op="cut")   # flottait
    for y in (-32.0, 32.0):
        insert_m3(po, (56.0, y, zf - 2.4), (0, 0, -1))
    for y in (-34.0, 0.0, 34.0):                                                   # 3 vis à bois dans le plateau
        vis_bois(po, (75.0, y, 4.0), (0, 0, -1), 4.0)
    out.append(po)
    out.append(P("Capteur Hall râtelier %d" % k, T(K.R_DOCK), "pcbv", "COM", "Capteur à effet Hall A3144, collé", 1.0)
               .box(32.15, 36.25, -1.5, 1.5, zf - 2.35 - 1.5, zf - 2.35))
    out.append(P("Repère râtelier %d" % k, T(K.R_DOCK), TOOL_LOOK[k], "PLA", "Repère de couleur d'outil (PLA)", None)
               .box(38, 54, -12, 12, zf, zf + 0.6))
    for p in out:
        p.place(K.rz(K.DOCK_ANGLES[k]))
    return out


# ================================================================== 09 bras maître passif (échelle 0,6) : vraies articulations
# Chaque articulation : un 608ZZ dans la pièce « porteuse » (lèvre Ø12,8 côté enfant, logement Ø22 ouvert côté capteur),
# l'axe imprimé Ø7,94 de la pièce « enfant » (épaulement sur la bague intérieure, ergot au bout), le porte-aimant serré sur la
# bague intérieure par une vis CHC M3 inox axiale (l'ergot l'entraîne), un joint torique 8 × 2 qui frotte dans l'alésage du
# support de capteur (le maître garde sa pose quand on le lâche), l'aimant diamétral au bout et l'AS5600 en face, à 1 mm.
# Le support de capteur, vissé sur la face B du porteur, retient le 608 ; le circuit est pincé par les rondelles de ses 2 vis.
# t : abscisse le long de n (de l'enfant vers le porteur), t = 0 sur la face A du porteur. Toutes les pièces du maître sont
# dessinées dans le repère de sa base (pose zéro) ; chacune s'imprime sans support (alésages et axes verticaux sur le plateau).
MJ_LEV, MJ_B, MJ_SUP = 1.5, 8.5, 23.15   # lèvre, face B du porteur (fin du logement du 608), face extérieure du support
MJ_INS, MJ_PCB = 10.3, 21.7              # début du taraudage du porte-aimant (fond de la rainure d'ergot), appui du circuit
MJ_VIS = 15.0                            # vis du support de capteur à ±15 mm de l'axe selon v
MP0 = Placement(K.M_POS, Rotation())
QUAL_AXE = " inox A2 (axe d'articulation du maître)"


def _ml(p, q):
    """Point du repère de base du bras maître (pose zéro) exprimé dans le repère local de la pièce p."""
    return p.F.inverse().multVec(MP0.multVec(_v3(q)))


def _md(p, d):
    return p.F.Rotation.inverted().multVec(_v3(d))


def art(nom, o, n, u):
    """Articulation : point de l'axe sur la face A du porteur, n de l'enfant vers le porteur, u vers la barrette à broches
    de l'AS5600 (côté où partent ses fils), v = n × u (axe des 2 vis du support)."""
    n, u = _u(n), _u(u)
    return dict(nom=nom, o=_v3(o), n=n, u=u, v=n.cross(u))


def jp(J, t, a=0.0, b=0.0):
    return J["o"] + J["n"] * t + J["u"] * a + J["v"] * b


def j_cyl(p, J, r, t0, t1, op=None):
    return p.cyl(r, _ml(p, jp(J, t0)), _md(p, J["n"]), t1 - t0, op=op)


def j_cone(p, J, r0, r1, t0, t1, op=None):
    return p.cone(r0, r1, _ml(p, jp(J, t0)), _md(p, J["n"]), t1 - t0, op=op)


def j_box(p, J, a0, a1, b0, b1, t0, t1, op=None):
    return uvn(p, _ml(p, J["o"]), _md(p, J["u"]), _md(p, J["v"]), _md(p, J["n"]), a0, a1, b0, b1, t0, t1, op=op)


def j_goutte(p, J, r, t0, t1, haut):
    """Pointe à 45° au-dessus d'un alésage d'axe horizontal à l'impression (haut : direction du haut sur le plateau)."""
    h = _u(haut)
    w = h.cross(J["n"])                                  # (w, h, n) direct
    rr = r + 0.05                                        # pans tangents à r + 0,05 : pas d'arête tangente au cercle
    c = rr * math.sqrt(0.5)
    p.prism(face(w_poly([(-c, c), (c, c), (0.0, rr * math.sqrt(2.0))])), _ml(p, jp(J, t0)), _md(p, w), _md(p, h), t1 - t0, op="cut")


def pivot_porteur(p, J, haut=None):
    """Logement du 608ZZ dans le porteur p (matière de t = 0 à 8,5 sur Ø40 au moins) et 2 avant-trous taraudés pour les vis
    du support de capteur. haut : direction du haut à l'impression quand l'axe y est horizontal (alésages en goutte)."""
    j_cyl(p, J, 6.4, -0.1, MJ_LEV + 0.05, op="cut")
    j_cyl(p, J, 11.0, MJ_LEV, MJ_B + 0.1, op="cut")
    if haut is not None:
        j_goutte(p, J, 6.4, -0.1, MJ_LEV + 0.05, haut)
        j_goutte(p, J, 11.0, MJ_LEV, MJ_B + 0.1, haut)
    for b in (-MJ_VIS, MJ_VIS):
        insert_m3(p, _ml(p, jp(J, MJ_B, 0.0, b)), _md(p, J["n"] * -1.0), ecrou=False, maxi=8.0)


def pivot_porte(p, J, t_ext, lv=None):
    """Axe de l'enfant p : épaulement Ø11,5 sur la bague intérieure, axe Ø7,94, ergot dans la rainure du porte-aimant, passage
    de la vis axiale depuis t_ext (< 0). La vis est la plus longue qui garde sa tête noyée dans un lamage partant de t_ext ;
    lv imposé : la tête est dans un vide déjà creusé (pas de lamage)."""
    j_cyl(p, J, 5.75, -0.5, MJ_LEV)
    j_cyl(p, J, 3.97, MJ_LEV, 8.3)
    j_box(p, J, -3.3, 3.3, -1.2, 1.2, 8.3, 10.1)
    if lv is None:
        lv = max(l for l in VIS_ISO if MJ_INS - (l - 4.85) - t_ext >= 3.3 and MJ_INS - (l - 4.85) <= MJ_LEV)
        t_cb = MJ_INS - (lv - 4.85)
        passage_m3(p, _ml(p, jp(J, t_ext)), _md(p, J["n"]), 10.2 - t_ext, tete="CHC", prof_tete=t_cb - t_ext, qual=QUAL_AXE)
    else:
        t_cb = MJ_INS - (lv - 4.85)
        passage_m3(p, _ml(p, jp(J, t_cb)), _md(p, J["n"]), 10.2 - t_cb, qual=QUAL_AXE)
    return t_cb


def as5600(nom, J, t_pcb, frame=None):
    m = P("Maître - capteur " + nom, frame or MP0, "pcbv", "COM", "Capteur magnétique AS5600 (sortie analogique)", 1.5)
    j_box(m, J, -11.5, 11.5, -11.5, 11.5, t_pcb, t_pcb + 1.6)
    j_box(m, J, -2.5, 2.5, -3.0, 3.0, t_pcb - 1.5, t_pcb)          # boîtier SOIC-8 du capteur, face à l'aimant
    return m


def articulation(J):
    """Pièces d'une articulation : (côté porteur : support de capteur, AS5600, 608ZZ), (côté enfant : porte-aimant, joint torique,
    aimant)."""
    k = J["nom"]
    s = P("Maître - support de capteur " + k, MP0, "gris", "PLA", "8.9 Support de capteur AS5600 d'articulation")
    j_cyl(s, J, 20.0, MJ_B, MJ_SUP)
    j_cone(s, J, 6.6, 5.7, MJ_B - 0.1, 9.3, op="cut")                         # entrée chanfreinée du joint torique
    j_cyl(s, J, 5.7, 9.2, 19.8, op="cut")                                    # alésage de friction Ø11,4
    j_box(s, J, -10.0, 11.8, -10.0, 10.0, 19.7, MJ_PCB + 0.05, op="cut")     # creux des composants, broches côté +u
    j_box(s, J, -11.8, 11.8, -11.8, 11.8, MJ_PCB, MJ_SUP + 0.1, op="cut")    # logement du circuit 23 × 23 (dépasse de 0,15)
    for b in (-MJ_VIS, MJ_VIS):                                              # vis + rondelle Ø9 qui pince le bord du circuit
        passage_m3(s, _ml(s, jp(J, 24.0, 0.0, b)), _md(s, J["n"] * -1.0), 24.0 - MJ_B)
    fix("Rondelle M3 large (DIN 9021, Ø9) sur le bord du circuit AS5600", s.name, 2)
    rl = bearing("Maître - roulement " + k, MP0, 11.0, 4.0, 7.0, "Roulement 608ZZ (8 × 22 × 7)",
                 tuple(_ml(s, jp(J, MJ_LEV))), tuple(_md(s, J["n"])))
    c = P("Maître - porte-aimant " + k, MP0, "noir", "PLA", "8.10 Porte-aimant d'articulation (joint torique 8 × 2)")
    j_cyl(c, J, 5.3, MJ_B, 10.5)                                             # collerette serrée sur la bague intérieure
    j_cyl(c, J, 4.0, 10.5, 12.9)                                             # gorge du joint torique
    j_cone(c, J, 4.0, 5.3, 12.9, 14.2)                                       # dessous du rebord à 45° (sans support)
    j_cyl(c, J, 5.3, 14.2, 19.2)
    j_box(c, J, -6.0, 6.0, -1.4, 1.4, MJ_B - 0.1, MJ_INS, op="cut")          # rainure de l'ergot de l'axe
    insert_m3(c, _ml(c, jp(J, MJ_INS)), _md(c, J["n"]), ecrou=False, maxi=5.5)
    j_cyl(c, J, 3.1, 16.6, 19.3, op="cut")                                   # logement de l'aimant Ø6 × 2,5 (collé)
    o = P("Maître - joint torique " + k, MP0, "noir", "COM", "Joint torique 8 × 2 nitrile (friction de l'articulation)", 0.1)
    j_cyl(o, J, 5.7, 10.7, 12.7)
    j_cyl(o, J, 4.0, 10.6, 12.8, op="cut")
    a = P("Maître - aimant " + k, MP0, "acier", "COM", "Aimant diamétral Ø6 × 2,5 (livré avec l'AS5600)", 0.5)
    j_cyl(a, J, 3.0, 16.65, 19.15)
    return [s, as5600(k, J, MJ_PCB), rl], [c, o, a]


def fentes_collier(p, c, le_long, nd, ep):
    """Arrêt de faisceau sans saillie : deux fentes à travers la paroi (épaisseur ep, normale nd côté faisceau) de part et
    d'autre du faisceau qui suit le_long, et une gorge de 1,2 mm au dos où passe le collier."""
    c, a, n = _v3(c), _u(le_long), _u(nd)
    b = n.cross(a)
    for s in (-4.5, 4.5):
        uvn(p, c, a, b, n, -1.5, 1.5, s - 0.8, s + 0.8, -ep - 0.1, 0.1, op="cut")
    uvn(p, c, a, b, n, -1.5, 1.5, -5.3, 5.3, -ep - 0.1, -ep + 1.2, op="cut")
    fix("Collier de serrage 2,5 mm (modules d'alimentation, câbles)", p.name)


def lot_maitre():
    out = []
    Z2, Z3, X4, D5 = K.M_ZS, K.M_ZS + K.M_L1, K.M_L2, K.M_D5
    T = K.M_TRIG + V(X4, 0, Z3)                                   # pivot de la gâchette (repère de base, pose zéro)
    J1 = art("J1", (0, 0, 40.5), Z_, (-1, 0, 0))                  # porteur : tourelle ; enfant : embase
    J2 = art("J2", (0, 30.0, Z2), Y_, (0, 0, -1))                 # porteur : tourelle (joue) ; enfant : bras
    J3 = art("J3", (0, 30.0, Z3), Y_, (0, 0, -1))                 # porteur : avant-bras ; enfant : bras
    J4 = art("J4", (X4, 30.0, Z3), Y_, (-1, 0, 0))                # porteur : avant-bras ; enfant : poignet
    J5 = art("J5", (X4 + D5 - 0.5, 0, Z3), (-1, 0, 0), Y_)        # porteur : palier J5 du poignet ; enfant : poignée
    A = {j["nom"]: articulation(j) for j in (J1, J2, J3, J4, J5)}

    # 8.1 embase : axe J1 en haut, creuse sous un toit à 45°, bride vissée sur le plateau MDF
    e = P("Maître - embase", MP0, "socle", "PLA", "8.1 Embase du bras maître")
    e.cyl(48, (0, 0, 0), Z_, 4)
    e.cyl(36, (0, 0, 4), Z_, 36)
    e.edges("fillet", [(36, 0, 40)], 4.0)
    e.cyl(33, (0, 0, -0.1), Z_, 4.2, op="cut")
    e.cone(33, 3.3, (0, 0, 4), Z_, 29.7, op="cut")
    pivot_porte(e, J1, 32.25 - 40.5)
    for a in (0, 120, 240):
        vis_bois(e, (42 * math.cos(math.radians(a)), 42 * math.sin(math.radians(a)), 4), (0, 0, -1), 4)
    fentes_collier(e, (-40.5, 0, 4), X_, Z_, 4)                    # arrivée de la nappe et des fils des capteurs
    out.append(e)

    # 8.2 tourelle : plateau porteur de J1 (support de capteur dessus) et joue porteuse de J2 (608 en goutte : imprimée debout)
    t = P("Maître - tourelle", MP0, "gris", "PLA", "8.2 Tourelle du maître")
    t.prism_xy(face_union(w_circle(0, 0, 40), w_rect(-30, 30, 0, 38.5, 3)), 40.5, 8.5)
    t.prism_xz(face_union(w_poly([(-26, 46), (26, 46), (20, Z2), (-20, Z2)]), w_circle(0, Z2, 20)), 30.0, 8.5)
    pivot_porteur(t, J1)
    pivot_porteur(t, J2, haut=Z_)
    t.cyl(4, (-30, 12, 49), Z_, 29)                                # poteau de l'élastique de compensation
    t.cone(4, 5.5, (-30, 12, 78), Z_, 1.5)
    t.cyl(5.5, (-30, 12, 79.5), Z_, 2)
    fentes_collier(t, (-8, 38.5, 72), Z_, Y_, 8.5)                 # fils de J2 vers le plateau
    out.append(t)

    # 8.3 bras : enfant de J2 et de J3 (axes vers +Y), imprimé face -Y au plateau
    b = P("Maître - bras", MP0, "gris", "PLA", "8.3 Bras du maître")
    b.prism_xz(face(w_link((0, Z2), 20, (0, Z3), 20)), 21.0, 8.5)
    b.edges("fillet", [(-20, 21.0, (Z2 + Z3) / 2)], 1.5)
    pivot_porte(b, J2, 21.0 - 30.0)
    pivot_porte(b, J3, 21.0 - 30.0)
    b.cyl(2.5, (-13, 20.9, Z2 + 57), Y_, 8.7, op="cut")            # boucle de l'élastique
    fentes_collier(b, (12, 21.0, Z2 + 54), Z_, (0, -1, 0), 8.5)
    out.append(b)
    out.append(P("Maître - élastique de compensation", MP0, "accent", "COM", "Élastique de compensation de gravité", 1.0)
               .cyl(1.5, (-23.5, 12, 74), (10.5, 6.8, 91), math.sqrt(10.5 ** 2 + 6.8 ** 2 + 91 ** 2)))

    # 8.4 avant-bras : porteur de J3 et de J4 (faces A en -Y, supports de capteur en +Y), imprimé face -Y au plateau
    f = P("Maître - avant-bras", MP0, "gris", "PLA", "8.4 Avant-bras du maître")
    f.prism_xz(face(w_link((0, Z3), 20, (X4, Z3), 20)), 30.0, 8.5)
    f.edges("fillet", [(X4 / 2, 38.5, Z3 + 20)], 1.5)
    pivot_porteur(f, J3)
    pivot_porteur(f, J4)
    fentes_collier(f, (X4 / 2, 38.5, Z3 - 9), X_, Y_, 8.5)
    out.append(f)

    # 8.5 poignet : flasque enfant de J4 (imprimé face -Y au plateau) + 8.11 palier J5 vissé dessous (imprimé face A au plateau)
    w = P("Maître - poignet", MP0, "gris", "PLA", "8.5 Poignet du maître")
    w.prism_xz(face_union(w_circle(X4, Z3, 20), w_rect(X4, X4 + D5 - 0.5, Z3 - 20, Z3 + 20, 4)), 21.0, 8.5)
    pivot_porte(w, J4, 21.0 - 30.0)
    pj = P("Maître - palier J5", MP0, "gris", "PLA", "8.11 Palier J5 du poignet")
    pj.prism_yz(face_union(w_circle(0, Z3, 20), w_rect(0, 21.0, Z3 - 20, Z3 + 20, 4)), X4 + D5 - 9.0, 8.5)
    pivot_porteur(pj, J5)
    for s_ in (-12.0, 12.0):                                       # flasque et palier : 2 vis CHC dans le palier
        passage_m3(w, (X4 + D5 - 5.5, 29.5, Z3 + s_), (0, -1, 0), 8.5, tete="CHC", prof_tete=3.4)
        insert_m3(pj, (X4 + D5 - 5.5, 21.0, Z3 + s_), (0, -1, 0), ecrou=False, maxi=8.0)
    out += [w, pj]
    fix("Collier de serrage 2,5 mm (modules d'alimentation, câbles)", "Maître - palier J5", 2)     # deux colliers bout à bout, autour du palier

    # 8.6 poignée : enfant de J5 (axe vers -X), imprimée debout sur son pommeau, l'axe J5 en haut ; tout ce qui déborde vers
    # le plateau (+X) est taillé à 45° (moyeu, joue -Y de la gâchette). La vis axiale se serre par l'alésage Ø7 du manche.
    X0 = X4 + D5
    h = P("Maître - poignée", MP0, "noir", "PLA", "8.6 Poignée de pilotage")
    h.cyl(14, (X0, 0, Z3), X_, 6)                                  # moyeu
    h.cone(14, 11, (X0 + 6, 0, Z3), X_, 3)                         # raccord du moyeu au manche à 45°
    h.cyl(11, (X0 + 9, 0, Z3), X_, 44)                             # manche Ø22
    h.cyl(14, (X0 + 53, 0, Z3), X_, 4)                             # pommeau Ø28 : assise sur le plateau, butée de la main
    h.edges("fillet", [(X0 + 53, 9.8995, Z3 + 9.8995)], 1.5)
    h.prism_xz(face(w_poly([(X0 + 9, Z3), (X0 + 49.5, Z3), (X0 + 49.5, Z3 + 8.5), (X0 + 27, Z3 + 31), (X0 + 9, Z3 + 31)])),
               -6.5, 3.0)                                          # joue -Y de la gâchette, dessous à 45°
    # méplat Y > 3,4 où se visse le support de capteur de gâchette (fin à 45° côté moyeu, pas de plafond à l'impression)
    h.prism(face(w_poly([(X0 + 6.4, 14.5), (X0 + 17.5, 3.4), (X0 + 49.1, 3.4), (X0 + 49.1, 14.5)])), (0, 0, Z3 - 7.5),
            X_, Y_, 22.5, op="cut")                                # arrêté au-dessus du bouton de couplage
    t_cb = pivot_porte(h, J5, None, lv=20)
    h.cyl(3.5, _ml(h, jp(J5, t_cb)), X_, X0 + 57.1 - jp(J5, t_cb).x, op="cut")   # accès à la vis axiale, passage des fils
    # fente de l'alésage au méplat (12/12/2026) : le méplat (y = 3,4) entamait l'alésage (r 3,5) et laissait deux parois de
    # 0 à 0,5 mm ; le canal des fils du capteur en isolait un bout, que Bambu Studio voyait flotter. Bords de la fente à
    # 1,3 et 1,6 mm de paroi ; le bord haut (z' = 3) passe par l'axe du canal, qui débouche dedans sans laisser de lame ;
    # bout côté moyeu à 45° (pas de plafond à l'impression). Le support de capteur 8.12 ne change pas.
    h.prism(face(w_poly([(X0 + 14.0, 0.0), (X0 + 17.5, 3.5), (X0 + 49.1, 3.5), (X0 + 49.1, 0.0)])), (0, 0, Z3 - 2.8),
            X_, Y_, 5.8, op="cut")
    h.cyl(2.5, (X0 + 12, 0, Z3), (0, 0, -1), 12, op="cut")         # sortie des fils sous le manche, vers le poignet
    h.cyl(5.2, (X0 + 34, 0, Z3 - 8), (0, 0, -1), 4, op="cut")      # bouton de couplage, sous le manche (sous les doigts)
    h.cyl(2.0, (X0 + 34, 0, Z3 - 2), (0, 0, -1), 6.2, op="cut")
    h.cyl(1.25, (T.x, -6.6, T.z), Y_, 3.2, op="cut")               # vis-axe de la gâchette, taraudée dans la joue -Y
    fix("Vis CHC M3 × 5 inox A2 (axe de la gâchette, taraudée)", h.name)
    # 8.12 support de capteur de gâchette : plaque imprimée à plat (face -Y au plateau), vissée sur le méplat par 2 vis CHC
    JT = art("gâchette", (T.x, 3.5, T.z), Y_, (0, 0, -1))           # « porteur » : le support ; « enfant » : la gâchette
    sg = P("Maître - support de capteur de gâchette", MP0, "noir", "PLA", "8.12 Support de capteur de gâchette")
    sg.cyl(11, (X0 + 9.5, 0, Z3), X_, 39.5)                        # reprend le segment du manche enlevé par le méplat
    sg.box(X0 + 9, X0 + 50, -12, 3.5, Z3 - 12, Z3 + 12, op="cut")
    sg.prism(face(w_poly([(X0 + 9, 3.0), (X0 + 18.05, 3.0), (X0 + 9, 12.05)])), (0, 0, Z3 - 12), X_, Y_, 24, op="cut")
    sg.box(X0 + 9, X0 + 50, 3.0, 12, Z3 - 12, Z3 - 7.4, op="cut")
    sg.box(X0 + 17.6, X0 + 49, 3.5, 7.95, Z3, Z3 + 10.7)
    sg.box(X0 + 9.5, X0 + 49, 3.5, 7.95, Z3 + 10.6, Z3 + 38.8)
    j_cyl(sg, JT, 4.7, -0.1, 1.2, op="cut")                        # fenêtre du bossage de la gâchette (aimant)
    j_box(sg, JT, -10.0, 11.8, -10.0, 10.0, 1.2, 3.05, op="cut")   # creux des composants
    j_box(sg, JT, -11.8, 11.8, -11.8, 11.8, 3.0, 4.55, op="cut")   # logement du circuit (ouvert vers le haut à l'impression)
    sg.cyl(1.5, (T.x, 5.6, T.z - 11.9), (0, 0, -1), 10.9, op="cut")  # fils du capteur : vers le bas dans la plaque...
    sg.cyl(1.5, (T.x, 5.6, Z3 + 3), (0, -1, 0), 2.2, op="cut")      # ... puis à travers le méplat jusqu'à l'alésage du manche
    h.cyl(1.5, (T.x, 3.5, Z3 + 3), (0, -1, 0), 4.0, op="cut")
    for x_ in (-MJ_VIS, MJ_VIS):                                    # circuit pincé par 2 vis M3 × 5 et rondelles Ø9
        avant_trou(sg, (T.x + x_, 7.95, T.z), (0, -1, 0), 4.2)
    fix("Vis CHC M3 × 5 (circuit AS5600 de la gâchette, taraudée)", sg.name, 2)
    fix("Rondelle M3 large (DIN 9021, Ø9) sur le bord du circuit AS5600", sg.name, 2)
    for x_ in (22.0, 44.0):                                         # support sur le méplat : têtes noyées dans le segment
        passage_m3(sg, (X0 + x_, 11.3, Z3 + 6), (0, -1, 0), 7.8, tete="CHC", prof_tete=5.3)
        insert_m3(h, (X0 + x_, 3.4, Z3 + 6), (0, -1, 0), ecrou=False, maxi=6.0)
    out += [h, sg]
    xb = X0 + 34.0                                                  # homme mort : poussoir tactile 6 × 6 × 7 collé au fond du logement
    out.append(P("Maître - bouton de couplage", MP0, "noir", "COM", "Poussoir tactile 6 × 6 × 7 (homme mort), collé", 0.5)
               .box(xb - 3.0, xb + 3.0, -3.0, 3.0, Z3 - 11.5, Z3 - 8.0).cyl(1.75, (xb, 0, Z3 - 11.4), (0, 0, -1), 3.6))
    cb = P("Maître - capuchon de couplage", MP0, "vert", "PLA", "8.13 Capuchon du bouton de couplage")
    cb.cyl(4.9, (xb, 0, Z3 - 9.2), (0, 0, -1), 6.8)                 # guidé par le logement Ø10,4, collé sur le poussoir
    cb.edges("chamfer", [(xb + 4.9, 0, Z3 - 16.0)], 0.8)
    cb.box(xb - 5.0, xb + 5.0, -3.3, 3.3, Z3 - 12.0, Z3 - 9.1, op="cut")
    cb.cyl(1.8, (xb, 0, Z3 - 11.9), (0, 0, -1), 3.1, op="cut")
    out.append(cb)
    out.append(as5600("de gâchette", JT, 3.0))
    g = P("Maître - gâchette", MP0, "accent", "PLA", "8.7 Gâchette")
    g.prism_xz(face(w_link((T.x, T.z), 5, (T.x + 22, T.z + 3), 3)), -3, 6)
    g.cyl(4.5, (T.x, 3.0, T.z), Y_, 1.5)                            # bossage porte-aimant, guidé dans le support de capteur
    g.cyl(1.7, (T.x, -3.1, T.z), Y_, 2.7, op="cut")                 # palier sur la vis-axe
    g.cyl(3.1, (T.x, 1.9, T.z), Y_, 2.7, op="cut")
    out.append(g)
    out.append(P("Maître - aimant de gâchette", MP0, "acier", "COM", "Aimant diamétral Ø6 × 2,5 (livré avec l'AS5600)", 0.5)
               .cyl(3.0, (T.x, 1.95, T.z), Y_, 2.5))
    for k in ("J1", "J2", "J3", "J4", "J5"):
        out += A[k][0] + A[k][1]
    return out


# ================================================================== 10 cellule : convoyeur, bacs, pupitre
# Repères 10.x (les 2.x, 4.x et 5.x de la V3 faisaient doublon avec le robot).
# Convoyeur et pupitre redessinés le 22/12 : ceux de la V3 n'étaient que des volumes. L'arbre du 28BYJ-48 ne sort que de 10 mm
# (1 mm dans le rouleau), presque rien n'avait de vis et le pupitre était une boîte fermée. Tout se visse maintenant en M3.
# Repère du convoyeur : x en travers (robot du côté -x), y le long de la bande (elle avance vers -y), dessus de bande à 55.
Y_MOT, Y_TEN, Z_ROL, R_ROL, E_BANDE = -60.0, 220.0, 34.0, 19.0, 2.0
D_CV = T(0, 0, -500.0)                       # construit loin du robot : les vis sont associées aux avant-trous par leur position
E_PAT = 4.5                                  # épaisseur des pattes vissées (vis M3 × 10 dans les 6 mm du flasque)
RFID_Y = (-24.0, 44.0)                       # support du RC522 : décalé pour que l'antenne soit sous la pièce prise (y = 0)
# Les têtes des vis M3 dépassent de 3 mm des flasques. Le 25/12, avec les vis dans la CAO : celle du lecteur RFID (y 34, z 44) était
# dans la patte du guide, alors à y 40, et la vis basse de la traverse y 175 (z 26) dans l'équerre, alors haute de 25 mm.
Y_PAT = (50.0, 130.0)                        # pattes du guide 10.6 (largeur 14)
H_EQ = 21.0                                  # hauteur des équerres 10.7 (leur vis est à z = 15)


def lot_convoyeur():
    out = []
    pl = K.station(K.PHI_PICK).multiply(T(0, 0, 500.0))

    def mk(name, look, mat, ref, mass=None):
        p = P(name, D_CV, look, mat, ref, mass)
        out.append(p)
        return p
    vis_taraude = lambda p, pt, d, maxi=6.0: insert_m3(p, pt, d, ecrou=False, maxi=maxi)
    profil = lambda: face(w_rect_top(-85, 245, 0, 60, 10))
    for s, nm in ((1, "extérieur"), (-1, "côté robot")):
        ext, dedans = s * 36.0, (-s, 0, 0)
        # flasque en deux moitiés imprimées à plat, à mi-bois sous la traverse y = 90 (d'un seul tenant, 328 mm)
        a = mk("Flasque convoyeur %s - moitié moteur" % nm, V3.LOOK["smoke"], "PLA", "10.3 Flasque de convoyeur, moitié moteur")
        a.prism_yz(profil(), min(s * 30, ext), 6)
        a.box(s * 29, s * 37, 99.8, 246, -1, 61, op="cut")
        a.box(s * 29, s * 33.1, 79.8, 101, -1, 61, op="cut")                     # languette extérieure de 2,9 mm
        if s > 0:
            a.cyl(6.75, (29, Y_MOT, Z_ROL), X_, 8, op="cut")                      # moyeu du rouleau et collerette du moteur
            for dy in (-17.5, 17.5):
                avant_trou(a, (ext, Y_MOT + dy, Z_ROL - 8), dedans, 6.0)
            fix("Vis CHC M3 × 6 (oreilles du moteur 28BYJ-48)", a.name, 2)
            fix("Rondelle M3 (DIN 125, Ø7) sous les vis du moteur 28BYJ-48", a.name, 2)
            for z in (40, 47):
                vis_taraude(a, (ext, -15, z), dedans)                             # support du capteur IR
        else:                                                                     # axe imprimé du rouleau d'entraînement (608)
            a.cyl(5.75, (-30.5, Y_MOT, Z_ROL), X_, 3.2)
            a.cyl(3.97, (-27.5, Y_MOT, Z_ROL), X_, 6.6)
            a.cone(3.97, 3.4, (-20.9, Y_MOT, Z_ROL), X_, 0.6)
        a.prism_yz(face(w_link((30, 24), 9, (44, 24), 9)), min(s * 29, s * 37), 8, op="cut")     # fils du lecteur RFID
        for y in (56, 63):                                                        # collier : tient les fils au-dessus du retour de bande
            a.box(s * 29, s * 37, y, y + 2, 25, 31, op="cut")
        for y in (2, 34):
            passage_m3(a, (ext, y, 44), dedans, 6)                                # support du lecteur RFID
        for z in (26, 42):
            passage_m3(a, (ext, 90, z), dedans, 6)                                # traverse, à travers les deux languettes
        vis_taraude(a, (ext, 10, 15), dedans)                                     # équerre
        vis_taraude(a, (ext, Y_PAT[0], 50), dedans)                               # guide
        b = mk("Flasque convoyeur %s - moitié tendeur" % nm, V3.LOOK["smoke"], "PLA", "10.4 Flasque de convoyeur, moitié tendeur")
        b.prism_yz(profil(), min(s * 30, ext), 6)
        b.box(s * 29, s * 37, -86, 80.0, -1, 61, op="cut")
        b.box(s * 33.0, s * 37, 79, 100.0, -1, 61, op="cut")                     # languette intérieure de 3 mm
        b.box(s * 35.5, s * 45, 186, 196, 27, 41)                                 # écrou de la vis de tension, taraudé
        avant_trou(b, (s * 40.5, 186, Z_ROL), Y_, 10.0)
        fix("Vis CHC M3 × 25 noire (tension de la bande)", b.name)
        b.prism_yz(face(w_link((214, Z_ROL), 6.3, (226, Z_ROL), 6.3)), min(s * 29, s * 37), 8, op="cut")
        b.cyl(9, (s * 29, 132, 24), (s, 0, 0), 8, op="cut")
        for z in (26, 42):
            b.cyl(R_PAS, (s * 29, 90, z), (s, 0, 0), 5, op="cut")
            passage_m3(b, (ext, 175, z), dedans, 6)
        for dz in (-13, 13):
            vis_taraude(b, (ext, Y_TEN, Z_ROL + dz), dedans)                      # serrage du palier tendeur
        vis_taraude(b, (ext, 180, 15), dedans)
        vis_taraude(b, (ext, Y_PAT[1], 50), dedans)
        # palier du rouleau tendeur : axe imprimé Ø7,94, réglé par la vis de tension puis serré par 2 vis dans des lumières
        t = mk("Palier tendeur %s" % nm, "accent", "PLA", "10.5 Palier du rouleau tendeur (axe imprimé)")
        t.box(ext, s * 41, Y_TEN - 14, Y_TEN + 14, Z_ROL - 18, Z_ROL + 18)
        t.cyl(5.75, (s * 36.5, Y_TEN, Z_ROL), dedans, 9.2)
        t.cyl(3.97, (s * 27.5, Y_TEN, Z_ROL), dedans, 6.6)
        t.cone(3.97, 3.4, (s * 20.9, Y_TEN, Z_ROL), dedans, 0.6)
        for dz in (-13, 13):
            t.prism_yz(face(w_link((Y_TEN - 6, Z_ROL + dz), 1.75, (Y_TEN + 6, Z_ROL + dz), 1.75)), min(s * 35, s * 42), 7, op="cut")
            passage_m3(t, (s * 41, Y_TEN, Z_ROL + dz), dedans, 5)
        fix("Rondelle M3 (DIN 125, Ø7) sous les vis du palier tendeur", t.name, 2)
        # guide de centrage : posé sur le chant des flasques, deux pattes vissées ; il relie aussi les deux moitiés
        g = mk("Guide de centrage %s" % nm, "coque", "PLA", "10.6 Guide de centrage")
        g.prism_xy(face(w_poly([(s * 30.5, -30), (s * 16.5, -30), (s * 16.5, 150), (s * 28, 200), (s * 30.5, 200)])), 56, 7)
        g.box(s * 29.9, s * 36, -30, 200, 60, 63)
        g.box(s * 29.9, s * 31, -31, 201, 55, 60, op="cut")
        for y in Y_PAT:
            g.box(s * 35.5, s * (36 + E_PAT), y - 7, y + 7, 60, 63)
            g.box(ext, s * (36 + E_PAT), y - 7, y + 7, 44, 63)
            passage_m3(g, (s * (36 + E_PAT), y, 50), dedans, E_PAT)
        for yc in (10, 180):
            q = mk("Équerre %s y%d" % (nm, yc), "coque", "PLA", "10.7 Équerre de fixation")
            q.prism_xz(face(w_poly([(s * 36, 0), (s * 54, 0), (s * 54, E_PAT), (s * (36 + E_PAT), E_PAT), (s * (36 + E_PAT), H_EQ), (s * 36, H_EQ)])),
                       yc - 10, 20)
            vis_bois(q, (s * 47.5, yc, E_PAT), (0, 0, -1), E_PAT)
            passage_m3(q, (s * (36 + E_PAT), yc, 15), dedans, E_PAT)
    for y, drive, nm, look in ((Y_MOT, True, "Rouleau d'entraînement", "accent"), (Y_TEN, False, "Rouleau tendeur", "coque")):
        r = mk(nm, look, "PLA", ("10.1 " if drive else "10.2 ") + nm)
        r.cyl(R_ROL, (-27, y, Z_ROL), X_, 54)
        r.cone(R_ROL + 1.7, R_ROL, (-27, y, Z_ROL), X_, 1.7)                     # rebords à 45° : la bande (50 mm) reste centrée
        r.cone(R_ROL + 1.7, R_ROL, (27, y, Z_ROL), (-1, 0, 0), 1.7)
        for sx in ((-1,) if drive else (-1, 1)):                                  # logement du 608, fond conique sans support
            r.cyl(11.05, (sx * 27.1, y, Z_ROL), (-sx, 0, 0), 6.85, op="cut")      # le chanfrein du 608 s'appuie sur le cône
            r.cone(11.05, 2.55, (sx * 20.25, y, Z_ROL), (-sx, 0, 0), 8.5, op="cut")
        if drive:                                                                 # moyeu traversant le flasque, sur l'arbre à 2 plats
            r.cyl(6.0, (26.5, y, Z_ROL), X_, 7.7)
            r.prism_yz(face_common(w_circle(y, Z_ROL, 2.6), w_rect(y - 1.58, y + 1.58, Z_ROL - 4, Z_ROL + 4)), 24.8, 9.5, op="cut")
            r.cyl(2.65, (31.9, y, Z_ROL), X_, 2.4, op="cut")
            r.cone(2.65, 3.2, (33.7, y, Z_ROL), X_, 0.55, op="cut")
    for i, (x, y) in enumerate(((-27, Y_MOT), (-27, Y_TEN), (20, Y_TEN))):
        out.append(bearing("Roulement 608 n°%d" % (i + 1), D_CV, 11.0, 4.0, 7.0, "Roulement 608ZZ (8 × 22 × 7)", (x, y, Z_ROL), X_, ch=0.3))
    ch = lambda r: face(w_link((Y_MOT, Z_ROL), r, (Y_TEN, Z_ROL), r), [w_link((Y_MOT, Z_ROL), R_ROL, (Y_TEN, Z_ROL), R_ROL)])
    mk("Bande de convoyeur", "courroie", "CAOUT", "Bande 50 mm, développé 680").prism_yz(ch(R_ROL + E_BANDE), -25, 50)
    for yc in (90, 175):                                                          # traverses : 2 vis de chaque côté, 2 pour la sole
        t = mk("Traverse y%d" % yc, "coque", "PLA", "10.8 Traverse")
        t.box(-30, 30, yc - 8, yc + 8, 18, 50)
        for s in (-1, 1):
            for z in (26, 42):
                vis_taraude(t, (s * 30, yc, z), (-s, 0, 0), 9.0)
            vis_taraude(t, (s * 10, yc, 50), (0, 0, -1), 9.0)
    # lecteur RFID : cadre ouvert dessous (composants, quartz et broches vers le bas), le circuit est tenu par la sole
    y0, y1 = RFID_Y
    sr = mk("Support lecteur RFID", "coque", "PLA", "10.10 Support lecteur RFID")
    sr.box(-30, 30, y0, y1, 40, 50)
    # le circuit (1,6 mm) affleure le dessus : la sole le serre. Quatre picots d'une couche s'écrasent s'il est un peu plus épais
    sr.box(-20.1, 20.1, y0 + 3.7, y1 - 3.7, 48.2, 50.1, op="cut")
    sr.box(-18.2, 18.2, y0 + 5.5, y1 - 5.5, 39.9, 48.3, op="cut")
    for sx in (-1, 1):
        for y in (y0 + 14.0, y1 - 14.0):
            sr.box(sx * 18.6, sx * 19.6, y - 0.4, y + 0.4, 48.1, 48.4)
    for s in (-1, 1):
        for y in (2, 34):
            vis_taraude(sr, (s * 30, y, 44), (-s, 0, 0), 9.0)
        vis_taraude(sr, (s * 25, 18, 50), (0, 0, -1), 8.0)
    rf = mk("Lecteur RFID RC522", "pcb", "COM", "Module RFID RC522", 9.0)
    rf.box(-19.75, 19.75, y0 + 4, y1 - 4, 48.4, 50.0)
    rf.box(-6, 6, 8, 20, 46.9, 48.5)
    rf.box(-10.2, 10.2, 35.6, 38.1, 37.5, 48.5)                                   # barrette de 8 broches
    rf.box(-10.2, 10.2, 36.0, 37.7, 49.9, 51.4)                                   # ses soudures, dans le creux de la sole
    so = mk("Sole de glissement", "gris", "PLA", "10.9 Sole de glissement")
    so.box(-29.8, 29.8, -36, 196, 50, 53)
    so.box(-11.0, 11.0, 34.8, 38.9, 49.9, 51.6, op="cut")                         # au-dessus des soudures du lecteur RFID
    for x, y in ((-10, 90), (10, 90), (-10, 175), (10, 175), (-25, 18), (25, 18)):
        passage_m3(so, (x, y, 53), (0, 0, -1), 3, tete="FHC")
    so.edges("chamfer", [(0, 196, 53), (0, -36, 53)], 1.2)                        # la bande ne bute pas sur le bord d'entrée
    # moteur 28BYJ-48, cotes de la fiche Kiatronics : arbre Ø5 à 2 plats de 3 mm, sorti de 10 mm, à 8 mm du centre du corps
    mo = mk("Moteur pas-à-pas", "acier", "COM", "Moteur pas-à-pas 28BYJ-48", 32.0)
    mo.cyl(14, (36, Y_MOT, Z_ROL - 8), X_, 19)
    mo.prism_yz(face(w_link((Y_MOT - 17.5, Z_ROL - 8), 3.5, (Y_MOT + 17.5, Z_ROL - 8), 3.5)), 36, 0.9)
    for dy in (-17.5, 17.5):
        mo.cyl(2.1, (35, Y_MOT + dy, Z_ROL - 8), X_, 3, op="cut")
    mo.cyl(4.5, (34.5, Y_MOT, Z_ROL), X_, 2.0)
    mo.cyl(2.5, (32, Y_MOT, Z_ROL), X_, 3.0)
    mo.prism_yz(face_common(w_circle(Y_MOT, Z_ROL, 2.5), w_rect(Y_MOT - 1.5, Y_MOT + 1.5, Z_ROL - 4, Z_ROL + 4)), 26, 6.5)
    mo.box(37, 52, Y_MOT - 7.3, Y_MOT + 7.3, Z_ROL - 25, Z_ROL - 20)
    # capteur infrarouge : la carte (environ 32 × 14) se visse dans la lumière ou se tient par un collier dans les encoches
    si = mk("Support capteur IR", "coque", "PLA", "10.11 Support capteur IR")
    xp = 36 + E_PAT
    si.prism_xz(face(w_poly([(36, 36), (xp, 36), (xp, 53), (xp + 11, 64), (69, 64), (69, 67), (36, 67)])), -22, 14)
    for z in (40, 47):
        passage_m3(si, (xp, -15, z), (-1, 0, 0), E_PAT)
    si.prism_xy(face(w_link((55, -15), 1.7, (64, -15), 1.7)), 60, 8, op="cut")
    for y in (-22, -8):
        si.box(46.5, 50, y - 1.2, y + 1.2, 50, 68, op="cut")
    fix("Collier de serrage 2,5 mm (modules d'alimentation, câbles)", si.name)
    fix("Vis CHC M3 × 10 (capteur infrarouge, dans la lumière)", si.name)
    fix("Écrou M3 (DIN 934) du capteur infrarouge", si.name)
    ir = mk("Capteur IR", "pcb", "COM", "Capteur infrarouge d'obstacle", 4.0)
    ir.box(36, 68, -22, -8, 67, 68.6)
    ir.box(44, 62, -20, -10, 68.6, 72)
    for y in (-18.5, -11.5):
        ir.cyl(2.5, (30, y, 70.9), X_, 7)                         # la LED mord de 0,2 mm dans le circuit : seulement tangente, elle resterait un corps à part
    for p in out:
        p.place(pl)
    return out


def panneau_incline(D, H0, H1, e):
    """Repère d'un panneau incliné d'épaisseur e, haut de H0 devant (y = 0) et H1 derrière (y = D) : onf(u, v, w), w = 0 sur la face
    avant ; zi(y) : hauteur du dessous du panneau ; sur(pièce, contour, u, v, w0, longueur, op) : prisme normal au panneau."""
    pente, h = (H1 - H0) / D, math.hypot(D, H1 - H0)
    cs, sn = D / h, (H1 - H0) / h
    FX, FY, FN = V(1, 0, 0), V(0, cs, sn), V(0, -sn, cs)

    def onf(u, v, w):
        return V(0, 0, H0) + FX * u + FY * v + FN * w

    def sur(p, wire, u, v, w0, dist, op=None):
        p.prism(face(wire), onf(u, v, w0), FX, FY, dist, op)
    return onf, (lambda y: H0 + pente * y - e / cs), sur, FN


def boite_inclinee(s, W, D, H0, H1, e, zi):
    """Boîtier ouvert dessous, à parois d'épaisseur e, sous un panneau incliné (imprimé panneau sur le plateau, sans support)."""
    s.prism_yz(face(w_poly([(0, e), (D, e), (D, H1), (0, H0)])), 0, W)
    s.prism_yz(face(w_poly([(e, -1), (D - e, -1), (D - e, zi(D - e)), (e, zi(e))])), e, W - 2 * e, op="cut")


def poteaux(s, coins, a, e, zi):
    """Poteaux carrés pleine hauteur (demi-côté a) où se vissent les 4 vis du fond."""
    for x, y in coins:
        s.prism_yz(face(w_poly([(y - a, e), (y + a, e), (y + a, zi(y + a) + 0.5), (y - a, zi(y - a) + 0.5)])), x - a, 2 * a)
        insert_m3(s, (x, y, e), Z_, ecrou=False, maxi=12.0)


def lot_pupitre():
    """Pupitre incliné ouvert dessous : tout se monte par le fond, tenu par 4 vis ; les deux oreilles du fond se vissent sur la
    table. Boîtier imprimé panneau sur le plateau. Hauteurs 40 et 70 mm : un arrêt d'urgence Ø22 dépasse de 43 mm derrière le
    panneau (fiche Schneider XB7), un bouton Ø16 d'environ 30."""
    out = []
    U = T(150, -470, 0)
    W, D, H0, H1, e = 200.0, 100.0, 40.0, 70.0, 3.0
    onf, zi, sur_panneau, FN = panneau_incline(D, H0, H1, e)
    s = P("Boîtier de pupitre", U, V3.LOOK["box"], "PLA", "10.14 Boîtier de pupitre (ouvert dessous)")
    boite_inclinee(s, W, D, H0, H1, e, zi)
    coins = [(x, y) for x in (e + 4.5, W - e - 4.5) for y in (e + 4.5, D - e - 4.5)]
    poteaux(s, coins, 5.0, e, zi)
    LCD, AU = (55, 62), (150, 66)
    KCD = [(80, 20), (175, 21)]                                                   # interrupteurs à bascule KCD1 : sélecteur, général
    BP = [(110, 20, "vert", "Marche"), (140, 20, "bleu", "Réarmement")]
    LED = [(20, "jaune", "yellow"), (35, "rouge", "red"), (50, "bleu", "blue")]
    # afficheur prêté : Waveshare LCD1602 I2C, cotes de sa fiche. Son cadre (71,3 × 26,8, haut de 8,1 mm devant le circuit) se cache
    # derrière la fenêtre, à 0,2 mm du panneau ; l'ancien logement, prévu pour un cadre de 7 mm, était trop petit de 0,9 mm en
    # profondeur et de 0,1 mm en hauteur (trouvé le 24/12, avant impression).
    Z_LCD = -11.3                                                                 # face avant du circuit
    for su in (-1, 1):
        for sv in (-1, 1):
            q = onf(LCD[0] + 40.0 * su, LCD[1] + 12.5 * sv, Z_LCD)
            s.cyl(3.4, q, FN, -Z_LCD - 2.5)
            insert_m3(s, q, FN, ecrou=False, maxi=9.3)
    fix("Vis CHC M3 × 10 (afficheur LCD)", s.name, 4)
    sur_panneau(s, w_rect(-33, 33, -8.5, 9.5), LCD[0], LCD[1], -4, 5, op="cut")   # zone lisible 64,5 × 16, décalée de 0,5 mm
    s.edges("chamfer", [onf(LCD[0] + u, LCD[1] + v, 0) for u, v in ((0, -8.5), (0, 9.5), (-33, 0), (33, 0))], 2.0)
    s.cyl(11.25, onf(AU[0], AU[1], -5), FN, 7, op="cut")
    for u, v, _c, _n in BP:                                                       # 2 boutons Ø16
        s.cyl(8.1, onf(u, v, -5), FN, 7, op="cut")
    for u, v in KCD:                                                              # découpes 12,9 × 19,2, panneau aminci à 1,8 mm
        sur_panneau(s, w_rect(-6.45, 6.45, -9.6, 9.6), u, v, -5, 7, op="cut")     # pour que leurs languettes s'enclenchent
        sur_panneau(s, w_rect(-8.5, 8.5, -11.75, 11.75), u, v, -4.5, 2.7, op="cut")
    for u, _c, _n in LED:
        s.cyl(2.6, onf(u, 20, -5), FN, 7, op="cut")
    for x0, x1 in ((92, 128), (171, 186)):                                        # nappe et câble du moteur ; câbles 12 V
        s.box(x0, x1, D - e - 1, D + 1, -1, 14, op="cut")
    out.append(s)
    fd = P("Fond de pupitre", U, "gris", "PLA", "10.15 Fond de pupitre (4 vis)")
    fd.box(0, W, 0, D, 0, e)
    for x, y in coins:
        passage_m3(fd, (x, y, 0), Z_, e, tete="FHC")
    for x0, xv in ((-14, -7), (W - 1, W + 7)):                                    # oreilles : vis à bois dans la table
        fd.box(x0, x0 + 15, 35, 65, 0, e)
        vis_bois(fd, (xv, 50, e), (0, 0, -1), e)
    # Circuits nus sur appuis de 3 mm (les soudures passent dessous). Le module relais coupe le 12 V des servos ; le driver du
    # moteur se tient par son collier même si le modèle prêté est plus petit.
    rl_ = logement(fd, (20.0, 47.0, e), X_, Y_, Z_, RELAIS, lev=3.0, appui=2.5)[0]
    ul_ = logement(fd, (18.0, 8.0, e), X_, Y_, Z_, ULN, lev=3.0, appui=2.5)[0]
    CP = (113.25, 61.4, e)                                                        # carte P : nappe de l'embase, boutons, afficheur, LED
    plots_carte(fd, CP, Y_, X_, Z_, 20, 12)
    for x, y in ((110.0, 91.6), (179.0, 86.0)):
        passant(fd, (x, y, e), Y_, X_, Z_)                                        # arrêts de traction : nappe, câbles 12 V
    out.append(fd)
    out.append(module("Driver ULN2003", U, "Driver ULN2003", 7.0, ul_, X_, Y_, Z_, [(0, ULN[0], 0, ULN[1], 0, 1.6), (3, 17, 20, 30, 1.5, ULN[2])]))
    out.append(module("Module relais 12 V", U, "Module relais 30 A, bobine 12 V (coupe le 12 V des servos à l'arrêt d'urgence)", 40.0, rl_, X_, Y_, Z_,
                      [(0, RELAIS[0], 0, RELAIS[1], 0, 1.6), (2, 12, 4, 36, 1.5, 14), (24, 56, 6, 34, 1.5, RELAIS[2]), (61, 70, 8, 32, 1.5, 12)]))
    out.append(carte_pastilles("Carte P (pupitre)", U, "Carte à pastilles 51 × 31 mm (à découper et à souder)", 20.0, CP, Y_, X_, Z_, 20, 12,
                               [(6.0, 17.0, -13.0, 9.0, 14.0), (-17.0, 3.0, -8.0, -1.0, 14.0), (-17.0, 3.0, 2.0, 9.0, 14.0)]))
    l = P("Écran LCD 16x2", U, "vert", "COM", "Écran LCD 16x2 I2C", 35.0)           # Waveshare LCD1602 I2C Module
    sur_panneau(l, w_rect(-43.5, 43.5, -16, 16, 3.5), LCD[0], LCD[1], Z_LCD - 1.6, 1.6)
    sur_panneau(l, w_rect(-35.7, 35.6, -12.9, 13.9), LCD[0], LCD[1], Z_LCD - 0.1, 8.2)
    sur_panneau(l, w_poly([(35.5, -8), (40.1, -3.5), (40.1, 3.5), (35.5, 8)]), LCD[0], LCD[1], Z_LCD - 0.1, 3.7)   # rétroéclairage
    sur_panneau(l, w_rect(-31, 38, -13, 13), LCD[0], LCD[1], Z_LCD - 4.9, 3.4)     # composants du dos
    sur_panneau(l, w_rect(-40.5, -31, -6, 6), LCD[0], LCD[1], Z_LCD - 9.5, 8.0)    # connecteur PH2.0 et sa fiche
    for su in (-1, 1):
        for sv in (-1, 1):
            l.cyl(3.0, onf(LCD[0] + 40.0 * su, LCD[1] + 12.5 * sv, Z_LCD - 3.8), FN, 2.3)
            l.cyl(1.6, onf(LCD[0] + 40.0 * su, LCD[1] + 12.5 * sv, Z_LCD - 4.0), FN, 4.2, op="cut")
    out.append(l)
    a = P("Arrêt d'urgence - corps", U, "jaune", "COM", "Bouton d'arrêt d'urgence Ø22 à accrochage, contact NF", 30.0)
    a.cyl(11, onf(AU[0], AU[1], -13), FN, 13)
    a.cyl(14.5, onf(AU[0], AU[1], 0), FN, 3)
    a.cyl(14.0, onf(AU[0], AU[1], -7), FN, 3.9)                                   # écrou, sous le panneau
    sur_panneau(a, w_rect(-18.7, 18.7, -15, 15), AU[0], AU[1], -50.0, 38.0)       # bloc de contact
    out += [a, P("Arrêt d'urgence - coup de poing", U, "rouge", "COM", "Bouton d'arrêt d'urgence Ø22", 10.0).cyl(19.95, onf(AU[0], AU[1], 3), FN, 18)]
    for u, v, c, nm in BP:
        q = P("Bouton %s" % nm, U, c, "COM", "Bouton poussoir Ø16", 8.0)
        q.cyl(8, onf(u, v, -30), FN, 36)
        q.cyl(9.5, onf(u, v, 0), FN, 1.5)
        out.append(q)
    for u, c, en in LED:
        out.append(P("LED %s" % en, U, c, "COM", "LED 5 mm", 0.3).cyl(2.5, onf(u, 20, -4), FN, 7))
    for (u, v), nm, ref, c in zip(KCD, ("Sélecteur AUTO / MIMIC", "Interrupteur général"),
                                  ("Interrupteur à bascule KCD1 : sélecteur AUTO / MIMIC", "Interrupteur à bascule KCD1 : 12 V général"), ("accent", "noir")):
        k = P(nm, U, c, "COM", ref, 5.0)
        sur_panneau(k, w_rect(-6.3, 6.3, -9.4, 9.4), u, v, -13.0, 13.1)
        sur_panneau(k, w_rect(-7.5, 7.5, -10.5, 10.5), u, v, 0, 2.0)
        sur_panneau(k, w_rect(-5.0, 5.0, -8.0, 8.0), u, v, 1.9, 2.1)
        sur_panneau(k, w_rect(-2.4, 2.4, -7.0, 7.0), u, v, -22.0, 9.1)            # cosses
        out.append(k)
    return out


# Matériel prêté par l'IUT, coté sur les documents officiels, rien n'est repris de mémoire.
# Écran Adafruit 1770 (fichiers de la carte) : origine au centre du circuit, x à droite et y vers le haut, vu de l'arrière.
# Uno R4 WiFi (fiche ABX00087, plan p. 19 et vue de dessus p. 8) : origine au coin USB / broches analogiques, vue de dessus.
TFT_X, TFT_Y, TFT_VIS = 28.575, 38.1, 34.0        # trous Ø3,0 des oreilles ; axe des vis, juste à côté des oreilles (bord à 31,24)
UNO_VIS = [(66.04, 7.62), (66.04, 35.56)]         # les deux seuls trous où une tête de vis M3 a la place
UNO_PICOTS = [(13.97, 2.54), (15.24, 50.8)]       # tête de vis contre la prise jack, ou contre le connecteur : picots
UNO_PINCE = (7.0, -2.4)                           # vis et rondelle Ø9 qui pincent le bord du circuit, devant la prise jack


def lot_console():
    """Boîtier de l'écran tactile, à gauche du bras jumeau : même dessin que le pupitre, ouvert dessous, fermé par un fond à 4 vis.
    L'écran est en portrait, broches SPI en haut. Sa dalle passe entière dans la fenêtre et affleure : une dalle résistive pressée
    par un cadre se croit touchée en permanence, et sa hauteur exacte ne compte plus. Il est tenu par ses quatre oreilles, un
    picot dans chaque trou et une rondelle qui pince le bord : rien n'est percé ni collé sur le matériel prêté.
    L'Uno R4 est à plat sur le fond, prise USB-C dans le côté gauche."""
    out = []
    U = T(-447, -475, 0)
    W, D, H0, H1, e = 88.0, 104.0, 40.0, 86.0, 3.0
    onf, zi, sur, FN = panneau_incline(D, H0, H1, e)
    uc, vc, wp = W / 2, 56.85, -5.0                                               # centre de l'écran ; face avant de son circuit
    rv = lambda x0, x1, y0, y1, r=0.0: w_rect(x0, x1, -y1, -y0, r)                # rectangle donné dans le repère de l'écran
    ec = lambda x, y, w: onf(uc + x, vc - y, w)
    X0, Y0, ZU = 5.5, 21.0, 8.0                                                   # Uno R4 : coin et dessous du circuit
    un = lambda x, y, z=0.0: V(X0 + x, Y0 + y, ZU + z)
    s = P("Boîtier d'écran tactile", U, V3.LOOK["box"], "PLA", "10.17 Boîtier de l'écran tactile (ouvert dessous)")
    boite_inclinee(s, W, D, H0, H1, e, zi)
    coins = [(x, y) for x in (e + 3.5, W - e - 3.5) for y in (e + 3.5, D - e - 3.5)]
    poteaux(s, [c for c in coins if c[1] < D / 2], 4.0, e, zi)
    for x, y in coins:                                                            # poteaux arrière courts : pleine hauteur, ils bouchaient l'accès
        if y > D / 2:                                                             # aux deux vis hautes de l'écran (trouvé le 24/12). Pente à 45° à l'impression
            s.prism_yz(face(w_poly([(y - 4.0, e), (y + 4.0, e), (y + 4.0, 37.0), (y - 4.0, 16.5)])), x - 4.0, 8.0)
            insert_m3(s, (x, y, e), Z_, ecrou=False, maxi=12.0)
    sur(s, rv(-25.4, 25.4, -35.16, 34.84, 0.8), uc, vc, -4.0, 5.0, op="cut")      # fenêtre : 0,4 mm autour de la dalle (50 × 69,2)
    sur(s, rv(-26.0, 26.0, -36.8, 35.4, 1.0), uc, vc, -4.0, 2.8, op="cut")        # derrière une lèvre de 1,2 mm : place du câble plat
    for y in (-TFT_Y, TFT_Y):                                                     # soudures des deux rangées de broches
        sur(s, rv(-26.0, 26.0, y - 1.8, y + 1.8), uc, vc, -4.0, 2.0, op="cut")
    s.edges("chamfer", [ec(0, 34.84, 0), ec(0, -35.16, 0), ec(25.4, 0, 0), ec(-25.4, 0, 0)], 0.6)
    for sx in (-1, 1):
        for y in (-TFT_Y, TFT_Y):
            for x0, w0 in ((26.2, wp), (31.6, wp - 1.5)):                         # appui de l'oreille ; talon, 0,1 mm plus bas que le circuit
                sur(s, rv(min(sx * x0, sx * 41.5), max(sx * x0, sx * 41.5), y - 4.7, y + 4.7), uc, vc, w0, -2.5 - w0)
            s.cyl(R_PICOT, ec(sx * TFT_X, y, wp - 1.4), FN, 2.0)
            insert_m3(s, ec(sx * TFT_VIS, y, wp - 1.5), FN, ecrou=False, maxi=5.5)
    fix("Vis CHC M3 × 6 (écran tactile, taraudée)", s.name, 4)
    fix("Rondelle M3 large (DIN 9021, Ø9) sur le bord de l'écran tactile", s.name, 4)
    s.box(-1, e + 0.1, Y0 + 30.4, Y0 + 45.4, -1, 16.5, op="cut")                  # prise USB-C de l'Uno R4 : encoche ouverte dessous
    s.box(59, 73, D - e - 1, D + 1, -1, 14, op="cut")                             # arrivée de la nappe
    out.append(s)
    fd = P("Fond d'écran tactile", U, "gris", "PLA", "10.18 Fond du boîtier de l'écran tactile (4 vis)")
    fd.box(0, W, 0, D, 0, e)
    for x, y in coins:
        passage_m3(fd, (x, y, 0), Z_, e, tete="FHC")
    for x0, xv, y0 in ((-14, -7, 18), (W - 1, W + 7, 37)):                        # oreilles : vis à bois dans la table
        fd.box(x0, x0 + 15, y0, y0 + 30, 0, e)
        vis_bois(fd, (xv, y0 + 15, e), (0, 0, -1), e)
    for x, y in UNO_VIS:
        fd.cyl(3.6, un(x, y, -5.5), Z_, 5.5)
        insert_m3(fd, un(x, y), (0, 0, -1), ecrou=False, maxi=7.0)
    for x, y in UNO_PICOTS:
        fd.cyl(R_APPUI, un(x, y, -5.5), Z_, 5.5)
        fd.cyl(R_PICOT, un(x, y, -0.5), Z_, 1.9)
    fd.box(X0 + 2.5, X0 + 11.5, Y0 - 7.0, Y0 + 1.6, e - 0.5, ZU)                  # appui du bord avant, et son talon
    fd.box(X0 + 2.5, X0 + 11.5, Y0 - 7.0, Y0 - 0.35, ZU - 0.5, ZU + 0.9)
    insert_m3(fd, un(*UNO_PINCE, 0.9), (0, 0, -1), ecrou=False, maxi=7.5)
    fix("Vis CHC M3 × 8 (carte Uno R4, taraudée dans l'entretoise)", fd.name, 3)
    fix("Rondelle M3 large (DIN 9021, Ø9) sur le bord de la carte Uno R4", fd.name, 1)
    passant(fd, (66.0, 86.0, e), Y_, X_, Z_)                                      # arrêt de traction de la nappe
    out.append(fd)
    # écran : circuit et broches (fiches Dupont comprises), dalle, image
    c = P("Écran tactile - circuit", U, "pcb", "COM", "Écran tactile 2,8 pouces Adafruit 1770 (prêté par l'IUT), ILI9341, dalle résistive", 22.0)
    sur(c, rv(-25.4, 25.4, -40.64, 40.64), uc, vc, wp - 1.6, 1.6)
    for y in (-TFT_Y, TFT_Y):
        sur(c, rv(-31.24, 31.24, y - 2.54, y + 2.54, 2.5), uc, vc, wp - 1.6, 1.6)
    sur(c, rv(-25.4, 25.4, -39.37, -36.83), uc, vc, wp - 18.1, 16.6)              # barrette soudée au dos et fiches Dupont de 14 mm
    sur(c, rv(-24.9, 24.9, -39.0, -37.2), uc, vc, wp - 0.1, 1.6)                  # soudures devant
    sur(c, rv(-25.4, -11.0, 18.0, 33.0), uc, vc, wp - 3.5, 2.0)                   # lecteur microSD
    sur(c, rv(-20.0, 20.0, -14.0, -5.0), uc, vc, wp - 3.6, 2.1)                   # connecteur du câble plat
    for sx in (-1, 1):
        for y in (-TFT_Y, TFT_Y):
            c.cyl(1.5, ec(sx * TFT_X, y, wp - 1.7), FN, 1.8, op="cut")
    out.append(c)
    t = P("Écran tactile - dalle", U, "noir", "COM", "Écran tactile 2,8 pouces Adafruit 1770 : dalle", 18.0)
    sur(t, rv(-25.0, 25.0, -34.76, 34.44), uc, vc, wp, 4.4)
    out.append(t)
    im = P("Écran tactile - image", U, "accent", "COM", "Écran tactile 2,8 pouces Adafruit 1770 : zone affichée 43,2 × 57,6", 0.1)
    sur(im, rv(-21.6, 21.6, -25.84, 31.76), uc, vc, wp + 4.4, 0.1)
    out.append(im)
    u = P("Arduino Uno R4 WiFi", U, "pcb", "COM", "Arduino Uno R4 WiFi (prêtée par l'IUT) : pilote l'écran tactile", 25.0)
    u.prism_xy(face(w_poly([(X0 + x, Y0 + y) for x, y in ((0, 0), (66.04, 0), (66.04, 2.54), (68.58, 5.08), (68.58, 37.9), (66.04, 40.44), (66.04, 51.8),
                                                         (64.5, 53.34), (0, 53.34))])), ZU, 1.6)
    for x0, x1, y0, y1, h in ((-0.9, 7.5, 33.3, 42.6, 3.2), (-2.0, 12.4, 4.16, 13.13, 11.0), (2.1, 10.4, 46.2, 52.7, 3.5),       # USB-C, jack, RESET
                              (17.25, 65.0, 49.5, 52.0, 8.5 + 14.0), (26.35, 44.0, 1.3, 3.8, 8.5), (43.9, 64.95, 1.3, 3.8, 8.5 + 14.0),   # fiches comprises
                              (16.4, 24.1, 1.4, 3.9, 8.5), (14.9, 22.6, 39.4, 44.5, 8.5), (62.3, 67.3, 24.2, 31.8, 8.5),        # OFF, ESP, ICSP
                              (0.2, 20.9, 13.8, 29.3, 2.6), (63.1, 68.1, 11.4, 17.4, 3.0)):                                     # radio, Qwiic
        u.box(X0 + x0, X0 + x1, Y0 + y0, Y0 + y1, ZU + 1.5, ZU + 1.6 + h)
    for x, y in UNO_VIS + UNO_PICOTS:
        u.cyl(1.6, un(x, y, -0.1), Z_, 1.8, op="cut")
    out.append(u)
    return out


def lot_cellule():
    V3.K = K
    V3.C_PL = K.station(K.PHI_PICK)                                                # pièces posées sur la bande
    bacs = V3.lot_bacs()
    for p in bacs:
        m = G.META[p.name]
        if m["ref"].startswith("4.1 Bac"):
            m.update(mat="PLA", ref="10.12 Bac de tri", mass=None)
            L = _dans(p, K.station(K.BIN_ANGLES[("Bac jaune", "Bac rouge", "Bac bleu").index(p.name)]))
            for c in (-26, 26):                                                   # 2 vis à bois au fond, dans la table
                vis_bois(p, L.multVec(V(c, c, 3)), (0, 0, -1), 3)
        elif m["ref"] == "Étiquette de couleur":
            m.update(ref="Étiquette de couleur (papier ou vinyle, à coller)")
        elif m["ref"].startswith("4.2 Pièce"):
            m.update(ref="10.13 Pièce à trier avec tag RFID")
    return lot_convoyeur() + bacs + lot_pupitre() + lot_console() + calage_alimentation()


LOTS = [("01_embase", lot_embase), ("02_tourelle", lot_tourelle), ("03_bras", lot_bras), ("04_avant_bras", lot_avant_bras),
        ("05_poignet", lambda: lot_poignet() + lot_rotor()), ("06_outil1", lambda: lot_outil(1)), ("07_outil2", lambda: lot_outil(2)),
        ("08_outil3", lambda: lot_outil(3)), ("09_maitre", lot_maitre), ("10_cellule", lot_cellule)]

if __name__ == "__main__":
    G.BODIES.clear(); G.COLORS.clear(); G.META.clear()
    only = globals().get("ONLY")
    groups = [(n, f()) for n, f in LOTS if not only or n in only]
    # familles de réglage, tout en PLA : « PETCF » pour les pièces porteuses internes et les dentures (imprimées pleines),
    # « PLA » pour le bras maître qui ne porte rien ; les coques visibles restent en « PETG ».
    PCF = ("Tourelle - arbre creux", "Tourelle - bague d'arrêt", "Tourelle - cale", "Bras - arbre J2", "Bras - manivelle", "Bras - entretoise",
           "Bras - poulie", "Avant-bras - arbre J3", "Avant-bras - entretoise", "Avant-bras - poulie", "Pignon J1", "Poulie J2", "Poulie J3",
           "Compensateur - ", "Disque à cames", "Mors de verrou", "Pignon de verrou", "Fourche râtelier")
    PCF_T = ("Plaque outil", "Pignon de pince", "Mors A", "Mors B", "Rallonge du mors B")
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
    print("Alertes de fixation :", len(ALERTES))
    for a in ALERTES:
        print("  ", a)
    seuls = longueurs_vis()                            # points de vissage sans passage en face (vis posées depuis un composant)
    print("Points de vissage sans passage en face :", len(seuls))
    for a in seuls:
        print("  ", a)
    json.dump(dict(visserie=dict(sorted(FIX.items())), detail={k: dict(v) for k, v in sorted(FIXD.items())}, alertes=ALERTES,
                   vissages_sans_passage=seuls, serrage={k: dict(v) for k, v in SERRAGE.items()}, moyeux=MOYEUX,
                   points=collections.Counter(g for _, _, _, g, _ in REC_INS)), open(os.path.join(OUT, "fixations.json"), "w"),
              ensure_ascii=False, indent=1)
    for s in summary:
        print("%-14s %4d commandes, %3d corps cumulés, volume cumulé %.1f mm3" % (s["lot"], s["commandes"], s["corps"], s["volume_total"]))
    monde = lambda pc, d: [round(c, 6) + 0.0 for c in pc.MV.Rotation.multVec(pc.D(d))]
    poses, axes, voiles = {}, {}, {}
    for pc in (pc for _, ps in groups for pc in ps if bas_de(pc) is not None):
        bas = bas_de(pc)
        poses[pc.name], axes[pc.name] = monde(pc, bas), monde(pc, next(V(*a) for a in (X_, Y_, Z_) if abs(V(*a).dot(bas)) < 0.5))
    for pc in (pc for _, ps in groups for pc in ps if pc.name in VOILES):
        q = [[pc.MV.multVec(pc.P((b[i], b[2 + j], b[4 + k]))) for i in (0, 1) for j in (0, 1) for k in (0, 1)] for b in VOILES[pc.name]]
        voiles[pc.name] = [[round(f(c[i] for c in pts), 4) for i in range(3) for f in (min, max)] for pts in q]
    json.dump({n: dict(G.META[n], volume=round(G.BODIES[n].Volume, 3), solides=len(G.BODIES[n].Solids), pose=poses.get(n), axe=axes.get(n),
                       voiles=voiles.get(n)) for n in G.BODIES},
              open(os.path.join(OUT, "corps.json"), "w"), ensure_ascii=False, indent=1)
    Part.makeCompound([G.BODIES[n] for n in G.BODIES]).exportBrep(os.path.join(OUT, "reference.brep"))
    json.dump(list(G.BODIES.keys()), open(os.path.join(OUT, "ordre_corps.json"), "w"), ensure_ascii=False)
