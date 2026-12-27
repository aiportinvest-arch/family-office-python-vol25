"""16장 (a) 미국 연방 유산·증여세와 §121 제외를 표준 라이브러리로 다시 쓴다(가상 입력)."""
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
    """(올해 과세 증여, 올해 쓰는 공제, 남는 평생 공제) — 수증자 한 명, 앞 증여세 0."""
    taxable = max(value - ANNUAL, 0)
    used_before = tentative(prior_taxable)
    this_year = tentative(prior_taxable + taxable) - used_before
    return taxable, this_year, tentative(BEA) - used_before - this_year


def home_exclusion(gain, joint=True, months=60):
    limit = 500_000 if joint else 250_000
    return min(gain, limit) if months >= 24 else None


if __name__ == "__main__":
    print(f"기초 공제액 $15,000,000 의 표 세액(적용 공제): ${tentative(BEA):,.0f}")
    print(f"유산 $4,000,000: 임시 세액 ${tentative(4_000_000):,.0f} · 세금 ${estate_tax(4_000_000):,.0f}")
    print(f"비거주자 $400,000: 세금 ${estate_tax(400_000, nonresident=True):,.0f}")
    for label, prior in (("앞 증여 0", 0), ("2025년 과세분 31,000 반영", 31_000)):
        taxable, used, left = gift_credit_used(100_000, prior)
        print(f"2026년 $100,000 증여, {label}: 과세 ${taxable:,} · 공제 ${used:,.0f}"
              f" · 남음 ${left:,.0f}")
    print(f"§121 차익 $380,000 부부합산: 제외 ${home_exclusion(380_000):,}")
    print(f"§121 차익 $620,000 부부합산: 남는 차익 ${620_000 - home_exclusion(620_000):,}")
    for gross in (15_000_000, 15_100_000, 20_000_000):
        print(f"유산 ${gross:,}: 세금 ${estate_tax(gross):,.0f}")
    print(f"유산 $15,000,000 + 과세 증여 $112,000: 세금 ${estate_tax(15_000_000, 112_000):,.0f}")
