"""Capítulo 17 (a)+(b): pequeña reescritura del ocultamiento por patrones,
comparada con la función del sitio. Todas las frases son inventadas."""
import os
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
root = os.environ.get("AIPORT_ROOT")
if not root:
    print("Sin el código del sitio, lea la salida en out/")
    sys.exit(2)
sys.path.insert(0, str(Path(root) / "coord"))
from aifi_coordinator import pii_mask

# (a) Aquí solo se reescriben seis patrones. El archivo del sitio tiene más.
MINI = [
    ("email", r"[\w.+-]+@[\w-]+\.[A-Za-z]{2,}"),
    ("id_number", r"\b\d{6}-[1-8]\d{6}\b"),
    ("id_number", r"\b\d{3}-\d{2}-\d{4}\b"),
    ("phone", r"\b010[- ]?\d{3,4}[- ]?\d{4}\b"),
    ("account", r"\b\d{3}-\d{2,6}-\d{6}\b"),
    ("name", r"\b(?:[Mm]e llamo|[Mm]i nombre es)\s+[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+"
             r"(?:\s+[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+){0,2}"),
]


def mini_mask(text):
    counts = {}
    for kind, pat in MINI:
        text, n = re.subn(pat, f"[MASK:{kind}]", text)
        if n:
            counts[kind] = counts.get(kind, 0) + n
    return text, counts


CASES = [
    "Mi nombre es Gildong Hong, teléfono 010-0000-1234",
    "Correo nobody@example.com, cuenta 110-123-456789",
    "ID de residente 990101-1234567, SSN 123-45-6789",
    "Nacido en 1962, depósitos KRW 1,200,000,000, pensión KRW 700,000 al mes",
    "Soy Gildong Hong. Depósitos de KRW 100 millones",
    "Llámeme al cero uno cero, luego doce treinta y cuatro",
]
same = 0
for i, s in enumerate(CASES, 1):
    a, b = mini_mask(s), pii_mask.mask(s)
    same += a == b
    print(f"[{i}] {b[0]}")
    print(f"    conteo {b[1] or 'ninguno'} · "
          f"{'igual que' if a == b else 'distinto de'} la reescritura")
print(f"comparación: {same}/{len(CASES)} iguales")
kinds = {r["kind"] for r in pii_mask.rules()["rules"]}
print(f"reglas del sitio: {len(pii_mask.rules()['rules'])}, tipos: {len(kinds)}")
