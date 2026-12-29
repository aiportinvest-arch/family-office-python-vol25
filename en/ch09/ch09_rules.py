"""Ch. 9 (a) Range test and banned-word check, rebuilt. All cards are made up."""
EPS = 1e-9
# The engine's list is Korean: escaped spelling -> English meaning
WORDS = {"\ucd94\ucc9c": "recommend",
         "\uad8c\uc720": "solicit",
         "\ub2f9\uc2e0\uc5d0\uac8c \ub9de\ub294": "right for you",
         "\uadc0\ud558\uc5d0\uac8c \ub9de\ub294": "right for you (formal)",
         "\uac00\uc785\ud558\uc138\uc694": "sign up",
         "\uc0ac\uc138\uc694": "buy",
         "\ud558\uc138\uc694": "please do",
         "\ub9de\ucda4 \ud3ec\ud2b8\ud3f4\ub9ac\uc624": "tailored portfolio",
         "\ucd5c\uc801 \ud3ec\ud2b8\ud3f4\ub9ac\uc624": "optimal portfolio"}

# (id, currency, equity share, yearly return, max month-end fall, reference?)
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
    for korean, english in (
            ("\uc21c\uc704\uc640 \ucd94\ucc9c\uc740 \uc5c6\uc2b5\ub2c8\ub2e4.",
             "There is no ranking and no recommendation."),
            ("\ud754\ud788 \uc774\uc57c\uae30\ub418\ub294 \uc720\ud615\uc785\ub2c8\ub2e4.",
             "This is a commonly discussed type."),
            ("\uc9c0\uae08 \uac00\uc785\ud558\uc138\uc694",
             "Sign up now"),
            ("\uacc4\uc57d \uc870\uac74\uc744 \ud655\uc778\ud558\uc138\uc694",
             "Please check the contract terms"),
    ):
        print(f"banned {[WORDS[w] for w in hit(korean)]} <- {english}")
    print()
    for label, args in [("Base 5.1% · fall 15.3%", (0.051, 0.153, "USD")),
                        ("High target 27.2%", (0.272, 0.153, "USD")),
                        ("Fall up to 40%", (0.051, 0.40, "USD")),
                        ("Fall 40% · retirement acct", (0.051, 0.40, "USD", True))]:
        r = match(*args)
        print(f"{label}: range {r['matched']} other {r['partial']} "
              f"reference {r['reference']} not judged {r['not_eval']} flag {r['gap']}")
