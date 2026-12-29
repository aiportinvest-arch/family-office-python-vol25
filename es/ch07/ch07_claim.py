"""Cap. 7 (a) Factores de cobro y Social Security tributable (datos inventados)."""
import calendar
from datetime import date, timedelta
from fractions import Fraction


def age_reached(birth, years):
    """Una edad se cumple la víspera del cumpleaños."""
    y, m = birth.year + years, birth.month
    day = min(birth.day, calendar.monthrange(y, m)[1])
    return date(y, m, day) - timedelta(days=1)


def factor(k):
    """k meses respecto de los 67: k>0 reducción, k<0 aumento."""
    if k > 0:
        cut = Fraction(5, 9) * min(k, 36) + Fraction(5, 12) * max(k - 36, 0)
        return 1 - cut / 100
    return 1 + Fraction(2, 3) * -k / 100


def months_early(birth, claim_age):
    """Regla mensual (nacidos 1960+): si no se cumple el día 1, mes siguiente."""
    def index(d):
        return d.year * 12 + d.month
    reached = age_reached(birth, claim_age)
    start = index(reached) + (1 if claim_age < 67 and reached.day != 1 else 0)
    return index(age_reached(birth, 67)) - start if claim_age < 67 else (67 - claim_age) * 12


def kr_factor(start, claim):
    d = (claim - start) * 12
    return 1 - 0.005 * min(-d, 60) if d < 0 else 1 + 0.006 * min(d, 60)


def taxable_ss(other, ss, year_index, inflation=0.025, low=25000, high=34000):
    """Declarante soltero. Umbrales sin indexar: en términos reales bajan."""
    base, adj = (x / (1 + inflation) ** year_index for x in (low, high))
    pi = other + 0.5 * ss
    if pi <= base:
        return 0.0
    if pi <= adj:
        return min(ss / 2, (pi - base) / 2)
    return min(0.85 * ss, 0.85 * (pi - adj) + min(ss / 2, (adj - base) / 2))


if __name__ == "__main__":
    birth, pia = date(1976, 7, 1), 2500
    print("Edad   meses de reducción  factor(mensual)  al mes  factor(anual)  al mes")
    for a in (62, 64, 66, 67, 68, 70):
        m, y = factor(months_early(birth, a)), factor((67 - a) * 12)
        print(f"{a:<5}  {months_early(birth, a):>18}  {float(m):>15.6f}  "
              f"{float(pia * m):>8,.2f}"
              f"  {float(y):>11.6f}  {float(pia * y):>8,.2f}")
    print("\nMeses de reducción a los 62, según el cumpleaños")
    for d in (date(1976, 7, 1), date(1976, 7, 2), date(1976, 7, 3)):
        print(f"  nacido {d}: {months_early(d, 62)} meses, "
              f"{float(pia * factor(months_early(d, 62))):,.2f}")
    print("\nPensión Nacional de Corea (desde 65):",
          {a: round(kr_factor(65, a), 3) for a in (60, 63, 65, 68, 70)})
    print("\nOtro ingreso  SS tributable (SS 30,000, 2 años después)")
    for other in (0, 10000, 20000, 40000):
        print(f"{other:>12,}  {taxable_ss(other, 30000, 2):>10,.2f}")
