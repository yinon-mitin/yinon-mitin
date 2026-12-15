import re
import unittest
from pathlib import Path
import xml.etree.ElementTree as ET

from build import render_readme, render_svg, schedule
from session import PROMPT, SESSION, line_text

SVG = render_svg(SESSION, schedule(SESSION))


class SvgTest(unittest.TestCase):
    def test_valid_xml(self):
        ET.fromstring(SVG)

    def test_text_present(self):
        joined = "".join(ET.fromstring(SVG).itertext()).replace("\u00a0", " ")
        for step in SESSION:
            self.assertIn(step.command, joined)
            for line in step.output:
                self.assertIn(line_text(line), joined)

    def test_single_infinite_animation(self):
        self.assertEqual(SVG.count("infinite"), 1)

    def test_spaces_are_non_breaking(self):
        # Browsers collapse plain spaces in SVG text and shift the grid.
        for el in ET.fromstring(SVG).iter("{http://www.w3.org/2000/svg}text"):
            self.assertNotIn(" ", el.text or "")

    def test_reduced_motion_rule(self):
        self.assertIn("prefers-reduced-motion: reduce", SVG)

    def test_no_script_or_external_refs(self):
        for bad in ("<script", "href=", "@import", "url("):
            self.assertNotIn(bad, SVG)

    def test_lines_fit_viewbox(self):
        width = float(ET.fromstring(SVG).get("width"))
        longest = max(
            max(len(PROMPT + s.command) for s in SESSION),
            max(len(line_text(line)) for s in SESSION for line in s.output),
        )
        self.assertLessEqual(18 + longest * 7.8, width - 18 + 0.01)

    def test_viewbox_matches_size(self):
        root = ET.fromstring(SVG)
        self.assertEqual(
            root.get("viewBox"), f"0 0 {root.get('width')} {root.get('height')}"
        )


if __name__ == "__main__":
    unittest.main()


class FinalCursorTest(unittest.TestCase):
    def test_blink_keyframes_fully_defined(self):
        # Partial keyframes stay static when the SVG is shown through <img>.
        block = re.search(r"@keyframes blink\{(.*?)\}\}", SVG).group(1)
        for stop in ("0%", "50%", "100%"):
            self.assertIn(stop, block)

    def test_final_cursor_single_animation(self):
        style = re.search(r'class="f"[^>]*style="animation:([^"]*)"', SVG).group(1)
        self.assertNotIn(",", style)
        self.assertIn("blink", style)


class CommittedOutputTest(unittest.TestCase):
    def test_files_match_session(self):
        root = Path(__file__).resolve().parent.parent
        self.assertEqual((root / "terminal.svg").read_text(encoding="utf-8"), SVG)
        self.assertEqual((root / "README.md").read_text(encoding="utf-8"), render_readme(SESSION))
