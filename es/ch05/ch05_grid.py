"""Capítulo 5 (a): recalcula la tabla de sensibilidad y los cuatro cambios de
"qué pasaría si" con la biblioteca estándar (datos ficticios)."""


def benefit(claim):
    """Pensión anual si $2,500 al mes (a los 67) se solicitan a la edad `claim`,
    con las proporciones anuales del cálculo de gasto."""
    k = (67 - claim) * 12
    cut = 5 / 9 * min(k, 36) + 5 / 12 * max(k - 36, 0) if k > 0 else 0
    add = 2 / 3 * -k if k < 0 else 0
    return 2500 * 12 * (1 - cut / 100 + add / 100)


def pensions(start, end, claim=67):
    return [benefit(claim) if start + t >= claim else 0.0 for t in range(end - start)]


def no_borrow(x0, pnet, r):
    """Mayor gasto anual que nunca deja el saldo en negativo."""
    num, den, best = x0, 0.0, None
    for t, p in enumerate(pnet):
        d = (1 + r) ** -t
        num, den = num + p * d, den + d
        best = num / den if best is None else min(best, num / den)
    return best


def monthly(start=65, r=0.03, end=95, asset=100000, claim=67):
    return no_borrow(asset * 0.85, pensions(start, end, claim), r) / 12


def depletion(target, start=65, r=0.03, end=95, asset=100000):
    """Edad en que el saldo es negativo por primera vez con el gasto objetivo."""
    x = asset * 0.85
    for t, p in enumerate(pensions(start, end)):
        after = x - (12 * target - p)
        if after < -1e-9 * asset:
            return start + t
        x = after * (1 + r)
    return None


AGES = [55, 58, 60, 62, 65, 68]
RATES = [0.0, 0.01, 0.02, 0.03, 0.04, 0.05, 0.06]
PRESETS = [("Lo que ingresó actualmente", {}, 2600),
           ("Empezar a gastar 3 años antes", {"start": 62}, 2600),
           ("Ahorros 15% más altos", {"asset": 115000}, 2600),
           ("En vivo 5 años más", {"end": 100}, 2600),
           ("Choque de gasto del 20%", {}, 3120)]

if __name__ == "__main__":
    print("Edad " + "".join(f"{int(r * 100):>6}%" for r in RATES))
    for a in AGES:
        print(f"{a}   " + "".join(f"{monthly(a, r):7,.0f}" for r in RATES))
    print()
    print(f"{'Cambio':<29}{'Mes':>6}{'Rango 1%~5%':>13} Objetivo")
    for name, kw, target in PRESETS:
        lo, mid, hi = (monthly(r=r, **kw) for r in (0.01, 0.03, 0.05))
        dep = depletion(target, **kw)
        print(f"{name:<29}{mid:6,.0f}{lo:7,.0f}~{hi:,.0f} "
              f"{'dura' if dep is None else 'a los ' + str(dep)}")
