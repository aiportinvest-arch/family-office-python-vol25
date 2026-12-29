"""Cap. 6 (b) Recalcula con (a) los pasos del motor; envía una clave de pantalla."""
import os
import sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("Sin las fuentes del sitio: lea la salida guardada en out/")
    sys.exit(2)
sys.dont_write_bytecode = True
sys.path[:0] = [str(Path(root) / "engine"), str(Path(root) / "coord"),
                str(Path(__file__).parent)]
from aifi_core import api, derivation  # noqa: E402
from aifi_coordinator_service import validate  # noqa: E402
import ch06_replay as mine  # noqa: E402
from ch05_grid import monthly  # noqa: E402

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

for flag in (True, "full"):
    v = api.cashflow.spending_range(HH, ASS, include_derivation=flag).value
    d = v["derivation"]
    nb = v["scenarios"]["base"]["monthly_spending_no_borrow"]
    print(f"{str(flag):<5} {len(d)} grupos, pasos base "
          f"{len(d['base.monthly_spending_no_borrow'])}, al mes {nb:,.2f}")

summary = api.cashflow.spending_range(HH, ASS, include_derivation=True).value
print("¿Mismos pasos en summary y full?:", summary["derivation"] == d)

for st in d["base.monthly_spending_no_borrow"]:
    names = {i["name"]: i["value"] for i in st["inputs"]}
    head = f"{st['step']} {st['formula_id']:<24}"
    if not st["expr"]:
        print(head, "paso de decisión (sin fórmula) ->", st["result"]["value"])
        continue
    a = derivation.evaluate(st["expr"], names)
    b = mine.evaluate(st["expr"], names)
    assert abs(a - b) < 1e-9 and abs(a - st["result"]["value"]) < 1e-6
    print(head, f"fórmula {len(st['expr']):>4} car. -> {a:,.2f}")
print(f"Fórmula cerrada (script del cap. 5): {monthly():,.2f}")

for body in ({"lang": "es"}, {"lang": "es", "screen": "mobile"},
             {"include_derivation": "all"}):
    try:
        validate.calc_request(body)
        print(body, "-> aceptada")
    except validate.Invalid as e:
        print(body, "-> rechazada", e)
