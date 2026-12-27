"""5장 (b) 엔진의 sensitivity_grid 를 불러 (a)의 42칸과 대조하고, 칸 수 상한을 확인한다."""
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
import ch05_grid as mine  # noqa: E402

HH = {"members": [{"id": "m1", "birth_year": 1976, "citizenship": ["US"]}],
      "items": [{"id": "i1", "kind": "asset", "cat": "cash", "owner": "m1",
                 "amount": 100000, "currency": "USD", "period": "once", "liquid": True},
                {"id": "i2", "kind": "flow", "cat": "pension_income", "owner": "m1",
                 "amount": 2500, "currency": "USD", "period": "month",
                 "pension_kind": "us_ss_pia"}]}
ASS = {k: {"inflation": 0.025, "residence": "US", "tax_year": 2026, "filing": "single",
           "base_currency": "USD", "start_age": {"member": "m1", "age": 65}, "end_age": 95,
           "withdrawal_tax_rate": 0.15, "real_return": r, "claim_ages": {"i2": 67}}
       for k, r in (("low", 0.01), ("base", 0.03), ("high", 0.05))}


def grid(xs, ys):
    return api.cashflow.sensitivity_grid({
        "household": HH, "assumptions": ASS, "scenario": "base", "value": "no_borrow",
        "x_axis": {"param": "real_return", "values": xs},
        "y_axis": {"param": "start_age", "values": ys}})


g = grid(mine.RATES, mine.AGES).value
worst, split = 0.0, []
for iy, age in enumerate(g["y"]):
    for ix, r in enumerate(g["x"]):
        cell = g["cells"][iy][ix]
        worst = max(worst, abs(cell["monthly_spending_no_borrow"] - mine.monthly(age, r)))
    at3 = g["cells"][iy][g["x"].index(0.03)]
    split.append((age, at3["monthly_spending_no_borrow"], at3["monthly_spending_lifetime_avg"]))
print(f"칸 {len(g['y'])}×{len(g['x'])} 대조, 가장 큰 차이 {worst:.6f}달러")
print("지금 입력의 칸:", g["base_cell"])
print("3% 열   빌리지 않고 / 평생 평균")
for age, nb, avg in split:
    print(f"  {age}세  {nb:8,.0f} / {avg:,.0f}")

big = grid([i / 1000 for i in range(26)], list(range(40, 65)))
print("26×25 칸:", big.value.code, "|", big.value.reason)
