"""Capítulo 18 (b): llama la misma consulta sucesoria en tres idiomas y cuenta
qué cambia y qué se mantiene. Datos inventados."""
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
from aifi_core import api, kr_benefits

HANGUL = re.compile("[\uac00-\ud7a3]")
SPEC = dict(year=2026, decedent_status="us_citizen_or_domiciliary", gross_estate_usd=20_000_000,
            deductions_other_usd=0, adjusted_taxable_gifts_usd=0)


def korean(v):
    if isinstance(v, str):
        return 1 if HANGUL.search(v) else 0
    if isinstance(v, dict):
        return sum(korean(x) for x in v.values())
    if isinstance(v, list):
        return sum(korean(x) for x in v)
    return 0


base = None
for lang in ("ko", "en", "es"):
    v = api.kr.query("us_estate_tax_federal", dict(SPEC, lang=lang)).value
    codes = [x["code"] for x in v["not_included"]]
    base = base or v
    same = v["estate_tax_usd"] == base["estate_tax_usd"]
    print(f"{lang}: impuesto {v['estate_tax_usd']:,.0f} · cadenas con coreano "
          f"{korean(v)} · mismo impuesto que ko {same}")
    print("    código de tratado entre lo excluido:", [c for c in codes if "TREATY" in c][0])
    t = v["texts"][0]
    shown = "(frase en coreano)" if HANGUL.search(t) else t[:44] + "…"
    print("    texts[0]:", shown)



def has_lang(fn):                    # recorre las capas hasta la del idioma
    while fn is not None:
        if fn.__module__.endswith("lang_en"):
            return True
        fn = getattr(fn, "__wrapped__", None)
    return False


names = sorted(kr_benefits.QUERIES)
wrapped = [n for n in names if has_lang(kr_benefits.QUERIES[n])]
print(f"consultas envueltas para el idioma: {len(wrapped)} de {len(names)}")
for name in ("us_estate_tax_federal", "kr_estate_tax", "kr_pension_income_tax"):
    r = api.kr.query(name, {"lang": "en"}).value
    why = HANGUL.sub("", r.reason) != r.reason
    shown = HANGUL.sub("?", r.reason) if why else r.reason
    note = " (en parte en coreano)" if why else ""
    print(f"{name}, sin datos, lang=en:\n  {shown!r}{note}")
