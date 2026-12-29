"""Cap. 12 (b): llama a kr_estate_tax del motor con las entradas de
ejemplo de la pantalla y compara con (a). man = 10,000 KRW."""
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
from ch12_estate import E, estate  # noqa: E402

SPEC = {"death_date": "2026-06-01", "decedent_resident_kr": True, "gross_estate_krw": 20 * E,
        "debts_funeral_krw": 1 * E, "spouse_alive": True, "child_count": 2,
        "spouse_actual_inheritance_krw": 10 * E, "prior_gifts_none_confirmed": True,
        "report_months": 5}
STAT = {k: v for k, v in SPEC.items() if k != "spouse_actual_inheritance_krw"}
STAT.update(spouse_actual_inheritance_basis="statutory",
            heirs=[{"id": "c1", "kind": "child"}, {"id": "c2", "kind": "child"}])


def run(spec):
    return api.kr.query("kr_estate_tax", spec).value


share = 19 * E * 1.5 / 3.5
for label, spec, mine in [("cónyuge 10 eok", SPEC, estate(20 * E, E, 10 * E)),
                          ("cuotas legales", STAT, estate(20 * E, E, share)),
                          ("financiero neto 9 eok", dict(SPEC, net_financial_assets_krw=9 * E),
                           estate(20 * E, E, 10 * E, fin=9 * E)),
                          ("declarado en el mes 7", dict(SPEC, report_months=7),
                           estate(20 * E, E, 10 * E, months=7)),
                          ("A=19 eok", dict(SPEC, spouse_limit_A_krw=19 * E),
                           estate(20 * E, E, 10 * E, limit_a=19 * E))]:
    v = run(spec)
    assert abs(v["estate_tax_total_krw"] - mine["total"]) < 1, label
    assert abs(v["deductions_applied_krw"] - mine["ded"]) < 1, label
    print(f"{label}: base {v['taxable_base_krw'] / E:.2f} eok · impuesto "
          f"{v['estate_tax_total_krw'] / 10_000:,.0f} man · mínimo "
          f"{v['tax_is_lower_bound']}")
print()
for r in run(STAT)["heirs_statutory_split"]:
    print(f"{r['id']}: cuota {r['amount_krw'] / E:.2f} eok · impuesto prorrat. "
          f"{r['allocated_tax_reference_krw'] / 10_000:,.0f} man KRW")
print()
for label, extra in [("donaciones previas en blanco", {"prior_gifts_none_confirmed": None}),
                     ("fallecimiento en 2025", {"death_date": "2025-12-31"}),
                     ("monto del cónyuge en blanco", {"spouse_actual_inheritance_krw": None})]:
    u = run(dict(SPEC, **extra))
    need = [n if n.isascii() else "fecha de vigencia de la reforma"
            for n in u.missing_inputs]
    print(f"{label}: {u.code} {need}")
