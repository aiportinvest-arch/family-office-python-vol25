# 4장: 닫힌 식·빌리지 않는 지출·잔액 경로·필요 수익률을 다시 쓰기(예시 가구, 가상)
ASSET, TAU, N, START = 100_000, 0.15, 30, 65
PENSION = [0, 0] + [30_000] * 28          # Social Security 월 2,500달러를 67세부터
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


for name, r in (("낮음 1%", 0.01), ("기준 3%", 0.03), ("높음 5%", 0.05)):
    s, at = no_borrow(r)
    print(f"{name}: 닫힌 식 {closed_form(r) / 12:,.2f}  빌리지 않고 {s / 12:,.2f}  묶는 해 {START + at}세")
    for target in (2200, 2600, 3000):
        age, low = path(r, target)
        print(f"   목표 {target:,}: {'남음' if age is None else f'{age}세 소진'}  최저 잔액 {low:,.0f}")
for target in (2200, 2600, 3000):
    r = required(target)
    if r is None:
        print(f"필요 수익률 {target:,}: 탐색 하한 -99%에서도 버팀")
    else:
        print(f"필요 수익률 {target:,}: 실질 {r:.1%}, 명목 {(1 + r) * 1.025 - 1:.1%}")
