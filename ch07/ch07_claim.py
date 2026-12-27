"""7장 (a) 표준 라이브러리로 연금 수령 배율과 Social Security 과세 몫을 다시 만든다(가상 입력)."""
import calendar
from datetime import date, timedelta
from fractions import Fraction


def age_reached(birth, years):
    """그 나이에 도달한 날은 생일 전날이다."""
    y, m = birth.year + years, birth.month
    day = min(birth.day, calendar.monthrange(y, m)[1])
    return date(y, m, day) - timedelta(days=1)


def factor(k):
    """정상수령(67세) 전후 k 개월. k>0 감액, k<0 가산."""
    if k > 0:
        cut = Fraction(5, 9) * min(k, 36) + Fraction(5, 12) * max(k - 36, 0)
        return 1 - cut / 100
    return 1 + Fraction(2, 3) * -k / 100


def months_early(birth, claim_age):
    """월 단위 규칙(1960년 이후 출생): 도달일이 1일이 아니면 다음 달부터 청구."""
    def index(d):
        return d.year * 12 + d.month
    reached = age_reached(birth, claim_age)
    start = index(reached) + (1 if claim_age < 67 and reached.day != 1 else 0)
    return index(age_reached(birth, 67)) - start if claim_age < 67 else (67 - claim_age) * 12


def kr_factor(start, claim):
    d = (claim - start) * 12
    return 1 - 0.005 * min(-d, 60) if d < 0 else 1 + 0.006 * min(d, 60)


def taxable_ss(other, ss, year_index, inflation=0.025, low=25000, high=34000):
    """단독 신고. 기준액은 물가에 연동되지 않아 실질로는 해마다 작아진다."""
    base, adj = (x / (1 + inflation) ** year_index for x in (low, high))
    pi = other + 0.5 * ss
    if pi <= base:
        return 0.0
    if pi <= adj:
        return min(ss / 2, (pi - base) / 2)
    return min(0.85 * ss, 0.85 * (pi - adj) + min(ss / 2, (adj - base) / 2))


if __name__ == "__main__":
    birth, pia = date(1976, 7, 1), 2500
    print("청구  감액개월  배율(월 단위)  월 연금   해 단위 배율  월 연금")
    for a in (62, 64, 66, 67, 68, 70):
        m, y = factor(months_early(birth, a)), factor((67 - a) * 12)
        print(f"{a}세  {months_early(birth, a):>6}  {float(m):>10.6f}  {float(pia * m):>9,.2f}"
              f"  {float(y):>10.6f}  {float(pia * y):>9,.2f}")
    print("\n생일에 따라 달라지는 62세 감액 개월")
    for d in (date(1976, 7, 1), date(1976, 7, 2), date(1976, 7, 3)):
        print(f"  {d} 생: {months_early(d, 62)}개월, {float(pia * factor(months_early(d, 62))):,.2f}")
    print("\n국민연금(65세 개시):", {a: round(kr_factor(65, a), 3) for a in (60, 63, 65, 68, 70)})
    print("\n다른 소득  과세되는 SS (SS 30,000, 2년 뒤)")
    for other in (0, 10000, 20000, 40000):
        print(f"{other:>8,}  {taxable_ss(other, 30000, 2):>10,.2f}")
