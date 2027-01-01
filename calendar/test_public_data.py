import unittest
from datetime import date, timedelta

from public_data import parse_public_calendar
from render import daily_counts, render


def fixture(length=365, wrong_total=False, missing_tip=False):
    first = date(2026, 1, 2)
    result = ['<h2 id="js-contribution-activity-description">'
              f'{17 if wrong_total else 16} contributions in the last year</h2>']
    for i in range(length):
        day = first + timedelta(days=i)
        key = f"contribution-day-component-{i}"
        count = "16 contributions" if i == length - 1 else "No contributions"
        result.append(f'<td data-date="{day}" id="{key}" class="ContributionCalendar-day"></td>')
        if not (missing_tip and i == 0):
            result.append(f'<tool-tip for="{key}">{count} on {day.day}.</tool-tip>')
    return "".join(result)


class PublicDataTest(unittest.TestCase):
    def test_valid(self):
        days = daily_counts(parse_public_calendar(fixture(370)))
        self.assertEqual(len(days), 365)
        self.assertEqual(sum(days.values()), 16)
        self.assertIn("16 contributions over 1 active days", render(days))

    def test_missing_and_mismatch(self):
        for html in ("<html></html>", fixture(wrong_total=True), fixture(missing_tip=True)):
            with self.assertRaises(ValueError):
                parse_public_calendar(html)

    def test_incomplete(self):
        with self.assertRaises(ValueError):
            daily_counts(parse_public_calendar(fixture(364)))

    def test_bad_tooltip(self):
        with self.assertRaises(ValueError):
            parse_public_calendar(fixture().replace("16 contributions on", "not a count on"))

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            parse_public_calendar(fixture() + fixture())


if __name__ == "__main__":
    unittest.main()
