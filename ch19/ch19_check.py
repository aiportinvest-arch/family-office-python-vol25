"""19장 (b): 생성기를 임시 폴더에서 돌려 --check 가 무엇을 잡는지 본다."""
import json
import os
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 out/ 의 출력을 읽는다")
    sys.exit(2)
sys.path.insert(0, str(Path(root)))
import make_family_ai as gen

fact = {"ko": "두 화면은 같은 엔진을 씁니다.", "en": "Both views use one engine.", "es": "Ambas usan un motor."}
src = {"updated": "2026-01-01", "where": {}, "facts": {"v1": fact}, "sections": [],
       "qa": [{"id": "g.views", "screens": [], "facts": ["v1"], "q": fact}],
       "screen_facts": {}, "screen_names": {}}


def run(*args):
    sys.argv = ["gen", *args]
    code = gen.main()
    print(f"    종료 코드 {code}")


with tempfile.TemporaryDirectory() as td:
    gen.SRC, gen.OUT = Path(td) / "source.json", Path(td)
    gen.SRC.write_text(json.dumps(src, ensure_ascii=False), encoding="utf-8")
    print("1) 만들기")
    run()
    print("2) 그대로 검사")
    run("--check")
    qa = gen.OUT / "qa_family.json"
    qa.write_text(qa.read_text(encoding="utf-8").replace("같은 엔진", "다른 엔진"), encoding="utf-8")
    print("3) 산출물을 손으로 고친 뒤 검사")
    run("--check")
    print("4) 다시 만들고 검사")
    run()
    run("--check")
    src["facts"]["v1"]["ko"] = "두 화면은 같은 계산을 씁니다."
    gen.SRC.write_text(json.dumps(src, ensure_ascii=False), encoding="utf-8")
    print("5) 원본만 고치고 검사")
    run("--check")
