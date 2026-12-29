# Chapter 3: the three branches of the input guard, rewritten (made-up input)
KNOWN = {"members", "items", "liabilities", "events", "obligations", "care", "life_paths"}
WAGE, DEP = "wage and other income", "dependents"
GAP = {"earned_income": WAGE, "salary": WAGE, "wage": WAGE,
       "dependents": DEP, "children": DEP}
RULES = [("amount is negative", "CONTRADICTORY_INPUT"),
         ("no liquid asset", "MISSING_INPUT"),
         ("birth_year missing", "MISSING_INPUT"), ("tax_year", "RULE_GAP")]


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
        print(f"{name}: UNKNOWN (ask back) {sorted(gaps)}")
    elif ignored:
        print(f"{name}: computed + INPUT_IGNORED {ignored}")
    else:
        print(f"{name}: computed")


run("base input     ", {})
run("add salary     ", {"salary": 60000})
run("add children   ", {"children": 2})
run("add pet        ", {"pet": "dog"})
run("salary and pet ", {"salary": 60000, "pet": "dog"})
for text in ("item a1 amount is negative", "no liquid asset",
             "wrong scenario name"):
    print(f"error sentence '{text}' -> {classify(text)}")
