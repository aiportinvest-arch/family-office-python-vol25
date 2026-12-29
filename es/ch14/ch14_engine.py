"""Cap. 14 (b): llama a gift_ledger y kr_gift_tax y compara con (a).
man = 10,000 KRW."""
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
from ch14_formula import BOOK, EOK, LIMIT, MAN, gift_tax, used_in_window  # noqa: E402


def ask(kind, spec):
    return api.kr.query(kind, spec).value


gifts = [{"date": d.isoformat(), "country": "KR", "donor": "father", "donee": "me",
          "value": v, "relation": "lineal_ascendant", "donee_minor": False,
          "deduction_used_krw": u} for d, v, u in BOOK]
book = ask("gift_ledger", {"as_of": "2026-10-17", "gifts": gifts})
now = book["kr_deduction_remaining_as_of"][0]
assert now["remaining_krw"] == LIMIT - used_in_window(BOOK, BOOK[-1][0].replace(2026, 10, 17))
print(f"libro: suma de 10 años "
      f"{book['kr_10y_window'][0]['sum_krw'] / MAN:,.0f} man · "
      f"deducción libre {now['remaining_krw'] / MAN:,.0f} man KRW")
one = {"gift_date": "2026-06-01", "donor_relation": "lineal_ascendant",
       "donee_resident_kr": True, "gift_value_krw": EOK, "donee_minor": False,
       "donee_is_child_of_donor": True, "marriage_birth_event": "none",
       "report_months": 2, "prior_gifts_none_confirmed": True}
grand = dict(one, donee_is_child_of_donor=False, substitute_of_deceased_nearest_descendant=False)
for label, spec, mine in (("1 eok adulto", one, gift_tax(EOK)),
                          ("1 eok menor", dict(one, donee_minor=True), gift_tax(EOK, minor=True)),
                          ("1 eok salta generación", grand, gift_tax(EOK, skip=True)),
                          ("1 eok declarado tarde", dict(one, report_months=4), gift_tax(EOK, months=4))):
    v = ask("kr_gift_tax", spec)["gift_tax_total_krw"]
    assert abs(v - mine["pay"]) < 1, label
    print(f"igual  {label}: KRW {v:,.0f}")
prior = {"date": "2021-03-10", "value_krw": 3_000 * MAN, "same_donor_group": True,
         "relation": "lineal_ascendant", "deduction_used_krw": 3_000 * MAN, "tax_paid_krw": 0,
         "marriage_birth_deduction_used_krw": 0}
spec = dict(one, gift_date="2026-03-10", gift_value_krw=4_000 * MAN, prior_gifts=[prior])
del spec["prior_gifts_none_confirmed"]
v = ask("kr_gift_tax", spec)["gift_tax_total_krw"]
assert abs(v - gift_tax(4_000 * MAN, [(3_000 * MAN, 3_000 * MAN, 0)])["pay"]) < 1
print(f"igual  4 mil man sumados a lo previo: KRW {v:,.0f}")
print()
for label, kind, s in (
        ("donación en 2025", "kr_gift_tax", dict(one, gift_date="2025-03-10")),
        ("donaciones previas vacías", "kr_gift_tax", dict(one, prior_gifts_none_confirmed=None)),
        ("exactamente 10 años antes", "kr_gift_tax", dict(spec, gift_date="2031-03-10")),
        ("libro vacío sin confirmar", "gift_ledger", {"as_of": "2026-10-17", "gifts": []})):
    u = ask(kind, s)
    need = list(u.missing_inputs)[0]
    if not need.isascii():
        need = "fecha de vigencia de la reforma"
    print(f"{label}: {u.code} {need[:31]}")
