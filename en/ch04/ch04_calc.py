# Chapter 4: closed form, no-borrowing spending, balance path and required
# return, rewritten (example household, made up)
ASSET, TAU, N, START = 100_000, 0.15, 30, 65
PENSION = [0, 0] + [30_000] * 28          # Social Security $2,500 a month from 67
X0 = ASSET * (1 - TAU)


def closed_form(r):
    d = [(1 + r) ** -t for t in range(N)]
    return (X0 + sum(p * w for p, w in zip(PENSION, d))) / sum(d)


def no_borrow(r):
    num, den, best, at = X0, 0.0, None, 0
    for t in range(N):
        d = (1 + r) ** -t
        num, den = num + PENSION[t] * d, den + d
        if best is None or num / den < best:
            best, at = num / den, t
    return best, at


def path(r, monthly):
    x, low, first = X0, None, None
    for t in range(N):
        after = x - (12 * monthly - PENSION[t])
        if first is None and after < -1e-9 * X0:
            first = t
        low = after if low is None else min(low, after)
        x = after * (1 + r)
    return (None if first is None else START + first), low


def slack(r, monthly):
    acc, low = X0, None
    for t in range(N):
        acc -= (12 * monthly - PENSION[t]) * (1 + r) ** -t
        low = acc if low is None else min(low, acc)
    return low


def required(monthly):
    lo = -0.99
    if slack(lo, monthly) >= 0:
        return None
    step = lo
    while slack(step, monthly) < 0:
        lo, step = step, step + 0.001
    for _ in range(100):
        mid = (lo + step) / 2
        lo, step = (mid, step) if slack(mid, monthly) < 0 else (lo, mid)
    return step


for name, r in (("Low 1%", 0.01), ("Base 3%", 0.03), ("High 5%", 0.05)):
    s, at = no_borrow(r)
    print(f"{name}: closed form {closed_form(r) / 12:,.2f}  "
          f"no borrowing {s / 12:,.2f}  binding age {START + at}")
    for target in (2200, 2600, 3000):
        age, low = path(r, target)
        state = "lasts" if age is None else f"runs out at {age}"
        print(f"   target {target:,}: {state}  lowest balance {low:,.0f}")
for target in (2200, 2600, 3000):
    r = required(target)
    if r is None:
        print(f"required return {target:,}: lasts even at the -99% search floor")
    else:
        print(f"required return {target:,}: real {r:.1%}, "
              f"nominal {(1 + r) * 1.025 - 1:.1%}")
