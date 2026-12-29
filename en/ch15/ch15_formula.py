"""Ch. 15 (a): filling blanks and the condition for an item in the
"not included" list, rewritten (made-up inputs). man = ten thousand KRW."""
MAN = 10_000
STANDARD = {                       # field: (value, article)
    "kr_estate_tax": {"report_months": (0, "§67①·§69①"),
                      "debts_funeral_krw": (500 * MAN, "Decree §9②1·2")},
    "kr_gift_tax": {"report_months": (0, "§68①·§69②")},
}
REQUIRED = {"kr_estate_tax": ("death_date", "gross_estate_krw", "debts_funeral_krw",
                              "report_months", "prior_gifts_none_confirmed")}


def fill(name, spec, use_standard=False):
    out, done = dict(spec), []
    if use_standard:
        for field, (value, source) in STANDARD.get(name, {}).items():
            if out.get(field) is None:
                out[field] = value
                done.append((field, value, source))
    return out, done


def first_missing(name, spec):
    return next((f for f in REQUIRED.get(name, ()) if spec.get(f) is None), None)


def foreign_credit(tax0, base, paid=None, foreign_base=None):
    """Foreign tax credit: needs both values, capped by the ratio."""
    if (paid is None) != (foreign_base is None):
        raise ValueError("enter both values")
    if paid is None:
        return 0.0, True                       # (credit, stays in not-included)
    return min(paid, tax0 * min(foreign_base / base, 1.0)), False


SCREEN = {"death_date": "2026-06-01", "gross_estate_krw": 200_000 * MAN,
          "debts_funeral_krw": None, "report_months": None, "prior_gifts_none_confirmed": True}

if __name__ == "__main__":
    for switch in (False, True):
        spec, done = fill("kr_estate_tax", SCREEN, switch)
        print(f"standard assumptions {'on' if switch else 'off'}: {len(done)} filled,"
              f" first missing {first_missing('kr_estate_tax', spec)}")
        for field, value, source in done:
            print(f"  {field} = {value:,} ({source})")
    print()
    tax0, base = 7_000 * MAN, 40_000 * MAN
    for label, paid, fbase in (("no entry", None, None),
                               ("foreign tax 3,000", 3_000 * MAN, 10_000 * MAN),
                               ("foreign tax 1,000", 1_000 * MAN, 10_000 * MAN)):
        credit, left = foreign_credit(tax0, base, paid, fbase)
        total = tax0 - credit - 0.03 * (tax0 - credit)
        print(f"{label}: credit {credit / MAN:,.0f} · pay {total / MAN:,.1f} man"
              f" · listed {left}")
