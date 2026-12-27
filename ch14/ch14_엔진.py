"""14장 (b) 엔진의 gift_ledger·kr_gift_tax 를 불러 (a)와 대조한다."""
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
from ch14_식 import BOOK, EOK, LIMIT, MAN, gift_tax, used_in_window  # noqa: E402


def ask(kind, spec):
    return api.kr.query(kind, spec).value


gifts = [{"date": d.isoformat(), "country": "KR", "donor": "father", "donee": "me",
          "value": v, "relation": "lineal_ascendant", "donee_minor": False,
          "deduction_used_krw": u} for d, v, u in BOOK]
book = ask("gift_ledger", {"as_of": "2026-10-17", "gifts": gifts})
now = book["kr_deduction_remaining_as_of"][0]
assert now["remaining_krw"] == LIMIT - used_in_window(BOOK, BOOK[-1][0].replace(2026, 10, 17))
print(f"장부: 10년 창 합계 {book['kr_10y_window'][0]['sum_krw'] / MAN:,.0f}만 원 · "
      f"남은 공제 {now['remaining_krw'] / MAN:,.0f}만 원")
one = {"gift_date": "2026-06-01", "donor_relation": "lineal_ascendant",
       "donee_resident_kr": True, "gift_value_krw": EOK, "donee_minor": False,
       "donee_is_child_of_donor": True, "marriage_birth_event": "none",
       "report_months": 2, "prior_gifts_none_confirmed": True}
grand = dict(one, donee_is_child_of_donor=False, substitute_of_deceased_nearest_descendant=False)
for label, spec, mine in (("1억 성년", one, gift_tax(EOK)),
                          ("1억 미성년", dict(one, donee_minor=True), gift_tax(EOK, minor=True)),
                          ("1억 세대 건너뜀", grand, gift_tax(EOK, skip=True)),
                          ("1억 신고 늦음", dict(one, report_months=4), gift_tax(EOK, months=4))):
    v = ask("kr_gift_tax", spec)["gift_tax_total_krw"]
    assert abs(v - mine["pay"]) < 1, label
    print(f"일치  {label}: {v:,.0f}원")
prior = {"date": "2021-03-10", "value_krw": 3_000 * MAN, "same_donor_group": True,
         "relation": "lineal_ascendant", "deduction_used_krw": 3_000 * MAN, "tax_paid_krw": 0,
         "marriage_birth_deduction_used_krw": 0}
spec = dict(one, gift_date="2026-03-10", gift_value_krw=4_000 * MAN, prior_gifts=[prior])
del spec["prior_gifts_none_confirmed"]
v = ask("kr_gift_tax", spec)["gift_tax_total_krw"]
assert abs(v - gift_tax(4_000 * MAN, [(3_000 * MAN, 3_000 * MAN, 0)])["pay"]) < 1
print(f"일치  합산 4천만: {v:,.0f}원")
print()
for label, kind, s in (
        ("2025년 증여", "kr_gift_tax", dict(one, gift_date="2025-03-10")),
        ("이전 증여 빈칸", "kr_gift_tax", dict(one, prior_gifts_none_confirmed=None)),
        ("정확히 10년 전", "kr_gift_tax", dict(spec, gift_date="2031-03-10")),
        ("장부가 비었는데 확인 없음", "gift_ledger", {"as_of": "2026-10-17", "gifts": []})):
    u = ask(kind, s)
    print(f"{label}: {u.code} {list(u.missing_inputs)[0][:30]}")
