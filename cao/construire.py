# -*- coding: utf-8 -*-
"""Construit la cellule dans NØDE CAD (outil en ligne de commande) lot par lot, et vérifie chaque lot
contre le volume total et le nombre de corps calculés par le générateur.

Variables d'environnement : NODECAD_CLI (chemin de node-cad-cli, sinon on le cherche dans le PATH),
LOTS (dossier des lots, par défaut cao/lots_v13) et BUILD (dossier de sortie, par défaut cao/build_v13)."""
import json, subprocess, sys, os, time
B = os.path.dirname(os.path.abspath(__file__))              # dossier cao/ du dépôt
CLI = os.environ.get("NODECAD_CLI", "node-cad-cli")
LOTS = os.environ.get("LOTS", B + "/lots_v13")
BUILD = os.environ.get("BUILD", B + "/build_v13")
os.makedirs(BUILD, exist_ok=True)
att = json.load(open(LOTS + "/attendus.json", encoding="utf-8"))
first = int(sys.argv[1]) if len(sys.argv) > 1 else 1
prev = None if first == 1 else BUILD + "/c%02d.nodecad" % (first - 1)
for i, a in enumerate(att, 1):
    if i < first:
        continue
    # « fichier » est le nom du lot, cherché dans LOTS (les anciens attendus.json donnaient un chemin complet)
    d = json.load(open(os.path.join(LOTS, os.path.basename(a["fichier"])), encoding="utf-8"))
    d["commands"].append({"command": "inspect.measure", "params": {"summary": True}})
    s = BUILD + "/s%02d.json" % i
    json.dump(d, open(s, "w"), ensure_ascii=False)
    out = BUILD + "/c%02d.nodecad" % i
    cmd = [CLI, "run", s, "--save", out, "--results", "--timings", "--json-out", BUILD + "/r%02d.json" % i, "--quiet", "--validation", "off"]
    if prev:
        cmd += ["--in", prev]
    t0 = time.time()
    p = subprocess.run(cmd, capture_output=True, text=True)
    dt = time.time() - t0
    if p.returncode != 0:
        print("LOT %s : ÉCHEC (%.1f s)\n%s" % (a["lot"], dt, (p.stderr or p.stdout)[-1500:]))
        sys.exit(1)
    r = json.load(open(BUILD + "/r%02d.json" % i))
    res = r if isinstance(r, list) else r.get("results", r)
    m = res[-1]
    vol = sum(b["volume_mm3"] for b in m["bodies"] if b.get("closed", True))
    nb = len(m["bodies"])
    ok = abs(vol - a["volume_total"]) <= 2e-4 * a["volume_total"] and nb == a["corps"]
    print("LOT %-13s %5.1f s  corps %3d/%3d  volume %.1f / %.1f mm3  écart %+.4f %%  %s"
          % (a["lot"], dt, nb, a["corps"], vol, a["volume_total"], 100 * (vol - a["volume_total"]) / a["volume_total"], "OK" if ok else "ÉCART"))
    if not ok:
        sys.exit(2)
    prev = out
print("Modèle complet :", prev)
