"""Chapter 18 (b): call one estate-tax query in three languages and count what
changes and what stays. Made-up inputs."""

import os
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
root = os.environ.get("AIPORT_ROOT")
if not root:
    print("Without the site source, read the output under out/")
    sys.exit(2)
sys.path.insert(0, str(Path(root) / "engine"))
from aifi_core import api, kr_benefits

HANGUL = re.compile("[\uac00-\ud7a3]")
SPEC = dict(
    year=2026,
    decedent_status="us_citizen_or_domiciliary",
    gross_estate_usd=20_000_000,
    deductions_other_usd=0,
    adjusted_taxable_gifts_usd=0,
)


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
    print(
        f"{lang}: tax {v['estate_tax_usd']:,.0f} · strings with Korean {korean(v)} · "
        f"same tax as ko {v['estate_tax_usd'] == base['estate_tax_usd']}"
    )
    print(
        "    treaty code among the excluded:",
        [c for c in codes if "TREATY" in c][0],
    )
    t = v["texts"][0]
    print(
        "    texts[0]:", "(a Korean sentence)" if HANGUL.search(t) else t[:44] + "…"
    )


def has_lang(fn):  # follow the wrappers inward to the language layer
    while fn is not None:
        if fn.__module__.endswith("lang_en"):
            return True
        fn = getattr(fn, "__wrapped__", None)
    return False


names = sorted(kr_benefits.QUERIES)
wrapped = [n for n in names if has_lang(kr_benefits.QUERIES[n])]
print(f"queries wrapped for language: {len(wrapped)} of {len(names)}")
for name in ("us_estate_tax_federal", "kr_estate_tax", "kr_pension_income_tax"):
    r = api.kr.query(name, {"lang": "en"}).value
    why = HANGUL.sub("", r.reason) != r.reason
    shown = re.sub("[\uac00-\ud7a3]+", "<ko>", r.reason) if why else r.reason
    note = " (partly Korean)" if why else ""
    print(f"{name}, empty input, lang=en:\n  {shown!r}{note}")
