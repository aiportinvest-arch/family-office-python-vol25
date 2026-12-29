"""Ch. 15 (b): the engine's assumption echo, registry and not-included
list, compared with (a). man = ten thousand KRW."""
import os
import sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("Without the site source, read the output in out/")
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
print("assumptions off:", u.code, list(u.missing_inputs))
v = ask(dict(BASE, use_standard_assumptions=True))
filled = [a["field"] for a in v["assumptions"] if "registry_key" in a]
assert filled == [f for f, _, _ in fill("kr_estate_tax", BASE, True)[1]]
print("assumptions on: filled", filled)
print("  also listed", [a["field"] for a in v["assumptions"] if "code" in a])
print(f"  pay KRW {v['estate_tax_total_krw']:,.0f} · floor {v['tax_is_lower_bound']}")

full = dict(BASE, debts_funeral_krw=10_000 * MAN, report_months=5)
for label, extra, paid, fbase in (
        ("screen inputs", {}, None, None),
        ("foreign tax 3,000", {"foreign_estate_tax_krw": 3_000 * MAN,
                        "foreign_taxable_base_krw": 10_000 * MAN}, 3_000 * MAN, 10_000 * MAN)):
    v = ask(dict(full, **extra))
    codes = [x["code"] for x in v["not_included"]]
    credit, left = foreign_credit(7_000 * MAN, 40_000 * MAN, paid, fbase)
    assert (FOREIGN in codes) == left
    total = 7_000 * MAN - credit - 0.03 * (7_000 * MAN - credit)
    assert abs(v["estate_tax_total_krw"] - total) < 1
    print(f"match  {label}: KRW {v['estate_tax_total_krw']:,.0f}"
          f" · not included {len(codes)}")
u = ask(dict(full, foreign_estate_tax_krw=3_000 * MAN))
print("only foreign tax:", u.code, list(u.missing_inputs))
reg = ask({}, "standard_assumptions_registry")
print("\nregistry", reg["version"], "· standard assumptions",
      len(reg["standard_assumptions"]))
# the registry names these fields in Korean; same order, shown in English
NAMES = ["official-price ratio", "average holding period", "estimated cost",
         "average expenses, debts and family"]
assert len(reg["no_value"]) == len(NAMES)
print("never filled:", ", ".join(NAMES))
print()
for label, debts in (("left blank", None), ("sent as 0", 0)):
    v = ask(dict(BASE, debts_funeral_krw=debts, use_standard_assumptions=True))
    filled = [a["field"] for a in v["assumptions"] if "registry_key" in a]
    print(f"funeral cost {label}: filled {len(filled)}"
          f" · pay KRW {v['estate_tax_total_krw']:,.0f}")
