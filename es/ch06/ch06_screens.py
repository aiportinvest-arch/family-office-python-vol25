"""Cap. 6 (c) Lee el HTML y CSS de ambas pantallas y cuenta las diferencias."""
import os
import re
import sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("Sin las fuentes del sitio: lea la salida guardada en out/")
    sys.exit(2)
site = Path(root) / "site"


def read(*parts):
    return site.joinpath(*parts).read_text(encoding="utf-8")


def facts(name):
    html = read("out", name)
    files = re.findall(r'<(?:script|link)\b[^>]*?(?:src|href)="([^"?]+\.(?:js|css))', html)
    return {"files": set(f.rsplit("/", 1)[-1] for f in files),
            "tabs": sorted(set(re.findall(r'data-tabk="(\w+)"', html))),
            "body": re.search(r"<body[^>]*>", html).group(0)}


pc, easy = facts("pc_es.html"), facts("es.html")
print("Archivos cargados:", len(pc["files"]), "/", len(easy["files"]))
print("Solo en la experta:", sorted(pc["files"] - easy["files"]))
print("Solo en la sencilla:", sorted(easy["files"] - pc["files"]))
print("Pestañas:", len(pc["tabs"]),
      "iguales" if pc["tabs"] == easy["tabs"] else "distintas")
print(pc["body"], "/", easy["body"])

css = read("assets", "pc.css").splitlines()
mx = [x for x in css if "body.mx" in x]
hide = [x for x in mx if "display: none" in x]
print(f"Líneas body.mx en pc.css: {len(mx)}; que ocultan: {len(hide)}")
for name in ("es_2.js", "pc_es_2.js"):
    first = read("assets", "js", name)
    m = re.search(r"matchMedia\('\((\w+-width): (\d+)px\)'\)", first)
    to = re.search(r"location\.replace\('(\w+\.html)'", first)
    print(f"{name}: {m.group(1)} {m.group(2)}px pasa a {to.group(1)}")
