#!/usr/bin/env python3
"""Generate clean frosted-glass dual-theme SVG assets for TargetZero1's profile README.

Produces 4 SVG pairs (8 files total):
  - assets/header-{dark,light}.svg  (borderless editorial hero + avatar + gradient rule)
  - assets/snake-{dark,light}.svg   (transparent 52-week grid + CSS-animated gliding snake)
  - assets/stats-{dark,light}.svg   (frosted-glass GitHub stats + rank ring)
  - assets/langs-{dark,light}.svg   (matching frosted-glass languages + streak footer)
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
        "pane_a": "#161923",
        "pane_b": "#0d1017",
        "sheen_op": 0.08,
        "rim_op": 0.28,
        "border": "#2a303f",
        "divider": "#232938",
        "fg": "#f0f3f8",
        "fg2": "#cbd2de",
        "muted": "#919aab",
        "dim": "#6e7787",
        "pill_bg": "#181c27",
        "pill_border": "#2e3547",
        "glow_a": 0.19,
        "glow_b": 0.13,
        "ring_bg": "#212633",
        "heat": ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"],
        "heat_stroke": "#21262d",
        "snake": "#a855f7",
        "snake_bright": "#d8b4fe",
        "bar": "#4ade80",
        "bar_bg": "#21262d",
        "title": "#f472b6",
        "title2": "#60a5fa",
    },
    "light": {
        "page": "#ffffff",
        "pane_a": "#ffffff",
        "pane_b": "#f4f6fb",
        "sheen_op": 0.72,
        "rim_op": 0.95,
        "border": "#dde3ee",
        "divider": "#e6eaf2",
        "fg": "#0f172a",
        "fg2": "#334155",
        "muted": "#596475",
        "dim": "#7b8696",
        "pill_bg": "#f3f5fa",
        "pill_border": "#d7deea",
        "glow_a": 0.11,
        "glow_b": 0.08,
        "ring_bg": "#e4e8f0",
        "heat": ["#ebedf0", "#9be9a8", "#40c463", "#30a14e", "#216e39"],
        "heat_stroke": "#d8dee4",
        "snake": "#9333ea",
        "snake_bright": "#c084fc",
        "bar": "#22c55e",
        "bar_bg": "#e5e7eb",
        "title": "#db2777",
        "title2": "#2563eb",
    },
}

LANG_COLORS: dict[str, str] = {
    "Rust": "#e09f74",
    "Lua": "#38bdf8",
    "Luau": "#0ea5e9",
    "JavaScript": "#eab308",
    "TypeScript": "#3178c6",
    "PHP": "#818cf8",
    "Python": "#3b82f6",
    "Blade": "#f43f5e",
    "HTML": "#f97316",
    "CSS": "#8b5cf6",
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
    img = Image.open(io.BytesIO(data)).convert("RGBA").resize((152, 152), Image.Resampling.LANCZOS)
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


def glass_defs(uid: str, t: dict[str, Any], g1: str, g2: str, w: int, h: int, rx: int) -> str:
    return (
        f'<clipPath id="cp-{uid}"><rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="{rx}"/></clipPath>'
        f'<linearGradient id="bg-{uid}" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="{t["pane_a"]}"/><stop offset="100%" stop-color="{t["pane_b"]}"/></linearGradient>'
        f'<linearGradient id="sh-{uid}" x1="0" y1="0" x2="0.85" y2="0.85">'
        f'<stop offset="0%" stop-color="#ffffff" stop-opacity="{t["sheen_op"]}"/>'
        f'<stop offset="48%" stop-color="#ffffff" stop-opacity="0"/></linearGradient>'
        f'<linearGradient id="rm-{uid}" x1="0" y1="0" x2="1" y2="0">'
        '<stop offset="0%" stop-color="#ffffff" stop-opacity="0"/>'
        f'<stop offset="50%" stop-color="#ffffff" stop-opacity="{t["rim_op"]}"/>'
        '<stop offset="100%" stop-color="#ffffff" stop-opacity="0"/></linearGradient>'
        f'<radialGradient id="g1-{uid}" cx="0.08" cy="0.1" r="0.58">'
        f'<stop offset="0%" stop-color="{g1}" stop-opacity="{t["glow_a"]}"/>'
        f'<stop offset="100%" stop-color="{g1}" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="g2-{uid}" cx="0.92" cy="0.92" r="0.56">'
        f'<stop offset="0%" stop-color="{g2}" stop-opacity="{t["glow_b"]}"/>'
        f'<stop offset="100%" stop-color="{g2}" stop-opacity="0"/></radialGradient>'
    )


def render_header(avatar_b64: str, mode: str) -> str:
    t = THEMES[mode]
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 142" width="900" height="142" role="img" aria-label="Hi, I am Vijay">
  <defs>
    <clipPath id="hav-{mode}"><rect x="26" y="26" width="80" height="80" rx="22"/></clipPath>
    <linearGradient id="htext-{mode}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#e5484d"/>
      <stop offset="50%" stop-color="#a855f7"/>
      <stop offset="100%" stop-color="#38bdf8"/>
    </linearGradient>
    <linearGradient id="hring-{mode}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#e5484d"/>
      <stop offset="100%" stop-color="#6366f1"/>
    </linearGradient>
    <radialGradient id="ha1-{mode}" cx="0.08" cy="0.45" r="0.42">
      <stop offset="0%" stop-color="#e5484d" stop-opacity="{t["glow_a"]}"/>
      <stop offset="100%" stop-color="#e5484d" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="ha2-{mode}" cx="0.82" cy="0.35" r="0.44">
      <stop offset="0%" stop-color="#6366f1" stop-opacity="{t["glow_b"]}"/>
      <stop offset="100%" stop-color="#6366f1" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="hrule-{mode}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#e5484d" stop-opacity="0"/>
      <stop offset="28%" stop-color="#e5484d" stop-opacity="0.75"/>
      <stop offset="55%" stop-color="#a855f7" stop-opacity="0.75"/>
      <stop offset="82%" stop-color="#38bdf8" stop-opacity="0.75"/>
      <stop offset="100%" stop-color="#38bdf8" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <rect width="900" height="142" fill="url(#ha1-{mode})"/>
  <rect width="900" height="142" fill="url(#ha2-{mode})"/>

  <rect x="22.5" y="22.5" width="87" height="87" rx="25" fill="none" stroke="url(#hring-{mode})" stroke-width="2"/>
  <image href="data:image/png;base64,{avatar_b64}" x="26" y="26" width="80" height="80" clip-path="url(#hav-{mode})" preserveAspectRatio="xMidYMid slice"/>
  <circle cx="99" cy="99" r="7.5" fill="{t["page"]}"/>
  <circle cx="99" cy="99" r="4.2" fill="#10b981"/>

  <text x="132" y="64" font-family="{SANS}" font-size="38" font-weight="800" letter-spacing="-0.9" fill="{t["fg"]}">Hi, I&apos;m <tspan fill="url(#htext-{mode})">Vijay</tspan></text>
  <rect x="376" y="40" width="116" height="26" rx="13" fill="{t["pill_bg"]}" stroke="{t["pill_border"]}" stroke-width="1"/>
  <text x="434" y="56.5" text-anchor="middle" font-family="{MONO}" font-size="11.2" font-weight="600" fill="{t["fg2"]}">@TargetZero1</text>

  <text x="132" y="92" font-family="{SANS}" font-size="14.8" fill="{t["muted"]}">Software &amp; Game Engineer  &#183;  Malang, Indonesia  &#183;  Rust &#183; Roblox &#183; Full-Stack</text>
  <rect x="22" y="130" width="856" height="1.8" rx="1" fill="url(#hrule-{mode})"/>
</svg>
"""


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

    # Pure-CSS gliding snake path across 34 tiles (smooth wave around center active weeks).
    path_coords: list[tuple[int, int]] = []
    for wi in range(14, 48):
        if wi < cols:
            wd = 2 if (wi // 4) % 2 == 0 else 4
            if wi % 4 == 0 and path_coords:
                mid = 3
                path_coords.append((wi, mid))
            path_coords.append((wi, wd))

    # Build CSS @keyframes translation for a 5-segment glowing snake.
    n_seg = 5
    segs: list[str] = []
    for s in range(n_seg):
        color = t["snake_bright"] if s == 0 else t["snake"]
        op = 1.0 - s * 0.16
        delay = f"-{s * 0.18:.2f}s"
        sx = ox + (14 + n_seg - s) * step
        sy = oy + 2 * step
        segs.append(
            f'<rect class="snk-{mode}" x="{sx:.1f}" y="{sy:.1f}" width="{cell:.1f}" height="{cell:.1f}" '
            f'rx="3" fill="{color}" fill-opacity="{op:.2f}" style="animation-delay:{delay};"/>'
        )

    days = [d for w in weeks for d in w["contributionDays"]]
    active = sum(1 for d in days if int(d["contributionCount"]) > 0)
    pct = min(1.0, active / max(1, len(days)))
    bar_w = 880.0 - 2 * ox
    prog_w = max(56.0, bar_w * pct)

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 156" width="880" height="156" role="img" aria-label="Animated contribution snake">
  <style>
    @keyframes glide-{mode} {{
      0% {{ transform: translate(0px, 0px); opacity: 0.95; }}
      20% {{ transform: translate(115px, 0px); opacity: 1; }}
      28% {{ transform: translate(115px, 33px); opacity: 1; }}
      52% {{ transform: translate(264px, 33px); opacity: 1; }}
      60% {{ transform: translate(264px, -16.5px); opacity: 1; }}
      82% {{ transform: translate(412px, -16.5px); opacity: 1; }}
      95% {{ transform: translate(460px, 16.5px); opacity: 0.9; }}
      100% {{ transform: translate(0px, 0px); opacity: 0.95; }}
    }}
    .snk-{mode} {{
      animation: glide-{mode} 9s linear infinite;
    }}
  </style>
  {"".join(rects)}
  {"".join(segs)}
  <rect x="{ox:.1f}" y="138" width="{bar_w:.1f}" height="8" rx="4" fill="{t["bar_bg"]}"/>
  <rect x="{ox:.1f}" y="138" width="{prog_w:.1f}" height="8" rx="4" fill="{t["bar"]}"/>
</svg>
"""


def _stat_icon(kind: str, x: float, y: float, color: str) -> str:
    tr = f'transform="translate({x:.1f},{y:.1f}) scale(0.86)"'
    if kind == "star":
        return (
            f'<path {tr} fill="none" stroke="{color}" stroke-width="1.5" stroke-linejoin="round" '
            'd="M8 1.5l1.95 3.95 4.35.63-3.15 3.07.74 4.35L8 11.45 4.11 13.5l.74-4.35L1.7 6.08l4.35-.63z"/>'
        )
    if kind == "commit":
        return (
            f'<g {tr} fill="none" stroke="{color}" stroke-width="1.5" stroke-linecap="round">'
            '<circle cx="8" cy="8" r="3"/><line x1="1" y1="8" x2="5" y2="8"/><line x1="11" y1="8" x2="15" y2="8"/></g>'
        )
    if kind == "dl":
        return (
            f'<g {tr} fill="none" stroke="{color}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M8 2v8M4.8 7l3.2 3.2L11.2 7M2.5 13.5h11"/></g>'
        )
    if kind == "repo":
        return (
            f'<g {tr} fill="none" stroke="{color}" stroke-width="1.5" stroke-linejoin="round">'
            '<path d="M3 2h8.5A1.5 1.5 0 0 1 13 3.5v10H4.5A1.5 1.5 0 0 1 3 12z"/><path d="M3 11.2h10"/></g>'
        )
    if kind == "bolt":
        return (
            f'<path {tr} fill="none" stroke="{color}" stroke-width="1.5" stroke-linejoin="round" '
            'd="M9.2 1.5L3 9h4.5l-.7 5.5L13 7H8.5z"/>'
        )
    return (
        f'<g {tr} fill="none" stroke="{color}" stroke-width="1.5" stroke-linecap="round">'
        '<circle cx="8" cy="5.5" r="2.6"/><path d="M2.8 13.5c.6-2.8 2.6-4.2 5.2-4.2s4.6 1.4 5.2 4.2"/></g>'
    )


def render_stats(data: dict[str, Any], paperbat_dl: int, mode: str) -> str:
    t = THEMES[mode]
    uid = f"st-{mode}"
    repos = data["repositories"]["nodes"]
    stars = sum(int(r["stargazerCount"]) for r in repos)
    repo_count = int(data["repositories"]["totalCount"])
    followers = int(data["followers"]["totalCount"])
    commits, _, peak, _ = calendar_metrics(data)
    rank = compute_rank(stars, commits, followers)

    rows = [
        ("star", "Total Stars:", f"{stars:,}", "#eab308"),
        ("commit", "Commits (1Y):", f"{commits:,}", "#4ade80"),
        ("dl", "Paperbat Downloads:", fmt_compact(paperbat_dl), "#f472b6"),
        ("repo", "Public Repos:", str(repo_count), "#60a5fa"),
        ("user", "Followers:", str(followers), "#a78bfa"),
        ("bolt", "Peak Day:", f"{peak} commits", "#f97316"),
    ]
    rows_svg = [
        f"{_stat_icon(icon, 24, 62 + i * 24 - 11.5, col)}"
        f'<text x="45" y="{62 + i * 24}" font-family="{SANS}" font-size="12.6" font-weight="600" fill="{t["fg2"]}">{esc(lbl)}</text>'
        f'<text x="256" y="{62 + i * 24}" text-anchor="end" font-family="{MONO}" font-size="12.4" font-weight="700" fill="{t["fg"]}">{esc(val)}</text>'
        for i, (icon, lbl, val, col) in enumerate(rows)
    ]

    r = 40.0
    circ = 2 * 3.14159265 * r
    dash = circ * 0.88
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 436 214" width="436" height="214" role="img" aria-label="Vijay GitHub Stats">
  <defs>
    {glass_defs(uid, t, "#e5484d", "#8b5cf6", 436, 214, 16)}
    <linearGradient id="rk-{mode}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#ec4899"/>
      <stop offset="100%" stop-color="#60a5fa"/>
    </linearGradient>
  </defs>
  <g clip-path="url(#cp-{uid})">
    <rect width="436" height="214" fill="url(#bg-{uid})"/>
    <rect width="436" height="214" fill="url(#g1-{uid})"/>
    <rect width="436" height="214" fill="url(#g2-{uid})"/>
    <rect width="436" height="214" fill="url(#sh-{uid})"/>
    <rect x="0" y="0.75" width="436" height="1.2" fill="url(#rm-{uid})"/>
    <text x="24" y="34" font-family="{SANS}" font-size="15.5" font-weight="700" fill="{t["title"]}">Vijay&apos;s GitHub Stats</text>
    {"".join(rows_svg)}
    <circle cx="352" cy="116" r="{r:.1f}" fill="none" stroke="{t["ring_bg"]}" stroke-width="7.5"/>
    <circle cx="352" cy="116" r="{r:.1f}" fill="none" stroke="url(#rk-{mode})" stroke-width="7.5"
      stroke-linecap="round" stroke-dasharray="{dash:.1f} {circ:.1f}" transform="rotate(-90 352 116)"/>
    <text x="352" y="125" text-anchor="middle" font-family="{SANS}" font-size="26" font-weight="800" fill="{t["fg"]}">{esc(rank)}</text>
    <text x="352" y="176" text-anchor="middle" font-family="{MONO}" font-size="9.2" fill="{t["dim"]}">RANK TIER</text>
  </g>
  <rect x="0.75" y="0.75" width="434.5" height="212.5" rx="16" fill="none" stroke="{t["border"]}" stroke-width="1"/>
</svg>
"""


def render_langs(data: dict[str, Any], mode: str) -> str:
    t = THEMES[mode]
    uid = f"lg-{mode}"
    _, active_days, _, longest_streak = calendar_metrics(data)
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

    bar_x, bar_y, bar_w, bar_h = 24.0, 52.0, 388.0, 8.5
    segs: list[str] = []
    legend: list[str] = []
    cx = bar_x
    for idx, (lang, size) in enumerate(top):
        pct = (size / top_sum) * 100.0
        col = palette.get(lang, "#94a3b8")
        sw = bar_w * (size / top_sum)
        segs.append(f'<rect x="{cx:.1f}" y="{bar_y}" width="{sw:.1f}" height="{bar_h}" fill="{col}"/>')
        cx += sw
        lx = 24 + (idx % 2) * 204
        ly = 88 + (idx // 2) * 25
        legend.append(
            f'<circle cx="{lx + 5}" cy="{ly - 4}" r="4.5" fill="{col}"/>'
            f'<text x="{lx + 16}" y="{ly}" font-family="{SANS}" font-size="12.4" font-weight="600" fill="{t["fg2"]}">{esc(lang)}</text>'
            f'<text x="{lx + 182}" y="{ly}" text-anchor="end" font-family="{MONO}" font-size="11.6" fill="{t["muted"]}">{pct:.1f}%</text>'
        )

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 436 214" width="436" height="214" role="img" aria-label="Most Used Languages">
  <defs>
    {glass_defs(uid, t, "#38bdf8", "#10b981", 436, 214, 16)}
    <clipPath id="lgb-{mode}"><rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="4.25"/></clipPath>
  </defs>
  <g clip-path="url(#cp-{uid})">
    <rect width="436" height="214" fill="url(#bg-{uid})"/>
    <rect width="436" height="214" fill="url(#g1-{uid})"/>
    <rect width="436" height="214" fill="url(#g2-{uid})"/>
    <rect width="436" height="214" fill="url(#sh-{uid})"/>
    <rect x="0" y="0.75" width="436" height="1.2" fill="url(#rm-{uid})"/>
    <text x="24" y="34" font-family="{SANS}" font-size="15.5" font-weight="700" fill="{t["title2"]}">Most Used Languages</text>
    <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="4.25" fill="{t["bar_bg"]}"/>
    <g clip-path="url(#lgb-{mode})">{"".join(segs)}</g>
    {"".join(legend)}
    <line x1="24" y1="162" x2="412" y2="162" stroke="{t["divider"]}" stroke-width="1"/>
    <text x="24" y="180" font-family="{MONO}" font-size="9.0" font-weight="600" fill="{t["dim"]}">ACTIVE DAYS</text>
    <text x="24" y="197" font-family="{SANS}" font-size="14" font-weight="700" fill="{t["fg"]}">{active_days} days</text>
    <text x="166" y="180" font-family="{MONO}" font-size="9.0" font-weight="600" fill="{t["dim"]}">LONGEST STREAK</text>
    <text x="166" y="197" font-family="{SANS}" font-size="14" font-weight="700" fill="{t["fg"]}">{longest_streak} days</text>
    <text x="318" y="180" font-family="{MONO}" font-size="9.0" font-weight="600" fill="{t["dim"]}">TOP REPO</text>
    <text x="318" y="197" font-family="{SANS}" font-size="14" font-weight="700" fill="#e5484d">paperbat</text>
  </g>
  <rect x="0.75" y="0.75" width="434.5" height="212.5" rx="16" fill="none" stroke="{t["border"]}" stroke-width="1"/>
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
        snk = load(f"snake-{mode}.svg", 900)
        st = load(f"stats-{mode}.svg", 442)
        lg = load(f"langs-{mode}.svg", 442)
        total_h = hdr.height + snk.height + st.height + 92
        canvas = Image.new("RGBA", (940, total_h), bg)
        y = 20
        canvas.alpha_composite(hdr, (20, y))
        y += hdr.height + 24
        canvas.alpha_composite(snk, (20, y))
        y += snk.height + 24
        canvas.alpha_composite(st, (20, y))
        canvas.alpha_composite(lg, (478, y))
        out = out_dir / f"preview-v3-{mode}.png"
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
        write_svg(f"header-{mode}.svg", render_header(avatar_b64, mode))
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
