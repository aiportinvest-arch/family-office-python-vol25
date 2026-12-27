"""9장 (b) 엔진의 ocio 함수를 불러 (a)와 대조하고, 공개 카드로 예시 가구의 범위를 본다."""
import os
import sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 out/ 의 출력을 읽는다")
    sys.exit(2)
sys.dont_write_bytecode = True
sys.path[:0] = [str(Path(root) / "engine"), str(Path(__file__).parent)]
from aifi_core import api, ocio  # noqa: E402
import ch09_rules as mine  # noqa: E402

flat = [{"id": i, "currency": c, "equity": e, "cagr": g, "mdd_month_end": m}
        for i, c, e, g, m, _ in mine.CARDS]
n = 0
for required in (0.0, 0.045, 0.051, 0.07, 0.085, 0.091, 0.272):
    for max_dd in (0.09, 0.14, 0.153, 0.30, 0.40):
        for pension in (False, True):
            a = mine.match(required, max_dd, "USD", pension)
            b = ocio.match_flat(flat, required, max_dd, "USD", pension)
            assert [a["matched"], a["partial"], a["reference"], a["not_eval"], a["gap"]] == [
                b["matched"], b["partial_currency"], b["reference"],
                b["not_evaluated"], b["gap_flag"]], (required, max_dd, pension)
            n += 1
print(f"match_flat 대조 {n}건 일치")
print("금지어 목록 일치:", tuple(mine.WORDS) == tuple(ocio.FORBIDDEN_V1))


def run(required, max_dd, currency="USD", pension=False):
    spec = {"required_return_low": required, "max_tolerable_drawdown": max_dd,
            "currency": currency, "country": "US" if currency == "USD" else "KR",
            "pension_account": pension, "record_dirs": []}
    return api.ocio.model_range(spec).value


print()
for label, args in [("예시 가구 5.1% · -15.3%", (0.051, -0.153)),
                    ("낙폭 -25%까지", (0.051, -0.25)),
                    ("높은 목표 27.2%", (0.272, -0.153)),
                    ("원화 5.1% · -15.3%", (0.051, -0.153, "KRW"))]:
    v = run(*args)
    print(f"{label}: 범위 {v['matched_model_ids']} 다른 통화 {v['partial_currency_model_ids']}")
    print(f"  표시 {v['gap_flag']} · 걸린 금지어 {v['forbidden_words_hit']}")
