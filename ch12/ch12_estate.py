"""12장 (a) 거주자 상속세의 뼈대(공제, 세율표, 신고세액공제, 법정상속분)를 다시 쓴 것."""
E = 100_000_000
BRACKETS = ((1 * E, .10), (5 * E, .20), (10 * E, .30), (30 * E, .40), (None, .50))


def tax(base):
    total, low = 0.0, 0.0
    for high, rate in BRACKETS:
        part = max(base - low, 0.0)
        total += rate * (part if high is None else min(part, high - low))
        low = high if high is not None else low
    return total


def estate(gross, debts, spouse_share, children=2, fin=0.0, months=5, limit_a=None):
    cost = max(gross - debts, 0.0)
    lump = max(2 * E + children * 0.5 * E, 5 * E)
    limit = 30 * E
    if limit_a is not None:
        limit = min(limit, max(limit_a * 1.5 / (1.5 + children), 0.0))
    spouse = 5 * E if spouse_share < 5 * E else min(spouse_share, limit)
    fin_ded = fin if fin <= 0.2 * E else min(max(fin * 0.20, 0.2 * E), 2 * E)
    ded = min(lump + spouse + fin_ded, cost)
    base = cost - ded
    computed = tax(base) if base >= 500_000 else 0.0
    credit = 0.03 * computed if months <= 6 else 0.0
    return {"cost": cost, "ded": ded, "spouse": spouse, "base": base, "computed": computed,
            "credit": credit, "total": computed - credit, "upper": limit_a is None}


def shares(children=2, spouse=True):
    weight = 1.5 if spouse else 0.0
    total = weight + children
    head = [("spouse", weight / total)] if spouse else []
    return head + [(f"c{i + 1}", 1 / total) for i in range(children)]


if __name__ == "__main__":
    base = estate(20 * E, 1 * E, 10 * E)
    for key, label in (("cost", "과세가액"), ("ded", "공제"), ("base", "과세표준"),
                       ("computed", "산출세액"), ("credit", "신고세액공제"), ("total", "납부할 세액")):
        print(f"{label}: {base[key] / E:.4f}억")
    print()
    for who, ratio in shares():
        print(f"{who}: 법정상속분 {ratio:.4f} -> {ratio * base['cost'] / E:.2f}억")
    print()
    stat = 19 * E * 1.5 / 3.5
    for label, args in [("배우자 10억(화면 예시)", {}), ("배우자 법정상속분", {"spouse_share": stat}),
                        ("배우자 5억 미만", {"spouse_share": 3 * E}), ("순금융재산 9억", {"fin": 9 * E}),
                        ("신고 7개월", {"months": 7}), ("한도식 A=19억", {"limit_a": 19 * E})]:
        kw = dict({"gross": 20 * E, "debts": 1 * E, "spouse_share": 10 * E}, **args)
        r = estate(**kw)
        print(f"{label}: 공제 {r['ded'] / E:.2f}억 · 세액 {r['total'] / 10_000:,.0f}만 원")
