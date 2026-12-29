# Chapter 2: call the real validate_items and confidence function
import os
import sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("Without the site source, read the output in out/")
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
    counts = value["counts"]
    print(f"{name}: error {counts['error']}, warn {counts['warn']}, "
          f"usable {value['usable_for_calc']}")
    print("   ", ", ".join(f"{f.item_ids[0]}:{f.code}" for f in found) or "no check fired")
    return found


first = show("Unconfirmed, with blanks ", [item("a1", Cat.CASH, 100000, "USD"), item("p1", Cat.PENSION_INCOME, 2500, "USD"),
                                  item("a2", Cat.FINANCIAL, None, "")])
filled = [item("a1", Cat.CASH, 100000, "USD"), item("p1", Cat.PENSION_INCOME, 2500, "USD", TaxBasis.PRE)]
show("All filled, unconfirmed  ", filled)
for i in filled:
    i.confirm = Confirm.CONFIRMED
show("Confirmed field by field ", filled)
# The engine asks in Korean; show the English wording by finding code.
ASKS = {"L010": "Please check that this value is right"}
print("Question for the first issue:", [ASKS.get(f.code) for f in first if f.asks][0])
print()
for channel in ("voice", "document"):
    for c in (0.84, 0.85, 0.89, 0.90, None):
        d = decide(channel, "amount", 100000, confidence=c)
        print(channel, c, "->", "keep value" if d["value_kept"] else "blank and ask again",
              "/ confirm one by one", d["must_confirm"])
