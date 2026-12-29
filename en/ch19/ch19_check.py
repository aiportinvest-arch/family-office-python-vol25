"""Chapter 19 (b): run the generator in a temporary folder and see what --check
catches."""

import contextlib
import io
import json
import os
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
root = os.environ.get("AIPORT_ROOT")
if not root:
    print("Without the site source, read the output under out/")
    sys.exit(2)
sys.path.insert(0, str(Path(root)))
import make_family_ai as gen

fact = {
    "ko": "[ko] Both views use one engine.",
    "en": "Both views use one engine.",
    "es": "Ambas usan un motor.",
}
src = {
    "updated": "2026-01-01",
    "where": {},
    "facts": {"v1": fact},
    "sections": [],
    "qa": [{"id": "g.views", "screens": [], "facts": ["v1"], "q": fact}],
    "screen_facts": {},
    "screen_names": {},
}


def run(*args):
    sys.argv = ["gen", *args]
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = gen.main()
    text = buf.getvalue()  # the generator writes its messages in Korean
    for ko, en in (
        ("\uc37c\uc74c", "wrote"),
        ("\uac19\uc74c", "same"),
        ("\ub2e4\ub984", "differs"),
        ("\uc0ac\uc2e4 ", "facts "),
        ("\uc904 \u00b7 \uc808", " · sections"),
        ("\u00b7 \uc9c8\ubb38", "· questions"),
    ):
        text = text.replace(ko, en)
    print(text, end="")
    print(f"    exit code {code}")


with tempfile.TemporaryDirectory() as td:
    gen.SRC, gen.OUT = Path(td) / "source.json", Path(td)
    gen.SRC.write_text(json.dumps(src, ensure_ascii=False), encoding="utf-8")
    print("1) build")
    run()
    print("2) check as built")
    run("--check")
    qa = gen.OUT / "qa_family.json"
    qa.write_text(
        qa.read_text(encoding="utf-8").replace("one engine", "another engine"),
        encoding="utf-8",
    )
    print("3) check after editing the output by hand")
    run("--check")
    print("4) rebuild and check")
    run()
    run("--check")
    src["facts"]["v1"]["en"] = "Both views use one calculation."
    gen.SRC.write_text(json.dumps(src, ensure_ascii=False), encoding="utf-8")
    print("5) edit only the source and check")
    run("--check")
