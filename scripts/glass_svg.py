"""Pure monochrome Apple macOS / iOS frosted glass SVG renderers."""

from __future__ import annotations

import html
import textwrap
import xml.etree.ElementTree as ET
from typing import Any

SANS = "'SF Pro Display', 'Inter', 'Segoe UI', system-ui, -apple-system, sans-serif"
MONO = "'SF Mono', 'JetBrains Mono', 'Cascadia Code', 'Consolas', monospace"

THEMES: dict[str, dict[str, Any]] = {
    "dark": {
        "page": "#0d1117",
        "pane_a": "#2c313d",
        "pane_m": "#1b1f28",
        "pane_b": "#12141a",
        "sheen_a": 0.21,
        "sheen_m": 0.07,
        "sheen_b": 0.0,
        "ambient": 0.18,
        "rim": 0.52,
        "brd_a": "rgba(255,255,255,0.44)",
        "brd_m": "rgba(203,210,224,0.18)",
        "brd_b": "rgba(255,255,255,0.22)",
        "border": "#3c4252",
        "divider": "#323744",
        "fg": "#ffffff",
        "fg2": "#e4e7ee",
        "muted": "#b2b9c7",
        "dim": "#858d9d",
        "tile_fill": "#ffffff",
        "tile_fill_op": 0.12,
        "tile_stroke": "#ffffff",
        "tile_stroke_op": 0.28,
        "glyph": "#ffffff",
        "btn_bg": "#323744",
        "btn_border": "#525a6c",
        "win_bg": "#181b23",
        "win_bar": "#262b36",
        "win_dot": "#7c8496",
        "win_page": "#f8fafc",
        "win_ink": "#1e222b",
        "win_line": "#cbd5e1",
        "bar_bg": "#2b303c",
        "ramp": ["#ffffff", "#d8dde7", "#aeb5c4", "#7e8698", "#555d6e"],
        "heat": ["#232732", "#3f4656", "#697287", "#a5aec0", "#f4f6fa"],
        "heat_stroke": "#2f3542",
    },
    "light": {
        "page": "#ffffff",
        "pane_a": "#ffffff",
        "pane_m": "#f4f6fa",
        "pane_b": "#e2e6ef",
        "sheen_a": 0.88,
        "sheen_m": 0.32,
        "sheen_b": 0.0,
        "ambient": 0.025,
        "rim": 0.98,
        "brd_a": "rgba(255,255,255,0.95)",
        "brd_m": "rgba(205,211,223,0.9)",
        "brd_b": "rgba(180,188,204,0.85)",
        "border": "#cdd3df",
        "divider": "#d6dce6",
        "fg": "#0f1117",
        "fg2": "#343945",
        "muted": "#525866",
        "dim": "#6d7483",
        "tile_fill": "#ffffff",
        "tile_fill_op": 0.72,
        "tile_stroke": "#c4cad7",
        "tile_stroke_op": 0.85,
        "glyph": "#1f232b",
        "btn_bg": "#ffffff",
        "btn_border": "#c6ccd8",
        "win_bg": "#eef1f6",
        "win_bar": "#e1e5ed",
        "win_dot": "#9aa3b2",
        "win_page": "#ffffff",
        "win_ink": "#18181b",
        "win_line": "#cbd5e1",
        "bar_bg": "#dce1eb",
        "ramp": ["#111318", "#3b414f", "#6a7284", "#9aa3b4", "#cdd3df"],
        "heat": ["#e4e7ee", "#c5cbd6", "#8d95a6", "#4e5566", "#161920"],
        "heat_stroke": "#d2d7e2",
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


def fmt_month_year(iso: str | None) -> str:
    if not iso or len(iso) < 7:
        return "2026"
    months = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
    m = int(iso[5:7])
    return f"{months[m - 1] if 1 <= m <= 12 else 'Jan'} {iso[:4]}"


def wrap_lines(text: str, width: int, max_lines: int = 2) -> list[str]:
    lines = textwrap.wrap(text, width=width, break_long_words=False)
    if len(lines) <= max_lines:
        return lines
    out = lines[:max_lines]
    out[-1] = f"{out[-1].rstrip('.,; ')}..."
    return out


def validate_svg(svg_text: str, name: str) -> None:
    ET.fromstring(svg_text.encode("utf-8"))


def _glass_defs(uid: str, t: dict[str, Any], w: int, h: int, rx: int) -> str:
    amb_col = "#ffffff" if t["page"] == "#0d1117" else "#ffffff"
    b1 = ("#ffffff", 0.44) if t["page"] == "#0d1117" else ("#e6eaf2", 1.0)
    b2 = ("#cbd2e0", 0.18) if t["page"] == "#0d1117" else ("#cdd3df", 1.0)
    b3 = ("#ffffff", 0.22) if t["page"] == "#0d1117" else ("#b8c0cf", 1.0)
    return (
        f'<clipPath id="cp-{uid}"><rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="{rx}"/></clipPath>'
        f'<linearGradient id="bg-{uid}" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="{t["pane_a"]}"/>'
        f'<stop offset="55%" stop-color="{t["pane_m"]}"/>'
        f'<stop offset="100%" stop-color="{t["pane_b"]}"/></linearGradient>'
        f'<linearGradient id="sh-{uid}" x1="0" y1="0" x2="0.88" y2="0.92">'
        f'<stop offset="0%" stop-color="#ffffff" stop-opacity="{t["sheen_a"]}"/>'
        f'<stop offset="38%" stop-color="#e5e9f2" stop-opacity="{t["sheen_m"]}"/>'
        f'<stop offset="78%" stop-color="#ffffff" stop-opacity="{t["sheen_b"]}"/></linearGradient>'
        f'<radialGradient id="am-{uid}" cx="0.12" cy="0.04" r="0.68">'
        f'<stop offset="0%" stop-color="{amb_col}" stop-opacity="{t["ambient"]}"/>'
        f'<stop offset="100%" stop-color="{amb_col}" stop-opacity="0"/></radialGradient>'
        f'<linearGradient id="rm-{uid}" x1="0" y1="0" x2="1" y2="0">'
        '<stop offset="0%" stop-color="#ffffff" stop-opacity="0"/>'
        f'<stop offset="50%" stop-color="#ffffff" stop-opacity="{t["rim"]}"/>'
        '<stop offset="100%" stop-color="#ffffff" stop-opacity="0"/></linearGradient>'
        f'<linearGradient id="bd-{uid}" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="{b1[0]}" stop-opacity="{b1[1]}"/>'
        f'<stop offset="52%" stop-color="{b2[0]}" stop-opacity="{b2[1]}"/>'
        f'<stop offset="100%" stop-color="{b3[0]}" stop-opacity="{b3[1]}"/></linearGradient>'
    )


def _glass_open(uid: str, w: int, h: int) -> str:
    return (
        f'<g clip-path="url(#cp-{uid})">'
        f'<rect width="{w}" height="{h}" fill="url(#bg-{uid})"/>'
        f'<rect width="{w}" height="{h}" fill="url(#am-{uid})"/>'
        f'<rect width="{w}" height="{h}" fill="url(#sh-{uid})"/>'
        f'<rect x="0" y="0.75" width="{w}" height="1.5" fill="url(#rm-{uid})"/>'
    )


def _glass_close(t: dict[str, Any], w: int, h: int, rx: int) -> str:
    uid = f"bd-{w}-{h}-{rx}"
    _ = uid
    return (
        f'</g><rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="{rx}" '
        f'fill="none" stroke="{t["border"]}" stroke-width="1.05"/>'
        f'<rect x="1.5" y="1.5" width="{w - 3}" height="{h - 3}" rx="{max(4, rx - 1)}" '
        'fill="none" stroke="#ffffff" stroke-opacity="'
        f'{"0.10" if t["page"] == "#0d1117" else "0.85"}" stroke-width="0.7"/>'
    )


def _glyph(kind: str, cx: float, cy: float, color: str, scale: float = 1.0) -> str:
    tr = f'transform="translate({cx - 8 * scale:.1f},{cy - 8 * scale:.1f}) scale({scale})"'
    if kind == "doc":
        return f'<g {tr} fill="none" stroke="{color}" stroke-width="1.45" stroke-linecap="round" stroke-linejoin="round"><path d="M4 2h5.5L13 5.5V14H4z"/><path d="M9.5 2v3.5H13M6.2 8.5h4.6M6.2 11h3.2"/></g>'
    if kind == "pulse":
        return f'<g {tr} fill="none" stroke="{color}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><polyline points="1.5 8.5 4.2 8.5 6.2 3.2 9.4 12.8 11.4 8.5 14.5 8.5"/></g>'
    if kind == "cpu":
        return f'<g {tr} fill="none" stroke="{color}" stroke-width="1.4" stroke-linecap="round"><rect x="4" y="4" width="8" height="8" rx="1.6"/><rect x="6.5" y="6.5" width="3" height="3" rx="0.5" fill="{color}" stroke="none"/><path d="M6 1.8v2.2M10 1.8v2.2M6 12v2.2M10 12v2.2M1.8 6h2.2M1.8 10h2.2M12 6h2.2M12 10h2.2"/></g>'
    if kind == "cloud":
        return f'<g {tr} fill="none" stroke="{color}" stroke-width="1.45" stroke-linecap="round" stroke-linejoin="round"><path d="M4.2 12.2h7.6a2.7 2.7 0 0 0 .4-5.37 4.2 4.2 0 0 0-8.1-.8 2.9 2.9 0 0 0 .1 6.17z"/><path d="M8 7.5v3.2M6.6 9.3L8 10.7l1.4-1.4"/></g>'
    if kind == "drop":
        return f'<g {tr} fill="none" stroke="{color}" stroke-width="1.45" stroke-linejoin="round"><path d="M8 2.2C5.2 6.1 3.8 8.2 3.8 10.1a4.2 4.2 0 1 0 8.4 0c0-1.9-1.4-4-4.2-7.9z"/><path d="M6.4 10.7a1.8 1.8 0 0 0 1.8 1.6" stroke-linecap="round"/></g>'
    if kind == "code":
        return f'<g {tr} fill="none" stroke="{color}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><polyline points="5.5 4.2 1.8 8 5.5 11.8"/><polyline points="10.5 4.2 14.2 8 10.5 11.8"/><line x1="9.2" y1="3" x2="6.8" y2="13"/></g>'
    if kind == "pad":
        return f'<g {tr} fill="none" stroke="{color}" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"><rect x="1.8" y="4.8" width="12.4" height="7" rx="3.2"/><path d="M4.8 8.3h2.4M6 7.1v2.4"/><circle cx="10.6" cy="7.7" r="0.65" fill="{color}" stroke="none"/><circle cx="12" cy="9" r="0.65" fill="{color}" stroke="none"/></g>'
    if kind == "repo":
        return f'<g {tr} fill="none" stroke="{color}" stroke-width="1.45" stroke-linejoin="round"><path d="M3 2.5h8.5a1.5 1.5 0 0 1 1.5 1.5v9.5H4.5A1.5 1.5 0 0 1 3 12z"/><path d="M3 11.2h10"/></g>'
    if kind == "download":
        return f'<g {tr} fill="none" stroke="{color}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M8 2.5v7.8M5 7.4L8 10.5l3-3.1M2.8 13.2h10.4"/></g>'
    if kind == "link":
        return f'<g {tr} fill="none" stroke="{color}" stroke-width="1.45" stroke-linecap="round" stroke-linejoin="round"><path d="M6.8 9.2l2.4-2.4"/><path d="M9.8 4.4l.8-.8a2.5 2.5 0 0 1 3.5 3.5l-1.9 1.9a2.5 2.5 0 0 1-3.5 0"/><path d="M6.2 11.6l-.8.8a2.5 2.5 0 0 1-3.5-3.5l1.9-1.9a2.5 2.5 0 0 1 3.5 0"/></g>'
    return f'<g {tr} fill="none" stroke="{color}" stroke-width="1.45" stroke-linejoin="round"><path d="M2.5 3.8A1.8 1.8 0 0 1 4.3 2h7.4a1.8 1.8 0 0 1 1.8 1.8v6.1a1.8 1.8 0 0 1-1.8 1.8H7l-3.2 2.4v-2.4H4.3a1.8 1.8 0 0 1-1.8-1.8z"/></g>'


def _star(x: float, y: float, color: str, size: float = 0.72) -> str:
    return (
        f'<path transform="translate({x:.1f},{y:.1f}) scale({size})" fill="{color}" '
        'd="M8 .25a.75.75 0 0 1 .673.418l1.882 3.815 4.21.612a.75.75 0 0 1 .416 1.279'
        "l-3.046 2.97.719 4.192a.75.75 0 0 1-1.088.791L8 12.347l-3.766 1.98a.75.75 0 "
        '0 1-1.088-.79l.72-4.194L.818 6.374a.75.75 0 0 1 .416-1.28l4.21-.611L7.327.668A.75.75 0 0 1 8 .25Z"/>'
    )


def _fork(x: float, y: float, color: str, size: float = 0.72) -> str:
    return (
        f'<path transform="translate({x:.1f},{y:.1f}) scale({size})" fill="{color}" '
        'd="M5 5.372v.878c0 .414.336.75.75.75h4.5a.75.75 0 0 0 .75-.75v-.878a2.25 2.25 '
        "0 1 1 1.5 0v.878a2.25 2.25 0 0 1-2.25 2.25h-1.5v2.128a2.251 2.251 0 1 1-1.5 0"
        "V8.5h-1.5A2.25 2.25 0 0 1 3.5 6.25v-.878a2.25 2.25 0 1 1 1.5 0ZM5 3.25a.75.75 "
        '0 1 0-1.5 0 .75.75 0 0 0 1.5 0Zm6.75.75a.75.75 0 1 0 0-1.5.75.75 0 0 0 0 1.5Zm-3 8.75a.75.75 0 1 0-1.5 0 .75.75 0 0 0 1.5 0Z"/>'
    )


def _arrow(x: float, y: float, color: str) -> str:
    return (
        f'<g transform="translate({x:.1f},{y:.1f})" fill="none" stroke="{color}" '
        'stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M2 10L10 2M4.5 2H10v5.5"/></g>'
    )


def _tile(x: float, y: float, size: int, rx: int, t: dict[str, Any]) -> str:
    return (
        f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="{rx}" '
        f'fill="{t["tile_fill"]}" fill-opacity="{t["tile_fill_op"]}" '
        f'stroke="{t["tile_stroke"]}" stroke-opacity="{t["tile_stroke_op"]}" stroke-width="0.9"/>'
    )


def render_hero(data: dict[str, Any], avatar_b64: str, paperbat_dl: int, mode: str) -> str:
    t = THEMES[mode]
    uid = f"hero-{mode}"
    repos = data["repositories"]["nodes"]
    stars = sum(int(r["stargazerCount"]) for r in repos)
    repo_count = int(data["repositories"]["totalCount"])
    followers = int(data["followers"]["totalCount"])
    cal = data["contributionsCollection"]["contributionCalendar"]
    commits = int(cal["totalContributions"])
    peak = max((int(d["contributionCount"]) for w in cal["weeks"] for d in w["contributionDays"]), default=0)

    kpis = [
        ("TOTAL STARS", f"{stars:,}", f"{repo_count} repos"),
        ("PAPERBAT DOWNLOADS", fmt_compact(paperbat_dl), "releases"),
        ("YEARLY COMMITS", f"{commits:,}", f"peak {peak}/day"),
        ("FOLLOWERS", str(followers), "GitHub"),
    ]
    kpi_svg: list[str] = []
    for i, (lbl, val, sub) in enumerate(kpis):
        x = 36 + i * 234
        if i > 0:
            kpi_svg.append(f'<line x1="{x - 18}" y1="196" x2="{x - 18}" y2="238" stroke="{t["divider"]}" stroke-width="1"/>')
        sub_x = x + max(len(val) * 13.5, 28) + 10
        kpi_svg.append(
            f'<text x="{x}" y="206" font-family="{MONO}" font-size="9.4" font-weight="600" letter-spacing="0.7" fill="{t["dim"]}">{esc(lbl)}</text>'
            f'<text x="{x}" y="235" font-family="{SANS}" font-size="24" font-weight="700" letter-spacing="-0.6" fill="{t["fg"]}">{esc(val)}</text>'
            f'<text x="{sub_x:.1f}" y="233" font-family="{MONO}" font-size="10" fill="{t["muted"]}">{esc(sub)}</text>'
        )

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 264" width="1000" height="264" role="img" aria-label="Vijaypal Singh Brara">
  <defs>
    {_glass_defs(uid, t, 1000, 264, 24)}
    <clipPath id="av-{mode}"><rect x="36" y="38" width="100" height="100" rx="24"/></clipPath>
  </defs>
  {_glass_open(uid, 1000, 264)}
  <rect x="35.5" y="37.5" width="101" height="101" rx="24" fill="none" stroke="{t["border"]}" stroke-width="1.2"/>
  <image href="data:image/png;base64,{avatar_b64}" x="36" y="38" width="100" height="100" clip-path="url(#av-{mode})" preserveAspectRatio="xMidYMid slice"/>
  <text x="164" y="58" font-family="{MONO}" font-size="10.2" font-weight="600" letter-spacing="0.6" fill="{t["dim"]}">SOFTWARE &amp; GAME ENGINEER  &#183;  MALANG, INDONESIA</text>
  <text x="164" y="99" font-family="{SANS}" font-size="35" font-weight="700" letter-spacing="-0.9" fill="{t["fg"]}">Vijaypal Singh Brara</text>
  <text x="530" y="97" font-family="{MONO}" font-size="13" fill="{t["dim"]}">@TargetZero1</text>
  <text x="164" y="131" font-family="{SANS}" font-size="15" fill="{t["muted"]}">Building small, local-first Rust desktop tools, Blood language tooling, and Roblox games.</text>
  <line x1="36" y1="174" x2="964" y2="174" stroke="{t["divider"]}" stroke-width="1"/>
  {"".join(kpi_svg)}
  {_glass_close(t, 1000, 264, 24)}
</svg>
"""


def render_dock_button(key: str, label: str, icon_kind: str, mode: str) -> str:
    t = THEMES[mode]
    uid = f"dk-{key}-{mode}"
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 42" width="240" height="42" role="img" aria-label="{esc(label)}">
  <defs>{_glass_defs(uid, t, 240, 42, 13)}</defs>
  {_glass_open(uid, 240, 42)}
  {_glyph(icon_kind, 22, 21, t["glyph"], 0.92)}
  <text x="41" y="25.5" font-family="{SANS}" font-size="12.8" font-weight="600" fill="{t["fg"]}">{esc(label)}</text>
  {_arrow(215, 15, t["dim"])}
  {_glass_close(t, 240, 42, 13)}
</svg>
"""


def render_flagship_paperbat(repo: dict[str, Any], downloads: int, mode: str) -> str:
    t = THEMES[mode]
    uid = f"fp-{mode}"
    stars = int(repo["stargazerCount"])
    forks = int(repo["forkCount"])
    dl = fmt_compact(downloads)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 212" width="1000" height="212" role="img" aria-label="paperbat">
  <defs>{_glass_defs(uid, t, 1000, 212, 24)}</defs>
  {_glass_open(uid, 1000, 212)}
  <text x="36" y="42" font-family="{MONO}" font-size="9.6" font-weight="600" letter-spacing="0.8" fill="{t["dim"]}">FLAGSHIP  &#183;  RUST DESKTOP APP</text>
  {_tile(36, 56, 38, 11, t)}
  {_glyph("doc", 55, 75, t["glyph"], 1.15)}
  <text x="88" y="85" font-family="{SANS}" font-size="29" font-weight="700" letter-spacing="-0.8" fill="{t["fg"]}">paperbat</text>
  <text x="36" y="121" font-family="{SANS}" font-size="14.5" fill="{t["muted"]}">Free, offline PDF editor in pure Rust. Edit, sign, redact, and OCR</text>
  <text x="36" y="142" font-family="{SANS}" font-size="14.5" fill="{t["muted"]}">with a 7.23 MB Tauri + Leptos app, 46 CLI commands, and 44 MCP tools.</text>

  {_star(36, 170, t["muted"], 0.76)}
  <text x="53" y="180.5" font-family="{MONO}" font-size="11.8" font-weight="600" fill="{t["fg"]}">{stars:,}</text>
  {_fork(108, 170, t["muted"], 0.76)}
  <text x="124" y="180.5" font-family="{MONO}" font-size="11.8" fill="{t["muted"]}">{forks}</text>
  {_glyph("download", 174, 176, t["muted"], 0.8)}
  <text x="187" y="180.5" font-family="{MONO}" font-size="11.8" font-weight="600" fill="{t["fg"]}">{esc(dl)}</text>
  <circle cx="246" cy="176" r="3.8" fill="{t["muted"]}"/>
  <text x="256" y="180.5" font-family="{MONO}" font-size="11.8" fill="{t["muted"]}">Rust</text>

  <rect x="406" y="160" width="136" height="32" rx="10" fill="{t["btn_bg"]}" stroke="{t["btn_border"]}" stroke-width="1"/>
  <text x="466" y="180" text-anchor="middle" font-family="{SANS}" font-size="12" font-weight="600" fill="{t["fg"]}">Explore repo</text>
  {_arrow(518, 170, t["muted"])}

  <!-- Monochrome macOS frosted window preview -->
  <rect x="614" y="30" width="332" height="154" rx="16" fill="{t["win_bg"]}" stroke="{t["border"]}" stroke-width="1"/>
  <rect x="614" y="30" width="332" height="24" rx="16" fill="{t["win_bar"]}"/>
  <rect x="614" y="42" width="332" height="12" fill="{t["win_bar"]}"/>
  <circle cx="630" cy="42" r="3.3" fill="{t["win_dot"]}" fill-opacity="0.7"/>
  <circle cx="641" cy="42" r="3.3" fill="{t["win_dot"]}" fill-opacity="0.5"/>
  <circle cx="652" cy="42" r="3.3" fill="{t["win_dot"]}" fill-opacity="0.35"/>
  <rect x="668" y="64" width="224" height="106" rx="8" fill="{t["win_page"]}" stroke="{t["border"]}" stroke-width="0.8"/>
  <rect x="690" y="82" width="84" height="5.5" rx="2.5" fill="{t["win_ink"]}" fill-opacity="0.82"/>
  <rect x="690" y="96" width="174" height="3.5" rx="1.7" fill="{t["win_line"]}"/>
  <rect x="690" y="106" width="146" height="3.5" rx="1.7" fill="{t["win_line"]}"/>
  <path d="M694 142 C710 124, 728 150, 750 132 C766 119, 782 144, 804 134 C818 127, 834 140, 852 132" fill="none" stroke="{t["win_ink"]}" stroke-width="2" stroke-linecap="round"/>
  <rect x="706" y="153" width="256" height="28" rx="14" fill="{t["pane_a"]}" stroke="{t["border"]}" stroke-width="1"/>
  <text x="834" y="170.5" text-anchor="middle" font-family="{MONO}" font-size="9.8" font-weight="600" fill="{t["fg2"]}">7.23 MB  &#183;  Offline OCR  &#183;  MCP</text>
  {_glass_close(t, 1000, 212, 24)}
</svg>
"""


def render_project_card(
    repo: dict[str, Any],
    subtitle: str,
    icon_kind: str,
    desc: str,
    mode: str,
) -> str:
    t = THEMES[mode]
    name = repo["name"]
    display = "rust-z" if name == "rust-z" else name.replace("-", " ").replace("_", " ")
    slug = name.lower().replace("_", "-")
    uid = f"pc-{slug}-{mode}"
    stars = int(repo["stargazerCount"])
    forks = int(repo["forkCount"])
    lang = (repo.get("primaryLanguage") or {}).get("name") or "Rust"
    updated = fmt_month_year(repo.get("pushedAt"))
    lines = wrap_lines(desc, width=54, max_lines=2)
    desc_svg = "".join(
        f'<text x="26" y="{81 + i * 18.5}" font-family="{SANS}" font-size="12.6" fill="{t["muted"]}">{esc(ln)}</text>'
        for i, ln in enumerate(lines)
    )
    meta = [
        f'<circle cx="30" cy="124" r="3.6" fill="{t["muted"]}"/>',
        f'<text x="40" y="128" font-family="{MONO}" font-size="10.4" fill="{t["muted"]}">{esc(lang)}</text>',
    ]
    mx = 40 + len(lang) * 6.7 + 16
    if stars > 0:
        meta.append(_star(mx, 118.5, t["muted"], 0.68))
        meta.append(f'<text x="{mx + 14:.1f}" y="128" font-family="{MONO}" font-size="10.4" fill="{t["muted"]}">{stars}</text>')
        mx += 14 + len(str(stars)) * 6.7 + 14
    if forks > 0:
        meta.append(_fork(mx, 118.5, t["muted"], 0.68))
        meta.append(f'<text x="{mx + 14:.1f}" y="128" font-family="{MONO}" font-size="10.4" fill="{t["muted"]}">{forks}</text>')

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 492 148" width="492" height="148" role="img" aria-label="{esc(display)}">
  <defs>{_glass_defs(uid, t, 492, 148, 20)}</defs>
  {_glass_open(uid, 492, 148)}
  {_tile(26, 22, 32, 9, t)}
  {_glyph(icon_kind, 42, 38, t["glyph"], 0.98)}
  <text x="69" y="37" font-family="{SANS}" font-size="16" font-weight="700" letter-spacing="-0.25" fill="{t["fg"]}">{esc(display)}</text>
  <text x="69" y="51.5" font-family="{MONO}" font-size="9.4" fill="{t["dim"]}">{esc(subtitle)}</text>
  {_arrow(454, 28, t["dim"])}
  {desc_svg}
  {"".join(meta)}
  <text x="466" y="128" text-anchor="end" font-family="{MONO}" font-size="10" fill="{t["dim"]}">{esc(updated)}</text>
  {_glass_close(t, 492, 148, 20)}
</svg>
"""


def render_pulse(data: dict[str, Any], mode: str) -> str:
    t = THEMES[mode]
    uid = f"pulse-{mode}"
    totals: dict[str, int] = {}
    for repo in data["repositories"]["nodes"]:
        for edge in ((repo.get("languages") or {}).get("edges")) or []:
            nm = edge["node"]["name"]
            key = "JS / TS" if nm in ("JavaScript", "TypeScript") else ("Lua / Luau" if nm in ("Lua", "Luau") else nm)
            totals[key] = totals.get(key, 0) + int(edge["size"])
    top = sorted(totals.items(), key=lambda kv: kv[1], reverse=True)[:5]
    top_sum = sum(v for _, v in top) or 1
    bar_x, bar_y, bar_w, bar_h = 36.0, 44.0, 928.0, 8.0
    segs, legend = [], []
    cx = bar_x
    for i, (lang, size) in enumerate(top):
        pct = (size / top_sum) * 100.0
        col = t["ramp"][i % len(t["ramp"])]
        sw = bar_w * (size / top_sum)
        segs.append(f'<rect x="{cx:.1f}" y="{bar_y}" width="{sw:.1f}" height="{bar_h}" fill="{col}"/>')
        cx += sw
        lx = 36.0 + i * 184.0
        legend.append(
            f'<circle cx="{lx + 4:.1f}" cy="66" r="3.8" fill="{col}"/>'
            f'<text x="{lx + 14:.1f}" y="70" font-family="{SANS}" font-size="12" fill="{t["fg2"]}">{esc(lang)}</text>'
            f'<text x="{lx + 14 + len(lang) * 7.2 + 12:.1f}" y="70" font-family="{MONO}" font-size="11" fill="{t["dim"]}">{pct:.1f}%</text>'
        )

    level_map = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
    cal = data["contributionsCollection"]["contributionCalendar"]
    all_weeks = cal["weeks"]
    total = int(cal["totalContributions"])
    days = [d for w in all_weeks for d in w["contributionDays"]]
    peak = max((int(d["contributionCount"]) for d in days), default=0)
    longest = cur = 0
    for d in days:
        if int(d["contributionCount"]) > 0:
            cur += 1
            longest = max(longest, cur)
        else:
            cur = 0
    vis = all_weeks[-34:]
    step_x = 928.0 / len(vis)
    cw = min(21.0, step_x - 4.8)
    cells = [
        f'<rect x="{36.0 + wi * step_x:.1f}" y="{120.0 + int(day["weekday"]) * 13.8:.1f}" '
        f'width="{cw:.1f}" height="10.8" rx="2.8" fill="{t["heat"][level_map.get(day["contributionLevel"], 0)]}" '
        f'stroke="{t["heat_stroke"]}" stroke-width="0.35"/>'
        for wi, wk in enumerate(vis)
        for day in wk["contributionDays"]
    ]
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 236" width="1000" height="236" role="img" aria-label="Languages and activity">
  <defs>
    {_glass_defs(uid, t, 1000, 236, 22)}
    <clipPath id="lb-{mode}"><rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="4"/></clipPath>
  </defs>
  {_glass_open(uid, 1000, 236)}
  <text x="36" y="30" font-family="{SANS}" font-size="13.5" font-weight="600" fill="{t["fg"]}">Languages</text>
  <text x="964" y="30" text-anchor="end" font-family="{MONO}" font-size="10" fill="{t["dim"]}">by code bytes</text>
  <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="4" fill="{t["bar_bg"]}"/>
  <g clip-path="url(#lb-{mode})">{"".join(segs)}</g>
  {"".join(legend)}
  <line x1="36" y1="88" x2="964" y2="88" stroke="{t["divider"]}" stroke-width="1"/>
  <text x="36" y="109" font-family="{SANS}" font-size="13.5" font-weight="600" fill="{t["fg"]}">Activity</text>
  <text x="964" y="109" text-anchor="end" font-family="{MONO}" font-size="10" fill="{t["dim"]}">{total:,} contributions  &#183;  {longest}d longest streak  &#183;  {peak} peak/day</text>
  {"".join(cells)}
  {_glass_close(t, 1000, 236, 22)}
</svg>
"""
