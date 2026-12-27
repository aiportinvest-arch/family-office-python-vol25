"""6장 (c) 두 화면의 HTML·CSS 를 읽어 같은 것과 다른 것을 센다."""
import os
import re
import sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 out/ 의 출력을 읽는다")
    sys.exit(2)
site = Path(root) / "site"


def read(*parts):
    return site.joinpath(*parts).read_text(encoding="utf-8")


def facts(name):
    html = read("out", name)
    files = re.findall(r'<(?:script|link)\b[^>]*?(?:src|href)="([^"?]+\.(?:js|css))', html)
    return {"files": set(f.rsplit("/", 1)[-1] for f in files),
            "tabs": sorted(set(re.findall(r'data-tabk="(\w+)"', html))),
            "body": re.search(r"<body[^>]*>", html).group(0)}


pc, easy = facts("pc_ko.html"), facts("ko.html")
print("불러오는 파일 수:", len(pc["files"]), "/", len(easy["files"]))
print("PC 에만:", sorted(pc["files"] - easy["files"]))
print("쉬운 화면에만:", sorted(easy["files"] - pc["files"]))
print("탭:", len(pc["tabs"]), "개, 같음" if pc["tabs"] == easy["tabs"] else "개, 다름")
print(pc["body"], "/", easy["body"])

css = read("assets", "pc.css").splitlines()
mx = [x for x in css if "body.mx" in x]
hide = [x for x in mx if "display: none" in x]
print(f"pc.css 의 body.mx 줄 {len(mx)}개, 그 가운데 감추기 {len(hide)}개")
for name in ("ko_1.js", "pc_ko_1.js"):
    first = read("assets", "js", name)
    m = re.search(r"matchMedia\('\((\w+-width): (\d+)px\)'\)", first)
    to = re.search(r"location\.replace\('(\w+\.html)'", first)
    print(f"{name}: {m.group(1)} {m.group(2)}px 이면 {to.group(1)} 로 옮김")
