import re
import unittest

from tests.forbidden import forbidden_words_in

from build import render_readme
from session import SESSION

README = render_readme(SESSION)


class ReadmeTest(unittest.TestCase):
    def test_links(self):
        for url in (
            "https://www.linkedin.com/in/yinon-mitin/",
            "mailto:yinon.mitin@gmail.com",
            "https://t.me/yinon_mitin",
        ):
            self.assertIn(f'href="{url}"', README)

    def test_alt_has_commands(self):
        alt = re.search(r'<img src="terminal.svg"[^>]* alt="([^"]*)"', README).group(1)
        for step in SESSION:
            self.assertIn(step.command, alt)

    def test_image_relative(self):
        self.assertIn('src="terminal.svg"', README)

    def test_every_badge_has_logo(self):
        badges = re.findall(r'src="(https://img\.shields\.io/badge/[^"]+)"', README)
        self.assertEqual(len(badges), 3)
        for url in badges:
            self.assertIn("logo=", url)

    def test_no_forbidden_words(self):
        self.assertEqual(forbidden_words_in(README), [])


if __name__ == "__main__":
    unittest.main()
