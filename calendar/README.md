# Profile calendar

Generate an animated SVG of the last 365 days of GitHub contributions. The chart shows daily counts, active days, and the most contributions in a single day. Taller columns represent busier days on a logarithmic scale.

![Sample contribution calendar](../assets/calendar.svg)

## Run locally

Use Python 3.10+ and the [GitHub CLI](https://cli.github.com/) signed in to GitHub.com. From the repository root, run

```sh
python3 calendar/render.py --login LEGACY603 --output calendar.svg
```

The script reads dates and counts from the [GitHub GraphQL API](https://docs.github.com/en/graphql/reference/users#contributioncalendar) using your existing CLI session. It requests no repository names, commit messages, or source code. Counts reflect what your account can see. Check the output before publishing, especially if you have access to private contributions.

For an offline render, use `--input response.json` with a saved response to the query in [render.py](render.py). Run the tests without a login or network connection.

```sh
python3 -m unittest discover -s calendar
```

The profile displays a dated snapshot. Replace `assets/calendar.svg` with the reviewed output to refresh it. The generator runs on demand and never pushes changes.
