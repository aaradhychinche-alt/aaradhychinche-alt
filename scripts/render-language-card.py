"""Render GitHub language bytes from personal repositories and WhatBreaks."""
import argparse
from collections import Counter
from html import escape
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen

QUERY = """
query($login: String!, $cursor: String) {
  user(login: $login) {
    repositories(first: 50, after: $cursor, ownerAffiliations: [OWNER], isFork: false, privacy: PUBLIC) {
      nodes { ...LanguageBytes }
      pageInfo { hasNextPage endCursor }
    }
  }
  whatBreaks: repository(owner: "WhatBreaks", name: "WhatBreaks") { ...LanguageBytes }
}
fragment LanguageBytes on Repository {
  id
  nameWithOwner
  languages(first: 100) { edges { size node { name } } }
}
"""
COLORS = {
    "Go": "#67c9e0", "JavaScript": "#f3d570", "Jupyter Notebook": "#ec9a60",
    "Rust": "#ed8c8c", "TypeScript": "#82aaf6", "Python": "#9d90ec", "Other": "#7e7486",
}


def fetch_languages(username, token):
    totals, seen = Counter(), set()
    variables = {"login": username, "cursor": None}
    while True:
        request = Request(
            "https://api.github.com/graphql",
            data=json.dumps({"query": QUERY, "variables": variables}).encode(),
            headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json",
                     "User-Agent": "GitHub profile language card"},
        )
        with urlopen(request, timeout=30) as response:
            data = json.load(response)
        if data.get("errors"):
            raise RuntimeError("; ".join(item["message"] for item in data["errors"]))
        personal = data["data"]["user"]["repositories"]
        flagship = data["data"]["whatBreaks"]
        if not flagship:
            raise ValueError("WhatBreaks repository is unavailable")
        for repo in [*personal["nodes"], flagship]:
            if repo["id"] in seen:
                continue
            seen.add(repo["id"])
            for edge in (repo["languages"] or {"edges": []})["edges"]:
                totals[edge["node"]["name"]] += edge["size"]
        page = personal["pageInfo"]
        if not page["hasNextPage"]:
            return totals
        variables["cursor"] = page["endCursor"]


def render(totals):
    total = sum(totals.values())
    if not total:
        raise ValueError("GitHub returned no language bytes")
    entries = sorted(totals.items(), key=lambda item: (-item[1], item[0]))[:6]
    remaining = total - sum(size for _, size in entries)
    if remaining:
        entries.append(("Other", remaining))
    x, segments, labels = 19, [], []
    spare_colors = ("#9c8ae4", "#8ed1b4", "#efa872")
    for index, (name, size) in enumerate(entries):
        proportion = size / total
        width = 332 * proportion
        color = COLORS.get(name, spare_colors[index % len(spare_colors)])
        segments.append(f'<rect x="{x:.3f}" y="55" width="{width:.3f}" height="7" fill="{color}"/>')
        x += width
        col, row = divmod(index, 4)
        left, y = 19 + col * 168, 84 + row * 18
        labels.append(
            f'<circle cx="{left+4}" cy="{y-4}" r="3.5" fill="{color}"/>'
            f'<text x="{left+14}" y="{y}" fill="#eee4ec">{escape(name)}</text>'
            f'<text x="{left+157}" y="{y}" fill="#eac3d3" text-anchor="end">{proportion:.1%}</text>'
        )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="370" height="165" viewBox="0 0 370 165" role="img" aria-labelledby="title">
<title id="title">Language share by code bytes in personal public repositories and WhatBreaks</title>
<defs><clipPath id="coverage"><rect x="19" y="55" width="332" height="7" rx="3.5"/></clipPath></defs>
<rect x=".5" y=".5" width="369" height="164" rx="5" fill="#151619" stroke="#694356"/>
<g font-family="Arial,sans-serif" font-size="11.5">
<text x="19" y="27" fill="#ff8ca0" font-size="18" font-weight="700">Repository Languages</text>
<text x="19" y="43" fill="#ccc0ca" font-size="10.5">Personal public repos + WhatBreaks · by code bytes</text>
<g clip-path="url(#coverage)">{''.join(segments)}</g>
{''.join(labels)}
</g>
</svg>
'''


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("username")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    counts = fetch_languages(args.username, os.environ["GH_TOKEN"])
    args.output.write_text(render(counts), encoding="utf-8")
