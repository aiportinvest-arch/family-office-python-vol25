"""Cap. 10 (b) Ejecuta sol_ins.js y fam_fresh.js en node; compara con (a)."""
import json
import os
import subprocess
import sys
from datetime import date
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("Sin las fuentes del sitio: lea la salida guardada en out/")
    sys.exit(2)
sys.path.insert(0, str(Path(__file__).parent))
from ch10_quote import annuity, status  # noqa: E402

assets = Path(root) / "site" / "assets"
JS = r"""
const fs = require('fs'), vm = require('vm'), q = JSON.parse(fs.readFileSync(0, 'utf8'));
const els = {}, ev = {};
const node = id => els[id] || (els[id] = {textContent: '', addEventListener: (t, f) => { ev[id] = f; }});
const form = Object.assign(node('insform'), {reset() {}, elements: new Proxy({}, {get: (o, k) => ({value: q.form[k] || ''})})});
const row = q.rows.map(r => { const badge = {}; return {badge, getAttribute: k => r[k], hasAttribute: () => false,
  querySelector: s => s === '.cu-b .st' ? badge : null}; });
const names = ['Fuente al día', 'Por actualizar', 'Desactualizado'].map(t => ({textContent: t}));
const document = {documentElement: {lang: 'es'}, getElementById: node,
  querySelector: s => s === '.s2-srcs' ? {querySelectorAll: () => row} : null,
  querySelectorAll: () => names};
class Fixed extends Date { constructor(...a) { super(...(a.length ? a : [q.today + 'T12:00:00'])); } }
const ctx = {document, window: {}, Date: Fixed, fetch: () => Promise.reject(0)};
for (const f of q.files) vm.runInNewContext(fs.readFileSync(f, 'utf8'), ctx);
ev.insgo();
console.log(JSON.stringify({rate: els['o-rate'].textContent, be: els['o-be'].textContent,
  bepv: els['o-bepv'].textContent, st: els['insst'].textContent, badges: row.map(r => r.badge.textContent)}));
"""


def site(form, today="2026-12-24"):
    rows = [{"data-last": "2026-10-16", "data-cycle": c, "data-stale": s}
            for c, s in ((7, 14), (31, 62), (366, 731))]
    payload = {"form": form, "today": today, "rows": rows,
               "files": [str(assets / "sol_ins.js"), str(assets / "fam_fresh.js")]}
    res = subprocess.run([os.environ.get("NODE", "node"), "-e", JS], input=json.dumps(payload),
                         capture_output=True, text=True, encoding="utf-8", check=True)
    return json.loads(res.stdout)


FORM = {"ptype": "annuity", "premium": "100,000", "monthly": "550", "start_age": "70",
        "basis": "life", "cola": "none", "disc": "4"}
a, b = annuity(100_000, 550, 70, disc=0.04), site(FORM)
assert b["rate"].startswith(f"{a['rate']:.2%}") and b["be"] == f"age {a['be']}"
assert b["bepv"] == f"age {a['be_pv']}"
print("La cotización coincide:", b["rate"], "/", b["be"], "/", b["bepv"])
no_disc = site(dict(FORM, disc=""))
print("Sin tasa de descuento:", no_disc["bepv"])
print("Sin pago mensual:", site(dict(FORM, monthly=""))["st"])
for today in ("2026-10-19", "2026-11-02", "2026-12-24"):
    got = site(FORM, today)["badges"]
    want = [status(date(2026, 10, 16), date.fromisoformat(today), c, s)
            for c, s in ((7, 14), (31, 62), (366, 731))]
    assert got == want
    print(f"fam_fresh.js {today}: {' / '.join(got)}")
