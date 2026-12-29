"""Ch. 11 (a): owner split and totals, rewritten.

Amounts are in eok (hundred million KRW); the household is made up."""


def owners(owner, members):
    if owner is None:
        if len(members) == 1:
            return [(members[0], 1.0)]
        raise ValueError("MISSING_INPUT")
    if isinstance(owner, list):
        if abs(sum(s for _, s in owner) - 1) > 1e-9:
            raise ValueError("CONTRADICTORY_INPUT")
        return owner
    if owner == "joint":
        if len(members) < 2:
            raise ValueError("CONTRADICTORY_INPUT")
        return [(m, 1 / len(members)) for m in members]
    return [(owner, 1.0)]


def summary(assets, debts, members=("m1", "m2")):
    by_owner, by_kind = {}, {}
    for kind, value, owner in assets:
        for who, share in owners(owner, list(members)):
            row = by_owner.setdefault(who, {"assets": 0.0, "debts": 0.0, "ref": 0.0})
            row["ref" if kind == "corporate_share" else "assets"] += value * share
        if kind != "corporate_share":
            by_kind[kind] = by_kind.get(kind, 0.0) + value
    for value, owner in debts:
        for who, share in owners(owner, list(members)):
            by_owner.setdefault(who, {"assets": 0.0, "debts": 0.0, "ref": 0.0})["debts"] += value * share
    return by_owner, by_kind


HOUSE = [("real_estate", 9, "m1"), ("financial", 5, "m1"), ("cash", 4, "m1"),
         ("retirement_account", 2, "m1"), ("cash", 1.5, "m2"), ("retirement_account", 0.5, "m2")]
DEBT = [(1, "m1")]

if __name__ == "__main__":
    by_owner, by_kind = summary(HOUSE, DEBT)
    for who, r in by_owner.items():
        print(f"{who}: assets {r['assets']:.2f} debts {r['debts']:.2f} net {r['assets'] - r['debts']:.2f}")
    total = sum(by_kind.values())
    for kind, v in sorted(by_kind.items(), key=lambda x: -x[1]):
        print(f"{kind}: {v:.2f} ({v / total:.0%})")
    print(f"household assets {total:.2f} · net worth {total - 1:.2f}")
    print()
    joint = [("real_estate", 9, "joint")] + HOUSE[1:]
    print("home owned jointly:", {k: v["assets"] for k, v in summary(joint, DEBT)[0].items()})
    share = [("corporate_share", 3, "m1")] + HOUSE
    r = summary(share, DEBT)[0]["m1"]
    print(f"add 3 eok of company shares: assets {r['assets']:.2f}"
          f" · reference {r['ref']:.2f}")
