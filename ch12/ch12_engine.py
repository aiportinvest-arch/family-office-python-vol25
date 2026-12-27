"""12장 (b) 화면이 쓰는 예시 입력으로 엔진 kr_estate_tax 를 불러 (a)와 대조한다."""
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
from ch12_estate import E, estate  # noqa: E402

SPEC = {"death_date": "2026-06-01", "decedent_resident_kr": True, "gross_estate_krw": 20 * E,
        "debts_funeral_krw": 1 * E, "spouse_alive": True, "child_count": 2,
        "spouse_actual_inheritance_krw": 10 * E, "prior_gifts_none_confirmed": True,
        "report_months": 5}
STAT = {k: v for k, v in SPEC.items() if k != "spouse_actual_inheritance_krw"}
STAT.update(spouse_actual_inheritance_basis="statutory",
            heirs=[{"id": "c1", "kind": "child"}, {"id": "c2", "kind": "child"}])


def run(spec):
    return api.kr.query("kr_estate_tax", spec).value


share = 19 * E * 1.5 / 3.5
for label, spec, mine in [("배우자 10억", SPEC, estate(20 * E, E, 10 * E)),
                          ("법정상속분 가정", STAT, estate(20 * E, E, share)),
                          ("순금융 9억", dict(SPEC, net_financial_assets_krw=9 * E),
                           estate(20 * E, E, 10 * E, fin=9 * E)),
                          ("신고 7개월", dict(SPEC, report_months=7),
                           estate(20 * E, E, 10 * E, months=7)),
                          ("A=19억", dict(SPEC, spouse_limit_A_krw=19 * E),
                           estate(20 * E, E, 10 * E, limit_a=19 * E))]:
    v = run(spec)
    assert abs(v["estate_tax_total_krw"] - mine["total"]) < 1, label
    assert abs(v["deductions_applied_krw"] - mine["ded"]) < 1, label
    print(f"{label}: 과세표준 {v['taxable_base_krw'] / E:.2f}억 · 세액 "
          f"{v['estate_tax_total_krw'] / 10_000:,.0f}만 원 · 하한값 {v['tax_is_lower_bound']}")
print()
for r in run(STAT)["heirs_statutory_split"]:
    print(f"{r['id']}: 몫 {r['amount_krw'] / E:.2f}억 · 안분 세액 "
          f"{r['allocated_tax_reference_krw'] / 10_000:,.0f}만 원")
print()
for label, extra in [("사전증여 여부 빈칸", {"prior_gifts_none_confirmed": None}),
                     ("2025년 사망", {"death_date": "2025-12-31"}),
                     ("배우자 상속액 빈칸", {"spouse_actual_inheritance_krw": None})]:
    u = run(dict(SPEC, **extra))
    print(f"{label}: {u.code} {list(u.missing_inputs)}")
