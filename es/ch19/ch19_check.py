"""Capítulo 19 (b): ejecuta el generador en una carpeta temporal y mira qué
detecta --check."""
import contextlib
import io
import json
import os
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
root = os.environ.get("AIPORT_ROOT")
if not root:
    print("Sin el código del sitio, lea la salida en out/")
    sys.exit(2)
sys.path.insert(0, str(Path(root)))
import make_family_ai as gen

fact = {"ko": "[ko] Las dos usan un motor.", "en": "Both views use one engine.", "es": "Ambas usan un motor."}
src = {"updated": "2026-01-01", "where": {}, "facts": {"v1": fact}, "sections": [],
       "qa": [{"id": "g.views", "screens": [], "facts": ["v1"], "q": fact}],
       "screen_facts": {}, "screen_names": {}}


def run(*args):
    sys.argv = ["gen", *args]
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = gen.main()
    text = buf.getvalue()           # el generador escribe en coreano
    for ko, es in (("\uc37c\uc74c", "escrito"), ("\uac19\uc74c", "igual"),
                   ("\ub2e4\ub984", "distinto"), ("\uc0ac\uc2e4 ", "hechos "),
                   ("\uc904 \u00b7 \uc808", " · secciones"),
                   ("\u00b7 \uc9c8\ubb38", "· preguntas")):
        text = text.replace(ko, es)
    print(text, end="")
    print(f"    código de salida {code}")


with tempfile.TemporaryDirectory() as td:
    gen.SRC, gen.OUT = Path(td) / "source.json", Path(td)
    gen.SRC.write_text(json.dumps(src, ensure_ascii=False), encoding="utf-8")
    print("1) generar")
    run()
    print("2) comprobar tal cual")
    run("--check")
    qa = gen.OUT / "qa_family.json"
    qa.write_text(qa.read_text(encoding="utf-8").replace("un motor", "otro motor"), encoding="utf-8")
    print("3) comprobar tras editar la salida a mano")
    run("--check")
    print("4) regenerar y comprobar")
    run()
    run("--check")
    src["facts"]["v1"]["es"] = "Ambas usan un cálculo."
    gen.SRC.write_text(json.dumps(src, ensure_ascii=False), encoding="utf-8")
    print("5) editar solo la fuente y comprobar")
    run("--check")
