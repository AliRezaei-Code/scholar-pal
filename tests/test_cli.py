import json
import sys
import tempfile
import unittest
from pathlib import Path

from scholarpal.__main__ import ROOT, generate, prepare, read, render, validate, write


class StudyTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name) / "paper with spaces"
        prepare(str(ROOT / "sample.md"), self.folder, "Explain the weights")
        self.guide = json.loads(read(self.folder / "example.json"))

    def test_agent(self):
        script = "from pathlib import Path; print(Path('example.json').read_text())"
        generate(self.folder, [sys.executable, "-c", script])
        render(self.folder)
        self.assertIn("Chapter 2", read(self.folder / "lecture.txt"))
        self.assertIn("Page 2", read(self.folder / "source.txt"))
        self.assertIn("Explain the weights", read(self.folder / "brief.md"))

    def test_incomplete_response(self):
        with self.assertRaises(ValueError):
            generate(self.folder, [sys.executable, "-c", "print('incomplete')"])
        self.assertTrue((self.folder / "response.txt").exists())
        self.assertFalse((self.folder / "guide.json").exists())

    def test_invalid_reference(self):
        self.guide["lineage"][0]["url"] = "javascript:alert(1)"
        with self.assertRaises(ValueError):
            validate(self.guide, 2)

    def test_bad_page(self):
        for page in (True, 0, 3, "1"):
            self.guide["math"][0]["page"] = page
            with self.assertRaises(ValueError):
                validate(self.guide, 2)

    def test_no_script_injection(self):
        self.guide["title"] = "</script><script>alert(1)</script>"
        write(self.folder / "guide.json", json.dumps(self.guide))
        render(self.folder)
        self.assertEqual(read(self.folder / "index.html").count("</script>"), 1)

    def test_preserve_existing_study(self):
        with self.assertRaises(FileExistsError):
            prepare(str(ROOT / "sample.md"), self.folder, "")
