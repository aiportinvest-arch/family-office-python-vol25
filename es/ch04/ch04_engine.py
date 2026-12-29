# Capítulo 4: llama a las funciones reales de gasto y rendimiento y compara
import os
import sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("Sin el código del sitio, lea la salida en out/")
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
print("estado:", out["status"], "/ puntos para revisar:",
      len(out["recheck_codes"]))
for key, v in out["scenarios"].items():
    print(f"{key}: mensual {v['monthly']:,.2f}  "
          f"sin endeudarse {v['monthly_no_borrow']:,.2f}  "
          f"año que limita: {65 + v['binding_year_index']}")
    for target in (2200, 2600, 3000):
        dep = spend.balance_path(v, target, 65)["depletion"]
        state = "dura" if not dep["depleted"] else f"se agota a los {dep['age']}"
        print(f"   objetivo {target:,}: {state}  saldo mínimo {dep['min_balance']:,.0f}")

spec = {"spending_target": {"low": 2200, "base": 2600, "high": 3000, "currency": "USD"},
        "assets": {"total": 100000, "withdrawal_tax_rate": 0.15, "currency": "USD"},
        "pension_net_schedule": out["scenarios"]["base"]["pnet"], "horizon_years": 30, "inflation": 0.025}
for basis in ("lifetime_avg", "no_borrow"):
    levels = alm.required_return(dict(spec, spending_basis=basis)).value["levels"]
    print("rendimiento necesario, base =", basis)
    for key, lv in levels.items():
        tail = " (piso)" if lv.get("required_return_floor") else ""
        print(f"   {key}: real {lv['required_return_real']:.1%}, nominal {lv['required_return_nominal']:.1%}{tail}")
