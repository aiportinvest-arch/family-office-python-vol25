"""Ch. 6 (a) Rebuild the setting check and formula replay (made-up inputs)."""
import ast
import operator

OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
       ast.Div: operator.truediv, ast.Pow: operator.pow}


def parse_flag(v, granularity=None):
    """include_derivation, granularity → None (off) | 'summary' | 'full'."""
    if v is None or v is False:
        return None
    if v is not True and v != "full":
        raise ValueError("format")
    if granularity not in (None, "summary", "full"):
        raise ValueError("format")
    if v == "full" and granularity == "summary":
        raise ValueError("conflict")
    return granularity or ("summary" if v is True else "full")


def evaluate(expr, names):
    """No eval: walk the syntax tree and compute only the listed elements."""
    def walk(n):
        if isinstance(n, ast.Constant) and type(n.value) in (int, float):
            return n.value
        if isinstance(n, ast.Name):
            return names[n.id]
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.USub):
            return -walk(n.operand)
        if isinstance(n, ast.BinOp) and type(n.op) in OPS:
            return OPS[type(n.op)](walk(n.left), walk(n.right))
        if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "pow":
            return pow(*[walk(a) for a in n.args])
        raise ValueError(f"element not allowed: {type(n).__name__}")
    return walk(ast.parse(expr, mode="eval").body)


def four_steps(asset=100000, tau=0.15, r=0.03):
    """Example: 30 years, ages 65-94, a $30,000 pension from age 67."""
    pnet = [30000.0 if t >= 2 else 0.0 for t in range(30)]
    atau = evaluate("A * (1 - tau)", {"A": asset, "tau": tau})
    num, den, q = atau, 0.0, []
    for t, p in enumerate(pnet):
        num, den = num + p * (1 + r) ** -t, den + (1 + r) ** -t
        q.append(num / den)
    bind = q.index(min(q))
    top = "Atau" + "".join(f" + pnet_{t} * pow(1 + r, -{t})" for t in range(bind + 1))
    bottom = " + ".join(f"pow(1 + r, -{t})" for t in range(bind + 1))
    names = {"Atau": atau, "r": r, **{f"pnet_{t}": p for t, p in enumerate(pnet)}}
    year = evaluate(f"({top}) / ({bottom})", names)
    return atau, bind, year, evaluate("S / 12", {"S": year})


if __name__ == "__main__":
    print("include_derivation  granularity  result")
    for v, g in ((None, None), (True, None), ("full", None), (True, "full"),
                 ("full", "summary"), ("yes", None)):
        try:
            out = parse_flag(v, g) or "off"
        except ValueError as e:
            out = f"error ({e})"
        print(f"{str(v):<20}{str(g):<13}{out}")
    atau, bind, year, month = four_steps()
    print(f"\nStep 1 A(1-tau) = ${atau:,.0f}")
    print(f"Step 2 binding year = year {bind + 1} (age {65 + bind})")
    print(f"Step 3 yearly spending = ${year:,.2f}")
    print(f"Step 4 monthly spending = ${month:,.2f}")
    for bad in ("__import__('os')", "A * (1 - tau)"):
        try:
            evaluate(bad, {"A": 100000})
        except (ValueError, KeyError) as e:
            print(f"{bad!r} -> {type(e).__name__}: {e}")
