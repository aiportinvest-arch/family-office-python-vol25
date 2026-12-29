# Capítulo 3: las tres ramas del guardián de entrada (datos ficticios)
KNOWN = {"members", "items", "liabilities", "events", "obligations", "care", "life_paths"}
WAGE, DEP = "sueldo y otros ingresos", "dependientes"
GAP = {"earned_income": WAGE, "salary": WAGE, "wage": WAGE,
       "dependents": DEP, "children": DEP}
RULES = [("importe es negativo", "CONTRADICTORY_INPUT"),
         ("sin activo líquido", "MISSING_INPUT"),
         ("falta birth_year", "MISSING_INPUT"), ("tax_year", "RULE_GAP")]


def guard(household):
    gaps, ignored = {}, []
    for key in household:
        if key in GAP:
            gaps.setdefault(GAP[key], []).append("household." + key)
        elif key not in KNOWN:
            ignored.append("household." + key)
    return gaps, sorted(ignored)


def classify(message):
    for key, category in RULES:
        if key in message:
            return category
    return "RULE_GAP"


def run(name, extra):
    household = {"members": [], "items": [], **extra}
    gaps, ignored = guard(household)
    if gaps:
        print(f"{name}: UNKNOWN (preguntar) {sorted(gaps)}")
    elif ignored:
        print(f"{name}: calculado + INPUT_IGNORED {ignored}")
    else:
        print(f"{name}: calculado")


run("entrada base   ", {})
run("añadir salary  ", {"salary": 60000})
run("añadir children", {"children": 2})
run("añadir pet     ", {"pet": "perro"})
run("salary y pet   ", {"salary": 60000, "pet": "perro"})
for text in ("la partida a1: importe es negativo", "sin activo líquido",
             "nombre de escenario incorrecto"):
    print(f"frase de error '{text}' -> {classify(text)}")
