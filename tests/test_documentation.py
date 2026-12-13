import re
import unittest
from pathlib import Path
from xml.etree import ElementTree
ROOT=Path(__file__).resolve().parents[1]

class DocumentationTests(unittest.TestCase):
    def test_local_markdown_targets(self):
        for path in [*ROOT.glob("*.md"),*ROOT.glob("docs/**/*.md")]:
            for target in re.findall(r"\]\(([^)]+)\)",path.read_text(encoding="utf-8")):
                if target.startswith(("https:","http:","#")):
                    continue
                with self.subTest(path=path.name,target=target):
                    self.assertTrue((path.parent/target.split("#")[0]).exists())
    def test_svg_assets(self):
        files=list((ROOT/"docs/assets").glob("*.svg"))
        self.assertGreaterEqual(len(files),6)
        for path in files:
            root=ElementTree.parse(path).getroot()
            self.assertTrue(root.tag.endswith("}svg"))
            self.assertIsNotNone(root.get("viewBox"))
            for node in root.iter():
                self.assertNotIn(node.tag.rsplit("}",1)[-1],{"script","foreignObject"})
                self.assertFalse(any(k.lower().startswith("on") for k in node.attrib))
