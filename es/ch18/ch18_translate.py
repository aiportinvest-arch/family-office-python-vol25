"""Capítulo 18 (a)+(b): pequeña reescritura de la traducción solo con tablas,
comparada con translate del motor. Las entradas son frases en coreano escritas
como escapes; el comentario de cada una da su significado."""
import os
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
root = os.environ.get("AIPORT_ROOT")
if not root:
    print("Sin el código del sitio, lea la salida en out/")
    sys.exit(2)
sys.path.insert(0, str(Path(root) / "engine"))
from aifi_core import lang_en

# (a) una tabla de frases exactas y otra de regex para frases con números
EXACT = {"household \uac1d\uccb4 \uc5c6\uc74c": None}
PATTERNS = [
    (r"^\uc2e4\uc2dc\uac04 (\d+)\uc77c$", r"Live \1 days"),
    (r"^\ud544\uc218 \uc785\ub825 \ub204\ub77d: (.*)$", r"Required inputs missing: \1"),
    (r"^(.*) \ub294 true\|false$", r"\1 must be true or false"),
    (r"^(.*) \uc5c6\uc74c$", r"\1 is required"),
]


def mini(s):
    if EXACT.get(s):
        return EXACT[s]
    for pat, rep in PATTERNS:
        if re.match(pat, s):
            return re.sub(pat, rep, s)
    return None


CASES = {  # entrada en coreano: significado
    "\uc2e4\uc2dc\uac04 30\uc77c": "30 días en vivo",
    "\ud544\uc218 \uc785\ub825 \ub204\ub77d: death_date": "falta un dato obligatorio",
    "a.present \ub294 true|false": "a.present es true|false",
    "death_date \uc5c6\uc74c": "no hay death_date",
    "\uc0c8\ub85c \ucd94\uac00\ud55c \uc548\ub0b4 \ubb38\uc7a5\uc785\ub2c8\ub2e4": "un aviso recién añadido",
}
same = 0
for s, meaning in CASES.items():
    a, b = mini(s), lang_en.translate(s)
    same += a == b
    print(f"{meaning!r}\n  -> {b!r} ({'igual' if a == b else 'distinto'})")
print(f"comparación: {same}/{len(CASES)} iguales")
print(f"tablas del motor: {len(lang_en.EXACT)} frases, "
      f"{len(lang_en.PATTERNS)} regex")

# El orden cambia el resultado: ¿y si la regex amplia va primero?
# "falta un dato: no hay death_date"
s = "\ud544\uc218 \uc785\ub825 \ub204\ub77d: death_date \uc5c6\uc74c"
for label, order in (("estrecha primero", PATTERNS),
                     ("amplia primero", PATTERNS[::-1])):
    for pat, rep in order:
        if re.match(pat, s):
            # <ko> marca el coreano que queda
            out = re.sub("[\uac00-\ud7a3]+", "<ko>", re.sub(pat, rep, s))
            print(f"{label}: {out}")
            break
