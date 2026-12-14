"""Check the public chapter index and the five stable reader resources."""
from html.parser import HTMLParser
from pathlib import Path
import re
import unittest
from urllib.parse import parse_qs, urlsplit

ROOT = Path(__file__).resolve().parents[1]


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.links.append(dict(attrs))


class ReaderPageTests(unittest.TestCase):
    def test_chapter_routes(self):
        text = (ROOT / "reader.html").read_text("utf-8")
        parser = Links()
        parser.feed(text)
        routes = [urlsplit(a["href"]) for a in parser.links if a.get("class") == "row"]
        self.assertEqual([parse_qs(r.query) for r in routes],
                         [{"ch": [str(n)]} for n in range(1, 19)])
        self.assertEqual({r.path for r in routes}, {"index.html"})
        guide = (ROOT / "docs/windows.md").read_text("utf-8")
        pages = re.findall(r"\| (\d+) \| ([\d.]+) \| (\d+) \|", guide)
        self.assertEqual(len(pages), 18)
        for chapter, section, page in pages:
            self.assertIn(f"{section}절 · {page}쪽", text)
            self.assertTrue((ROOT / f"labs/VLAM_CH{int(chapter):02}_lab.py").is_file())

    def test_reader_files(self):
        parser = Links()
        parser.feed((ROOT / "reader.html").read_text("utf-8"))
        files = [a["href"] for a in parser.links if a.get("class") == "ref"]
        self.assertEqual(len(files), 5)
        self.assertEqual(len(set(files)), 5)
        for href in files:
            self.assertRegex(href, r"^https://drive\.google\.com/file/d/[\w-]+/view$")
        workbook = files[0].split("/")[-2]
        self.assertIn(f"https://colab.research.google.com/drive/{workbook}",
                      [a["href"] for a in parser.links])
        self.assertIn("1S7c5bv0HXlzFPVVc93Aidp7lqZ4kScLK", files[1])
