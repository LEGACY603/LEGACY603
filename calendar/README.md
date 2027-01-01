# Profile calendar

Generate an animated SVG of the last 365 days of GitHub contributions. The chart shows daily counts, active days, and the most contributions in a single day. Taller columns represent busier days on a logarithmic scale.

![Sample contribution calendar](../assets/calendar.svg)

## Refresh the public snapshot

Use the anonymous contribution calendar directly from GitHub; no token, private repository metadata, or authenticated session is needed. The parser checks the displayed total against the daily counts and rejects missing data.

```sh
python3 calendar/render.py --public --login LEGACY603 --output assets/calendar.svg
```

## Run locally with GraphQL

Use Python 3.10+ and the [GitHub CLI](https://cli.github.com/) signed in to GitHub.com. From the repository root, run

```sh
python3 calendar/render.py --login LEGACY603 --output calendar.svg
```

The script reads dates and counts from the [GitHub GraphQL API](https://docs.github.com/en/graphql/reference/users#contributioncalendar) using your existing CLI session. It requests no repository names, commit messages, or source code. Counts reflect what your account can see. Check the output before publishing, especially if you have access to private contributions.

For an offline render, use `--input response.json` with a saved response to the query in [render.py](render.py). Run the tests without a login or network connection.

```sh
python3 -m unittest discover -s calendar
```

The profile displays a dated snapshot. Review the rendered SVG before committing it. The generator itself never pushes changes.

## Scheduled refresh

The repository workflow [Refresh profile calendar](../.github/workflows/profile-calendar.yml) runs weekly on Mondays at 04:17 UTC and can also be started manually in the Actions tab. It uses public profile data, runs the test suite, and commits only a changed SVG under the GitHub Actions bot identity. No personal access token or extra secrets are needed. If GitHub changes the calendar markup, validation fails and the last verified snapshot stays published. Disable the workflow in Actions to stop the schedule.
