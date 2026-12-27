# 4장: 실제 지출 엔진과 필요 수익률 함수를 불러 같은 값인지 본다
import os
import sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 out/ 의 출력을 읽는다")
    sys.exit(2)
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(root) / "engine"))
from aifi_core import alm, spend

SC = {"inflation": 0.025, "residence": "US", "tax_year": 2026, "filing": "single", "base_currency": "USD",
      "start_age": {"member": "m1", "age": 65}, "end_age": 95, "withdrawal_tax_rate": 0.15, "claim_ages": {"p1": 67}}
HOUSE = {"members": [{"id": "m1", "birth_year": 1976, "citizenship": ["US"]}], "items": [
    {"id": "cash", "kind": "asset", "cat": "cash", "owner": "m1", "amount": 100000, "currency": "USD", "period": "once", "liquid": True},
    {"id": "p1", "kind": "flow", "cat": "pension_income", "owner": "m1", "amount": 2500, "currency": "USD", "period": "month", "pension_kind": "us_ss_pia"}]}
RATES = {"low": 0.01, "base": 0.03, "high": 0.05}
inp = {"household": HOUSE, "assumptions": {k: dict(SC, real_return=r) for k, r in RATES.items()}, "include_paths": True}
out = spend.spending_range(inp)
print("상태:", out["status"], "/ 다시 확인할 점", len(out["recheck_codes"]), "개")
for key, v in out["scenarios"].items():
    print(f"{key}: 월 {v['monthly']:,.2f}  빌리지 않고 {v['monthly_no_borrow']:,.2f}  묶는 해 {65 + v['binding_year_index']}세")
    for target in (2200, 2600, 3000):
        dep = spend.balance_path(v, target, 65)["depletion"]
        state = "남음" if not dep["depleted"] else f"{dep['age']}세 소진"
        print(f"   목표 {target:,}: {state}  최저 잔액 {dep['min_balance']:,.0f}")

spec = {"spending_target": {"low": 2200, "base": 2600, "high": 3000, "currency": "USD"},
        "assets": {"total": 100000, "withdrawal_tax_rate": 0.15, "currency": "USD"},
        "pension_net_schedule": out["scenarios"]["base"]["pnet"], "horizon_years": 30, "inflation": 0.025}
for basis in ("lifetime_avg", "no_borrow"):
    levels = alm.required_return(dict(spec, spending_basis=basis)).value["levels"]
    print("필요 수익률, 기준 =", basis)
    for key, lv in levels.items():
        tail = " (탐색 하한)" if lv.get("required_return_floor") else ""
        print(f"   {key}: 실질 {lv['required_return_real']:.1%}, 명목 {lv['required_return_nominal']:.1%}{tail}")
