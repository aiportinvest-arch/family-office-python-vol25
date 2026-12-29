"""Chapter 18 (b): call the screen's phrase lookup __t with node and see what
happens to a sentence that is not in the table. Korean keys are escapes."""

import json
import os
import subprocess
import sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("Without the site source, read the output under out/")
    sys.exit(2)
assets = Path(root) / "site" / "assets"

JS = r"""
const vm = require('vm'), fs = require('fs'), path = require('path');
const dir = process.argv[1], out = {};
for (const lang of ['ko', 'en', 'es']) {
  const c = { window: {}, document: { documentElement: { getAttribute: () => lang } } };
  vm.createContext(c);
  const files = ['i18n.js'];
  if (lang !== 'ko') files.push('i18n_en.js');
  if (lang === 'es') files.push('i18n_es.js');
  for (const f of files) vm.runInContext(fs.readFileSync(path.join(dir, f), 'utf8'), c);
  const table = (c.window.I18N || {})[lang] || {};
  const keys = Object.keys(table);
  if (lang === 'es') vm.runInContext(fs.readFileSync(path.join(dir, 'i18n_es_e.js'), 'utf8'), c);
  const extra = Object.keys((c.window.I18N || {})[lang] || {}).length - keys.length;
  out[lang] = { keys, extra, a: c.window.__t('\uB0B4 \uACB0\uACFC'), b: c.window.__t('\uD45C\uC5D0 \uC5C6\uB294 \uC0C8 \uBB38\uC7A5') };
}
console.log(JSON.stringify(out));
"""
node = os.environ.get("NODE", "node")
r = subprocess.run(
    [node, "-e", JS, str(assets)], capture_output=True, encoding="utf-8", check=True
)
out = json.loads(r.stdout)
MINE = "\ub0b4 \uacb0\uacfc"  # "My result"
NEW = "\ud45c\uc5d0 \uc5c6\ub294 \uc0c8 \ubb38\uc7a5"  # "a new sentence not in the table"
SHOW = {MINE: "(Korean source)", NEW: "(Korean source)"}
for lang, v in out.items():
    print(
        f"{lang}: table {len(v['keys'])} lines · __t(my result) = {SHOW.get(v['a'], v['a'])}"
        f"\n    missing sentence = {SHOW.get(v['b'], v['b'])}"
    )


def mini_t(lang, table, s):  # (a) the same rule, rewritten
    return s if lang == "ko" else table.get(s, s)


en = dict.fromkeys(out["en"]["keys"], "x")
print(f"extra English-keyed lines the Spanish screen reads: {out['es']['extra']}")
print(
    "missing-sentence check:", all(mini_t(l, {}, NEW) == out[l]["b"] for l in out)
)
es = set(out["es"]["keys"])
print(
    "keys only in English:",
    len(set(en) - es),
    "· only in Spanish:",
    len(es - set(en)),
)
