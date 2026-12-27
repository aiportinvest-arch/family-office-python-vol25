"""19장 (a)+(b): 사실 줄을 이어 붙여 답을 만드는 일을 다시 쓰고, 생성기의 build 와 대조한다. 사실 줄은 지어낸 것이다."""
import copy
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True
root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 out/ 의 출력을 읽는다")
    sys.exit(2)
sys.path.insert(0, str(Path(root)))
import make_family_ai as gen

FACTS = {
    "p1": {"ko": "직접 입력은 외부로 가지 않습니다.", "en": "Typed values are not sent out.", "es": "Los valores escritos no salen."},
    "p2": {"ko": "이름과 번호는 적지 마세요.", "en": "Do not write names or numbers.", "es": "No escriba nombres ni números."},
}
SRC = {"updated": "2026-01-01", "where": {}, "facts": FACTS, "sections": [],
       "qa": [{"id": "g.sent", "screens": ["f_easy"], "facts": ["p1", "p2"],
               "q": {"ko": "전송되나요?", "en": "Is it sent?", "es": "¿Se envía?"}}],
       "screen_facts": {"f_easy": ["p1"]},
       "screen_names": {"f_easy": {"ko": "쉬운 화면", "en": "Easy view", "es": "Vista fácil"}}}


def mine(ids, lang):
    return " ".join(FACTS[i][lang] for i in ids)


_, qa = gen.build(SRC)
want = {"g.sent": ["p1", "p2"], "f_easy.about": ["p1"]}
ok = all(it["a"][l] == mine(want[it["id"]], l) for it in qa["items"] for l in gen.LANGS)
for it in qa["items"]:
    print(f"{it['id']} 화면={it['screens']} 질문={it['q']['ko']}")
    print(f"    답={it['a']['ko']}")
print("다시 쓴 답과 같음:", ok)


def broken(label, change):
    s = copy.deepcopy(SRC)
    change(s)
    try:
        gen.build(s)
        print(f"{label}: 통과")
    except SystemExit as e:
        print(f"{label}: 멈춤 - {e}")


broken("스페인어 한 줄 비움", lambda s: s["facts"]["p2"].update(es=" "))
broken("없는 사실 줄 참조", lambda s: s["qa"][0]["facts"].append("p9"))
broken("같은 질문 번호 두 번", lambda s: s["qa"].append(dict(s["qa"][0])))
broken("답과 어긋나는 사실", lambda s: s["facts"]["p1"].update(ko="직접 입력도 전송됩니다."))
