"""9장 (a) 범위 판정과 금지어 검사를 표준 라이브러리로 다시 쓴 것. 카드는 모두 가상이다."""
EPS = 1e-9
WORDS = ("추천", "권유", "당신에게 맞는", "귀하에게 맞는", "가입하세요",
         "사세요", "하세요", "맞춤 포트폴리오", "최적 포트폴리오")

# (id, 통화, 주식 비중, 연 수익률, 월말 최대 낙폭 크기, 참고 모델인가)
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
    for s in ("순위와 추천은 없습니다.", "흔히 이야기되는 유형입니다.",
              "지금 가입하세요", "계약 조건을 확인하세요"):
        print(f"금지어 {hit(s)} <- {s}")
    print()
    for label, args in [("기준 5.1% · 낙폭 15.3%", (0.051, 0.153, "USD")),
                        ("높은 목표 27.2%", (0.272, 0.153, "USD")),
                        ("낙폭 40%까지", (0.051, 0.40, "USD")),
                        ("낙폭 40% · 연금계좌", (0.051, 0.40, "USD", True))]:
        r = match(*args)
        print(f"{label}: 범위 {r['matched']} 다른 통화 {r['partial']} "
              f"참고 {r['reference']} 판정 못 함 {r['not_eval']} 표시 {r['gap']}")
