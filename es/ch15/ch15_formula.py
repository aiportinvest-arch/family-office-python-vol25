"""Cap. 15 (a): llenado de vacíos y condición de una línea de 'no
incluido', reescritos (entradas inventadas). man = 10,000 KRW."""
MAN = 10_000
STANDARD = {                       # campo: (valor, artículo)
    "kr_estate_tax": {"report_months": (0, "§67①·§69①"),
                      "debts_funeral_krw": (500 * MAN, "Decreto §9②1·2")},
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
    """Crédito por impuesto extranjero: exige ambos valores; con tope."""
    if (paid is None) != (foreign_base is None):
        raise ValueError("ingrese ambos valores")
    if paid is None:
        return 0.0, True                       # (crédito, sigue en no incluido)
    return min(paid, tax0 * min(foreign_base / base, 1.0)), False


SCREEN = {"death_date": "2026-06-01", "gross_estate_krw": 200_000 * MAN,
          "debts_funeral_krw": None, "report_months": None, "prior_gifts_none_confirmed": True}

if __name__ == "__main__":
    for switch in (False, True):
        spec, done = fill("kr_estate_tax", SCREEN, switch)
        print(f"supuestos estándar {'sí' if switch else 'no'}: {len(done)} llenos,"
              f" falta primero {first_missing('kr_estate_tax', spec)}")
        for field, value, source in done:
            print(f"  {field} = {value:,} ({source})")
    print()
    tax0, base = 7_000 * MAN, 40_000 * MAN
    for label, paid, fbase in (("sin dato", None, None),
                               ("imp. extranjero 3,000", 3_000 * MAN,
                                10_000 * MAN),
                               ("imp. extranjero 1,000", 1_000 * MAN, 10_000 * MAN)):
        credit, left = foreign_credit(tax0, base, paid, fbase)
        total = tax0 - credit - 0.03 * (tax0 - credit)
        print(f"{label}: crédito {credit / MAN:,.0f} · pago {total / MAN:,.1f} man"
              f" · listado {left}")
