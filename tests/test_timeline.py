import unittest

from build import schedule
from session import SESSION


class TimelineTest(unittest.TestCase):
    def setUp(self):
        self.tl = schedule(SESSION)

    def test_char_gaps_in_range(self):
        for st in self.tl.steps:
            for a, b in zip(st.chars_at, st.chars_at[1:]):
                self.assertGreaterEqual(b - a, 18)
                self.assertLessEqual(b - a, 40)

    def test_order(self):
        steps = self.tl.steps
        for i, st in enumerate(steps):
            self.assertLess(st.prompt_at, st.chars_at[0])
            self.assertLess(st.chars_at[-1], st.run_at)
            self.assertLessEqual(st.run_at, st.output_at)
            nxt = steps[i + 1].prompt_at if i + 1 < len(steps) else self.tl.final_prompt_at
            self.assertLess(st.output_at, nxt)

    def test_total_under_6500(self):
        self.assertLessEqual(self.tl.final_prompt_at, 6500)

    def test_deterministic(self):
        self.assertEqual(schedule(SESSION), schedule(SESSION))

    def test_one_time_per_char(self):
        for step, st in zip(SESSION, self.tl.steps):
            self.assertEqual(len(st.chars_at), len(step.command))


if __name__ == "__main__":
    unittest.main()
