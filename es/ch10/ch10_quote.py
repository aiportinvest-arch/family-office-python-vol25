"""Cap. 10 (a) Aritmética de cotización y estado de fuentes. Datos inventados."""
from datetime import date


def annuity(prem, mo, start, cola=0.0, disc=None, period=None):
    cum = cum_pv = 0.0
    be = be_pv = None
    table = {}
    end = start + period if period else 100
    for i, age in enumerate(range(start, max(end, 101))):
        pay = mo * 12 * (1 + cola) ** i if age < end else 0.0
        cum += pay
        if disc is not None:
            cum_pv += pay / (1 + disc) ** (i + 1)
        if be is None and cum >= prem:
            be = age + 1
        if disc is not None and be_pv is None and cum_pv >= prem:
            be_pv = age + 1
        if age + 1 in (85, 90, 95, 100):
            table[age + 1] = (round(cum), round(cum_pv))
    return {"rate": mo * 12 / prem, "be": be, "be_pv": be_pv, "table": table}


def status(last, today, cycle, stale):
    age = (today - last).days
    if age <= cycle:
        return "Fuente al día"
    return "Por actualizar" if age <= stale else "Desactualizado"


if __name__ == "__main__":
    base = annuity(100_000, 550, 70, disc=0.04)
    print(f"E1 tasa de pago {base['rate']:.2%}")
    print(f"E2 equilibrio (nominal) edad {base['be']} · "
          f"E3 valor presente 4% edad {base['be_pv']}")
    for age, (nom, pv) in base["table"].items():
        print(f"E4 a los {age}: pagado {nom:,} · VP {pv:,}")
    print(f"E9 beneficio total {200 * 365 * 3:,} · primas {3000 * 20:,}")
    print(f"E10 prima anual {180 * 12:,}")
    print()
    for label, kw in [("Descuento 0%", {"disc": 0.0}), ("Descuento 6%", {"disc": 0.06}),
                      ("Alza 3% anual · 4%", {"disc": 0.04, "cola": 0.03}),
                      ("10 años ciertos · 4%", {"disc": 0.04, "period": 10})]:
        r = annuity(100_000, 550, 70, **kw)
        e2, e3 = (f"edad {v}" if v else "no se alcanza" for v in (r["be"], r["be_pv"]))
        print(f"{label}: E2 {e2} · E3 {e3}")
    print()
    last = date(2026, 10, 16)
    for today in (date(2026, 10, 19), date(2026, 11, 2), date(2026, 12, 24)):
        row = [status(last, today, c, s) for c, s in ((7, 14), (31, 62), (366, 731))]
        print(f"abierto {today}: semanal {row[0]} / mensual {row[1]} / anual {row[2]}")
