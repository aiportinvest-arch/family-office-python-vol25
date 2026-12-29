# Capítulo 3: cambia un campo cada vez en el motor de gasto real
import copy
import os
import sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("Sin el código del sitio, lea la salida en out/")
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


# El motor escribe sus motivos en coreano; aquí se imprimen en español según
# la clave de entrada.
REASONS = {
    "household.salary": "guardián: sueldo y otros ingresos",
    "household.items.[].amount": "la partida cash tiene importe negativo",
    "household.items.[].liquid": "sin activo líquido",
    "household.members.[].birth_year": "no se puede calcular ni low ni high",
    "assumptions.low": "los escenarios no son exactamente {low, base, high}",
    "assumptions.{s}.state_tax_rate": "guardián: impuesto estatal",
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
    extra = f" ignorado {out['ignored_inputs']}" if out.get("ignored_inputs") else ""
    print(f"{name}: base mensual {out['scenarios']['base']['monthly']:,.2f}{extra}")


def items(inp):
    return inp["household"]["items"]


run("entrada base       ", lambda i: None)
run("añadir salary      ", lambda i: i["household"].update(salary=60000))
run("añadir pet         ", lambda i: i["household"].update(pet="perro"))
run("ahorro negativo    ", lambda i: items(i)[0].update(amount=-1))
run("ahorro no líquido  ", lambda i: items(i)[0].update(liquid=False))
run("quitar birth_year  ", lambda i: i["household"]["members"][0].pop("birth_year"))
run("quitar caso bajo   ", lambda i: i["assumptions"].pop("low"))
run("añadir imp. estatal", lambda i: i["assumptions"]["base"].update(state_tax_rate=0.05))

home = {"id": "home", "kind": "asset", "cat": "primary_residence", "owner": "m1", "amount": 400000,
        "currency": "USD", "period": "once", "liquid": False}
inp = copy.deepcopy(BASE)
items(inp).append(home)
inp["include_household_model"] = True
out = spend.spending_range(inp)
print("Añadir casa de 400,000, sin cambio de valor: base mensual",
      f"{out['scenarios']['base']['monthly']:,.2f}")
print("   marcas:", [c for c in out["recheck_codes"] if "ILLIQUID" in c or "NET_WORTH" in c])
gaps, kind_bad, ignored = spend._input_guard({"household": {"salary": 1, "pet": 1}})
LABEL = {"household.salary": "sueldo y otros ingresos"}
print("el guardián devuelve: preguntar", [LABEL[v[0]] for v in gaps.values()],
      "/ errores de formato", kind_bad, "/ ignorado", sorted(ignored))
