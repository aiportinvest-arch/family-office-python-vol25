"""Cap. 9 (b) Compara ocio del motor con (a) y prueba las fichas públicas."""
import os
import sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("Sin las fuentes del sitio: lea la salida guardada en out/")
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
print(f"match_flat: coinciden {n} comparaciones")
print("La lista de palabras coincide:", tuple(mine.WORDS) == tuple(ocio.FORBIDDEN_V1))


def run(required, max_dd, currency="USD", pension=False):
    spec = {"required_return_low": required, "max_tolerable_drawdown": max_dd,
            "currency": currency, "country": "US" if currency == "USD" else "KR",
            "pension_account": pension, "record_dirs": []}
    return api.ocio.model_range(spec).value


print()
for label, args in [("Ejemplo 5.1% · -15.3%", (0.051, -0.153)),
                    ("Caída hasta -25%", (0.051, -0.25)),
                    ("Objetivo alto 27.2%", (0.272, -0.153)),
                    ("KRW 5.1% · -15.3%", (0.051, -0.153, "KRW"))]:
    v = run(*args)
    print(f"{label}: rango {v['matched_model_ids']} "
          f"otra moneda {v['partial_currency_model_ids']}")
    print(f"  marca {v['gap_flag']} · palabras prohibidas {v['forbidden_words_hit']}")
