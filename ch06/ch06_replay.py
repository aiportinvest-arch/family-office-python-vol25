"""6장 (a) 표준 라이브러리로 계산 과정의 설정값 판정과 식 재생을 다시 만든다(가상 입력)."""
import ast
import operator

OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
       ast.Div: operator.truediv, ast.Pow: operator.pow}


def parse_flag(v, granularity=None):
    """include_derivation, granularity → None(꺼짐) | 'summary' | 'full'."""
    if v is None or v is False:
        return None
    if v is not True and v != "full":
        raise ValueError("형식")
    if granularity not in (None, "summary", "full"):
        raise ValueError("형식")
    if v == "full" and granularity == "summary":
        raise ValueError("충돌")
    return granularity or ("summary" if v is True else "full")


def evaluate(expr, names):
    """eval 을 쓰지 않고 구문 트리를 걸으며 정해 둔 요소만 계산한다."""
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
        raise ValueError(f"허용하지 않는 요소: {type(n).__name__}")
    return walk(ast.parse(expr, mode="eval").body)


def four_steps(asset=100000, tau=0.15, r=0.03):
    """65~94세 30해, 67세부터 연금 30,000달러인 예시 가구."""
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
    print("include_derivation  granularity  결과")
    for v, g in ((None, None), (True, None), ("full", None), (True, "full"),
                 ("full", "summary"), ("yes", None)):
        try:
            out = parse_flag(v, g) or "꺼짐"
        except ValueError as e:
            out = f"오류({e})"
        print(f"{str(v):<20}{str(g):<13}{out}")
    atau, bind, year, month = four_steps()
    print(f"\n1단계 A(1-tau) = {atau:,.0f}달러")
    print(f"2단계 지출을 묶는 해 = {bind + 1}번째 (만 {65 + bind}세)")
    print(f"3단계 연 지출 = {year:,.2f}달러")
    print(f"4단계 월 지출 = {month:,.2f}달러")
    for bad in ("__import__('os')", "A * (1 - tau)"):
        try:
            evaluate(bad, {"A": 100000})
        except (ValueError, KeyError) as e:
            print(f"{bad!r} -> {type(e).__name__}: {e}")
