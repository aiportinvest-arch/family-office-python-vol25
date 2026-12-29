"""Capítulo 19 (a)+(b): lee la lista real de preguntas, recalcula la primera lista
de cada pantalla y coteja la frase de tasas del panel con el motor."""
import json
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
from aifi_core import taxkr

qa = json.loads((Path(root) / "site" / "assets" / "guide" / "qa_family.json").read_text(encoding="utf-8"))
items = qa["items"]
about = [x for x in items if x["id"].startswith("f_")]  # una descripción por pantalla, creada por el generador
print(f"preguntas: {len(items)} (descripciones de pantalla: {len(about)}), "
      f"actualizado {qa['updated']}, estado {qa['status']}")


def first_and_rest(screen):
    here = [x for x in items if screen in x["screens"]]
    general = [x for x in items if "*" in x["screens"] and x not in here]
    first = here + general[:max(0, 6 - len(here))]
    return len(here), len(first), len(items) - len(first)


for s in ("f_home", "f_easy", "f_expert", "f_solutions", "f_report", "f_privacy"):
    h, f, r = first_and_rest(s)
    print(f"{s:12s} pantalla {h:2d} · primera lista {f:2d} · otras {r:2d}")

q = "pensión"
hit = [x for x in items
       if q in (x["q"]["es"] + " " + x["a"]["es"]).lower()]
title = [x for x in hit if q in x["q"]["es"].lower()]
print(f"búsqueda '{q}': {len(hit)} resultados (en la pregunta {len(title)}, "
      f"solo en la respuesta {len(hit) - len(title)})")

sents = {}
for x in items:
    for s in re.split(r"(?<=\.) ", x["a"]["es"]):
        sents.setdefault(s, set()).add(x["id"])
print(f"frases distintas en las respuestas: {len(sents)}; "
      f"compartidas por dos o más: {sum(len(v) > 1 for v in sents.values())}")

text = next(x for x in items if x["id"] == "f.private_pension")["a"]["es"]
print("texto del panel:", re.search(r"\(5, [^)]*\)", text).group())
print("tasas del motor:",
      " · ".join(f"{a} años: {taxkr.private_rate(a):.1%}" for a in (65, 75, 85)))
