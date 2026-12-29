"""Cap. 11 (b): llama a asset_portfolio_summary y
estate_household_summary del motor y compara con (a)."""
import os
import sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("Sin el código fuente del sitio, lea la salida en out/")
    sys.exit(2)
sys.dont_write_bytecode = True
sys.path[:0] = [str(Path(root) / "engine"), str(Path(__file__).parent)]
from aifi_core import api  # noqa: E402
from ch11_assets import DEBT, HOUSE, summary  # noqa: E402

E = 100_000_000
CAT = {"real_estate": "primary_residence"}
MEMBERS = [{"id": "m1", "relation": "self", "member_residence": "KR"},
           {"id": "m2", "relation": "spouse"}, {"id": "c1", "relation": "child"},
           {"id": "c2", "relation": "child"}]


def ledger(assets, members=MEMBERS):
    items = [{"kind": "asset", "cat": CAT.get(k, k), "amount": v * E, "currency": "KRW", "owner": o}
             for k, v, o in assets]
    debts = [{"balance": v * E, "currency": "KRW", "owner": o} for v, o in DEBT]
    return {"members": members, "items": items, "liabilities": debts}


def port(hh):
    return api.kr.query("asset_portfolio_summary", {"household": hh})


mine = summary(HOUSE, DEBT)[0]
v = port(ledger(HOUSE)).value
for who, r in mine.items():
    got = v["by_owner"][who]["KRW"]
    assert abs(got["assets"] - r["assets"] * E) < 1 and abs(got["liabilities"] - r["debts"] * E) < 1
print("sumas por propietario iguales · neto del hogar (eok)", v["totals_by_currency"]["KRW"]["net_worth"] / E)
print("códigos de supuesto:", v["codes"])
joint = port(ledger([("real_estate", 9, "joint")], MEMBERS[:2])).value
print("copropiedad:", [c for c in joint["codes"] if "JOINT" in c])
bad = port(ledger([("cash", 1, None)])).value
print("propietario en blanco:", bad.code, bad.missing_inputs)
bad = port(ledger([("cash", 1, "joint")], MEMBERS[:1])).value
print("copropiedad con 1 miembro:", bad.code)

r = api.kr.query("estate_household_summary", {
    "household": ledger(HOUSE), "decedent": "m1", "death_date": "2026-06-01",
    "queries": ["asset_portfolio_summary", "kr_estate_tax"],
    "specs": {"kr_estate_tax": {"spouse_actual_inheritance_krw": 10 * E,
                                "prior_gifts_none_confirmed": True, "report_months": 5}}}).value
print()
print("valores derivados del paquete del hogar:")
for d in r["derived"]:
    val = d["value"]
    if d["field"].endswith("_krw"):
        val = f"{val / E:g} eok"
    print(f"  {d['field']} = {val}")
tax = r["results"]["kr_estate_tax"]["value"]
print("impuesto sucesorio KRW", round(tax["estate_tax_total_krw"]),
      "· parcial", r["partial"])
