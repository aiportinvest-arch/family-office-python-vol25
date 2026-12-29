"""Capítulo 16 (a): impuesto federal de EE. UU. sobre sucesiones y donaciones
y exclusión §121, reescritos solo con la biblioteca estándar (datos inventados)."""
STEPS = ((10_000, .18), (20_000, .20), (40_000, .22), (60_000, .24), (80_000, .26),
         (100_000, .28), (150_000, .30), (250_000, .32), (500_000, .34), (750_000, .37),
         (1_000_000, .39), (None, .40))
BEA, ANNUAL, NRA_CREDIT = 15_000_000, 19_000, 13_000


def tentative(x):
    total, low = 0.0, 0
    for high, rate in STEPS:
        total += max((x if high is None else min(x, high)) - low, 0) * rate
        low = high or low
    return total


def estate_tax(gross, adjusted_gifts=0, nonresident=False):
    if nonresident:
        return max(tentative(gross) - NRA_CREDIT, 0.0)
    return max(tentative(gross + adjusted_gifts) - tentative(BEA), 0.0)


def gift_credit_used(value, prior_taxable=0):
    """(donación gravable del año, crédito usado este año, crédito vitalicio
    restante) para un donatario, sin impuesto pagado antes."""
    taxable = max(value - ANNUAL, 0)
    used_before = tentative(prior_taxable)
    this_year = tentative(prior_taxable + taxable) - used_before
    return taxable, this_year, tentative(BEA) - used_before - this_year


def home_exclusion(gain, joint=True, months=60):
    limit = 500_000 if joint else 250_000
    return min(gain, limit) if months >= 24 else None


if __name__ == "__main__":
    print(f"Impuesto de tabla sobre la exclusión básica de $15,000,000 "
          f"(crédito aplicable): ${tentative(BEA):,.0f}")
    print(f"Sucesión $4,000,000: impuesto provisional "
          f"${tentative(4_000_000):,.0f} · impuesto ${estate_tax(4_000_000):,.0f}")
    print(f"No residente $400,000: impuesto "
          f"${estate_tax(400_000, nonresident=True):,.0f}")
    for label, prior in (("sin donaciones previas", 0),
                         ("con 31,000 gravables de 2025", 31_000)):
        taxable, used, left = gift_credit_used(100_000, prior)
        print(f"Donación de $100,000 en 2026, {label}:\n  gravable ${taxable:,}"
              f" · crédito usado ${used:,.0f} · queda ${left:,.0f}")
    print(f"§121 ganancia $380,000, conjunta: excluido "
          f"${home_exclusion(380_000):,}")
    print(f"§121 ganancia $620,000, conjunta: queda "
          f"${620_000 - home_exclusion(620_000):,}")
    for gross in (15_000_000, 15_100_000, 20_000_000):
        print(f"Sucesión ${gross:,}: impuesto ${estate_tax(gross):,.0f}")
    print(f"Sucesión $15,000,000 + donaciones gravables $112,000: impuesto "
          f"${estate_tax(15_000_000, 112_000):,.0f}")
