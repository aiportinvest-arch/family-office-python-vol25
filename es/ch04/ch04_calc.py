# Capítulo 4: fórmula cerrada, gasto sin endeudarse, trayectoria del saldo y
# rendimiento necesario (hogar de ejemplo, ficticio)
ASSET, TAU, N, START = 100_000, 0.15, 30, 65
PENSION = [0, 0] + [30_000] * 28          # Social Security: $2,500 al mes desde los 67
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


for name, r in (("Bajo 1%", 0.01), ("Base 3%", 0.03), ("Alto 5%", 0.05)):
    s, at = no_borrow(r)
    print(f"{name}: cerrada {closed_form(r) / 12:,.2f}  "
          f"sin endeudarse {s / 12:,.2f}  año que limita: {START + at}")
    for target in (2200, 2600, 3000):
        age, low = path(r, target)
        state = "dura" if age is None else f"se agota a los {age}"
        print(f"   objetivo {target:,}: {state}  saldo mínimo {low:,.0f}")
for target in (2200, 2600, 3000):
    r = required(target)
    if r is None:
        print(f"rendimiento {target:,}: se mantiene aun en el piso de -99%")
    else:
        print(f"rendimiento {target:,}: real {r:.1%}, "
              f"nominal {(1 + r) * 1.025 - 1:.1%}")
