"""Build portable notebook cells and standalone web downloads from labs/."""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "labs"))
from vlam_fixtures import read_fixture


def standalone(ch):
    path = ROOT / "labs" / f"VLAM_CH{ch:02}_lab.py"
    code = path.read_text(encoding="utf-8").split("\n", 1)[1].strip()
    if 13 <= ch <= 16:
        name = f"ch{ch}"
        call = f'read_fixture("{name}")'
        if code.count(call) != 1:
            raise ValueError(path.name)
        data = read_fixture(name)
        # Only the current chapter's sample data, no temporary module or import.
        code = re.sub(r"if __package__:[\s\S]+?    from vlam_fixtures import read_fixture",
                      lambda _: f"SAMPLE = {data!r}", code)
        code = code.replace(call, "SAMPLE")
    compile(code, path.name, "exec")
    return code


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    page = ROOT / "index.html"
    notebook = next(ROOT.glob("VLAM_*.ipynb"))
    nb = json.loads(notebook.read_bytes())
    html = page.read_text(encoding="utf-8")
    chapters = re.findall(r'^        ch: (\d+), part: (\d+), title: "(.+)",$', html, re.M)
    if [int(c[0]) for c in chapters] != list(range(1, 19)):
        raise ValueError("Expected chapters 1 to 18")
    cells = nb["cells"][:1]
    cells[0]["id"] = "vlam-0"
    sources = []
    for n, part, title in chapters:
        code = standalone(int(n))
        sources.append(json.dumps(code, ensure_ascii=False).replace("</", "<\\/"))
        cells.append(dict(cell_type="markdown", metadata={}, id=f"vlam-{len(cells)}",
                          source=[f"## 제{n}장 (PART 0{part}) · {title}\n"]))
        cells.append(dict(cell_type="code", metadata={}, id=f"vlam-{len(cells)}",
                          execution_count=None, outputs=[], source=code.splitlines(True)))
    nb["cells"] = cells
    it = iter(sources)
    html, count = re.subn(r"^        code: .*$", lambda _: "        code: " + next(it), html, flags=re.M)
    if count != 18:
        raise ValueError("Expected 18 web downloads")
    for file, expected in [(page, html), (notebook, json.dumps(nb, ensure_ascii=False, indent=2) + "\n")]:
        if file.read_text(encoding="utf-8") != expected:
            if args.check:
                raise SystemExit(f"Out of date: {file.name}")
            file.write_text(expected, encoding="utf-8", newline="\n")
    print("PASS: 18 scripts / 18 notebook cells / 18 web downloads")


if __name__ == "__main__":
    main()
