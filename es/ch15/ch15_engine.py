"""Cap. 15 (b): eco de supuestos, registro y lista de no incluidos del
motor, comparados con (a). man = 10,000 KRW."""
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
from ch15_formula import MAN, SCREEN, fill, foreign_credit  # noqa: E402

BASE = dict(SCREEN, decedent_resident_kr=True, spouse_alive=True, child_count=2,
            spouse_actual_inheritance_krw=100_000 * MAN)
FOREIGN = "NOT_INCLUDED_ESTATE_FOREIGN_TAX_CREDIT"


def ask(spec, kind="kr_estate_tax"):
    return api.kr.query(kind, spec).value


u = ask(BASE)
print("supuestos estándar no:", u.code, list(u.missing_inputs))
v = ask(dict(BASE, use_standard_assumptions=True))
filled = [a["field"] for a in v["assumptions"] if "registry_key" in a]
assert filled == [f for f, _, _ in fill("kr_estate_tax", BASE, True)[1]]
print("supuestos estándar sí: llenó", filled)
print("  también en la lista", [a["field"] for a in v["assumptions"] if "code" in a])
print(f"  pago KRW {v['estate_tax_total_krw']:,.0f}"
      f" · mínimo {v['tax_is_lower_bound']}")

full = dict(BASE, debts_funeral_krw=10_000 * MAN, report_months=5)
for label, extra, paid, fbase in (
        ("datos de pantalla", {}, None, None),
        ("imp. extranjero 3,000", {"foreign_estate_tax_krw": 3_000 * MAN,
                        "foreign_taxable_base_krw": 10_000 * MAN}, 3_000 * MAN, 10_000 * MAN)):
    v = ask(dict(full, **extra))
    codes = [x["code"] for x in v["not_included"]]
    credit, left = foreign_credit(7_000 * MAN, 40_000 * MAN, paid, fbase)
    assert (FOREIGN in codes) == left
    total = 7_000 * MAN - credit - 0.03 * (7_000 * MAN - credit)
    assert abs(v["estate_tax_total_krw"] - total) < 1
    print(f"igual  {label}: KRW {v['estate_tax_total_krw']:,.0f}"
          f" · no incluidos {len(codes)}")
u = ask(dict(full, foreign_estate_tax_krw=3_000 * MAN))
print("solo impuesto extranjero:", u.code, list(u.missing_inputs))
reg = ask({}, "standard_assumptions_registry")
print("\nregistro", reg["version"], "· supuestos estándar",
      len(reg["standard_assumptions"]))
# el registro nombra estos campos en coreano; mismo orden, en español
NAMES = ["razón del precio oficial", "años promedio de tenencia",
         "costo estimado", "gastos, deudas y familia promedio"]
assert len(reg["no_value"]) == len(NAMES)
print("nunca se llenan:", ", ".join(NAMES))
print()
for label, debts in (("en blanco", None), ("enviado como 0", 0)):
    v = ask(dict(BASE, debts_funeral_krw=debts, use_standard_assumptions=True))
    filled = [a["field"] for a in v["assumptions"] if "registry_key" in a]
    print(f"gasto funerario {label}: llenos {len(filled)}"
          f" · pago KRW {v['estate_tax_total_krw']:,.0f}")
