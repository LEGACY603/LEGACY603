import unittest
from datetime import date, timedelta
from xml.etree import ElementTree

from render import daily_counts, render


def fixture(length=366):
    start = date(2024, 1, 1)
    records = [
        {"date": str(start + timedelta(days=i)), "contributionCount": 0}
        for i in range(length)
    ]
    calendar = {"weeks": [{"contributionDays": records}]}
    return {"data": {"user": {"contributionsCollection": {"contributionCalendar": calendar}}}}


class CalendarTest(unittest.TestCase):
    def test_leap_year_and_no_activity(self):
        days = daily_counts(fixture())
        self.assertEqual(len(days), 365)
        self.assertEqual(min(days), date(2024, 1, 2))
        svg = ElementTree.fromstring(render(days))
        self.assertIn("0 contributions over 0 active days", svg[0].text)

    def test_partial_or_invalid_data(self):
        for bad in ({"errors": ["API error"]}, fixture(364), {"data": {"user": None}}):
            with self.assertRaises(ValueError):
                daily_counts(bad)

    def test_duplicate_date(self):
        data = fixture()
        calendar = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
        records = calendar["weeks"][0]["contributionDays"]
        records.append(records[-1])
        with self.assertRaises(ValueError):
            daily_counts(data)

    def test_high_counts_and_partial_weeks(self):
        for offset in range(7):
            days = daily_counts(fixture(365 + offset))
            days[min(days)] = 10000
            days[max(days)] = 1
            svg = render(days)
            self.assertIn("10001 contributions over 2 active days", svg)
            self.assertEqual(svg.count("<title>"), 3)
            ElementTree.fromstring(svg)


if __name__ == "__main__":
    unittest.main()
