# -*- coding: utf-8 -*-
"""Lance un script dans freecadcmd comme s'il était le programme principal.
freecadcmd n'exécute pas le bloc __main__ d'un fichier passé en argument, écrit en ASCII (UnicodeEncodeError sur les
accents ; PYTHONIOENCODING et PYTHONUTF8 sont ignorés, LC_ALL=fr_FR.UTF-8 le fait planter) : on force l'UTF-8 sur la
sortie et sur open(), puis on exécute SCRIPT avec __name__ = "__main__". GLOBALS (JSON) ajoute des variables globales
(PART et NPART pour interferences_v13.py, ANIM et CAM pour gen_assemblage_v13.py). Dernière ligne : FIN OK ou FIN ERREUR.
Usage : SCRIPT=gen_v13.py freecadcmd lancer_fc.py
Sur macOS, freecadcmd est dans /Applications/FreeCAD.app/Contents/Resources/bin/."""
import sys, io, os, json, builtins, traceback
try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", line_buffering=True)
_open = builtins.open


def _open_utf8(file, mode="r", buffering=-1, encoding=None, *a, **k):
    if "b" not in mode and encoding is None:
        encoding = "utf-8"
    return _open(file, mode, buffering, encoding, *a, **k)


builtins.open = _open_utf8
script = os.environ["SCRIPT"]
sys.argv = [script]
g = {"__name__": "__main__", "__file__": script}
g.update(json.loads(os.environ.get("GLOBALS") or "{}"))
print("DEBUT", script, flush=True)
try:
    exec(compile(open(script, encoding="utf-8").read(), script, "exec"), g)
    print("FIN OK", flush=True)
except BaseException:
    traceback.print_exc(file=sys.stdout)
    print("FIN ERREUR", flush=True)
sys.stdout.flush()
