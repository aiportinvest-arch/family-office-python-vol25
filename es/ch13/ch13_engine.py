"""Cap. 13 (b): llama a cuatro consultas del motor y compara con (a)
al won."""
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
from ch13_formula import EOK, acquisition, comprehensive, home_sale, property_tax  # noqa: E402


def ask(kind, spec):
    return api.kr.query(kind, spec).value


def same(label, engine, mine):
    assert abs(engine - mine) < 1, (label, engine, mine)
    print(f"igual  {label}: KRW {engine:,.0f}")


for v in (4, 10):
    house = {"assessed_value_krw": v * EOK, "one_house_household": True}
    r = ask("kr_property_tax", {"tax_year": 2026, "houses": [house]})
    same(f"impuesto predial {v} eok", r["property_tax_total_krw"], property_tax(v * EOK))
comp = {"tax_year": 2026, "taxpayer": "individual", "official_price_total_krw": 15 * EOK,
        "house_count": 1, "one_house_household": True, "owner_age": 66, "holding_years": 6,
        "property_tax_credit_krw": 300_000, "section8_4_special_case": False}
same("impuesto integral 15 eok", ask("kr_comprehensive_property_tax", comp)["comprehensive_tax_krw"],
     comprehensive(15 * EOK, 66, 6, 300_000))
sale = {"sale_price_krw": 15 * EOK, "acquisition_price_krw": 5 * EOK, "necessary_expenses_krw": 0,
        "acquired_on": "2014-03-10", "sold_on": "2026-11-20", "house_count_after": 1,
        "residence_years": 12, "adjusted_at_acq": False}
for p in (15, 20):
    r = ask("kr_home_sale_tax", dict(sale, sale_price_krw=p * EOK))
    same(f"impuesto a la ganancia {p} eok", r["income_tax_krw"], home_sale(p * EOK, 5 * EOK, 12, 12))
buy = {"acquired_on": "2026-10-01", "acquisition_value_krw": 8 * EOK, "buyer": "individual",
       "house_count_after": 2, "acquisition_in_adjusted_area": True}
for sc, temporary in zip(ask("kr_acquisition_tax", buy)["scenarios"], (True, False)):
    name = "2 viviendas temporal" if temporary else "2 viviendas no temporal"
    same(name, sc["acquisition_tax_krw"],
         acquisition(8 * EOK, 2, True, temporary))
print()
for label, kind, spec in (
        ("venta en 2027", "kr_home_sale_tax", dict(sale, sold_on="2027-01-05")),
        ("venta en el aniversario", "kr_home_sale_tax", dict(sale, acquired_on="2014-11-20")),
        ("predial del año 2027", "kr_property_tax", {"tax_year": 2027, "houses": [house]}),
        ("casa donada en zona regulada", "kr_acquisition_tax",
         dict(buy, cause="gift"))):
    u = ask(kind, spec)
    print(f"{label}: {u.code}")
