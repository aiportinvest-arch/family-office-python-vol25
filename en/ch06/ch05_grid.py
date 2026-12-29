"""Chapter 5 (a): recompute the sensitivity grid and the four what-ifs with the
standard library (made-up input)."""


def benefit(claim):
    """Yearly pension when $2,500 a month (at 67) is claimed at age `claim`,
    using the yearly ratios of the spending calculation."""
    k = (67 - claim) * 12
    cut = 5 / 9 * min(k, 36) + 5 / 12 * max(k - 36, 0) if k > 0 else 0
    add = 2 / 3 * -k if k < 0 else 0
    return 2500 * 12 * (1 - cut / 100 + add / 100)


def pensions(start, end, claim=67):
    return [benefit(claim) if start + t >= claim else 0.0 for t in range(end - start)]


def no_borrow(x0, pnet, r):
    """Largest yearly spending that never turns the balance negative."""
    num, den, best = x0, 0.0, None
    for t, p in enumerate(pnet):
        d = (1 + r) ** -t
        num, den = num + p * d, den + d
        best = num / den if best is None else min(best, num / den)
    return best


def monthly(start=65, r=0.03, end=95, asset=100000, claim=67):
    return no_borrow(asset * 0.85, pensions(start, end, claim), r) / 12


def depletion(target, start=65, r=0.03, end=95, asset=100000):
    """Age at which the balance first turns negative at the target spending."""
    x = asset * 0.85
    for t, p in enumerate(pensions(start, end)):
        after = x - (12 * target - p)
        if after < -1e-9 * asset:
            return start + t
        x = after * (1 + r)
    return None


AGES = [55, 58, 60, 62, 65, 68]
RATES = [0.0, 0.01, 0.02, 0.03, 0.04, 0.05, 0.06]
PRESETS = [("Current input", {}, 2600), ("3 years earlier", {"start": 62}, 2600),
           ("Savings +15%", {"asset": 115000}, 2600),
           ("Live 5 years more", {"end": 100}, 2600),
           ("Spending shock 20%", {}, 3120)]

if __name__ == "__main__":
    print("Start " + "".join(f"{int(r * 100):>6}%" for r in RATES))
    for a in AGES:
        print(f"{a}    " + "".join(f"{monthly(a, r):7,.0f}" for r in RATES))
    print()
    print(f"{'Change':<19}{'Monthly':>8}{'Range (1%~5%)':>16}  At target")
    for name, kw, target in PRESETS:
        lo, mid, hi = (monthly(r=r, **kw) for r in (0.01, 0.03, 0.05))
        dep = depletion(target, **kw)
        print(f"{name:<19}{mid:8,.0f}{lo:9,.0f}~{hi:,.0f}  "
              f"{'lasts' if dep is None else 'out at ' + str(dep)}")
