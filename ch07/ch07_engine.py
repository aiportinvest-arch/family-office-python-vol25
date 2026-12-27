"""7장 (b) 엔진의 연금 표, 청구 일정, 지출 계산, 과세 몫, 모름 분류를 (a)와 대조한다."""
import os
import sys
from datetime import date
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 out/ 의 출력을 읽는다")
    sys.exit(2)
sys.dont_write_bytecode = True
sys.path[:0] = [str(Path(root) / "engine"), str(Path(__file__).parent)]
from aifi_core import api, evidence, ledger as L, rules_extra, taxus  # noqa: E402
from aifi_core.rulemeta import REGISTRY  # noqa: E402
import ch07_claim as mine  # noqa: E402

hh = L.Household("h1", [L.Member("m1", birth_year=1976)], [L.Item(
    "i2", L.Kind.FLOW, L.Cat.PENSION_INCOME, 2500, "USD", "2026-01-01", "m1", "US",
    period=L.Period.MONTH, tax_basis=L.TaxBasis.PRE, pension_kind="us_ss_pia")])
HH = {"members": [{"id": "m1", "birth_year": 1976, "citizenship": ["US"]}],
      "items": [{"id": "i1", "kind": "asset", "cat": "cash", "owner": "m1",
                 "amount": 100000, "currency": "USD", "period": "once", "liquid": True},
                {"id": "i2", "kind": "flow", "cat": "pension_income", "owner": "m1",
                 "amount": 2500, "currency": "USD", "period": "month",
                 "pension_kind": "us_ss_pia"}]}
ASS = {k: {"inflation": 0.025, "residence": "US", "tax_year": 2026, "filing": "single",
           "base_currency": "USD", "start_age": {"member": "m1", "age": 65}, "end_age": 95,
           "withdrawal_tax_rate": 0.15, "real_return": r}
       for k, r in (("low", 0.01), ("base", 0.03), ("high", 0.05))}

table = api.pension.claim_options(hh).value["programs"][0]["options"]
for o in table:
    k = mine.months_early(date(1976, 7, 1), o["claim_age"])
    assert abs(o["monthly"] - float(2500 * mine.factor(k))) < 0.006
print("④ 표 아홉 줄이 월 단위 재구현과 일치:", [o["monthly"] for o in table[:3]])
sc = rules_extra.ss_claim_schedule("1976-07-01", 62, 0)
print("청구 달", sc["claim_month"], "감액", sc["reduction_months"], "개월")

for claim in (62, 67, 70):
    ass = {k: dict(v, claim_ages={"i2": claim}) for k, v in ASS.items()}
    base = api.cashflow.spending_range(HH, ass).value["scenarios"]["base"]
    print(f"지출 계산 {claim}세 청구: 연금 {base['pension_net_annual_last']:,.0f}/년,"
          f" 빌리지 않는 월 지출 {base['monthly_spending_no_borrow']:,.2f}")

R = taxus.Rules()
for other in (0, 10000, 20000, 40000):
    got = R.fed_return("single", 30000, other, 1, cum=1.025 ** 2)["taxable_ss"]
    assert abs(got - mine.taxable_ss(other, 30000, 2)) < 1e-6
print("과세되는 SS 네 경우 일치")

for code in ("MISSING_INPUT", "AMBIGUOUS_INPUT", "CONFLICT", "OUT_OF_SCOPE",
             "NOT_IMPLEMENTED", "RULE_UNVERIFIED"):
    name, who, _ = evidence.Unknown("예", code).category()
    print(f"{code:<16} -> {name:<20} {who}")
for rid in ("US.SS.EARLY_REDUCTION", "US.TAX.SS_TAXATION", "KR.NPS.DEFERRAL",
            "CORE.CASHFLOW.SPENDING_RANGE.v1"):
    print(f"{rid:<32} {REGISTRY.meta(rid).status}")
