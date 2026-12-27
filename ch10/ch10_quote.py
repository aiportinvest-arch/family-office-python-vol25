"""10장 (a) 견적 산수(E1~E4, E9, E10)와 출처 상태 판정을 다시 쓴 것. 입력은 가상이다."""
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
    return "최신" if age <= cycle else ("갱신 예정 지남" if age <= stale else "오래됨")


if __name__ == "__main__":
    base = annuity(100_000, 550, 70, disc=0.04)
    print(f"E1 지급률 {base['rate']:.2%}")
    print(f"E2 환수 연령(명목) {base['be']}세 · E3 현재가치 4% {base['be_pv']}세")
    for age, (nom, pv) in base["table"].items():
        print(f"E4 {age}세 누적 {nom:,} · 현재가치 {pv:,}")
    print(f"E9 급여 총액 {200 * 365 * 3:,} · 총 보험료 {3000 * 20:,}")
    print(f"E10 연 보험료 {180 * 12:,}")
    print()
    for label, kw in [("할인율 0%", {"disc": 0.0}), ("할인율 6%", {"disc": 0.06}),
                      ("연 3% 증액 · 4%", {"disc": 0.04, "cola": 0.03}),
                      ("10년 확정 · 4%", {"disc": 0.04, "period": 10})]:
        r = annuity(100_000, 550, 70, **kw)
        e2, e3 = (f"{v}세" if v else "도달 안 함" for v in (r["be"], r["be_pv"]))
        print(f"{label}: E2 {e2} · E3 {e3}")
    print()
    last = date(2026, 10, 16)
    for today in (date(2026, 10, 19), date(2026, 11, 2), date(2026, 12, 24)):
        row = [status(last, today, c, s) for c, s in ((7, 14), (31, 62), (366, 731))]
        print(f"{today} 연 날: 주 단위 {row[0]} / 월 단위 {row[1]} / 해 단위 {row[2]}")
