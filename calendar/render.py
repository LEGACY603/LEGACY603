"""Generate the contribution chart from GitHub GraphQL calendar data."""
import argparse
import json
import math
import subprocess
from datetime import date, timedelta
from pathlib import Path

from public_data import fetch_public

QUERY = """
query ProfileCalendar($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""


def fetch(login):
    result = subprocess.run(
        ["gh", "api", "graphql", "--hostname", "github.com",
         "-f", f"query={QUERY}", "-f", f"login={login}"],
        check=True, stdout=subprocess.PIPE, timeout=40,
    )
    return json.loads(result.stdout)


def daily_counts(response):
    """Keep 365 consecutive days. Never turn partial API errors into zeros."""
    if response.get("errors"):
        raise ValueError("GitHub returned GraphQL errors")
    user = response["data"]["user"]
    if not user:
        raise ValueError("Unknown GitHub user")
    weeks = user["contributionsCollection"]["contributionCalendar"]["weeks"]
    days = {}
    for week in weeks:
        for record in week["contributionDays"]:
            day = date.fromisoformat(record["date"])
            count = record["contributionCount"]
            if day in days or type(count) is not int or count < 0:
                raise ValueError(f"Invalid record on {day}")
            days[day] = count
    if len(days) < 365:
        raise ValueError("Incomplete year")
    first = max(days) - timedelta(days=364)
    year = {day: count for day, count in days.items() if day >= first}
    if len(year) != 365:
        raise ValueError("Missing calendar days")
    return year


def gradient(name, colors):
    stops = "".join(
        f'<stop offset="{i / (len(colors) - 1):.2f}" stop-color="#{color}"/>'
        for i, color in enumerate(colors)
    )
    return f'<linearGradient id="{name}" x2="0" y2="1">{stops}</linearGradient>'


def tower(count, week):
    height = min(95, round(8 + math.log2(count) * 14))
    if count >= 30:
        paint, cap = "coral", "#ff9bd1"
    elif count >= 7:
        paint, cap = "ice", "#83ffff"
    else:
        paint, cap = "violet", "#d5b9ff"
    side = f"M14 9.5v-{height}l14.4-1.6v{height}Z"
    return (
        f'<path d="M0 0v-{height}l14 9.5v{height}Z" fill="url(#{paint})"/>'
        f'<path d="{side}" fill="url(#{paint})"/>'
        f'<path d="{side}" fill="#100e50" opacity=".32"/>'
        f'<use href="#tile" y="-{height}" fill="{cap}"/>'
        f'<use href="#tile" y="-{height}" fill="white" opacity=".04" '
        f'class="beat" style="animation-delay:{week*.109-8:.2f}s"/>'
    )


def render(days):
    first, last = min(days), max(days)
    origin = first - timedelta(days=(first.weekday() + 1) % 7)
    span = f"{first:%d %b %Y} — {last:%d %b %Y}".upper()
    total = sum(days.values())
    active = sum(value > 0 for value in days.values())
    peak = max(days.values())
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="325" '
        'viewBox="0 0 1000 325" role="img" font-family="Verdana,Arial,sans-serif">',
        f'<title>{total} contributions over {active} active days, {span}</title>',
        """<style>
@keyframes pulse{0%,100%{opacity:.04}8%{opacity:.68}22%{opacity:.04}}
@media(prefers-reduced-motion:no-preference){.beat{animation:pulse 8s linear infinite}}
</style>
<defs>
<path id="tile" d="M0 0l14.4-1.6 14 9.5-14.4 1.6Z"/>
<g id="row">""",
        *(f'<use href="#tile" x="{j*15}" y="{j*10.4:.1f}"/>' for j in range(7)),
        '</g>',
        gradient("night", ("101530", "151333", "0a0c1e")),
        gradient("violet", ("392b81", "875cf9", "da87ff")),
        gradient("ice", ("0755c0", "1a91d1", "36fff5")),
        gradient("coral", ("792fc4", "e32f9b", "ff6d9d")),
        '</defs>',
        '<rect width="1000" height="325" fill="url(#night)" rx="18"/>',
        f'<text x="962" y="296" font-family="monospace" font-size="17" '
        f'text-anchor="end" fill="#c6c7ec">{span}</text>',
    ]
    stats = [(35, total, "contributions", "#5af4ff"),
             (251, active, "active days", "#ad91ff"),
             (444, peak, "best day", "#ff70de")]
    for x, number, label, color in stats:
        svg.append(f'<text x="{x}" y="59" font-size="35" font-weight="bold" '
                   f'fill="{color}">{number}</text><text x="{x}" y="82" '
                   f'font-size="18" fill="#dbe3ff">{label}</text>')

    columns = []
    for week in range(53):
        x, y = 37 + 16 * week, 206 - 1.8 * week
        start = origin + timedelta(weeks=week)
        rows = [j for j in range(7) if start + timedelta(days=j) in days]
        base = "373465" if week % 2 else "353060"
        tiles = ('<use href="#row"/>' if len(rows) == 7 else "".join(
            f'<use href="#tile" x="{15*j}" y="{10.4*j:.1f}"/>' for j in rows))
        svg.append(f'<g transform="translate({x} {y:.1f})"><g fill="#{base}">{tiles}</g>'
                   f'<g fill="#9490ff" opacity=".04" class="beat" '
                   f'style="animation-delay:{week*.109-8:.2f}s">{tiles}</g></g>')
        column = []
        for j in rows:
            day = start + timedelta(days=j)
            if day.day == 1:
                svg.append(f'<text x="{x+111}" y="{y+94.8:.1f}" fill="#bbbce4" '
                           f'font-family="monospace" font-size="17" text-anchor="middle">'
                           f'{day.strftime("%b").upper()}</text>')
            if days[day]:
                column.append(f'<g transform="translate({x+15*j} {y+10.4*j:.1f})">'
                              f'<title>{day} · {days[day]}</title>{tower(days[day], week)}</g>')
        columns.append("".join(column))
    return "\n".join([*svg, *reversed(columns), "</svg>", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--login", default="LEGACY603")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--input", type=Path, help="Read a saved GraphQL response")
    source.add_argument("--public", action="store_true", help="Use only anonymously visible profile counts")
    parser.add_argument("--output", type=Path, default=Path("calendar.svg"))
    args = parser.parse_args()
    response = (json.loads(args.input.read_bytes()) if args.input
                else fetch_public(args.login) if args.public else fetch(args.login))
    svg = render(daily_counts(response))
    args.output.write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    main()
