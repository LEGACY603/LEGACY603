"""Read only anonymous, publicly visible daily GitHub contribution counts."""
import re
from datetime import date
from html.parser import HTMLParser
from urllib.request import Request, urlopen

DAY_ID = "contribution-day-component-"
COUNT = re.compile(r"(No|[\d,]+) contributions? on .+\.", re.ASCII)


class _CalendarParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.days = {}
        self.tips = {}
        self.active_tip = None
        self.in_total = False
        self.total_text = ""

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if tag == "td" and "ContributionCalendar-day" in values.get("class", "").split():
            key, raw = values.get("id"), values.get("data-date")
            if not key or not raw or key in self.days:
                raise ValueError("Invalid calendar day")
            self.days[key] = date.fromisoformat(raw)
        if tag == "tool-tip" and values.get("for", "").startswith(DAY_ID):
            key = values["for"]
            if key in self.tips:
                raise ValueError("Duplicate daily tooltip")
            self.active_tip = key
            self.tips[key] = ""
        if tag == "h2" and values.get("id") == "js-contribution-activity-description":
            self.in_total = True

    def handle_data(self, data):
        if self.active_tip:
            self.tips[self.active_tip] += data
        if self.in_total:
            self.total_text += data

    def handle_endtag(self, tag):
        if tag == "tool-tip":
            self.active_tip = None
        if tag == "h2":
            self.in_total = False


def parse_public_calendar(html):
    parser = _CalendarParser()
    parser.feed(html)
    if not parser.days or parser.days.keys() != parser.tips.keys():
        raise ValueError("Missing or unexpected contribution data")
    records = []
    for key, day in sorted(parser.days.items(), key=lambda item: item[1]):
        match = COUNT.fullmatch(parser.tips[key].strip())
        if not match:
            raise ValueError(f"Unrecognized count for {day}")
        raw = match.group(1)
        count = 0 if raw == "No" else int(raw.replace(",", ""))
        records.append({"date": day.isoformat(), "contributionCount": count})
    total_match = re.search(r"([\d,]+)\s+contributions?\s+in the last year", parser.total_text)
    if not total_match:
        raise ValueError("Missing public contribution total")
    total = int(total_match.group(1).replace(",", ""))
    if sum(record["contributionCount"] for record in records[-365:]) != total:
        raise ValueError("Public total does not match daily counts")
    return {"data": {"user": {"contributionsCollection": {"contributionCalendar": {
        "weeks": [{"contributionDays": records}]
    }}}}}


def fetch_public(login):
    # GitHub usernames are ASCII letters, digits and hyphens; no external hosts.
    if not re.fullmatch(r"[A-Za-z0-9-]{1,39}", login):
        raise ValueError("Invalid GitHub login")
    request = Request(f"https://github.com/users/{login}/contributions",
                      headers={"Accept": "text/html", "User-Agent": "profile-calendar/1.0"})
    with urlopen(request, timeout=30) as response:
        if not response.geturl().startswith("https://github.com/"):
            raise ValueError("Unexpected calendar redirect")
        html = response.read(2_000_001)
    if len(html) > 2_000_000:
        raise ValueError("Unexpectedly large calendar response")
    return parse_public_calendar(html.decode("utf-8"))
