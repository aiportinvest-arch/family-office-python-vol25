# 3장: 실제 지출 엔진에 칸을 하나씩 바꿔 넣는다
import copy
import os
import sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 out/ 의 출력을 읽는다")
    sys.exit(2)
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(root) / "engine"))
from aifi_core import spend

SC = {"inflation": 0.025, "residence": "US", "tax_year": 2026, "filing": "single", "base_currency": "USD",
      "start_age": {"member": "m1", "age": 65}, "end_age": 95, "withdrawal_tax_rate": 0.15, "claim_ages": {"p1": 67}}
BASE = {"household": {"members": [{"id": "m1", "birth_year": 1976, "citizenship": ["US"]}], "items": [
    {"id": "cash", "kind": "asset", "cat": "cash", "owner": "m1", "amount": 100000, "currency": "USD", "period": "once", "liquid": True},
    {"id": "p1", "kind": "flow", "cat": "pension_income", "owner": "m1", "amount": 2500, "currency": "USD", "period": "month", "pension_kind": "us_ss_pia"}]},
    "assumptions": {k: dict(SC, real_return=r) for k, r in (("low", 0.01), ("base", 0.03), ("high", 0.05))}}


def run(name, change):
    inp = copy.deepcopy(BASE)
    change(inp)
    out = spend.spending_range(inp)
    if out["status"] != "OK":
        info = out.get("error") or out["errors"][0]
        print(f"{name}: UNKNOWN {info['category']} <- {out['reason'].split(' — ')[0]}")
        return
    extra = f" 무시 {out['ignored_inputs']}" if out.get("ignored_inputs") else ""
    print(f"{name}: 기준 월 {out['scenarios']['base']['monthly']:,.2f}{extra}")


def items(inp):
    return inp["household"]["items"]


run("기본 입력        ", lambda i: None)
run("salary 추가      ", lambda i: i["household"].update(salary=60000))
run("pet 추가         ", lambda i: i["household"].update(pet="개"))
run("예금을 음수로    ", lambda i: items(i)[0].update(amount=-1))
run("예금을 비유동으로", lambda i: items(i)[0].update(liquid=False))
run("출생연도 지움    ", lambda i: i["household"]["members"][0].pop("birth_year"))
run("낮음 가정 지움   ", lambda i: i["assumptions"].pop("low"))
run("주 소득세 키 넣음", lambda i: i["assumptions"]["base"].update(state_tax_rate=0.05))

home = {"id": "home", "kind": "asset", "cat": "primary_residence", "owner": "m1", "amount": 400000,
        "currency": "USD", "period": "once", "liquid": False}
inp = copy.deepcopy(BASE)
items(inp).append(home)
inp["include_household_model"] = True
out = spend.spending_range(inp)
print("집 40만 추가, 오르내림 빈칸: 기준 월", f"{out['scenarios']['base']['monthly']:,.2f}")
print("   붙은 표시:", [c for c in out["recheck_codes"] if "ILLIQUID" in c or "NET_WORTH" in c])
gaps, kind_bad, ignored = spend._input_guard({"household": {"salary": 1, "pet": 1}})
print("가드 반환: 되묻기", list(gaps), "/ 형식 오류", kind_bad, "/ 무시", sorted(ignored))
