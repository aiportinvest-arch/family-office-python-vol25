"""15장 (b) 엔진의 가정 에코·레지스트리·미반영 목록을 불러 (a)와 대조한다."""
import os
import sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 out/ 의 출력을 읽는다")
    sys.exit(2)
sys.dont_write_bytecode = True
sys.path[:0] = [str(Path(root) / "engine"), str(Path(__file__).parent)]
from aifi_core import api  # noqa: E402
from ch15_식 import MAN, SCREEN, fill, foreign_credit  # noqa: E402

BASE = dict(SCREEN, decedent_resident_kr=True, spouse_alive=True, child_count=2,
            spouse_actual_inheritance_krw=100_000 * MAN)
FOREIGN = "NOT_INCLUDED_ESTATE_FOREIGN_TAX_CREDIT"


def ask(spec, kind="kr_estate_tax"):
    return api.kr.query(kind, spec).value


u = ask(BASE)
print("표준 가정 끔:", u.code, list(u.missing_inputs))
v = ask(dict(BASE, use_standard_assumptions=True))
filled = [a["field"] for a in v["assumptions"] if "registry_key" in a]
assert filled == [f for f, _, _ in fill("kr_estate_tax", BASE, True)[1]]
print("표준 가정 켬: 채움", filled)
print("  함께 실린 가정", [a["field"] for a in v["assumptions"] if "code" in a])
print(f"  납부 {v['estate_tax_total_krw']:,.0f}원 · 하한값 {v['tax_is_lower_bound']}")

full = dict(BASE, debts_funeral_krw=10_000 * MAN, report_months=5)
for label, extra, paid, fbase in (
        ("화면 입력", {}, None, None),
        ("외국세 3,000만", {"foreign_estate_tax_krw": 3_000 * MAN,
                        "foreign_taxable_base_krw": 10_000 * MAN}, 3_000 * MAN, 10_000 * MAN)):
    v = ask(dict(full, **extra))
    codes = [x["code"] for x in v["not_included"]]
    credit, left = foreign_credit(7_000 * MAN, 40_000 * MAN, paid, fbase)
    assert (FOREIGN in codes) == left
    total = 7_000 * MAN - credit - 0.03 * (7_000 * MAN - credit)
    assert abs(v["estate_tax_total_krw"] - total) < 1
    print(f"일치  {label}: {v['estate_tax_total_krw']:,.0f}원 · 미반영 {len(codes)}줄")
u = ask(dict(full, foreign_estate_tax_krw=3_000 * MAN))
print("외국세만 입력:", u.code, list(u.missing_inputs))
reg = ask({}, "standard_assumptions_registry")
print("\n레지스트리", reg["version"], "· 표준 가정", len(reg["standard_assumptions"]), "개")
print("값을 만들지 않는 것:", ", ".join(x["field"] for x in reg["no_value"]))
print()
for label, debts in (("칸이 비어 있음", None), ("0원을 보냄", 0)):
    v = ask(dict(BASE, debts_funeral_krw=debts, use_standard_assumptions=True))
    filled = [a["field"] for a in v["assumptions"] if "registry_key" in a]
    print(f"장례비 {label}: 채움 {len(filled)}칸 · 납부 {v['estate_tax_total_krw']:,.0f}원")
