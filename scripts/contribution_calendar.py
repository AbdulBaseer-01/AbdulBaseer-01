"""Draw assets/calendar.svg and assets/calendar-narrow.svg.  No counts or totals are shown.

With GITHUB_TOKEN set (GitHub Actions) data comes from the GraphQL API.
Without it, the public contributions page is read, which is handy for local runs.
"""
import json
import os
import re
import sys
import urllib.request
from datetime import date, timedelta
from pathlib import Path

from theme import MUTED, document, text

USER = os.environ.get("PROFILE_USER", "AbdulBaseer-01")
OUT = Path(__file__).resolve().parent.parent / "assets"
RAMP = ["#19171E", "#302B3B", "#4B4359", "#726784", "#A99DB9"]
LEVELS = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
QUERY = """query($login: String!) { user(login: $login) { contributionsCollection {
  contributionCalendar { weeks { contributionDays { date contributionLevel } } } } } }"""


def request(url, data=None, headers=None):
    req = urllib.request.Request(url, data=data, headers={"User-Agent": "profile-calendar", **(headers or {})})
    with urllib.request.urlopen(req, timeout=30) as res:
        return res.read().decode("utf-8")


def from_graphql(token):
    body = json.dumps({"query": QUERY, "variables": {"login": USER}}).encode()
    reply = json.loads(request("https://api.github.com/graphql", body,
                               {"Authorization": f"bearer {token}", "Content-Type": "application/json"}))
    if reply.get("errors") or not reply.get("data", {}).get("user"):
        raise RuntimeError(f"GraphQL error: {reply.get('errors', reply)}")
    weeks = reply["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return {date.fromisoformat(d["date"]): LEVELS[d["contributionLevel"]]
            for week in weeks for d in week["contributionDays"]}


def from_public_page():
    page = request(f"https://github.com/users/{USER}/contributions")
    days = {}
    for cell in re.findall(r"<td[^>]*data-date=[^>]*>", page):
        day = re.search(r'data-date="([\d-]+)"', cell).group(1)
        level = re.search(r'data-level="(\d)"', cell).group(1)
        days[date.fromisoformat(day)] = int(level)
    return days


def draw(days, wide):
    weeks_shown, width, cell, pitch, left = (53, 880, 12, 15.3, 46) if wide else (26, 420, 11, 14.4, 36)
    last = max(days)
    this_sunday = last - timedelta(days=(last.weekday() + 1) % 7)
    first = this_sunday - timedelta(weeks=weeks_shown - 1)
    body, month, label_x = "", None, -99
    for w in range(weeks_shown):
        start = first + timedelta(weeks=w)
        x = left + w * pitch
        if start.month != month:
            month = start.month
            if x - label_x > 30 and w < weeks_shown - 2:
                body += text(f"{x:.1f}", 24, start.strftime("%b"), 10.5, MUTED)
                label_x = x
        for d in range(7):
            day = start + timedelta(days=d)
            if day in days:
                body += (f'<rect x="{x:.1f}" y="{34 + d * pitch:.1f}" width="{cell}" height="{cell}" '
                         f'rx="2.5" fill="{RAMP[days[day]]}"/>')
    for d, name in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        body += text(10 if wide else 8, f"{34 + d * pitch + cell - 2:.1f}", name, 10, MUTED)
    height = round(34 + 7 * pitch + 30)
    body += text(left, height - 11, f"{'Past year' if wide else 'Past six months'}, updated daily", 10.5, MUTED)
    body += text(width - 130, height - 11, "Less", 10.5, MUTED)
    body += "".join(f'<rect x="{width - 100 + i * 14}" y="{height - 20}" width="10" height="10" rx="2" fill="{c}"/>'
                    for i, c in enumerate(RAMP))
    body += text(width - 27, height - 11, "More", 10.5, MUTED)
    return document(width, height, "GitHub contribution calendar", body)


def main():
    token = os.environ.get("GITHUB_TOKEN")
    days = from_graphql(token) if token else from_public_page()
    if len(days) < 300:  # Never overwrite a good calendar with a broken one.
        sys.exit(f"Only {len(days)} days returned; keeping the existing calendar.")
    (OUT / "calendar.svg").write_text(draw(days, True), encoding="utf-8")
    (OUT / "calendar-narrow.svg").write_text(draw(days, False), encoding="utf-8")
    print(f"Calendar drawn through {max(days)}")


if __name__ == "__main__":
    main()
