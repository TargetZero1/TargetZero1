#!/usr/bin/env python3
"""Generate simple dark/light SVG assets for TargetZero1's profile README.

Produces 3 dual-theme SVG pairs (6 files total):
  - assets/snake-{dark,light}.svg  (transparent contribution grid + animated snake)
  - assets/stats-{dark,light}.svg  (GitHub stats card with rank ring)
  - assets/langs-{dark,light}.svg  (top languages companion card)
"""

from __future__ import annotations

import argparse
import html
import io
import json
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

SANS = "'Segoe UI', 'Inter', system-ui, -apple-system, sans-serif"
MONO = "'Consolas', 'JetBrains Mono', 'SFMono-Regular', monospace"

THEMES: dict[str, dict[str, Any]] = {
    "dark": {
        "page": "#0d1117",
        "card": "#0d1117",
        "border": "#30363d",
        "title": "#ec4899",
        "title2": "#60a5fa",
        "fg": "#e6edf3",
        "muted": "#8b949e",
        "ring_bg": "#21262d",
        "heat": ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"],
        "heat_stroke": "#21262d",
        "snake_head": "#a855f7",
        "snake_tail": "#7e22ce",
        "bar": "#4ade80",
        "bar_bg": "#21262d",
    },
    "light": {
        "page": "#ffffff",
        "card": "#ffffff",
        "border": "#d0d7de",
        "title": "#db2777",
        "title2": "#2563eb",
        "fg": "#1f2328",
        "muted": "#59636e",
        "ring_bg": "#e5e7eb",
        "heat": ["#ebedf0", "#9be9a8", "#40c463", "#30a14e", "#216e39"],
        "heat_stroke": "#d8dee4",
        "snake_head": "#9333ea",
        "snake_tail": "#c084fc",
        "bar": "#22c55e",
        "bar_bg": "#e5e7eb",
    },
}

LANG_COLORS: dict[str, str] = {
    "Rust": "#dea584",
    "Lua": "#38bdf8",
    "Luau": "#0ea5e9",
    "JavaScript": "#eab308",
    "TypeScript": "#3178c6",
    "PHP": "#818cf8",
    "Python": "#3572a5",
    "Blade": "#f43f5e",
    "HTML": "#e34c26",
    "CSS": "#8b5cf6",
    "Shell": "#22c55e",
    "PowerShell": "#012456",
    "PLpgSQL": "#336790",
    "Kotlin": "#a855f7",
    "Java": "#b07219",
}


def esc(text: str) -> str:
    return html.escape(str(text), quote=False)


def fmt_compact(value: int) -> str:
    if value >= 1_000_000:
        return f"{value / 1_000_000:.1f}M"
    if value >= 10_000:
        return f"{value / 1_000:.1f}k"
    if value >= 1_000:
        return f"{value / 1_000:.2f}k".rstrip("0").rstrip(".")
    return str(value)


def fetch_github_data() -> dict[str, Any]:
    query = (
        'query { user(login: "TargetZero1") { '
        "name login followers { totalCount } "
        "repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) { "
        "totalCount nodes { name stargazerCount forkCount "
        "languages(first: 10, orderBy: {field: SIZE, direction: DESC}) { "
        "edges { size node { name } } } } } "
        "contributionsCollection { contributionCalendar { "
        "totalContributions weeks { contributionDays { date contributionCount contributionLevel weekday } } "
        "} } } }"
    )
    raw = subprocess.check_output(
        ["gh", "api", "graphql", "-f", f"query={query}"],
        text=True,
        encoding="utf-8",
    )
    return json.loads(raw)["data"]["user"]


def fetch_paperbat_downloads() -> int:
    raw = subprocess.check_output(
        ["gh", "api", "repos/TargetZero1/paperbat/releases?per_page=100"],
        text=True,
        encoding="utf-8",
    )
    return sum(
        int(asset.get("download_count", 0))
        for rel in json.loads(raw)
        for asset in rel.get("assets", [])
    )


def compute_rank(stars: int, commits: int, followers: int) -> str:
    score = stars * 0.6 + commits * 0.12 + followers * 2.0
    if score >= 800:
        return "S+"
    if score >= 400:
        return "S"
    if score >= 180:
        return "A+"
    if score >= 90:
        return "A"
    return "B+"


def render_snake(data: dict[str, Any], mode: str) -> str:
    t = THEMES[mode]
    level_map = {
        "NONE": 0,
        "FIRST_QUARTILE": 1,
        "SECOND_QUARTILE": 2,
        "THIRD_QUARTILE": 3,
        "FOURTH_QUARTILE": 4,
    }
    weeks = data["contributionsCollection"]["contributionCalendar"]["weeks"]
    cols = len(weeks)
    cell = 12.2
    step = 16.5
    ox = (880.0 - (cols * step - (step - cell))) / 2.0
    oy = 12.0

    rects: list[str] = []
    for wi, week in enumerate(weeks):
        x = ox + wi * step
        for day in week["contributionDays"]:
            wd = int(day["weekday"])
            y = oy + wd * step
            lv = level_map.get(day["contributionLevel"], 0)
            rects.append(
                f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell:.1f}" height="{cell:.1f}" '
                f'rx="2.6" fill="{t["heat"][lv]}" stroke="{t["heat_stroke"]}" stroke-width="0.45"/>'
            )

    # Classic purple snake winding cleanly through the active center-right region.
    snake_pts = [
        (24, 1),
        (24, 2),
        (24, 3),
        (25, 3),
        (26, 3),
        (26, 2),
    ]
    snake_svg: list[str] = []
    for idx, (wi, wd) in enumerate(snake_pts):
        if wi < cols:
            x = ox + wi * step
            y = oy + wd * step
            col = t["snake_head"] if idx == len(snake_pts) - 1 else t["snake_tail"]
            op = 0.55 + idx * 0.09
            snake_svg.append(
                f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell:.1f}" height="{cell:.1f}" '
                f'rx="2.6" fill="{col}" fill-opacity="{op:.2f}"/>'
            )

    # Green progress bar underneath, matching the classic contribution snake look.
    days = [d for w in weeks for d in w["contributionDays"]]
    active = sum(1 for d in days if int(d["contributionCount"]) > 0)
    pct = min(1.0, active / max(1, len(days)))
    bar_w = 880.0 - 2 * ox
    prog_w = max(48.0, bar_w * pct)

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 152" width="880" height="152" role="img" aria-label="Contribution snake graph">
  {"".join(rects)}
  {"".join(snake_svg)}
  <rect x="{ox:.1f}" y="136" width="{bar_w:.1f}" height="8" rx="4" fill="{t["bar_bg"]}"/>
  <rect x="{ox:.1f}" y="136" width="{prog_w:.1f}" height="8" rx="4" fill="{t["bar"]}"/>
</svg>
"""


def _stat_icon(kind: str, x: float, y: float, color: str) -> str:
    t = f'transform="translate({x:.1f},{y:.1f}) scale(0.86)"'
    if kind == "star":
        return (
            f'<path {t} fill="none" stroke="{color}" stroke-width="1.5" stroke-linejoin="round" '
            'd="M8 1.5l1.95 3.95 4.35.63-3.15 3.07.74 4.35L8 11.45 4.11 13.5l.74-4.35L1.7 6.08l4.35-.63z"/>'
        )
    if kind == "commit":
        return (
            f'<g {t} fill="none" stroke="{color}" stroke-width="1.5" stroke-linecap="round">'
            '<circle cx="8" cy="8" r="3"/><line x1="1" y1="8" x2="5" y2="8"/><line x1="11" y1="8" x2="15" y2="8"/></g>'
        )
    if kind == "dl":
        return (
            f'<g {t} fill="none" stroke="{color}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M8 2v8M4.8 7l3.2 3.2L11.2 7M2.5 13.5h11"/></g>'
        )
    if kind == "repo":
        return (
            f'<g {t} fill="none" stroke="{color}" stroke-width="1.5" stroke-linejoin="round">'
            '<path d="M3 2h8.5A1.5 1.5 0 0 1 13 3.5v10H4.5A1.5 1.5 0 0 1 3 12z"/><path d="M3 11.2h10"/></g>'
        )
    return (
        f'<g {t} fill="none" stroke="{color}" stroke-width="1.5" stroke-linecap="round">'
        '<circle cx="8" cy="5.5" r="2.6"/><path d="M2.8 13.5c.6-2.8 2.6-4.2 5.2-4.2s4.6 1.4 5.2 4.2"/></g>'
    )


def render_stats(data: dict[str, Any], paperbat_dl: int, mode: str) -> str:
    t = THEMES[mode]
    repos = data["repositories"]["nodes"]
    stars = sum(int(r["stargazerCount"]) for r in repos)
    repo_count = int(data["repositories"]["totalCount"])
    followers = int(data["followers"]["totalCount"])
    commits = int(data["contributionsCollection"]["contributionCalendar"]["totalContributions"])
    rank = compute_rank(stars, commits, followers)

    rows = [
        ("star", "Total Stars:", f"{stars:,}", "#eab308"),
        ("commit", "Commits (1Y):", f"{commits:,}", "#4ade80"),
        ("dl", "Paperbat Downloads:", fmt_compact(paperbat_dl), "#f472b6"),
        ("repo", "Public Repos:", str(repo_count), "#60a5fa"),
        ("user", "Followers:", str(followers), "#a78bfa"),
    ]
    rows_svg: list[str] = []
    for idx, (icon, label, val, col) in enumerate(rows):
        y = 66 + idx * 25
        rows_svg.append(
            f"{_stat_icon(icon, 24, y - 11.5, col)}"
            f'<text x="46" y="{y}" font-family="{SANS}" font-size="13" font-weight="600" fill="{t["fg"]}">{esc(label)}</text>'
            f'<text x="242" y="{y}" text-anchor="end" font-family="{MONO}" font-size="13" font-weight="700" fill="{t["fg"]}">{esc(val)}</text>'
        )

    # Circular rank ring on the right (stroke-dasharray for ~88% arc).
    r = 39.0
    circ = 2 * 3.14159265 * r
    dash = circ * 0.86
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 432 195" width="432" height="195" role="img" aria-label="TargetZero1 GitHub Stats">
  <defs>
    <linearGradient id="rk-{mode}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#ec4899"/>
      <stop offset="100%" stop-color="#60a5fa"/>
    </linearGradient>
  </defs>
  <rect x="0.75" y="0.75" width="430.5" height="193.5" rx="12" fill="{t["card"]}" stroke="{t["border"]}" stroke-width="1"/>
  <text x="24" y="36" font-family="{SANS}" font-size="16" font-weight="700" fill="{t["title"]}">Vijay&apos;s GitHub Stats</text>
  {"".join(rows_svg)}
  <circle cx="348" cy="112" r="{r:.1f}" fill="none" stroke="{t["ring_bg"]}" stroke-width="7.5"/>
  <circle cx="348" cy="112" r="{r:.1f}" fill="none" stroke="url(#rk-{mode})" stroke-width="7.5"
    stroke-linecap="round" stroke-dasharray="{dash:.1f} {circ:.1f}" transform="rotate(-90 348 112)"/>
  <text x="348" y="121" text-anchor="middle" font-family="{SANS}" font-size="26" font-weight="800" fill="{t["fg"]}">{esc(rank)}</text>
</svg>
"""


def render_langs(data: dict[str, Any], mode: str) -> str:
    t = THEMES[mode]
    totals: dict[str, int] = {}
    for repo in data["repositories"]["nodes"]:
        for edge in ((repo.get("languages") or {}).get("edges")) or []:
            name = edge["node"]["name"]
            if name in ("JavaScript", "TypeScript"):
                key = "JS / TS"
            elif name in ("Lua", "Luau"):
                key = "Lua / Luau"
            else:
                key = name
            totals[key] = totals.get(key, 0) + int(edge["size"])
    top = sorted(totals.items(), key=lambda kv: kv[1], reverse=True)[:6]
    top_sum = sum(v for _, v in top) or 1
    palette = {
        "JS / TS": "#eab308",
        "Lua / Luau": "#38bdf8",
        "Rust": LANG_COLORS["Rust"],
        "PHP": LANG_COLORS["PHP"],
        "Python": LANG_COLORS["Python"],
        "Blade": LANG_COLORS["Blade"],
        "HTML": LANG_COLORS["HTML"],
        "CSS": LANG_COLORS["CSS"],
    }

    bar_x, bar_y, bar_w, bar_h = 24.0, 56.0, 384.0, 9.0
    segs: list[str] = []
    legend: list[str] = []
    cx = bar_x
    for idx, (lang, size) in enumerate(top):
        pct = (size / top_sum) * 100.0
        col = palette.get(lang, "#94a3b8")
        sw = bar_w * (size / top_sum)
        segs.append(f'<rect x="{cx:.1f}" y="{bar_y}" width="{sw:.1f}" height="{bar_h}" fill="{col}"/>')
        cx += sw
        col_idx = idx % 2
        row_idx = idx // 2
        lx = 24 + col_idx * 204
        ly = 98 + row_idx * 30
        legend.append(
            f'<circle cx="{lx + 5}" cy="{ly - 4}" r="4.8" fill="{col}"/>'
            f'<text x="{lx + 16}" y="{ly}" font-family="{SANS}" font-size="12.8" font-weight="600" fill="{t["fg"]}">{esc(lang)}</text>'
            f'<text x="{lx + 178}" y="{ly}" text-anchor="end" font-family="{MONO}" font-size="12" fill="{t["muted"]}">{pct:.1f}%</text>'
        )

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 432 195" width="432" height="195" role="img" aria-label="Most Used Languages">
  <defs>
    <clipPath id="lgbar-{mode}"><rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="4.5"/></clipPath>
  </defs>
  <rect x="0.75" y="0.75" width="430.5" height="193.5" rx="12" fill="{t["card"]}" stroke="{t["border"]}" stroke-width="1"/>
  <text x="24" y="36" font-family="{SANS}" font-size="16" font-weight="700" fill="{t["title2"]}">Most Used Languages</text>
  <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="4.5" fill="{t["bar_bg"]}"/>
  <g clip-path="url(#lgbar-{mode})">{"".join(segs)}</g>
  {"".join(legend)}
</svg>
"""


def write_svg(name: str, text: str) -> None:
    ET.fromstring(text.encode("utf-8"))
    (ASSETS / name).write_text(text, encoding="utf-8")


def render_previews(out_dir: Path) -> None:
    import resvg_py
    from PIL import Image

    for mode in ("dark", "light"):
        bg = THEMES[mode]["page"]
        snake = Image.open(
            io.BytesIO(resvg_py.svg_to_bytes((ASSETS / f"snake-{mode}.svg").read_text("utf-8"), width=880))
        ).convert("RGBA")
        stats = Image.open(
            io.BytesIO(resvg_py.svg_to_bytes((ASSETS / f"stats-{mode}.svg").read_text("utf-8"), width=432))
        ).convert("RGBA")
        langs = Image.open(
            io.BytesIO(resvg_py.svg_to_bytes((ASSETS / f"langs-{mode}.svg").read_text("utf-8"), width=432))
        ).convert("RGBA")
        canvas = Image.new("RGBA", (920, snake.height + stats.height + 64), bg)
        canvas.alpha_composite(snake, (20, 20))
        canvas.alpha_composite(stats, (20, snake.height + 44))
        canvas.alpha_composite(langs, (468, snake.height + 44))
        out = out_dir / f"preview-simple-{mode}.png"
        canvas.convert("RGB").save(out)
        print(f"rendered {out}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--preview-dir", default=None)
    args = parser.parse_args()

    ASSETS.mkdir(parents=True, exist_ok=True)
    # Remove any old SVGs, leaving non-SVG files like facebook-green.png.png untouched.
    for old in ASSETS.glob("*.svg"):
        old.unlink()

    data = fetch_github_data()
    paperbat_dl = fetch_paperbat_downloads()

    for mode in ("dark", "light"):
        write_svg(f"snake-{mode}.svg", render_snake(data, mode))
        write_svg(f"stats-{mode}.svg", render_stats(data, paperbat_dl, mode))
        write_svg(f"langs-{mode}.svg", render_langs(data, mode))

    print(f"generated {len(list(ASSETS.glob('*.svg')))} SVGs in {ASSETS}")
    if args.preview_dir:
        out = Path(args.preview_dir)
        out.mkdir(parents=True, exist_ok=True)
        render_previews(out)


if __name__ == "__main__":
    main()
