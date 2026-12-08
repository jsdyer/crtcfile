import sys, pathlib, unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import collect as c


class Records(unittest.TestCase):
    def test_archive(self):
        s = c.read(c.DATA / "status.json")
        rows = [x for p in s["files"].values() for x in c.read(c.DATA / p)]
        self.assertEqual(len(set(r["id"] for r in rows)), s["count"])
        self.assertIn(s["featured"], [r["id"] for r in rows])
        self.assertIsNone(c.safe("javascript:void(0)"))
        self.assertEqual(c.docdate("Letter 23 October 2026"), "2026-10-23")

    def test_heading(self):
        raw = b"<main><h1>Telecom Order CRTC 2026-12</h1><p>Gatineau, 17 July 26</p></main>"
        self.assertEqual(c.ruling(raw)["date"], "2026-07-17")
        with self.assertRaises(ValueError):
            c.ruling(raw.replace(b"July 26", b"July 24"))

    def test_dateline_after_line_break_but_not_a_citation(self):
        raw = b"<h1>Telecom Notice of Consultation CRTC 2020-1</h1><p>See Ottawa, 4 June 2019</p><p>Reference to application<br>Ottawa, 26 October 2020</p>"
        self.assertEqual(c.ruling(raw)["date"], "2020-10-26")
        with self.assertRaises(ValueError):
            c.ruling(raw.replace(b"<br>", b" "))
