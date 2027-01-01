#!/usr/bin/env python3
"""Generate minimal monochrome dual-theme SVG assets for TargetZero1.

Produces 4 SVG pairs (8 files total):
  - assets/header-{dark,light}.svg    (borderless monochrome editorial header)
  - assets/activity-{dark,light}.svg  (clean native 52-week contribution heatmap)
  - assets/stats-{dark,light}.svg     (monochrome stats card with arc rank)
  - assets/langs-{dark,light}.svg     (matching monochrome languages card)
"""

from __future__ import annotations

import argparse
import base64
import html
import io
import json
import subprocess
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

SANS = "'Inter', 'Segoe UI', system-ui, -apple-system, sans-serif"
MONO = "'JetBrains Mono', 'Cascadia Code', 'Consolas', 'SFMono-Regular', monospace"

THEMES: dict[str, dict[str, Any]] = {
    "dark": {
        "page": "#0d1117",
        "card": "#11141a",
        "border": "#21262d",
        "divider": "#21262d",
        "fg": "#f0f3f6",
        "fg2": "#c9d1d9",
        "muted": "#8b949e",
        "dim": "#656d76",
        "ring_bg": "#21262d",
        "ring_fg": "#f0f3f6",
        "bar_bg": "#21262d",
        "mono_ramp": ["#f0f3f6", "#c9d1d9", "#8b949e", "#6e7681", "#484f58", "#30363d"],
        "heat": ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"],
        "heat_stroke": "#21262d",
    },
    "light": {
        "page": "#ffffff",
        "card": "#f6f8fa",
        "border": "#d0d7de",
        "divider": "#d8dee4",
        "fg": "#1f2328",
        "fg2": "#424a53",
        "muted": "#59636e",
        "dim": "#6e7781",
        "ring_bg": "#d8dee4",
        "ring_fg": "#1f2328",
        "bar_bg": "#d8dee4",
        "mono_ramp": ["#1f2328", "#424a53", "#656d76", "#8c959f", "#afb8c1", "#d0d7de"],
        "heat": ["#ebedf0", "#9be9a8", "#40c463", "#30a14e", "#216e39"],
        "heat_stroke": "#d8dee4",
    },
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
        "name login avatarUrl followers { totalCount } "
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


def fetch_avatar_b64(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    data = urllib.request.urlopen(req, timeout=20).read()
    img = Image.open(io.BytesIO(data)).convert("RGBA").resize((140, 140), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return base64.b64encode(buf.getvalue()).decode("ascii")


def calendar_metrics(data: dict[str, Any]) -> tuple[int, int, int, int]:
    cal = data["contributionsCollection"]["contributionCalendar"]
    total = int(cal["totalContributions"])
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    active = sum(1 for d in days if int(d["contributionCount"]) > 0)
    peak = max((int(d["contributionCount"]) for d in days), default=0)
    longest = 0
    cur = 0
    for d in days:
        if int(d["contributionCount"]) > 0:
            cur += 1
            longest = max(longest, cur)
        else:
            cur = 0
    return total, active, peak, longest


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


def render_header(data: dict[str, Any], avatar_b64: str, paperbat_dl: int, mode: str) -> str:
    t = THEMES[mode]
    repos = data["repositories"]["nodes"]
    stars = sum(int(r["stargazerCount"]) for r in repos)
    repo_count = int(data["repositories"]["totalCount"])
    summary = f"{stars:,} stars  &#183;  {fmt_compact(paperbat_dl)} downloads  &#183;  {repo_count} repos"
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 104" width="900" height="104" role="img" aria-label="Vijaypal Singh Brara">
  <defs>
    <clipPath id="av-{mode}"><rect x="0" y="10" width="70" height="70" rx="14"/></clipPath>
  </defs>
  <rect x="0" y="10" width="70" height="70" rx="14" fill="{t["card"]}"/>
  <image href="data:image/png;base64,{avatar_b64}" x="0" y="10" width="70" height="70" clip-path="url(#av-{mode})" preserveAspectRatio="xMidYMid slice"/>
  <rect x="0.5" y="10.5" width="69" height="69" rx="14" fill="none" stroke="{t["border"]}" stroke-width="1"/>

  <text x="88" y="42" font-family="{SANS}" font-size="25" font-weight="700" letter-spacing="-0.5" fill="{t["fg"]}">Vijaypal Singh Brara</text>
  <text x="342" y="41" font-family="{MONO}" font-size="12.5" fill="{t["muted"]}">@TargetZero1</text>
  <text x="88" y="66" font-family="{SANS}" font-size="13.5" fill="{t["muted"]}">Software &amp; Game Engineer  &#183;  Malang, Indonesia</text>

  <text x="900" y="55" text-anchor="end" font-family="{MONO}" font-size="11.2" fill="{t["muted"]}">{summary}</text>
  <line x1="0" y1="98" x2="900" y2="98" stroke="{t["divider"]}" stroke-width="1"/>
</svg>
"""


def render_activity(data: dict[str, Any], mode: str) -> str:
    t = THEMES[mode]
    level_map = {
        "NONE": 0,
        "FIRST_QUARTILE": 1,
        "SECOND_QUARTILE": 2,
        "THIRD_QUARTILE": 3,
        "FOURTH_QUARTILE": 4,
    }
    weeks = data["contributionsCollection"]["contributionCalendar"]["weeks"]
    total, active_days, peak, longest = calendar_metrics(data)
    cols = len(weeks)
    cell = 11.4
    step = (852.0 - cell) / max(1, cols - 1)
    ox = 24.0
    oy = 46.0

    rects: list[str] = []
    for wi, week in enumerate(weeks):
        x = ox + wi * step
        for day in week["contributionDays"]:
            wd = int(day["weekday"])
            y = oy + wd * 13.5
            lv = level_map.get(day["contributionLevel"], 0)
            rects.append(
                f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell:.1f}" height="10.8" '
                f'rx="2.2" fill="{t["heat"][lv]}" stroke="{t["heat_stroke"]}" stroke-width="0.35"/>'
            )

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 156" width="900" height="156" role="img" aria-label="Contribution Activity">
  <rect x="0.5" y="0.5" width="899" height="155" rx="8" fill="{t["card"]}" stroke="{t["border"]}" stroke-width="1"/>
  <text x="24" y="29" font-family="{SANS}" font-size="13" font-weight="600" fill="{t["fg"]}">Contribution Activity</text>
  <text x="876" y="29" text-anchor="end" font-family="{MONO}" font-size="10.5" fill="{t["muted"]}">{total:,} contributions  &#183;  {active_days} active days  &#183;  {longest}d longest streak  &#183;  {peak} peak/day</text>
  {"".join(rects)}
</svg>
"""


def _mono_icon(kind: str, x: float, y: float, color: str) -> str:
    tr = f'transform="translate({x:.1f},{y:.1f}) scale(0.82)"'
    if kind == "star":
        return (
            f'<path {tr} fill="none" stroke="{color}" stroke-width="1.4" stroke-linejoin="round" '
            'd="M8 1.5l1.95 3.95 4.35.63-3.15 3.07.74 4.35L8 11.45 4.11 13.5l.74-4.35L1.7 6.08l4.35-.63z"/>'
        )
    if kind == "commit":
        return (
            f'<g {tr} fill="none" stroke="{color}" stroke-width="1.4" stroke-linecap="round">'
            '<circle cx="8" cy="8" r="2.8"/><line x1="1" y1="8" x2="5.2" y2="8"/><line x1="10.8" y1="8" x2="15" y2="8"/></g>'
        )
    if kind == "dl":
        return (
            f'<g {tr} fill="none" stroke="{color}" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M8 2v8M4.8 7l3.2 3.2L11.2 7M2.5 13.5h11"/></g>'
        )
    if kind == "repo":
        return (
            f'<g {tr} fill="none" stroke="{color}" stroke-width="1.4" stroke-linejoin="round">'
            '<path d="M3 2h8.5A1.5 1.5 0 0 1 13 3.5v10H4.5A1.5 1.5 0 0 1 3 12z"/><path d="M3 11.2h10"/></g>'
        )
    return (
        f'<g {tr} fill="none" stroke="{color}" stroke-width="1.4" stroke-linecap="round">'
        '<circle cx="8" cy="5.5" r="2.5"/><path d="M2.8 13.5c.6-2.8 2.6-4.2 5.2-4.2s4.6 1.4 5.2 4.2"/></g>'
    )


def render_stats(data: dict[str, Any], paperbat_dl: int, mode: str) -> str:
    t = THEMES[mode]
    repos = data["repositories"]["nodes"]
    stars = sum(int(r["stargazerCount"]) for r in repos)
    repo_count = int(data["repositories"]["totalCount"])
    followers = int(data["followers"]["totalCount"])
    commits, _, _, _ = calendar_metrics(data)
    rank = compute_rank(stars, commits, followers)

    rows = [
        ("star", "Total Stars", f"{stars:,}"),
        ("commit", "Commits (1Y)", f"{commits:,}"),
        ("dl", "Paperbat Downloads", fmt_compact(paperbat_dl)),
        ("repo", "Public Repos", str(repo_count)),
        ("user", "Followers", str(followers)),
    ]
    rows_svg = [
        f'{_mono_icon(icon, 24, 65 + i * 25 - 11, t["muted"])}'
        f'<text x="44" y="{65 + i * 25}" font-family="{SANS}" font-size="12.6" fill="{t["fg2"]}">{esc(lbl)}</text>'
        f'<text x="260" y="{65 + i * 25}" text-anchor="end" font-family="{MONO}" font-size="12.6" font-weight="600" fill="{t["fg"]}">{esc(val)}</text>'
        for i, (icon, lbl, val) in enumerate(rows)
    ]

    r = 38.0
    circ = 2 * 3.14159265 * r
    dash = circ * 0.88
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 440 192" width="440" height="192" role="img" aria-label="GitHub Stats">
  <rect x="0.5" y="0.5" width="439" height="191" rx="8" fill="{t["card"]}" stroke="{t["border"]}" stroke-width="1"/>
  <text x="24" y="32" font-family="{SANS}" font-size="13.5" font-weight="600" fill="{t["fg"]}">GitHub Stats</text>
  {"".join(rows_svg)}
  <circle cx="356" cy="108" r="{r:.1f}" fill="none" stroke="{t["ring_bg"]}" stroke-width="6.5"/>
  <circle cx="356" cy="108" r="{r:.1f}" fill="none" stroke="{t["ring_fg"]}" stroke-width="6.5"
    stroke-linecap="round" stroke-dasharray="{dash:.1f} {circ:.1f}" transform="rotate(-90 356 108)"/>
  <text x="356" y="116" text-anchor="middle" font-family="{SANS}" font-size="24" font-weight="700" fill="{t["fg"]}">{esc(rank)}</text>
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
    ramp = t["mono_ramp"]

    bar_x, bar_y, bar_w, bar_h = 24.0, 52.0, 392.0, 8.0
    segs: list[str] = []
    legend: list[str] = []
    cx = bar_x
    for idx, (lang, size) in enumerate(top):
        pct = (size / top_sum) * 100.0
        col = ramp[idx % len(ramp)]
        sw = bar_w * (size / top_sum)
        segs.append(f'<rect x="{cx:.1f}" y="{bar_y}" width="{sw:.1f}" height="{bar_h}" fill="{col}"/>')
        cx += sw
        lx = 24 + (idx % 2) * 206
        ly = 95 + (idx // 2) * 30
        legend.append(
            f'<circle cx="{lx + 4}" cy="{ly - 4}" r="4" fill="{col}"/>'
            f'<text x="{lx + 15}" y="{ly}" font-family="{SANS}" font-size="12.5" fill="{t["fg2"]}">{esc(lang)}</text>'
            f'<text x="{lx + 186}" y="{ly}" text-anchor="end" font-family="{MONO}" font-size="12" fill="{t["muted"]}">{pct:.1f}%</text>'
        )

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 440 192" width="440" height="192" role="img" aria-label="Most Used Languages">
  <defs>
    <clipPath id="lgb-{mode}"><rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="4"/></clipPath>
  </defs>
  <rect x="0.5" y="0.5" width="439" height="191" rx="8" fill="{t["card"]}" stroke="{t["border"]}" stroke-width="1"/>
  <text x="24" y="32" font-family="{SANS}" font-size="13.5" font-weight="600" fill="{t["fg"]}">Most Used Languages</text>
  <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="4" fill="{t["bar_bg"]}"/>
  <g clip-path="url(#lgb-{mode})">{"".join(segs)}</g>
  {"".join(legend)}
</svg>
"""


def write_svg(name: str, text: str) -> None:
    ET.fromstring(text.encode("utf-8"))
    (ASSETS / name).write_text(text, encoding="utf-8")


def render_previews(out_dir: Path) -> None:
    import resvg_py

    for mode in ("dark", "light"):
        bg = THEMES[mode]["page"]

        def load(name: str, w: int) -> Image.Image:
            png = resvg_py.svg_to_bytes((ASSETS / name).read_text("utf-8"), width=w)
            return Image.open(io.BytesIO(png)).convert("RGBA")

        hdr = load(f"header-{mode}.svg", 900)
        act = load(f"activity-{mode}.svg", 900)
        st = load(f"stats-{mode}.svg", 442)
        lg = load(f"langs-{mode}.svg", 442)
        canvas = Image.new("RGBA", (940, hdr.height + act.height + st.height + 84), bg)
        y = 20
        canvas.alpha_composite(hdr, (20, y))
        y += hdr.height + 22
        canvas.alpha_composite(act, (20, y))
        y += act.height + 22
        canvas.alpha_composite(st, (20, y))
        canvas.alpha_composite(lg, (478, y))
        out = out_dir / f"preview-minimal-{mode}.png"
        canvas.convert("RGB").save(out)
        print(f"rendered {out} ({canvas.width}x{canvas.height})")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--preview-dir", default=None)
    args = parser.parse_args()

    ASSETS.mkdir(parents=True, exist_ok=True)
    for old in ASSETS.glob("*.svg"):
        old.unlink()

    data = fetch_github_data()
    paperbat_dl = fetch_paperbat_downloads()
    avatar_b64 = fetch_avatar_b64(data["avatarUrl"])

    for mode in ("dark", "light"):
        write_svg(f"header-{mode}.svg", render_header(data, avatar_b64, paperbat_dl, mode))
        write_svg(f"activity-{mode}.svg", render_activity(data, mode))
        write_svg(f"stats-{mode}.svg", render_stats(data, paperbat_dl, mode))
        write_svg(f"langs-{mode}.svg", render_langs(data, mode))

    print(f"generated {len(list(ASSETS.glob('*.svg')))} SVGs in {ASSETS}")
    if args.preview_dir:
        out = Path(args.preview_dir)
        out.mkdir(parents=True, exist_ok=True)
        render_previews(out)


if __name__ == "__main__":
    main()
