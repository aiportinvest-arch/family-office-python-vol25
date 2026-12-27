# 3장: 입력 가드의 세 갈래를 다시 쓰기(가상 입력)
KNOWN = {"members", "items", "liabilities", "events", "obligations", "care", "life_paths"}
GAP = {"earned_income": "근로·기타 소득", "salary": "근로·기타 소득", "wage": "근로·기타 소득",
       "dependents": "부양가족", "children": "부양가족"}
RULES = [("금액이 음수", "CONTRADICTORY_INPUT"), ("유동 자산이 없음", "MISSING_INPUT"),
         ("birth_year 없음", "MISSING_INPUT"), ("tax_year", "RULE_GAP")]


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
        print(f"{name}: UNKNOWN(되묻기) {sorted(gaps)}")
    elif ignored:
        print(f"{name}: 계산함 + INPUT_IGNORED {ignored}")
    else:
        print(f"{name}: 계산함")


run("기본 입력      ", {})
run("salary 추가    ", {"salary": 60000})
run("children 추가  ", {"children": 2})
run("pet 추가       ", {"pet": "개"})
run("salary 와 pet  ", {"salary": 60000, "pet": "개"})
for text in ("항목 a1 금액이 음수", "유동 자산이 없음", "시나리오 이름이 틀림"):
    print(f"오류 문장 '{text}' -> {classify(text)}")
