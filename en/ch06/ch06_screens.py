"""Ch. 6 (c) Read both screens' HTML and CSS; count what differs."""
import os
import re
import sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("No site source: read the saved output under out/")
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


pc, easy = facts("pc_en.html"), facts("en.html")
print("Files loaded:", len(pc["files"]), "/", len(easy["files"]))
print("Expert screen only:", sorted(pc["files"] - easy["files"]))
print("Simple screen only:", sorted(easy["files"] - pc["files"]))
print("Tabs:", len(pc["tabs"]), "same" if pc["tabs"] == easy["tabs"] else "differ")
print(pc["body"], "/", easy["body"])

css = read("assets", "pc.css").splitlines()
mx = [x for x in css if "body.mx" in x]
hide = [x for x in mx if "display: none" in x]
print(f"body.mx lines in pc.css: {len(mx)}, of which hiding: {len(hide)}")
for name in ("en_1.js", "pc_en_1.js"):
    first = read("assets", "js", name)
    m = re.search(r"matchMedia\('\((\w+-width): (\d+)px\)'\)", first)
    to = re.search(r"location\.replace\('(\w+\.html)'", first)
    print(f"{name}: {m.group(1)} {m.group(2)}px moves to {to.group(1)}")
