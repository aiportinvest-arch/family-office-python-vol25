"""Chapter 16 (a): US federal estate and gift tax and the §121 exclusion, rewritten
with the standard library only (made-up inputs)."""

STEPS = (
    (10_000, 0.18),
    (20_000, 0.20),
    (40_000, 0.22),
    (60_000, 0.24),
    (80_000, 0.26),
    (100_000, 0.28),
    (150_000, 0.30),
    (250_000, 0.32),
    (500_000, 0.34),
    (750_000, 0.37),
    (1_000_000, 0.39),
    (None, 0.40),
)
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
    """(taxable gift this year, credit used this year, lifetime credit left)
    for one donee, with no gift tax paid before."""
    taxable = max(value - ANNUAL, 0)
    used_before = tentative(prior_taxable)
    this_year = tentative(prior_taxable + taxable) - used_before
    return taxable, this_year, tentative(BEA) - used_before - this_year


def home_exclusion(gain, joint=True, months=60):
    limit = 500_000 if joint else 250_000
    return min(gain, limit) if months >= 24 else None


if __name__ == "__main__":
    print(
        f"Table tax on the $15,000,000 basic exclusion (applicable credit): "
        f"${tentative(BEA):,.0f}"
    )
    print(
        f"Estate $4,000,000: tentative tax ${tentative(4_000_000):,.0f} · "
        f"tax ${estate_tax(4_000_000):,.0f}"
    )
    print(
        f"Nonresident $400,000: tax ${estate_tax(400_000, nonresident=True):,.0f}"
    )
    for label, prior in (
        ("no earlier gifts", 0),
        ("with 31,000 taxable from 2025", 31_000),
    ):
        taxable, used, left = gift_credit_used(100_000, prior)
        print(
            f"2026 gift of $100,000, {label}:\n  taxable ${taxable:,}"
            f" · credit used ${used:,.0f} · left ${left:,.0f}"
        )
    print(f"§121 gain $380,000, joint: excluded ${home_exclusion(380_000):,}")
    print(
        f"§121 gain $620,000, joint: gain left "
        f"${620_000 - home_exclusion(620_000):,}"
    )
    for gross in (15_000_000, 15_100_000, 20_000_000):
        print(f"Estate ${gross:,}: tax ${estate_tax(gross):,.0f}")
    print(
        f"Estate $15,000,000 + taxable gifts $112,000: tax "
        f"${estate_tax(15_000_000, 112_000):,.0f}"
    )
