"""Draw the weekday radar from GitHub contributionCalendar.weeks on stdin."""

import json
import math
import sys
from pathlib import Path


def render(weeks):
    names = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    counts = [0] * 7
    if not weeks or not any(week["contributionDays"] for week in weeks):
        raise ValueError("Missing GitHub contribution calendar")
    for week in weeks:
        for day in week["contributionDays"]:
            # GitHub numbers Sunday as 0. Put Monday at the top of the chart.
            counts[(day["weekday"] - 1) % 7] += day["contributionCount"]

    peak = max(counts)
    heading = "Busiest weekday" if counts.count(peak) == 1 else "Tied for busiest"
    highlight = names[counts.index(peak)] if peak else "No activity"
    summary = ", ".join(f"{name} {count}" for name, count in zip(names, counts))
    limit = max(4, math.ceil(peak / 4) * 4)

    def point(i, radius):
        angle = math.tau * i / 7
        return 340 + radius * math.sin(angle), 137 - radius * math.cos(angle)

    def polygon(radii):
        points = [point(i, r) for i, r in enumerate(radii)]
        return " ".join(f"{x:.1f},{y:.1f}" for x, y in points)

    radius = 89
    svg = [f"""<svg xmlns="http://www.w3.org/2000/svg" width="520" height="264" viewBox="0 0 520 264" role="img">
  <title>Contribution radar</title>
  <desc>GitHub contributions over the past year. {summary}. Scale from 0 to {limit}.</desc>
  <defs>
    <linearGradient id="area" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="#7dcfff" stop-opacity=".6"/>
      <stop offset="1" stop-color="#bb9af7" stop-opacity=".25"/>
    </linearGradient>
  </defs>
  <style>
    text {{font: 14px 'Segoe UI',sans-serif; fill: #a9b1d6}}
    .title {{font-size: 18px; font-weight: 600; fill: #70a5fd}}
    .peak {{font-size: 23px; font-weight: 700; fill: #bb9af7}}
    .value {{font-weight: 600; fill: #38daca}}
  </style>
  <rect width="520" height="264" rx="5" fill="#1a1b27"/>
  <text class="title" x="24" y="39">Contribution radar</text>
  <text x="24" y="61">Past 12 months</text>
  <text x="24" y="149">{heading if peak else "Past year"}</text>
  <text class="peak" x="24" y="179">{highlight}</text>
  <text x="24" y="203">{peak} contribution{"s" if peak != 1 else ""}</text>
  <g stroke="#394260" fill="none">"""]
    for ring in range(1, 5):
        svg.append(f'    <polygon points="{polygon([radius * ring / 4] * 7)}"/>')
    for i in range(7):
        x, y = point(i, radius)
        svg.append(f'    <path d="M340 137 L{x:.1f} {y:.1f}"/>')
    svg.append("  </g>")

    radii = [radius * count / limit for count in counts]
    svg.append(f'  <polygon points="{polygon(radii)}" fill="url(#area)" stroke="#7dcfff" stroke-width="2"/>')
    for i, (name, count) in enumerate(zip(names, counts)):
        x, y = point(i, radii[i])
        color = "#bb9af7" if count == peak else "#7dcfff"
        svg.append(f'  <circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{color}" stroke="#1a1b27"/>')
        x, y = point(i, radius + 17)
        anchor = "middle" if i == 0 else "start" if i <= 3 else "end"
        svg.append(f'  <text x="{x:.1f}" y="{y + 5:.1f}" text-anchor="{anchor}">'
                   f'{name[:3]} <tspan class="value">{count}</tspan></text>')
    return "\n".join([*svg, "</svg>", ""])


if __name__ == "__main__":
    chart = render(json.load(sys.stdin))
    Path("generated/radar.svg").write_text(chart, encoding="utf-8")
