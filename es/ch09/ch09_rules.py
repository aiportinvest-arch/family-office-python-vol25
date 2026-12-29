"""Cap. 9 (a) Prueba de rango y palabras prohibidas. Fichas inventadas."""
EPS = 1e-9
# La lista del motor está en coreano: escape -> significado en español
WORDS = {"\ucd94\ucc9c": "recomendar",
         "\uad8c\uc720": "solicitar",
         "\ub2f9\uc2e0\uc5d0\uac8c \ub9de\ub294": "ideal para usted",
         "\uadc0\ud558\uc5d0\uac8c \ub9de\ub294": "ideal para usted (formal)",
         "\uac00\uc785\ud558\uc138\uc694": "suscríbase",
         "\uc0ac\uc138\uc694": "compre",
         "\ud558\uc138\uc694": "haga por favor",
         "\ub9de\ucda4 \ud3ec\ud2b8\ud3f4\ub9ac\uc624": "portafolio a medida",
         "\ucd5c\uc801 \ud3ec\ud2b8\ud3f4\ub9ac\uc624": "portafolio óptimo"}

# (id, moneda, % acciones, rend. anual, caída máx. a fin de mes, referencia?)
CARDS = [("K1", "KRW", 0.20, 0.050, 0.10, False), ("K2", "KRW", 0.60, 0.080, 0.15, False),
         ("M1", "USD", 0.20, 0.045, 0.09, False), ("M2", "USD", 0.50, 0.070, 0.15, False),
         ("M3", "USD", 0.80, 0.090, 0.30, False), ("R1-X", "USD", None, 0.085, 0.14, True)]


def hit(text):
    return [w for w in WORDS if w in text]


def match(required, max_dd, currency, pension=False, cap=0.70):
    out = {"matched": [], "partial": [], "reference": [], "not_eval": [], "gap": None}
    for cid, cur, eq, cagr, mdd, ref in sorted(CARDS, key=lambda c: (c[4], c[0])):
        if pension and eq is None:
            if ref:
                out["not_eval"].append(cid)
            continue
        if pension and eq > cap + EPS:
            continue
        if not (mdd <= max_dd + EPS and cagr + EPS >= required):
            continue
        key = "reference" if ref else ("matched" if cur == currency else "partial")
        out[key].append(cid)
    own = [c[3] for c in CARDS if not c[5] and c[1] == currency
           and not (pension and c[2] is not None and c[2] > cap + EPS)]
    if own and required > max(own) + EPS:
        out["gap"], out["matched"] = "OVER_RANGE", []
    return out


if __name__ == "__main__":
    for korean, spanish in (
            ("\uc21c\uc704\uc640 \ucd94\ucc9c\uc740 \uc5c6\uc2b5\ub2c8\ub2e4.",
             "No hay clasificación ni recomendación."),
            ("\ud754\ud788 \uc774\uc57c\uae30\ub418\ub294 \uc720\ud615\uc785\ub2c8\ub2e4.",
             "Este es un tipo del que se habla a menudo."),
            ("\uc9c0\uae08 \uac00\uc785\ud558\uc138\uc694",
             "Suscríbase ahora"),
            ("\uacc4\uc57d \uc870\uac74\uc744 \ud655\uc778\ud558\uc138\uc694",
             "Revise las condiciones del contrato"),
    ):
        print(f"prohibidas {[WORDS[w] for w in hit(korean)]} <- {spanish}")
    print()
    for label, args in [("Base 5.1% · caída 15.3%", (0.051, 0.153, "USD")),
                        ("Objetivo alto 27.2%", (0.272, 0.153, "USD")),
                        ("Caída hasta 40%", (0.051, 0.40, "USD")),
                        ("Caída 40% · cta. retiro", (0.051, 0.40, "USD", True))]:
        r = match(*args)
        print(f"{label}: rango {r['matched']} otra {r['partial']} "
              f"referencia {r['reference']} sin evaluar {r['not_eval']} marca {r['gap']}")
