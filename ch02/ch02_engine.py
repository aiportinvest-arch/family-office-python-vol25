# 2장: 실제 validate_items 와 확신도 함수를 불러 대조한다
import os
import sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 out/ 의 출력을 읽는다")
    sys.exit(2)
sys.dont_write_bytecode = True
sys.path[:0] = [str(Path(root) / "engine"), str(Path(root) / "coord")]
from aifi_core.ledger import Cat, Confirm, Household, Item, Kind, Member, Period, Source, TaxBasis, validate, validate_items
from aifi_coordinator.confidence_policy import decide


def item(iid, cat, amount, currency, basis=TaxBasis.NA, confirm=Confirm.UNCONFIRMED):
    flow = cat == Cat.PENSION_INCOME
    return Item(iid, Kind.FLOW if flow else Kind.ASSET, cat, amount, currency, "2026-11-01", "p1", "US",
                period=Period.MONTH if flow else Period.ONCE, tax_basis=basis, source=Source.ESTIMATE,
                confirm=confirm, liquid=None if flow else True, link_id="ss" if flow else None)


def show(name, items):
    hh = Household("demo", [Member("p1", 1976)], items)
    found = validate_items(hh, today="2026-12-01")
    value = validate(hh, today="2026-12-01").value
    print(f"{name}: error {value['counts']['error']}, warn {value['counts']['warn']}, 계산 가능 {value['usable_for_calc']}")
    print("   ", ", ".join(f"{f.item_ids[0]}:{f.code}" for f in found) or "걸린 검사 없음")
    return found


first = show("확인 전(빈 칸 있음)", [item("a1", Cat.CASH, 100000, "USD"), item("p1", Cat.PENSION_INCOME, 2500, "USD"),
                                  item("a2", Cat.FINANCIAL, None, "")])
filled = [item("a1", Cat.CASH, 100000, "USD"), item("p1", Cat.PENSION_INCOME, 2500, "USD", TaxBasis.PRE)]
show("값은 참, 확인 전  ", filled)
for i in filled:
    i.confirm = Confirm.CONFIRMED
show("칸마다 확인한 뒤  ", filled)
print("첫 문제의 되묻는 문장:", [f.asks for f in first if f.asks][0])
print()
for channel in ("voice", "document"):
    for c in (0.84, 0.85, 0.89, 0.90, None):
        d = decide(channel, "amount", 100000, confidence=c)
        print(channel, c, "->", "값 유지" if d["value_kept"] else "비우고 되묻기", "/ 개별 확인", d["must_confirm"])
