"""8장 (a) 표준 라이브러리로 연도별 표, 결과 지문, 두 줄짜리 줄 사슬을 만든다(가상 입력)."""
import hashlib
import json

from ch05_grid import monthly, pensions

TARGET = {"low": 2200, "base": 2600, "high": 3000}
RATE = {"low": 0.01, "base": 0.03, "high": 0.05}


def path(month, r, asset=100000, tau=0.15):
    """월 지출 month 를 65~94세에 쓸 때 해마다의 연말 잔액."""
    x, out = asset * (1 - tau), []
    for p in pensions(65, 95):
        x = (x - (12 * month - p)) * (1 + r)
        out.append(x)
    return out


def canonical(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def digest(obj):
    return hashlib.sha256(canonical(obj).encode("utf-8")).hexdigest()


def chain(payloads):
    lines, prev = [], "0" * 64
    for seq, payload in enumerate(payloads, 1):
        row = {"seq": seq, "prev": prev, "payload": payload}
        row["hash"] = prev = digest(row)
        lines.append(row)
    return lines


TARGET_PATHS = {k: path(TARGET[k], RATE[k]) for k in TARGET}
S_PATHS = {k: path(monthly(r=RATE[k]), RATE[k]) for k in RATE}
ROWS = [{"age": 65 + i, **{k: round(v[i], 2) for k, v in TARGET_PATHS.items()},
         "pension": p} for i, p in enumerate(pensions(65, 95))]

if __name__ == "__main__":
    print("나이,asset_balance_low,base,high,pension_net_annual")
    for row in ROWS[:6] + ROWS[-1:]:
        print(f"{row['age']},{row['low']:.2f},{row['base']:.2f},{row['high']:.2f},{row['pension']:.0f}")
    print("\n연말 잔액(기준)   65세        94세")
    print(f"목표 2,600 경로 {TARGET_PATHS['base'][0]:>10,.2f} {TARGET_PATHS['base'][-1]:>10,.2f}")
    print(f"지킬 수 있는 지출 {S_PATHS['base'][0]:>8,.2f} {abs(S_PATHS['base'][-1]):>10,.2f}")
    changed = [dict(ROWS[0], base=round(ROWS[0]["base"] + 0.01, 2))] + ROWS[1:]
    print("\n표 지문     ", digest(ROWS)[:16])
    print("키 순서 바꿈", digest([dict(reversed(list(r.items()))) for r in ROWS])[:16])
    print("1센트 바꿈  ", digest(changed)[:16])
