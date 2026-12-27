"""10장 (b) 화면의 sol_ins.js 와 fam_fresh.js 를 node 에서 돌려 (a)와 대조한다."""
import json
import os
import subprocess
import sys
from datetime import date
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 out/ 의 출력을 읽는다")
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
const names = ['최신', '갱신 예정 지남', '오래됨'].map(t => ({textContent: t}));
const document = {documentElement: {lang: 'ko'}, getElementById: node,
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
assert b["rate"].startswith(f"{a['rate']:.2%}") and b["be"] == f"{a['be']}세"
assert b["bepv"] == f"{a['be_pv']}세"
print("견적 대조 일치:", b["rate"], "/", b["be"], "/", b["bepv"])
no_disc = site(dict(FORM, disc=""))
print("할인율을 비우면:", no_disc["bepv"])
print("월 지급액을 비우면:", site(dict(FORM, monthly=""))["st"])
for today in ("2026-10-19", "2026-11-02", "2026-12-24"):
    got = site(FORM, today)["badges"]
    want = [status(date(2026, 10, 16), date.fromisoformat(today), c, s)
            for c, s in ((7, 14), (31, 62), (366, 731))]
    assert got == want
    print(f"fam_fresh.js {today}: {' / '.join(got)}")
