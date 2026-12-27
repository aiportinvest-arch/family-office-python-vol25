"""14장 (a) 10년 창, 공제 사용, 증여세 식을 표준 라이브러리로 다시 쓴다(가상 기록)."""
from datetime import date

MAN, EOK = 10_000, 100_000_000
LIMIT, MINOR_LIMIT = 5_000 * MAN, 2_000 * MAN      # 직계존속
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
    """gifts: (날짜, 금액, 그때 쓴 공제 또는 None)"""
    inside = [used for day, _, used in gifts if years_before(upto) < day <= upto]
    return None if None in inside else sum(inside)


def gift_tax(amount, priors=(), minor=False, skip=False, months=2):
    """priors: (금액, 그때 쓴 공제, 그때 낸 세금) — 10년 안, 같은 증여자."""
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
    for label, upto in (("마지막 증여일", BOOK[-1][0]), ("기준일 2026-10-17", date(2026, 10, 17))):
        used = used_in_window(BOOK, upto)
        print(f"{label}: 창 {years_before(upto)} 뒤 · 공제 사용 {used // MAN:,}만 원"
              f" · 남음 {(LIMIT - used) // MAN:,}만 원")
    print()
    first = gift_tax(4_000 * MAN, [(3_000 * MAN, 3_000 * MAN, 0)])
    second = gift_tax(1_000 * MAN, [(3_000 * MAN, 3_000 * MAN, 0),
                                    (4_000 * MAN, 2_000 * MAN, first["pay"])])
    rows = [("첫 4천만(앞 3천만)", first), ("이어서 1천만", second),
            ("1억, 성년", gift_tax(EOK)), ("1억, 미성년", gift_tax(EOK, minor=True)),
            ("1억, 세대 건너뜀", gift_tax(EOK, skip=True)),
            ("1억, 신고 늦음", gift_tax(EOK, months=4))]
    for label, r in rows:
        print(f"{label}: 과세표준 {r['base'] / MAN:,.0f}만 · 산출 {r['tax'] / MAN:,.1f}만"
              f" · 앞 세액 {r['credit'] / MAN:,.1f}만 · 납부 {r['pay'] / MAN:,.2f}만 원")
