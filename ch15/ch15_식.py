"""15장 (a) 빈칸 채우기와 '반영되지 않은 항목'의 조건을 다시 쓴다(가상 입력)."""
MAN = 10_000
STANDARD = {                       # 칸: (값, 근거 조문)
    "kr_estate_tax": {"report_months": (0, "§67①·§69①"),
                      "debts_funeral_krw": (500 * MAN, "시행령 §9②1·2")},
    "kr_gift_tax": {"report_months": (0, "§68①·§69②")},
}
REQUIRED = {"kr_estate_tax": ("death_date", "gross_estate_krw", "debts_funeral_krw",
                              "report_months", "prior_gifts_none_confirmed")}


def fill(name, spec, use_standard=False):
    out, done = dict(spec), []
    if use_standard:
        for field, (value, source) in STANDARD.get(name, {}).items():
            if out.get(field) is None:
                out[field] = value
                done.append((field, value, source))
    return out, done


def first_missing(name, spec):
    return next((f for f in REQUIRED.get(name, ()) if spec.get(f) is None), None)


def foreign_credit(tax0, base, paid=None, foreign_base=None):
    """외국납부세액공제: 두 값을 함께 넣어야 하고, 비율 한도 안에서만."""
    if (paid is None) != (foreign_base is None):
        raise ValueError("두 값을 함께 입력")
    if paid is None:
        return 0.0, True                       # (공제액, 미반영 항목에 남는가)
    return min(paid, tax0 * min(foreign_base / base, 1.0)), False


SCREEN = {"death_date": "2026-06-01", "gross_estate_krw": 200_000 * MAN,
          "debts_funeral_krw": None, "report_months": None, "prior_gifts_none_confirmed": True}

if __name__ == "__main__":
    for switch in (False, True):
        spec, done = fill("kr_estate_tax", SCREEN, switch)
        print(f"표준 가정 {'켬' if switch else '끔'}: 채운 칸 {len(done)}개,"
              f" 처음 빠진 칸 {first_missing('kr_estate_tax', spec)}")
        for field, value, source in done:
            print(f"  {field} = {value:,} ({source})")
    print()
    tax0, base = 7_000 * MAN, 40_000 * MAN
    for label, paid, fbase in (("입력 없음", None, None), ("외국세 3,000만", 3_000 * MAN, 10_000 * MAN),
                               ("외국세 1,000만", 1_000 * MAN, 10_000 * MAN)):
        credit, left = foreign_credit(tax0, base, paid, fbase)
        total = tax0 - credit - 0.03 * (tax0 - credit)
        print(f"{label}: 공제 {credit / MAN:,.0f}만 · 납부 {total / MAN:,.1f}만 원 · 미반영 줄 {left}")
