# Chapter 3: change one field at a time in the real spending engine
import copy
import os
import sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("Without the site source, read the output in out/")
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


# The engine writes its reasons in Korean; print them in English by the input key.
REASONS = {
    "household.salary": "input guard: wage and other income",
    "household.items.[].amount": "item cash has a negative amount",
    "household.items.[].liquid": "no liquid asset",
    "household.members.[].birth_year": "neither low nor high can be computed",
    "assumptions.low": "scenario names are not exactly {low, base, high}",
    "assumptions.{s}.state_tax_rate": "input guard: state income tax",
}


def run(name, change):
    inp = copy.deepcopy(BASE)
    change(inp)
    out = spend.spending_range(inp)
    if out["status"] != "OK":
        info = out.get("error") or out["errors"][0]
        where = info.get("locations") or [{"key": info["what_needed"][0]}]
        print(f"{name}: UNKNOWN {info['category']} <- {REASONS[where[0]['key']]}")
        return
    extra = f" ignored {out['ignored_inputs']}" if out.get("ignored_inputs") else ""
    print(f"{name}: base monthly {out['scenarios']['base']['monthly']:,.2f}{extra}")


def items(inp):
    return inp["household"]["items"]


run("base input        ", lambda i: None)
run("add salary        ", lambda i: i["household"].update(salary=60000))
run("add pet           ", lambda i: i["household"].update(pet="dog"))
run("negative savings  ", lambda i: items(i)[0].update(amount=-1))
run("illiquid savings  ", lambda i: items(i)[0].update(liquid=False))
run("remove birth year ", lambda i: i["household"]["members"][0].pop("birth_year"))
run("remove low case   ", lambda i: i["assumptions"].pop("low"))
run("add state tax key ", lambda i: i["assumptions"]["base"].update(state_tax_rate=0.05))

home = {"id": "home", "kind": "asset", "cat": "primary_residence", "owner": "m1", "amount": 400000,
        "currency": "USD", "period": "once", "liquid": False}
inp = copy.deepcopy(BASE)
items(inp).append(home)
inp["include_household_model"] = True
out = spend.spending_range(inp)
print("Add a 400,000 home, value change blank: base monthly",
      f"{out['scenarios']['base']['monthly']:,.2f}")
print("   flags:", [c for c in out["recheck_codes"] if "ILLIQUID" in c or "NET_WORTH" in c])
gaps, kind_bad, ignored = spend._input_guard({"household": {"salary": 1, "pet": 1}})
LABEL = {"household.salary": "wage and other income"}
print("guard returns: ask back", [LABEL[v[0]] for v in gaps.values()],
      "/ format errors", kind_bad, "/ ignored", sorted(ignored))
