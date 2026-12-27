"""8장 (b) 엔진의 연도별 경로, 지문 함수, 줄 사슬 검사를 (a)와 대조한다."""
import copy
import os
import sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 out/ 의 출력을 읽는다")
    sys.exit(2)
sys.dont_write_bytecode = True
engine = Path(root) / "engine"
sys.path[:0] = [str(engine), str(Path(__file__).parent)]
from aifi_core import api, evidence, seal  # noqa: E402
import ch08_export as mine  # noqa: E402

HH = {"members": [{"id": "m1", "birth_year": 1976, "citizenship": ["US"]}],
      "items": [{"id": "i1", "kind": "asset", "cat": "cash", "owner": "m1",
                 "amount": 100000, "currency": "USD", "period": "once", "liquid": True},
                {"id": "i2", "kind": "flow", "cat": "pension_income", "owner": "m1",
                 "amount": 2500, "currency": "USD", "period": "month",
                 "pension_kind": "us_ss_pia"}]}
ASS = {k: {"inflation": 0.025, "residence": "US", "tax_year": 2026, "filing": "single",
           "base_currency": "USD", "start_age": {"member": "m1", "age": 65}, "end_age": 95,
           "withdrawal_tax_rate": 0.15, "real_return": r, "claim_ages": {"i2": 67}}
       for k, r in mine.RATE.items()}

sc = api.cashflow.spending_range(HH, ASS, include_paths=True,
                                 test_spending_monthly=mine.TARGET).value["scenarios"]
for k in mine.RATE:
    t = sc[k]["test_spending"]["asset_balance_end_by_year"]
    s = sc[k]["asset_balance_end_by_year"]
    gap = max(abs(a - b) for a, b in zip(t + s, mine.TARGET_PATHS[k] + mine.S_PATHS[k]))
    print(f"{k:<4} 목표 경로 끝 {t[-1]:>12,.0f} | 지킬 지출 경로 끝 {abs(s[-1]):.2f}"
          f" | 재구현과 차이 {'1센트 미만' if gap < 0.01 else gap}")
print("지문 일치:", evidence.sha256(mine.ROWS) == mine.digest(mine.ROWS))

lines = mine.chain([{"memo": "첫 저장"}, {"memo": "둘째 저장"}])
print("그대로:", seal.verify_chain(lines))
for label, key, value in (("내용 고침", "payload", {"memo": "첫 저장!"}),
                          ("앞 해시 고침", "prev", "f" * 64)):
    bad = copy.deepcopy(lines)
    bad[0 if key == "payload" else 1][key] = value
    print(f"{label}:", [(i["seq"], i["code"]) for i in seal.verify_chain(bad)])
print("다시 해시한 위조:", seal.verify_chain(mine.chain([{"memo": "첫 저장!"}, {"memo": "둘째 저장"}])))

callers = sorted({p.name for p in engine.joinpath("aifi_core").glob("*.py")
                  for line in p.read_text(encoding="utf-8").splitlines()
                  if ("seal_hash(" in line or "verify_chain(" in line)
                  and not line.lstrip().startswith("def ")})
print("지문·사슬 함수를 부르는 코어 파일:", callers)
