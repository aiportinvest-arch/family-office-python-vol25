"""18장 (b): 화면의 문구 조회 함수 __t 를 node 로 불러, 표에 없는 문장이 어떻게 되는지 본다."""
import json
import os
import subprocess
import sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 out/ 의 출력을 읽는다")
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
  out[lang] = { keys, extra, a: c.window.__t('내 결과'), b: c.window.__t('표에 없는 새 문장') };
}
console.log(JSON.stringify(out));
"""
node = os.environ.get("NODE", "node")
r = subprocess.run([node, "-e", JS, str(assets)], capture_output=True, encoding="utf-8", check=True)
out = json.loads(r.stdout)
for lang, v in out.items():
    print(f"{lang}: 표 {len(v['keys'])}줄 · __t('내 결과') = {v['a']} · 없는 문장 = {v['b']}")


def mini_t(lang, table, s):          # (a) 같은 규칙을 다시 쓴 것
    return s if lang == "ko" else table.get(s, s)


en = dict.fromkeys(out["en"]["keys"], "x")
print(f"스페인어 화면이 더 읽는 영어 키 표: {out['es']['extra']}줄")
print("없는 문장 대조:", all(mini_t(l, {}, "표에 없는 새 문장") == out[l]["b"] for l in out))
es = set(out["es"]["keys"])
print("영어 표에만 있는 키:", len(set(en) - es), "· 스페인어 표에만 있는 키:", len(es - set(en)))
