"""Cap. 9 (c) Ejecuta solv2.js en node: qué tipos se iluminan."""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("Sin las fuentes del sitio: lea la salida guardada en out/")
    sys.exit(2)
site = Path(root) / "site"
html = (site / "out" / "sol_es.html").read_text(encoding="utf-8")
EDGES = re.findall(r'<path class="ml (\w+) \w+" data-need="(\w+)" data-fam="(\w+)"', html)

JS = r"""
const fs = require('fs'), vm = require('vm');
const {edges, src} = JSON.parse(fs.readFileSync(0, 'utf8'));
function el(attr) {
  const cls = new Set(), ev = {};
  return {ev, cls, getAttribute: k => attr[k], addEventListener: (t, f) => { ev[t] = f; },
          classList: {toggle: (c, on) => { on ? cls.add(c) : cls.delete(c); }}};
}
const lines = edges.map(e => el({'data-need': e[1], 'data-fam': e[2]}));
const fams = [...new Set(edges.map(e => e[2]))].map(f => el({'data-fam': f}));
const needs = [...new Set(edges.map(e => e[1]))].map(n => el({'data-need': n}));
const map = Object.assign(el({}), {querySelectorAll: s =>
  s === '.ml' ? lines : s === '.mf' ? fams : lines.filter(l => l.cls.has('on'))});
const document = {querySelector: s => s === '.s2-map' ? map : null,
  querySelectorAll: s => s === '.mn, .need' ? needs : [], getElementById: () => null};
vm.runInNewContext(fs.readFileSync(src, 'utf8'), {document, addEventListener: () => {}});
const out = {};
for (const n of needs) {
  n.ev.focus();
  out[n.getAttribute('data-need')] = fams.filter(f => f.cls.has('on')).map(f => f.getAttribute('data-fam'));
  n.ev.blur();
}
console.log(JSON.stringify(out));
"""
payload = json.dumps({"edges": EDGES, "src": str(site / "assets" / "solv2.js")})
res = subprocess.run([os.environ.get("NODE", "node"), "-e", JS], input=payload,
                     capture_output=True, text=True, encoding="utf-8", check=True)
lit = json.loads(res.stdout)
for need, fams in lit.items():
    mine = {f for _, n, f in EDGES if n == need}
    assert mine == set(fams)
    kinds = sorted({k for k, n, _ in EDGES if n == need})
    print(f"{need:9s} líneas {','.join(kinds):12s} iluminan {', '.join(fams)}")
print(f"{len(EDGES)} líneas, {sum(k == 'data' for k, _, _ in EDGES)} con cifras públicas")
