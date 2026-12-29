"""Cap. 13 (a): impuestos de adquisición, predial, integral y a la
ganancia, reescritos con la biblioteca estándar (entradas inventadas)."""
EOK, MAN = 100_000_000, 10_000
PROP = ((0.6, 0.001), (1.5, 0.0015), (3, 0.0025), (None, 0.004))        # eok, tasa
ONE = ((0.6, 0.0005), (1.5, 0.001), (3, 0.002), (None, 0.0035))
COMP = ((3, .005), (6, .007), (12, .01), (25, .013), (50, .015), (94, .02), (None, .027))
INCOME = ((.14, .06), (.5, .15), (.88, .24), (1.5, .35), (3, .38), (5, .40), (10, .42), (None, .45))


def progressive(table, x):
    """Suma, tramo por tramo, el monto dentro del tramo por su tasa."""
    total, low = 0.0, 0.0
    for high, rate in table:
        top = x if high is None else min(x, round(high * EOK))
        total += max(top - low, 0.0) * rate
        low = top if high is None else round(high * EOK)
    return total


def acquisition(price, houses, adjusted, temporary):
    if price <= 6 * EOK:
        std = 0.01
    elif price <= 9 * EOK:
        std = round(price / (3 * EOK) * 2 - 3, 4) / 100
    else:
        std = 0.03
    heavy = houses == 2 and adjusted and not temporary
    return price * (0.04 + 0.02 * 2 if heavy else std)


def property_tax(value, one_house=True):
    ratio = 0.60
    if one_house:
        ratio = 0.43 if value <= 3 * EOK else 0.44 if value <= 6 * EOK else 0.45
    return progressive(ONE if one_house and value <= 9 * EOK else PROP, value * ratio)


def comprehensive(official, age, years, credit):
    base = max(official - 12 * EOK, 0) * 0.60
    cut = (0.4 if age >= 70 else 0.3 if age >= 65 else 0.2 if age >= 60 else 0.0)
    cut += 0.5 if years >= 15 else 0.4 if years >= 10 else 0.2 if years >= 5 else 0.0
    return max(progressive(COMP, base) - credit, 0) * (1 - min(cut, 0.8))


def home_sale(price, cost, hold, live):
    """Residente con una vivienda: 3+ años en propiedad, 2+ habitada."""
    if price <= 12 * EOK:
        return 0.0
    share = (price - 12 * EOK) / price
    gain = price - cost
    rate = min(min(0.04 * hold, 0.40) + min(0.04 * live, 0.40), 0.80)
    income = gain * share - gain * rate * share
    return progressive(INCOME, max(income - 250 * MAN, 0))


if __name__ == "__main__":
    print("[ejemplo de pantalla] predial",
          f"KRW {property_tax(4 * EOK):,.0f} · integral",
          f"KRW {comprehensive(15 * EOK, 66, 6, 30 * MAN):,.0f}")
    print("[ejemplo de pantalla] ganancia",
          f"KRW {home_sale(15 * EOK, 5 * EOK, 12, 12):,.0f}")
    for v in (3, 4, 6, 9, 10, 15):
        print(f"valor oficial {v:>2} eok -> predial KRW "
              f"{property_tax(v * EOK):>11,.0f}")
    for p in (12, 13, 15, 20):
        tax = home_sale(p * EOK, 5 * EOK, 12, 12)
        print(f"precio de venta {p} eok -> ganancia KRW {tax:>12,.0f}")
    for label, temporary in (("2 viviendas temporal", True),
                             ("sin excepción", False)):
        tax = acquisition(8 * EOK, 2, True, temporary)
        print(f"8 eok, 2a casa, zona regulada, {label}: KRW {tax:,.0f}")
