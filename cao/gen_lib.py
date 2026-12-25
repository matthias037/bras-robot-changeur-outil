# -*- coding: utf-8 -*-
"""
Mini-langage de construction pour NØDE CAD - Projet ISC3, groupe CPD 4.

Chaque opération émet la commande NØDE CAD correspondante ET construit la même géométrie avec
FreeCAD (Part), ce qui donne le volume et l'encombrement attendus de chaque pièce : chaque lot de
commandes envoyé à NØDE CAD est vérifié contre ces valeurs (champ `expect` des lots).

Les pièces sont décrites dans leur repère local ; `frame` place ce repère dans le monde (rotation
limitée aux quarts de tour, pour que les primitives restent alignées sur les axes). Une rotation
quelconque se fait ensuite avec `place()` (commande solid.move).
"""
import math, json, os
import FreeCAD as App
import Part
from FreeCAD import Vector as V, Placement, Rotation, Matrix

BATCHES = []          # [(nom, [commandes])]
BODIES = {}           # nom -> forme FreeCAD (repère monde)
COLORS = {}           # nom -> "#rrggbb"
META = {}             # nom -> dict (matière, masse, repère de nomenclature)


def _v(p):
    return V(*p) if not isinstance(p, V) else p


def _r(x):
    return round(float(x), 6)


def _pt(p):
    return [_r(p.x), _r(p.y), _r(p.z)]


def _check_axis_aligned(pl):
    m = pl.Rotation.toMatrix()
    for row in ((m.A11, m.A12, m.A13), (m.A21, m.A22, m.A23), (m.A31, m.A32, m.A33)):
        for c in row:
            if min(abs(c), abs(abs(c) - 1)) > 1e-9:
                raise ValueError("repère non aligné sur les axes : %s" % pl)


# ------------------------------------------------------------------ profils 2D (fils FreeCAD dans le plan XY local)
def w_rect(x0, x1, y0, y1, r=0.0):
    x0, x1 = min(x0, x1), max(x0, x1)
    y0, y1 = min(y0, y1), max(y0, y1)
    r = min(r, (x1 - x0) / 2 - 1e-6, (y1 - y0) / 2 - 1e-6)
    if r <= 1e-6:
        return Part.makePolygon([V(x0, y0, 0), V(x1, y0, 0), V(x1, y1, 0), V(x0, y1, 0), V(x0, y0, 0)])
    e = []
    e.append(Part.LineSegment(V(x0 + r, y0, 0), V(x1 - r, y0, 0)).toShape())
    e.append(_arc(x1 - r, y0 + r, r, -90, 0))
    e.append(Part.LineSegment(V(x1, y0 + r, 0), V(x1, y1 - r, 0)).toShape())
    e.append(_arc(x1 - r, y1 - r, r, 0, 90))
    e.append(Part.LineSegment(V(x1 - r, y1, 0), V(x0 + r, y1, 0)).toShape())
    e.append(_arc(x0 + r, y1 - r, r, 90, 180))
    e.append(Part.LineSegment(V(x0, y1 - r, 0), V(x0, y0 + r, 0)).toShape())
    e.append(_arc(x0 + r, y0 + r, r, 180, 270))
    return Part.Wire(e)


def _arc(cx, cy, r, a0, a1):
    return Part.ArcOfCircle(Part.Circle(V(cx, cy, 0), V(0, 0, 1), r), math.radians(a0), math.radians(a1)).toShape()


def w_rect_top(x0, x1, y0, y1, r):
    """Rectangle dont seuls les deux coins du haut sont arrondis."""
    e = [Part.LineSegment(V(x0, y0, 0), V(x1, y0, 0)).toShape(),
         Part.LineSegment(V(x1, y0, 0), V(x1, y1 - r, 0)).toShape(),
         _arc(x1 - r, y1 - r, r, 0, 90),
         Part.LineSegment(V(x1 - r, y1, 0), V(x0 + r, y1, 0)).toShape(),
         _arc(x0 + r, y1 - r, r, 90, 180),
         Part.LineSegment(V(x0, y1 - r, 0), V(x0, y0, 0)).toShape()]
    return Part.Wire(Part.__sortEdges__(e))


def face_union(*wires, holes=()):
    """Face réunissant plusieurs contours (qui se chevauchent), percée de `holes`."""
    # union faite en volume puis face du dessous reprise : donne une seule face, sans arête intérieure
    sol = Part.Face(wires[0]).extrude(V(0, 0, 1))
    for w in wires[1:]:
        sol = sol.fuse(Part.Face(w).extrude(V(0, 0, 1)))
    sol = sol.removeSplitter()
    bottom = [f for f in sol.Faces if f.BoundBox.ZLength < 1e-9 and abs(f.BoundBox.ZMax) < 1e-9]
    assert len(bottom) == 1, "profil en plusieurs morceaux"
    f = bottom[0]
    for h in holes:
        f = f.cut(Part.Face(h))
    assert len(f.Faces) == 1, "profil en plusieurs morceaux"
    return f.Faces[0]


def face_common(w, rect):
    f = Part.Face(w).common(Part.Face(rect))
    assert len(f.Faces) == 1
    return f.Faces[0]


def w_circle(cx, cy, r):
    return Part.Wire(Part.Circle(V(cx, cy, 0), V(0, 0, 1), r).toShape())


def w_poly(pts):
    pts = [V(p[0], p[1], 0) for p in pts]
    return Part.makePolygon(pts + [pts[0]])


def w_link(c0, r0, c1, r1):
    """Contour d'une biellette : deux cercles (centres c0, c1, rayons r0, r1) reliés par leurs tangentes extérieures."""
    (x0, y0), (x1, y1) = c0, c1
    d = math.hypot(x1 - x0, y1 - y0)
    th = math.atan2(y1 - y0, x1 - x0)
    b = math.acos((r0 - r1) / d)
    p = lambda cx, cy, r, a: V(cx + r * math.cos(a), cy + r * math.sin(a), 0)
    e = [Part.ArcOfCircle(Part.Circle(V(x0, y0, 0), V(0, 0, 1), r0), th + b, th - b + 2 * math.pi).toShape(),
         Part.LineSegment(p(x0, y0, r0, th - b), p(x1, y1, r1, th - b)).toShape(),
         Part.ArcOfCircle(Part.Circle(V(x1, y1, 0), V(0, 0, 1), r1), th - b, th + b).toShape(),
         Part.LineSegment(p(x1, y1, r1, th + b), p(x0, y0, r0, th + b)).toShape()]
    return Part.Wire(Part.__sortEdges__(e))


def w_tri_round(pts, r):
    """Triangle aux coins arrondis de rayon r (inscrit dans le triangle donné)."""
    inner = w_poly(pts).makeOffset2D(-r, join=2)
    return inner.makeOffset2D(r, join=0)


def gear_points(z, m, pa=20.0, n=6, backlash=0.012, phase=0.0):
    rp = m * z / 2.0
    rb = rp * math.cos(math.radians(pa))
    ra, rf = rp + m, rp - 1.25 * m
    inv = lambda a: math.tan(a) - a
    half = math.pi / (2 * z) + inv(math.radians(pa)) - backlash
    r0 = max(rb, rf)
    rs = [r0 + (ra - r0) * k / (n - 1.0) for k in range(n)]
    pts = []
    for i in range(z):
        c = 2 * math.pi * i / z + phase
        pts.append((rf, c - half))
        pts += [(r, c - (half - inv(math.acos(min(1.0, rb / r))))) for r in rs]
        pts += [(r, c + (half - inv(math.acos(min(1.0, rb / r))))) for r in reversed(rs)]
        pts.append((rf, c + half))
    return [(r * math.cos(a), r * math.sin(a)) for r, a in pts]


def w_gear(z, m, cx=0.0, cy=0.0, phase=0.0):
    return w_poly([(cx + x, cy + y) for x, y in gear_points(z, m, phase=phase)])


def face(outer, holes=()):
    f = Part.Face(outer)
    for h in holes:
        f = f.cut(Part.Face(h))
    return f


# ------------------------------------------------------------------ DXF (texte ASCII) d'une face plane du plan XY
def dxf_of(f):
    out = ["0", "SECTION", "2", "ENTITIES"]

    def line(a, b):
        out.extend(["0", "LINE", "8", "0", "10", "%.6f" % a.x, "20", "%.6f" % a.y, "11", "%.6f" % b.x, "21", "%.6f" % b.y])
    for e in f.Edges:
        c = e.Curve
        if isinstance(c, (Part.Line, Part.LineSegment)):
            line(e.Vertexes[0].Point, e.Vertexes[-1].Point)
        elif isinstance(c, Part.Circle):
            if e.isClosed():
                out.extend(["0", "CIRCLE", "8", "0", "10", "%.6f" % c.Center.x, "20", "%.6f" % c.Center.y, "40", "%.6f" % c.Radius])
            else:
                ang = lambda p: math.degrees(math.atan2(p.y - c.Center.y, p.x - c.Center.x)) % 360
                a0, a1 = ang(e.valueAt(e.FirstParameter)), ang(e.valueAt(e.LastParameter))
                am = ang(e.valueAt((e.FirstParameter + e.LastParameter) / 2))
                if not ((am - a0) % 360 < (a1 - a0) % 360):
                    a0, a1 = a1, a0
                out.extend(["0", "ARC", "8", "0", "10", "%.6f" % c.Center.x, "20", "%.6f" % c.Center.y, "40", "%.6f" % c.Radius,
                            "50", "%.6f" % a0, "51", "%.6f" % a1])
        else:
            pts = e.discretize(Deflection=0.01)
            for a, b in zip(pts[:-1], pts[1:]):
                line(a, b)
    out.extend(["0", "ENDSEC", "0", "EOF"])
    return "\n".join(out) + "\n"


def tangent_chain(shape, e0, tol=1e-6):
    """Arêtes reliées à e0 par une suite de jonctions tangentes (comme la sélection en chaîne de NØDE CAD)."""
    def tan(e, v):
        t = e.tangentAt(e.Curve.parameter(v.Point))
        return t * (1.0 / t.Length)
    chain, todo = [e0], [e0]
    while todo:
        e = todo.pop()
        for v in e.Vertexes:
            for e2 in shape.ancestorsOfType(v, Part.Edge):
                if any(e2.isSame(x) for x in chain) or e2.Length < 1e-9:
                    continue
                try:
                    if tan(e, v).cross(tan(e2, v)).Length < 1e-4:
                        chain.append(e2)
                        todo.append(e2)
                except Exception:
                    pass
    return chain


# ------------------------------------------------------------------ pièce
class Piece:
    """Un corps NØDE CAD construit par opérations successives, dans le repère local `frame`."""
    N_SK = [0]

    def __init__(self, name, frame=Placement(), color=None, mat="PLA", ref=None, mass=None):
        _check_axis_aligned(frame)
        if name in BODIES:
            raise ValueError("corps déjà défini : " + name)
        self.name, self.F, self.cmds, self.shape = name, frame, [], None
        self.MV = Placement()          # déplacements appliqués après la construction (place)
        COLORS[name] = color
        META[name] = dict(mat=mat, ref=ref or name, mass=mass)

    # -- transformations
    def P(self, p):
        return self.F.multVec(_v(p))

    def D(self, d):
        return self.F.Rotation.multVec(_v(d))

    def _apply(self, local_shape, op):
        s = local_shape.copy()
        s.Placement = self.F.multiply(s.Placement)
        if self.shape is None:
            if op != "new":
                raise ValueError(self.name + " : la première opération doit créer le corps")
            self.shape = s
        elif op == "join":
            self.shape = self.shape.fuse(s).removeSplitter()
        elif op == "cut":
            self.shape = self.shape.cut(s)
        else:
            raise ValueError(op)

    def _op(self):
        return "new" if self.shape is None else None

    def _common(self, op):
        p = {"operation": op}
        if op == "new":
            p["body_name"] = self.name
        else:
            p["targets"] = [self.name]
        return p

    # -- primitives
    def box(self, x0, x1, y0, y1, z0, z1, op=None):
        op = op or self._op() or "join"
        a, b = self.P((min(x0, x1), min(y0, y1), min(z0, z1))), self.P((max(x0, x1), max(y0, y1), max(z0, z1)))
        lo = V(min(a.x, b.x), min(a.y, b.y), min(a.z, b.z))
        hi = V(max(a.x, b.x), max(a.y, b.y), max(a.z, b.z))
        p = dict(length=_r(hi.x - lo.x), width=_r(hi.y - lo.y), height=_r(hi.z - lo.z), corner=_pt(lo))
        p.update(self._common(op))
        self.cmds.append({"command": "solid.box", "params": p})
        loc = Part.makeBox(abs(x1 - x0), abs(y1 - y0), abs(z1 - z0), V(min(x0, x1), min(y0, y1), min(z0, z1)))
        self._apply(loc, op)
        return self

    def cyl(self, r, base, axis, h, op=None):
        op = op or self._op() or "join"
        axis = _v(axis)
        axis = axis * (1.0 / axis.Length)
        p = dict(radius=_r(r), height=_r(h), base=_pt(self.P(base)), axis=_pt(self.D(axis)))
        p.update(self._common(op))
        self.cmds.append({"command": "solid.cylinder", "params": p})
        self._apply(Part.makeCylinder(r, h, _v(base), axis), op)
        return self

    def sphere(self, r, center, op=None):
        op = op or self._op() or "join"
        p = dict(radius=_r(r), center=_pt(self.P(center)))
        p.update(self._common(op))
        self.cmds.append({"command": "solid.sphere", "params": p})
        self._apply(Part.makeSphere(r, _v(center)), op)
        return self

    def cone(self, r0, r1, base, axis, h, op=None):
        op = op or self._op() or "join"
        axis = _v(axis)
        axis = axis * (1.0 / axis.Length)
        p = dict(radius=_r(r0), top_radius=_r(r1), height=_r(h), base=_pt(self.P(base)), axis=_pt(self.D(axis)))
        p.update(self._common(op))
        self.cmds.append({"command": "solid.cone", "params": p})
        self._apply(Part.makeCone(r0, r1, h, _v(base), axis), op)
        return self

    def prism(self, f, origin, xd, yd, dist, op=None, direction="positive"):
        """Extrusion d'une face plane `f` (dessinée dans le plan XY) placée sur le plan (origin, xd, yd) local."""
        op = op or self._op() or "join"
        o, x, y = _v(origin), _v(xd), _v(yd)
        n = x.cross(y)
        Piece.N_SK[0] += 1
        sk = "SK_%s_%d" % (self.name.replace(" ", "_"), Piece.N_SK[0])
        plane = dict(origin=_pt(self.P(o)), x_dir=_pt(self.D(x)), y_dir=_pt(self.D(y)))
        self.cmds.append({"command": "sketch.create", "params": {"plane": plane, "name": sk}})
        self.cmds.append({"command": "sketch.insert_dxf", "params": {"text": dxf_of(f)}})
        self.cmds.append({"command": "sketch.finish", "params": {}})
        p = dict(sketch=sk, distance=_r(dist), direction=direction)
        p.update(self._common(op))
        self.cmds.append({"command": "solid.extrude", "params": p})
        pl = Placement(Matrix(x.x, y.x, n.x, o.x, x.y, y.y, n.y, o.y, x.z, y.z, n.z, o.z, 0, 0, 0, 1))
        if direction == "positive":
            loc = f.extrude(V(0, 0, dist))
        elif direction == "negative":
            loc = f.extrude(V(0, 0, -dist))
        else:
            loc = f.copy()
            loc.translate(V(0, 0, -dist / 2.0))
            loc = loc.extrude(V(0, 0, dist))
        loc.Placement = pl.multiply(loc.Placement)
        self._apply(loc, op)
        return self

    # raccourcis de plans locaux
    def prism_xy(self, f, z0, dist, op=None):
        return self.prism(f, (0, 0, z0), (1, 0, 0), (0, 1, 0), dist, op)

    def prism_xz(self, f, y0, dist, op=None):
        """Profil dessiné en (x, z) local, extrudé selon +Y depuis y0."""
        # le plan (X, Z) a pour normale -Y : on part de y0 + dist et on extrude vers -Y
        return self.prism(f, (0, y0 + dist, 0), (1, 0, 0), (0, 0, 1), dist, op)

    def prism_yz(self, f, x0, dist, op=None):
        """Profil dessiné en (y, z) local, extrudé selon +X depuis x0."""
        return self.prism(f, (x0, 0, 0), (0, 1, 0), (0, 0, 1), dist, op)

    # -- congés et chanfreins (arêtes désignées par un point local, au milieu de l'arête)
    def edges(self, kind, picks, size, chain=True):
        """Congé ou chanfrein. Comme NØDE CAD, une désignation prend toute la chaîne d'arêtes tangentes."""
        wp = [self.P(p) for p in picks]
        key = "distance" if kind == "chamfer" else "radius"
        self.cmds.append({"command": "solid." + kind, "params": {"edges": [_pt(p) for p in wp], key: _r(size), "body": self.name}})
        sel = []
        for p in wp:
            v = Part.Vertex(p)
            e0 = min(self.shape.Edges, key=lambda e: e.distToShape(v)[0])
            for e in (tangent_chain(self.shape, e0) if chain else [e0]):
                if not any(e.isSame(x) for x in sel):
                    sel.append(e)
        self.shape = self.shape.makeChamfer(size, sel) if kind == "chamfer" else self.shape.makeFillet(size, sel)
        return self

    def shell(self, picks, t):
        """Coque d'épaisseur t vers l'intérieur, en ôtant les faces désignées."""
        wp = [self.P(p) for p in picks]
        self.cmds.append({"command": "solid.shell", "params": {"faces": [_pt(p) for p in wp], "thickness": _r(t),
                                                               "direction": "inside", "body": self.name}})
        fs = []
        for p in wp:
            v = Part.Vertex(p)
            fs.append(min(self.shape.Faces, key=lambda f: f.distToShape(v)[0]))
        self.shape = self.shape.makeThickness(fs, -t, 1e-4)
        return self

    # -- placement final quelconque
    def place(self, pl):
        m = pl.toMatrix()
        q = lambda x: round(float(x), 15)
        mat = [[q(m.A11), q(m.A12), q(m.A13), q(m.A14)], [q(m.A21), q(m.A22), q(m.A23), q(m.A24)],
               [q(m.A31), q(m.A32), q(m.A33), q(m.A34)]]
        self.cmds.append({"command": "solid.move", "params": {"bodies": [self.name], "matrix": mat, "tolerance": 1e-6,
                                                              "name": "Placement " + self.name}})
        self.MV = pl.multiply(self.MV)
        self.shape = self.shape.copy()
        self.shape.Placement = pl.multiply(self.shape.Placement)
        return self

    def done(self):
        BODIES[self.name] = self.shape
        look = COLORS.get(self.name)
        if look:
            p = {"bodies": [self.name]}
            p.update(look if isinstance(look, dict) else {"color": look})
            self.cmds.append({"command": "appearance.assign", "params": p})
        return self.cmds


def write_batches(outdir, groups):
    """groups : [(nom de lot, [Piece])]. Écrit un fichier JSON par lot et un récapitulatif des attentes."""
    os.makedirs(outdir, exist_ok=True)
    total_v, nb = 0.0, 0
    bb = None
    summary = []
    for gname, pieces in groups:
        cmds = []
        for pc in pieces:
            cmds += pc.done()
            s = BODIES[pc.name]
            total_v += s.Volume
            nb += 1
            bb = s.BoundBox if bb is None else bb.united(s.BoundBox)
        fn = os.path.join(outdir, gname + ".json")
        json.dump({"commands": cmds}, open(fn, "w"), ensure_ascii=False)
        # nom du fichier seul : construire.py le cherche dans le dossier des lots (aucun chemin propre à une machine)
        summary.append(dict(lot=gname, fichier=os.path.basename(fn), commandes=len(cmds), corps=nb, volume_total=round(total_v, 3),
                            bbox=dict(min=[round(bb.XMin, 3), round(bb.YMin, 3), round(bb.ZMin, 3)],
                                      max=[round(bb.XMax, 3), round(bb.YMax, 3), round(bb.ZMax, 3)])))
    json.dump(summary, open(os.path.join(outdir, "attendus.json"), "w"), ensure_ascii=False, indent=1)
    return summary
