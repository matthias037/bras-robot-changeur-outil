# -*- coding: utf-8 -*-
"""Étape 12 : études de mouvement, animation et recherche des collisions dans NØDE CAD, en parallèle.

Un processus joue toutes les phases et enregistre build_v13/c12.nodecad et les images de l'animation. Les autres rejouent la
même suite de commandes, chacun avec la recherche de collisions d'un morceau de phase (30 pas au plus). Les commandes et leurs
paramètres sont ceux de lots_v13/12_mouvements.json ; motion.interference ne fait que lire l'assemblage.
Écrit build_v13/r12.json (lu par analyse_r12.py). Échoue si un contrôle n'a pas parcouru tous ses pas.
Usage : python3 mouvements_v13.py       (tout)
        python3 mouvements_v13.py 4 6   (refait seulement la recherche de collisions de ces phases, dans le r12.json existant)"""
import copy, json, math, os, shutil, subprocess, sys, tempfile, time
from multiprocessing.pool import ThreadPool

H = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(H, "build_v13")
CLI = os.environ.get("NODE_CAD_CLI", "node-cad-cli")
cmds = json.load(open(os.path.join(H, "lots_v13", "12_mouvements.json"), encoding="utf-8"))["commands"]
INTERF = [i for i, c in enumerate(cmds) if c["command"] == "motion.interference"]
LOURD = ("motion.interference", "motion.export_animation")
PAS_MAX, DUREE_MAX = 30, 1800   # pas par morceau ; secondes laissées à chaque contrôle
TMP = tempfile.mkdtemp(prefix="mouvements_")


def etude(i):
    """Commande motion.study contrôlée par la commande i."""
    return [j for j in range(i) if cmds[j]["command"] == "motion.study" and cmds[j]["params"]["name"] == cmds[i]["params"]["study"]][-1]


def coupe(points, a, b):
    """Clés [pas, valeur] ramenées à l'intervalle a..b. Une coupe sans clé n'est permise que là où la valeur est constante."""
    def valeur(s):
        for p, v in points:
            if p == s:
                return v
        g, d = [v for p, v in points if p < s][-1], [v for p, v in points if p > s][0]
        assert g == d, ("coupe dans un mouvement sans clé", s, points)
        return g
    return [[0, valeur(a)]] + [[p - a, v] for p, v in points if a < p < b] + [[b - a, valeur(b)]]


def lance(t):
    """t = None : joue et enregistre tout, sans recherche de collisions ; sinon (phase, a, b) : recherche entre les pas a et b."""
    if t is None:
        suite, nom, sortie = [c for c in cmds if c["command"] != "motion.interference"], "base", ["--save", os.path.join(B, "c12.nodecad")]
    else:
        k, a, b = t
        i, nom, sortie = INTERF[k], "phase %d, pas %d à %d" % (k + 1, a, b), []
        e = etude(i)
        suite = [copy.deepcopy(c) for j, c in enumerate(cmds[:i + 1]) if j == i or c["command"] not in LOURD]
        c = [c for c in suite if c["command"] == "motion.study" and c["params"]["name"] == cmds[e]["params"]["name"]][-1]["params"]
        c["steps"] = b - a
        for cle in c["keys"]:
            assert set(cle) == {"joint", "points"}, cle.keys()
            cle["points"] = coupe(cle["points"], a, b)
        suite[-1]["params"]["budget_s"] = DUREE_MAX
    base = os.path.join(TMP, "base" if t is None else "p%d_%d" % (t[0], t[1]))
    json.dump({"commands": suite}, open(base + ".json", "w", encoding="utf-8"), ensure_ascii=False)
    t0 = time.time()
    p = subprocess.run(["nice", "-n", "5", CLI, "run", base + ".json", "--in", os.path.join(B, "c11.nodecad")] + sortie +
                       ["--results", "--timings", "--json-out", base + "_r.json", "--quiet", "--validation", "off"], capture_output=True, text=True)
    print("  %-22s code %d en %.0f s" % (nom, p.returncode, time.time() - t0), flush=True)
    return (nom, p.returncode, (p.stdout + p.stderr)[-1200:], json.load(open(base + "_r.json", encoding="utf-8")) if p.returncode == 0 else None)


def reunit(n, parts):
    """Un seul résultat par phase : pas remis à leur place, profondeur la plus grande des morceaux."""
    paires = {}
    for (a, b), r in parts:
        for c in r["collisions"]:
            c = dict(c, steps=[[s + a, f + a] for s, f in c["steps"]], first_step=c["first_step"] + a, last_step=c["last_step"] + a,
                     deepest_step=None if c["deepest_step"] is None else c["deepest_step"] + a)
            v = paires.setdefault((c["a"], c["b"]), c)
            if v is c:
                continue
            for s, f in c["steps"]:
                if v["steps"][-1][1] >= s - 1:
                    v["steps"][-1][1] = max(v["steps"][-1][1], f)
                else:
                    v["steps"].append([s, f])
            v["last_step"], v["depth_mm"] = c["last_step"], max(v["depth_mm"], c["depth_mm"])
            if v["volume_mm3"] is None or c["volume_mm3"] is None:
                v["volume_mm3"] = v["deepest_step"] = None
                v["not_measured"] = v["not_measured"] or c["not_measured"]
            elif c["volume_mm3"] > v["volume_mm3"]:
                v["volume_mm3"], v["deepest_step"] = c["volume_mm3"], c["deepest_step"]
    return dict(parts[0][1], steps=n, samples=n + 1, collisions=sorted(paires.values(), key=lambda c: -c["depth_mm"]),
                clear=all(r["clear"] for _, r in parts), truncated=any(r["truncated"] for _, r in parts), morceaux=[list(ab) for ab, _ in parts])


choix = sorted({int(x) - 1 for x in sys.argv[1:]}) or list(range(len(INTERF)))
complet = len(sys.argv) == 1
taches = [None] if complet else []
for k in choix:
    n = cmds[etude(INTERF[k])]["params"]["steps"]
    m = math.ceil(n / PAS_MAX)
    taches += [(k, round(j * n / m), round((j + 1) * n / m)) for j in range(m)]
if complet:
    shutil.rmtree(os.path.join(H, "anim_v13"), ignore_errors=True)
    os.makedirs(os.path.join(H, "anim_v13"))
with ThreadPool(7) as pool:
    res = dict(zip(taches, pool.map(lance, taches, chunksize=1)))
for nom, code, texte, _ in res.values():
    if code:
        print("ÉCHEC", nom, ":", texte)
        sys.exit(4)

# résultats remis dans l'ordre des commandes : ceux du premier processus, et chaque recherche de collisions à sa place
R12 = os.path.join(B, "r12.json")
if complet:
    base = iter(res[None][3]["results"])
    out = [None if i in INTERF else next(base) for i in range(len(cmds))]
else:
    out = json.load(open(R12, encoding="utf-8"))["results"]
for k in choix:
    n = cmds[etude(INTERF[k])]["params"]["steps"]
    out[INTERF[k]] = reunit(n, [((t[1], t[2]), res[t][3]["results"][-1]) for t in taches if t and t[0] == k])
incomplets = [k + 1 for k, i in enumerate(INTERF) if out[i]["truncated"]]
for k, i in enumerate(INTERF):
    assert out[i]["study"] == cmds[i]["params"]["study"] and out[i]["steps"] == cmds[etude(i)]["params"]["steps"], i
json.dump({"results": out}, open(R12, "w", encoding="utf-8"), ensure_ascii=False)
shutil.rmtree(TMP)
if incomplets:
    print("ÉCHEC : contrôle incomplet, phases", incomplets, "- relancer : python3 mouvements_v13.py", *incomplets)
    sys.exit(5)
print("ÉTAPE 12 : %d commandes, %d phases contrôlées, tous les pas parcourus" % (len(cmds), len(INTERF)))
