"""5장 (a) 표준 라이브러리로 민감도 격자와 What-if 네 가지를 다시 계산한다(가상 입력)."""


def benefit(claim):
    """월 2,500달러(67세 기준)를 claim 세에 청구할 때의 연 연금. 지출 계산이 쓰는 연 단위 비율."""
    k = (67 - claim) * 12
    cut = 5 / 9 * min(k, 36) + 5 / 12 * max(k - 36, 0) if k > 0 else 0
    add = 2 / 3 * -k if k < 0 else 0
    return 2500 * 12 * (1 - cut / 100 + add / 100)


def pensions(start, end, claim=67):
    return [benefit(claim) if start + t >= claim else 0.0 for t in range(end - start)]


def no_borrow(x0, pnet, r):
    """어느 해에도 잔액이 음수가 되지 않는 가장 큰 연 지출."""
    num, den, best = x0, 0.0, None
    for t, p in enumerate(pnet):
        d = (1 + r) ** -t
        num, den = num + p * d, den + d
        best = num / den if best is None else min(best, num / den)
    return best


def monthly(start=65, r=0.03, end=95, asset=100000, claim=67):
    return no_borrow(asset * 0.85, pensions(start, end, claim), r) / 12


def depletion(target, start=65, r=0.03, end=95, asset=100000):
    """목표 월 지출을 그대로 쓸 때 잔액이 처음 음수가 되는 나이."""
    x = asset * 0.85
    for t, p in enumerate(pensions(start, end)):
        after = x - (12 * target - p)
        if after < -1e-9 * asset:
            return start + t
        x = after * (1 + r)
    return None


AGES = [55, 58, 60, 62, 65, 68]
RATES = [0.0, 0.01, 0.02, 0.03, 0.04, 0.05, 0.06]
PRESETS = [("지금 입력", {}, 2600), ("3년 일찍", {"start": 62}, 2600),
           ("저축 15% 증가", {"asset": 115000}, 2600),
           ("5년 더 살기", {"end": 100}, 2600), ("지출 20% 충격", {}, 3120)]

if __name__ == "__main__":
    print("시작  " + "".join(f"{int(r * 100):>6}%" for r in RATES))
    for a in AGES:
        print(f"{a}세  " + "".join(f"{monthly(a, r):7,.0f}" for r in RATES))
    print()
    print(f"{'바꾼 것':<12}{'월 지출':>8}{'범위(1%~5%)':>16}  목표 지출 소진")
    for name, kw, target in PRESETS:
        lo, mid, hi = (monthly(r=r, **kw) for r in (0.01, 0.03, 0.05))
        dep = depletion(target, **kw)
        print(f"{name:<12}{mid:8,.0f}{lo:9,.0f}~{hi:,.0f}  "
              f"{'남음' if dep is None else str(dep) + '세'}")
