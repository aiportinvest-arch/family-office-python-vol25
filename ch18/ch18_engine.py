"""18장 (b): 같은 상속세 질의를 세 언어로 부르고, 무엇이 바뀌고 무엇이 그대로인지 센다. 가상 입력이다."""
import os
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 out/ 의 출력을 읽는다")
    sys.exit(2)
sys.path.insert(0, str(Path(root) / "engine"))
from aifi_core import api, kr_benefits

HANGUL = re.compile("[가-힣]")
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
    print(f"{lang}: 세액 {v['estate_tax_usd']:,.0f} · 한글 든 문자열 {korean(v)}개 · "
          f"ko 와 세액 같음 {v['estate_tax_usd'] == base['estate_tax_usd']}")
    print("    미반영 코드 중 조약 관련:", [c for c in codes if "TREATY" in c][0])
    print("    texts[0]:", v["texts"][0][:44] + "…")



def has_lang(fn):                    # 감싼 층을 안쪽까지 따라가 언어 처리 층을 찾는다
    while fn is not None:
        if fn.__module__.endswith("lang_en"):
            return True
        fn = getattr(fn, "__wrapped__", None)
    return False


names = sorted(kr_benefits.QUERIES)
wrapped = [n for n in names if has_lang(kr_benefits.QUERIES[n])]
print(f"질의 {len(names)}개 중 언어 처리를 감싼 것 {len(wrapped)}개")
for name in ("us_estate_tax_federal", "kr_estate_tax", "kr_pension_income_tax"):
    r = api.kr.query(name, {"lang": "en"}).value
    print(f"{name} 빈 입력 lang=en: {r.reason!r}")
