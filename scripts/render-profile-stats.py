"""Render language share and contribution counts from GitHub's public data."""
import argparse
from collections import Counter
from datetime import date, timedelta
from html import escape
import json
import math
import os
from pathlib import Path
from urllib.request import Request, urlopen

QUERY = """
query($login: String!, $cursor: String, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
      totalCommitContributions
      totalIssueContributions
      totalPullRequestContributions
      totalPullRequestReviewContributions
      totalRepositoryContributions
    }
    repositories(first: 50, after: $cursor, ownerAffiliations: [OWNER],
                 isFork: false, privacy: PUBLIC) {
      nodes { languages(first: 100) { edges { size node { name } } } }
      pageInfo { hasNextPage endCursor }
    }
  }
}
"""

AXES = (
    ("Commits", "totalCommitContributions"),
    ("Issues", "totalIssueContributions"),
    ("Pull requests", "totalPullRequestContributions"),
    ("Reviews", "totalPullRequestReviewContributions"),
    ("New repos", "totalRepositoryContributions"),
)
PALETTE = ("#ff8193", "#b28af6", "#78bceb", "#f4ae77", "#77d7bf", "#696675")


def github_stats(login, token, as_of):
    start = (as_of - timedelta(days=364)).isoformat()
    end = as_of.isoformat()
    variables = {"login": login, "cursor": None, "from": f"{start}T00:00:00Z", "to": f"{end}T23:59:59Z"}
    language_bytes = Counter()
    while True:
        request = Request(
            "https://api.github.com/graphql",
            data=json.dumps({"query": QUERY, "variables": variables}).encode(),
            headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json",
                     "User-Agent": "GitHub profile stats"},
        )
        with urlopen(request, timeout=30) as response:
            result = json.load(response)
        if result.get("errors"):
            raise RuntimeError("; ".join(error["message"] for error in result["errors"]))
        user = result["data"]["user"]
        repos = user["repositories"]
        for repo in repos["nodes"]:
            if repo["languages"]:
                for item in repo["languages"]["edges"]:
                    language_bytes[item["node"]["name"]] += item["size"]
        page = repos["pageInfo"]
        if not page["hasNextPage"]:
            return language_bytes, user["contributionsCollection"]
        variables["cursor"] = page["endCursor"]


def language_chart(languages):
    total = sum(languages.values())
    if not total:
        return '<text x="22" y="146" fill="#c8b8c9">No language data available</text>'
    leading = sorted(languages.items(), key=lambda item: (-item[1], item[0]))[:5]
    remainder = total - sum(size for _, size in leading)
    if remainder:
        leading.append(("Other", remainder))
    circumference = math.tau * 64
    offset = 0
    arcs, labels = [], []
    for index, (name, size) in enumerate(leading):
        fraction = size / total
        segment = circumference * fraction
        color = PALETTE[index]
        safe_name = escape(name)
        y = 95 + 27 * index
        if segment > 0:
            arcs.append(
                f'<circle cx="113" cy="157" r="64" fill="none" stroke="{color}" stroke-width="29" '
                f'stroke-dasharray="{max(segment-min(2,segment/3), .1):.2f} {circumference:.2f}" '
                f'stroke-dashoffset="{-offset:.2f}" transform="rotate(-90 113 157)">'
                f'<title>{safe_name}: {fraction:.1%}</title></circle>'
            )
        labels.append(
            f'<rect x="221" y="{y-11}" width="10" height="10" rx="2" fill="{color}"/>'
            f'<text x="240" y="{y-2}" fill="#f2e9f2" font-size="13">{safe_name}</text>'
            f'<text x="388" y="{y-2}" text-anchor="end" fill="#c8b8c9" font-size="12">{fraction:.1%}</text>'
        )
        offset += segment
    return ''.join(arcs + labels)


def radar_chart(stats):
    values = [stats[field] for _, field in AXES]
    maximum = 10 ** max(1, math.ceil(math.log10(max(1, *values))))
    axes = [index * math.tau / len(AXES) - math.pi / 2 for index in range(len(AXES))]

    def position(angle, radius):
        return 617 + math.cos(angle) * radius, 157 + math.sin(angle) * radius

    def scaled(value):
        return 77 * math.log10(value + 1) / math.log10(maximum + 1)

    def point(x, y):
        return f"{x:.2f},{y:.2f}"

    grid = []
    for exponent in range(round(math.log10(maximum)) + 1):
        radius = scaled(10 ** exponent)
        points = ' '.join(point(*position(angle, radius)) for angle in axes)
        grid.append(f'<polygon points="{points}" fill="none" stroke="#655165" stroke-dasharray="3 4"/>')
    marks, labels = [], []
    for angle, (name, _), value in zip(axes, AXES, values):
        x, y = position(angle, 77)
        grid.append(f'<path d="M617,157L{point(x,y)}" stroke="#655165"/>')
        x, y = position(angle, scaled(value))
        marks.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="3" fill="#ff9bad"/>')
        lx, ly = position(angle, 91)
        anchor = "start" if lx > 630 else "end" if lx < 604 else "middle"
        labels.append(
            f'<text x="{lx:.1f}" y="{ly-1:.1f}" text-anchor="{anchor}" font-size="12" fill="#f2e9f2">{name}</text>'
            f'<text x="{lx:.1f}" y="{ly+14:.1f}" text-anchor="{anchor}" font-weight="700" font-size="12" fill="#ff9bad">{value:,}</text>'
        )
    polygon = ' '.join(point(*position(angle, scaled(value))) for angle, value in zip(axes, values))
    fill = f'<polygon points="{polygon}" fill="#9f3d5d" fill-opacity=".58" stroke="#ff8298" stroke-width="2" stroke-linejoin="round"/>'
    return ''.join(grid) + fill + ''.join(marks + labels)


def render(languages, stats, as_of):
    contribution_total = sum(stats[field] for _, field in AXES)
    end_label = as_of.strftime('%b %d, %Y')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="824" height="294" viewBox="0 0 824 294" role="img" aria-labelledby="title">
<title id="title">Public repository languages and contribution counts over the last 365 days</title>
<defs><linearGradient id="bg" x2="1" y2="1"><stop stop-color="#131622"/><stop offset="1" stop-color="#221824"/></linearGradient></defs>
<rect x=".5" y=".5" width="823" height="293" rx="8" fill="url(#bg)" stroke="#46313d"/>
<path d="M411.5 16v262" stroke="#46313d"/>
<g font-family="Arial,sans-serif">
  <path d="M22 18h25v2H22z M435 18h25v2h-25z" fill="#ed657b"/>
  <text x="22" y="43" fill="#f6eff4" font-size="19" font-weight="700">Repository languages</text>
  <text x="22" y="60" fill="#c8b8c9" font-size="11">Share of code in public, non-fork repositories</text>
  {language_chart(languages)}
  <text x="22" y="265" fill="#ff9bad" font-weight="700" font-size="22">{contribution_total:,}</text>
  <text x="22" y="281" fill="#c8b8c9" font-size="11">Public contributions across these five categories</text>
  <text x="435" y="43" fill="#f6eff4" font-size="19" font-weight="700">Contribution radar</text>
  {radar_chart(stats)}
  <text x="435" y="281" fill="#c8b8c9" font-size="11">Last 365 days through {end_label} · logarithmic scale</text>
</g>
</svg>
'''


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("username")
    parser.add_argument("output", type=Path)
    options = parser.parse_args()
    today = date.today()
    languages, stats = github_stats(options.username, os.environ["GH_TOKEN"], today)
    options.output.write_text(render(languages, stats, today), encoding="utf-8")
