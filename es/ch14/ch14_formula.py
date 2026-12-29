"""Cap. 14 (a): ventana de 10 años, uso de la deducción y fórmula del
impuesto a las donaciones (registros inventados). man = 10,000 KRW."""
from datetime import date

MAN, EOK = 10_000, 100_000_000
LIMIT, MINOR_LIMIT = 5_000 * MAN, 2_000 * MAN      # ascendiente directo
STEPS = ((1 * EOK, .10), (5 * EOK, .20), (10 * EOK, .30), (30 * EOK, .40), (None, .50))


def years_before(day, n=10):
    return day.replace(year=day.year - n)


def tax_of(base):
    total, low = 0.0, 0.0
    for high, rate in STEPS:
        total += max((base if high is None else min(base, high)) - low, 0) * rate
        low = high or low
    return total if base >= 50 * MAN else 0.0


def used_in_window(gifts, upto):
    """gifts: (fecha, monto, deducción usada entonces o None)"""
    inside = [used for day, _, used in gifts if years_before(upto) < day <= upto]
    return None if None in inside else sum(inside)


def gift_tax(amount, priors=(), minor=False, skip=False, months=2):
    """priors: (monto, deducción usada, impuesto pagado) — últimos 10 años,
    mismo donante."""
    limit = MINOR_LIMIT if minor else LIMIT
    deduct = min(max(limit - sum(u for _, u, _ in priors), 0), amount)
    total = sum(v for v, _, _ in priors)
    if total < 1_000 * MAN:
        priors, total = (), 0
    base = max(total + amount - sum(u for _, u, _ in priors) - deduct, 0)
    tax = tax_of(base)
    extra = tax * 0.30 if skip else 0.0
    credit = 0.0
    if priors and tax:
        share = sum(max(v - u, 0) for v, u, _ in priors) / base
        credit = min(sum(p for _, _, p in priors), tax * share)
    report = 0.03 * max(tax + extra - credit, 0) if months <= 3 else 0.0
    return {"base": base, "tax": tax, "credit": credit,
            "pay": tax + extra - credit - report}


BOOK = [(date(2016, 6, 1), 3_000 * MAN, 3_000 * MAN),
        (date(2025, 3, 1), 4_000 * MAN, 2_000 * MAN)]

if __name__ == "__main__":
    for label, upto in (("fecha última donación", BOOK[-1][0]),
                        ("al 2026-10-17", date(2026, 10, 17))):
        used = used_in_window(BOOK, upto)
        print(f"{label}: después de {years_before(upto)} · usado "
              f"{used // MAN:,} man · libre {(LIMIT - used) // MAN:,} man KRW")
    print()
    first = gift_tax(4_000 * MAN, [(3_000 * MAN, 3_000 * MAN, 0)])
    second = gift_tax(1_000 * MAN, [(3_000 * MAN, 3_000 * MAN, 0),
                                    (4_000 * MAN, 2_000 * MAN, first["pay"])])
    rows = [("primeros 4 mil man (tras 3 mil)", first),
            ("luego 1 mil man", second),
            ("1 eok, adulto", gift_tax(EOK)), ("1 eok, menor", gift_tax(EOK, minor=True)),
            ("1 eok, salta una generación", gift_tax(EOK, skip=True)),
            ("1 eok, declarado tarde", gift_tax(EOK, months=4))]
    for label, r in rows:
        print(f"{label}: base {r['base'] / MAN:,.0f} · imp. {r['tax'] / MAN:,.1f}"
              f" · previo {r['credit'] / MAN:,.1f}"
              f" · pago {r['pay'] / MAN:,.2f} man")
