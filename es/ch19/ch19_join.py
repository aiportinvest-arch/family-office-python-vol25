"""Capítulo 19 (a)+(b): reescribe cómo se arman respuestas uniendo líneas de
hechos y lo compara con build del generador. Las líneas son inventadas."""
import copy
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True
root = os.environ.get("AIPORT_ROOT")
if not root:
    print("Sin el código del sitio, lea la salida en out/")
    sys.exit(2)
sys.path.insert(0, str(Path(root)))
import make_family_ai as gen

FACTS = {
    "p1": {"ko": "[ko] Lo tecleado no sale.", "en": "Typed values are not sent out.", "es": "Los valores escritos no salen."},
    "p2": {"ko": "[ko] Sin nombres ni números.", "en": "Do not write names or numbers.", "es": "No escriba nombres ni números."},
}
SRC = {"updated": "2026-01-01", "where": {}, "facts": FACTS, "sections": [],
       "qa": [{"id": "g.sent", "screens": ["f_easy"], "facts": ["p1", "p2"],
               "q": {"ko": "[ko] ¿Se envía?", "en": "Is it sent?", "es": "¿Se envía?"}}],
       "screen_facts": {"f_easy": ["p1"]},
       "screen_names": {"f_easy": {"ko": "[ko] Vista fácil", "en": "Easy view", "es": "Vista fácil"}}}


def mine(ids, lang):
    return " ".join(FACTS[i][lang] for i in ids)


_, qa = gen.build(SRC)
want = {"g.sent": ["p1", "p2"], "f_easy.about": ["p1"]}
ok = all(it["a"][l] == mine(want[it["id"]], l) for it in qa["items"] for l in gen.LANGS)
for it in qa["items"]:
    print(f"{it['id']} pantallas={it['screens']}\n    pregunta={it['q']['es']}")
    print(f"    respuesta={it['a']['es']}")
print("igual que las respuestas reescritas:", ok)


def spanish(msg):                    # el generador escribe en coreano
    for ko, es in (("\ube60\uc9c4 \uc5b8\uc5b4", "falta un idioma"),
                   ("\uc5c6\ub294 fact", "fact inexistente"),
                   ("\uc911\ubcf5 \uc9c8\ubb38 id", "id de pregunta repetido")):
        msg = msg.replace(ko, es)
    return msg


def broken(label, change):
    s = copy.deepcopy(SRC)
    change(s)
    try:
        gen.build(s)
        print(f"{label}: pasa")
    except SystemExit as e:
        print(f"{label}: se detiene - {spanish(str(e))}")


broken("línea en español en blanco", lambda s: s["facts"]["p2"].update(es=" "))
broken("línea de hechos inexistente", lambda s: s["qa"][0]["facts"].append("p9"))
broken("mismo id de pregunta dos veces", lambda s: s["qa"].append(dict(s["qa"][0])))
broken("hecho que contradice el sitio",
       lambda s: s["facts"]["p1"].update(es="Lo tecleado también se envía."))
