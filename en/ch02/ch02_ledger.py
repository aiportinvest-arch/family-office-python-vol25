# Chapter 2: five ledger checks and the confidence thresholds, rewritten
# (made-up values)
import re

ISO = re.compile(r"^[A-Z]{3}$")
THRESHOLD = {"voice": 0.85, "document": 0.90}


def check(item):
    out = []
    if item.get("amount") is None:
        out.append(("L001", "error"))
    if not ISO.match(item.get("currency") or ""):
        out.append(("L002", "error"))
    if item["kind"] == "flow" and item.get("tax_basis") is None:
        out.append(("L008", "error"))
    if item["source"] == "estimate" and item["confirm"] == "unconfirmed":
        out.append(("L010", "warn"))
    if item["confirm"] == "conflict":
        out.append(("L015", "error"))
    return out


def keep(channel, confidence):
    return confidence is not None and confidence >= THRESHOLD[channel]


def row(name, items):
    found = [(i["id"], c, s) for i in items for c, s in check(i)]
    n = {s: sum(1 for f in found if f[2] == s) for s in ("error", "warn")}
    print(f"{name}: error {n['error']}, warn {n['warn']}, "
          f"usable {n['error'] == 0}")
    print("   ", ", ".join(f"{i}:{c}" for i, c, _ in found) or "no check fired")


def item(iid, kind, amount, currency, basis, source="estimate", confirm="unconfirmed"):
    return {"id": iid, "kind": kind, "amount": amount, "currency": currency,
            "tax_basis": basis, "source": source, "confirm": confirm}


before = [item("a1", "asset", 100000, "USD", None), item("p1", "flow", 2500, "USD", None),
          item("a2", "asset", None, "", None)]
filled = [item("a1", "asset", 100000, "USD", None), item("p1", "flow", 2500, "USD", "pre_tax")]
done = [dict(i, confirm="confirmed") for i in filled]
row("Unconfirmed, with blanks ", before)
row("All filled, unconfirmed  ", filled)
row("Confirmed field by field ", done)
print()
for channel in ("voice", "document"):
    for c in (0.84, 0.85, 0.89, 0.90, None):
        print(channel, c, "->", "keep value" if keep(channel, c) else "blank and ask again")
