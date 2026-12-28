from argparse import ArgumentParser
from calendar import month_abbr
from datetime import date, timedelta
from html.parser import HTMLParser
from pathlib import Path
import math
import re
from urllib.request import Request, urlopen


class ContributionCalendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.cells = {}
        self.counts = {}
        self.tooltip_for = None

    def handle_starttag(self, tag, attrs):
        cell = dict(attrs)
        if tag == "tool-tip":
            self.tooltip_for = cell.get("for")
        if tag != "td":
            return
        day, level, cell_id = cell.get("data-date"), cell.get("data-level"), cell.get("id")
        if day and cell_id and level in ("0", "1", "2", "3", "4"):
            self.cells[cell_id] = (date.fromisoformat(day), int(level))

    def handle_data(self, text):
        if not self.tooltip_for:
            return
        match = re.match(r"^\s*(No|[\d,]+) contributions? on ", text)
        if match:
            count = match.group(1)
            self.counts[self.tooltip_for] = 0 if count == "No" else int(count.replace(",", ""))

    def handle_endtag(self, tag):
        if tag == "tool-tip":
            self.tooltip_for = None

    def calendar(self):
        if self.cells.keys() - self.counts.keys():
            raise ValueError("GitHub did not return a count for every day")
        return {
            day: (level, self.counts[cell_id])
            for cell_id, (day, level) in self.cells.items()
        }


def fetch_days(username):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]{0,38}", username):
        raise ValueError("Expected a GitHub username")
    request = Request(
        f"https://github.com/users/{username}/contributions",
        headers={"User-Agent": "GitHub profile skyline", "Accept": "text/html"},
    )
    with urlopen(request, timeout=30) as response:
        calendar = ContributionCalendar()
        calendar.feed(response.read().decode("utf-8"))
    days = calendar.calendar()
    if not 360 <= len(days) <= 373:
        raise ValueError(f"Expected a year of calendar data, got {len(days)} days")
    if (max(days) - min(days)).days + 1 != len(days):
        raise ValueError("GitHub returned an incomplete contribution calendar")
    return days


parser = ArgumentParser(description="Render a public GitHub contribution skyline.")
parser.add_argument("username")
parser.add_argument("output", type=Path)
args = parser.parse_args()
daily = fetch_days(args.username)
first, last = min(daily), max(daily)
start = first - timedelta(days=(first.weekday() + 1) % 7)
width, depth = 10.8, 8.3
rise, fall = 1.2, 6.1
heights = [1.6, 9, 20, 32, 48]
colors = [
    ("#242a36", "#191d27", "#282c38"),
    ("#65303f", "#381c2a", "#4a2838"),
    ("#a64155", "#5c2538", "#773142"),
    ("#df5b70", "#8c3048", "#a33b50"),
    ("#ff8994", "#ac3a54", "#ca4d62"),
]

def coords(week, row):
    return 32 + week * 13.1 + row * 9.8, 166 - week * 1.21 + row * 7.2

def point(x, y):
    return f"{x:.1f} {y:.1f}"

def blocks():
    shapes = []
    for i, (height, (top, left, right)) in enumerate(zip(heights, colors)):
        a = point(0, -height)
        b = point(width, -height - rise)
        c = point(width + depth, -height - rise + fall)
        d = point(depth, -height + fall)
        bottom_b = point(width, -rise)
        bottom_c = point(width + depth, -rise + fall)
        bottom_d = point(depth, fall)
        shapes.append(f'<g id="b{i}"><path fill="{left}" d="M{d}L{c} {bottom_c} {bottom_d}Z"/><path fill="{right}" d="M{b}L{c} {bottom_c} {bottom_b}Z"/><path fill="{top}" d="M{a}L{b} {c} {d}Z"/></g>')
    return "".join(shapes)

def web():
    center = (746, 27)
    steps = [i * math.tau / 14 for i in range(14)]
    at = lambda r, t: point(center[0] + r * math.cos(t), center[1] + r * math.sin(t))
    rays = "".join(f'M{point(*center)}L{at(245,t)}' for t in steps)
    rings = "".join(f'M{at(r,0)}' + "".join(f'Q{at(r*.85,t+math.pi/14)} {at(r,t+math.tau/14)}' for t in steps)
                    for r in [29, 49, 75, 109, 150, 197, 243])
    return f'<path d="{rays}{rings}" fill="none" stroke="#6e3a53" stroke-width=".8" opacity=".48"/>'

cells, labels = [], []
for day, (level, count) in daily.items():
    week, row = divmod((day - start).days, 7)
    x, y = coords(week, row)
    label = f"{day.strftime('%b %d, %Y')} · {count:,} {'contribution' if count == 1 else 'contributions'}"
    day_id = day.isoformat()
    markup = (
        f'<a class="day" id="{day_id}" href="#{day_id}" aria-label="{label}">'
        f'<title>{label}</title>'
        f'<use href="#b{level}" x="{x:.1f}" y="{y:.1f}"/>'
        f'<text class="detail" x="23" y="92" fill="#ffb9c5" '
        f'font-family="Arial,sans-serif" font-size="15" font-weight="700">{label}</text>'
        '</a>'
    )
    cells.append((y, markup))
    if day.day == 1 and (last - day).days > 20:
        lx, ly = coords(week, 7.45)
        labels.append(f'<text x="{lx:.1f}" y="{ly+4:.1f}">{month_abbr[day.month]}</text>')

outline = [(0, -.25), (52.9, -.25), (52.9, 7.05), (0, 7.05)]
plane = " ".join(point(*coords(w, r)) for w, r in outline)
legend = "".join(f'<rect x="{704+i*14}" y="246" width="10" height="10" rx="1" fill="{color[0]}"/>'
                 for i, color in enumerate(colors))
spiderlegs = 'M-3-4l-7-6 2-8-5-6 M-4-2l-11-5-4-10 M-4 2l-11 3-5 9 M-3 5l-7 8 2 7'
mark = f'<g transform="translate(748 42) scale(.78)" fill="#f47880" opacity=".92"><g fill="none" stroke="#f47880" stroke-width="1.7" stroke-linecap="round"><path d="{spiderlegs}"/><path d="{spiderlegs}" transform="scale(-1 1)"/></g><path d="M0-10C5-10 4-5 4-4C10 2 5 10 0 13C-5 10-10 2-4-4C-4-5-5-10 0-10Z"/></g>'
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="824" height="275" viewBox="0 0 824 275" role="img" aria-labelledby="title">
<title id="title">Spider-Verse 3D skyline of public GitHub contributions through {last.isoformat()}</title>
<style>
  .day {{ cursor: pointer; }}
  .detail {{ display: none; pointer-events: none; }}
  .day:is(:hover, :focus-visible, :target) .detail {{ display: inline; }}
  .day:is(:hover, :focus-visible, :target) use {{ stroke: #ffb9c5; stroke-width: .65; }}
  svg:has(.day:is(:hover, :focus-visible)) .day:target:not(:hover, :focus-visible) .detail {{ display: none; }}
</style>
<defs>
  <linearGradient id="sky" x1="0" x2="1" y1="0" y2="1" gradientUnits="objectBoundingBox"><stop stop-color="#111620"/><stop offset="1" stop-color="#221823"/></linearGradient>
  <clipPath id="edge"><rect x="1" y="1" width="822" height="273" rx="7"/></clipPath>{blocks()}
</defs>
<rect x=".5" y=".5" width="823" height="274" rx="8" fill="url(#sky)" stroke="#46313d"/>
<g clip-path="url(#edge)" aria-label="Daily contributions">
  {web()}{mark}
  <polygon points="{plane}" fill="#151924" stroke="#3d2a3b" stroke-width="1"/>
  {''.join(markup for _, markup in sorted(cells))}
</g>
<g font-family="Arial,sans-serif" pointer-events="none">
  <path d="M23 22h26v2H23z" fill="#eb6377"/>
  <text x="23" y="48" fill="#f6f0f4" font-size="21" font-weight="700">GitHub contribution skyline</text>
  <text x="23" y="68" fill="#c3b5c4" font-size="11">Hover over a day or select it to see the count</text>
  <g fill="#c3b5c4" font-size="10">{''.join(labels)}</g>
  <text x="23" y="255" fill="#c3b5c4" font-size="11">Public contributions through {last.strftime('%b %d, %Y')}</text>
  <text x="673" y="255" fill="#c3b5c4" font-size="10">Less</text>{legend}
  <text x="778" y="255" fill="#c3b5c4" font-size="10">More</text>
</g>
</svg>
'''
args.output.write_text(svg, encoding="utf-8")
