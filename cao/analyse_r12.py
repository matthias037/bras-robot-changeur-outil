# Résumé des contrôles d'interférence des études de mouvement (build_v13/r12.json). Code 1 si une collision est réelle ou un contrôle incomplet.
# La profondeur est estimée sur les maillages de contact : jusqu'à 0,06 mm entre deux pièces qui se touchent ou engrènent. Le contrôle
# exact, sur les solides, est celui de FreeCAD (balayage_v13.py).
import json, sys
PROF, VOL = 0.3, 0.5   # mm, mm3 : au-delà, la collision est réelle
r = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "build_v13/r12.json", encoding="utf-8"))
L = [x for x in r["results"] if isinstance(x, dict) and "collisions" in x]
reels, incomplets, pire = 0, [], 0.0
for x in L:
    print("--- %s : %d pas, %d paires testées, %d contacts%s" % (x["study"], x["steps"], x["pairs"], len(x["collisions"]), " ; CONTRÔLE INCOMPLET" if x["truncated"] else ""))
    if x["truncated"]:
        incomplets.append(x["study"])
    for c in sorted(x["collisions"], key=lambda c: -(c.get("depth_mm") or 0)):
        d, v = c.get("depth_mm") or 0, c.get("volume_mm3")
        reel = d > PROF or (v or 0) > VOL
        reels, pire = reels + reel, max(pire, d)
        print("   %-22s %-22s prof %.3f mm  vol %s  pas %s%s" % (c["a"], c["b"], d, "-" if v is None else "%.2f" % v, c.get("steps"), "  <== RÉEL" if reel else ""))
print("BILAN : %d phases, %d pas, collisions réelles %d, recouvrement le plus grand %.3f mm, contrôles incomplets %s" % (len(L), sum(x["steps"] for x in L), reels, pire, incomplets or "aucun"))
sys.exit(1 if reels or incomplets or len(L) != 6 else 0)
