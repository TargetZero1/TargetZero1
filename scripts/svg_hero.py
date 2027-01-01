"""Hero banner, frosted action dock, and Bento analytics SVG renderers."""

from __future__ import annotations

import math
from typing import Any

from svg_theme import (
    LANG_COLORS,
    MONO,
    SANS,
    THEMES,
    arrow_up_right,
    esc,
    fmt_compact,
    icon_glyph,
    star_svg,
)


def _compute_language_shares(repos: list[dict[str, Any]]) -> list[tuple[str, float, str]]:
    totals: dict[str, int] = {}
    for repo in repos:
        edges = ((repo.get("languages") or {}).get("edges")) or []
        for edge in edges:
            name = edge["node"]["name"]
            if name in ("JavaScript", "TypeScript"):
                key = "JS / TS"
            elif name in ("Lua", "Luau"):
                key = "Lua / Luau"
            else:
                key = name
            totals[key] = totals.get(key, 0) + int(edge["size"])
    grand = sum(totals.values()) or 1
    color_lookup = {
        "JS / TS": "#eab308",
        "Lua / Luau": "#38bdf8",
        "Rust": LANG_COLORS["Rust"],
        "PHP": LANG_COLORS["PHP"],
        "Python": LANG_COLORS["Python"],
        "HTML": LANG_COLORS["HTML"],
        "CSS": LANG_COLORS["CSS"],
        "Blade": LANG_COLORS["Blade"],
    }
    ordered = sorted(totals.items(), key=lambda kv: kv[1], reverse=True)
    top = ordered[:5]
    top_sum = sum(v for _, v in top) or 1
    return [
        (k, (v / grand) * 100.0, color_lookup.get(k, "#94a3b8"))
        for k, v in top
        if (v / top_sum) >= 0.02
    ]


def _smooth_path(pts: list[tuple[float, float]]) -> str:
    if not pts:
        return ""
    if len(pts) == 1:
        return f"M {pts[0][0]:.1f} {pts[0][1]:.1f}"
    d = [f"M {pts[0][0]:.1f} {pts[0][1]:.1f}"]
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        cx = (x0 + x1) / 2.0
        d.append(f"C {cx:.1f} {y0:.1f} {cx:.1f} {y1:.1f} {x1:.1f} {y1:.1f}")
    return " ".join(d)


def _donut_arc(cx: float, cy: float, r: float, a0: float, a1: float) -> str:
    rad0 = math.radians(a0 - 90.0)
    rad1 = math.radians(a1 - 90.0)
    x0 = cx + r * math.cos(rad0)
    y0 = cy + r * math.sin(rad0)
    x1 = cx + r * math.cos(rad1)
    y1 = cy + r * math.sin(rad1)
    large = 1 if (a1 - a0) > 180.0 else 0
    return f"M {x0:.2f} {y0:.2f} A {r:.2f} {r:.2f} 0 {large} 1 {x1:.2f} {y1:.2f}"


def render_hero(
    data: dict[str, Any],
    avatar_b64: str,
    paperbat_downloads: int,
    mode: str,
) -> str:
    t = THEMES[mode]
    repos = data["repositories"]["nodes"]
    total_stars = sum(int(r["stargazerCount"]) for r in repos)
    repo_count = int(data["repositories"]["totalCount"])
    followers = int(data["followers"]["totalCount"])
    cal = data["contributionsCollection"]["contributionCalendar"]
    total_contrib = int(cal["totalContributions"])
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    peak_day = max((int(d["contributionCount"]) for d in days), default=0)

    kpis = [
        ("TOTAL STARS", f"{total_stars:,}", f"across {repo_count} repos", "#eab308", "star"),
        (
            "PAPERBAT DOWNLOADS",
            fmt_compact(paperbat_downloads),
            "GitHub releases",
            "#e5484d",
            "download",
        ),
        (
            "1Y CONTRIBUTIONS",
            f"{total_contrib:,}",
            f"peak {peak_day} in 1 day",
            "#10b981",
            "pulse",
        ),
        ("OPEN SOURCE", f"{repo_count} repos", f"{followers} followers", "#38bdf8", "repo"),
    ]
    kpi_svgs: list[str] = []
    for idx, (label, val, sub, accent, icon) in enumerate(kpis):
        x = 32 + idx * 238
        glyph = (
            star_svg(x + 17, 232, accent, 0.85)
            if icon == "star"
            else icon_glyph(icon, x + 24, 238, accent, 0.92)
        )
        kpi_svgs.append(
            f'<rect x="{x}" y="216" width="224" height="72" rx="14" '
            f'fill="{t["inner"]}" stroke="{t["border"]}" stroke-width="1"/>'
            f'<rect x="{x + 12}" y="226" width="24" height="24" rx="7" '
            f'fill="{accent}" fill-opacity="0.14" stroke="{accent}" stroke-opacity="0.3" stroke-width="0.9"/>'
            f"{glyph}"
            f'<text x="{x + 44}" y="241" font-family="{MONO}" font-size="9.5" '
            f'font-weight="600" letter-spacing="0.6" fill="{t["dim"]}">{esc(label)}</text>'
            f'<text x="{x + 14}" y="274" font-family="{SANS}" font-size="22" '
            f'font-weight="700" letter-spacing="-0.5" fill="{t["fg"]}">{esc(val)}</text>'
            f'<text x="{x + 210}" y="273" text-anchor="end" font-family="{MONO}" '
            f'font-size="9.6" fill="{t["muted"]}">{esc(sub)}</text>'
        )

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 316" width="1000" height="316" role="img" aria-label="TargetZero1 Hero">
  <defs>
    <clipPath id="hero-clip-{mode}">
      <rect x="0.75" y="0.75" width="998.5" height="314.5" rx="22"/>
    </clipPath>
    <clipPath id="avatar-clip-{mode}">
      <rect x="34" y="42" width="118" height="118" rx="30"/>
    </clipPath>
    <pattern id="hero-dots-{mode}" width="22" height="22" patternUnits="userSpaceOnUse">
      <circle cx="1" cy="1" r="1" fill="{t["dot"]}" fill-opacity="{t["dot_op"]}"/>
    </pattern>
    <radialGradient id="hg1-{mode}" cx="0.12" cy="0.12" r="0.52">
      <stop offset="0%" stop-color="#e5484d" stop-opacity="{t["glow_op"]}"/>
      <stop offset="100%" stop-color="{t["bg"]}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="hg2-{mode}" cx="0.88" cy="0.14" r="0.52">
      <stop offset="0%" stop-color="#6366f1" stop-opacity="{t["glow_op"]}"/>
      <stop offset="100%" stop-color="{t["bg"]}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="hg3-{mode}" cx="0.55" cy="0.95" r="0.46">
      <stop offset="0%" stop-color="#10b981" stop-opacity="{t["glow_soft"]}"/>
      <stop offset="100%" stop-color="{t["bg"]}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="ring-{mode}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#e5484d"/>
      <stop offset="52%" stop-color="#8b5cf6"/>
      <stop offset="100%" stop-color="#38bdf8"/>
    </linearGradient>
    <linearGradient id="spec-{mode}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t["specular"]}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t["specular"]}" stop-opacity="{t["spec_op"]}"/>
      <stop offset="100%" stop-color="{t["specular"]}" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <style>
    @keyframes pulse-{mode} {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.45; }}
    }}
    .live-{mode} {{ animation: pulse-{mode} 2.2s ease-in-out infinite; }}
  </style>
  <g clip-path="url(#hero-clip-{mode})">
    <rect width="1000" height="316" fill="{t["bg"]}"/>
    <rect width="1000" height="316" fill="url(#hero-dots-{mode})"/>
    <rect width="1000" height="316" fill="url(#hg1-{mode})"/>
    <rect width="1000" height="316" fill="url(#hg2-{mode})"/>
    <rect width="1000" height="316" fill="url(#hg3-{mode})"/>
    <rect x="0" y="1" width="1000" height="1.5" fill="url(#spec-{mode})"/>

    <rect x="30" y="38" width="126" height="126" rx="34" fill="none" stroke="url(#ring-{mode})" stroke-width="2.4"/>
    <rect x="34" y="42" width="118" height="118" rx="30" fill="{t["inner"]}"/>
    <image href="data:image/png;base64,{avatar_b64}" x="34" y="42" width="118" height="118" clip-path="url(#avatar-clip-{mode})" preserveAspectRatio="xMidYMid slice"/>
    <circle cx="144" cy="150" r="10.5" fill="{t["bg"]}"/>
    <circle class="live-{mode}" cx="144" cy="150" r="6" fill="#10b981"/>

    <rect x="184" y="38" width="328" height="26" rx="13" fill="{t["pill_bg"]}" stroke="{t["pill_border"]}" stroke-width="1"/>
    <circle class="live-{mode}" cx="199" cy="51" r="3.4" fill="#10b981"/>
    <text x="210" y="54.5" font-family="{MONO}" font-size="9.6" font-weight="600" letter-spacing="0.65" fill="{t["fg2"]}">SOFTWARE &amp; GAME ENGINEER  &#183;  INDONESIA</text>

    <rect x="850" y="38" width="118" height="26" rx="13" fill="{t["pill_bg"]}" stroke="{t["pill_border"]}" stroke-width="1"/>
    <text x="909" y="54.5" text-anchor="middle" font-family="{MONO}" font-size="10" font-weight="600" fill="{t["muted"]}">UM &#183; Malang</text>

    <text x="184" y="109" font-family="{SANS}" font-size="38" font-weight="800" letter-spacing="-1.0" fill="{t["fg"]}">Vijaypal Singh Brara</text>
    <rect x="572" y="83" width="122" height="28" rx="8" fill="{t["inner"]}" stroke="{t["border"]}" stroke-width="1"/>
    <text x="633" y="101" text-anchor="middle" font-family="{MONO}" font-size="12" font-weight="600" fill="#e5484d">@TargetZero1</text>

    <text x="184" y="141" font-family="{SANS}" font-size="15.2" fill="{t["muted"]}">Building tiny, zero-adware Rust desktop apps, Blood language tooling, and Roblox games.</text>
    <text x="184" y="164" font-family="{SANS}" font-size="15.2" fill="{t["muted"]}">Focused on native performance, clean interfaces, and local-first software that just works.</text>

    <line x1="32" y1="194" x2="968" y2="194" stroke="{t["border_soft"]}" stroke-width="1"/>
    {"".join(kpi_svgs)}
  </g>
  <rect x="0.75" y="0.75" width="998.5" height="314.5" rx="22" fill="none" stroke="{t["border"]}" stroke-width="1.2"/>
</svg>
"""


def render_dock_button(
    btn_id: str,
    label: str,
    sub: str,
    accent: str,
    icon_kind: str,
    mode: str,
) -> str:
    t = THEMES[mode]
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 48" width="240" height="48" role="img" aria-label="{esc(label)}">
  <defs>
    <radialGradient id="dk-{btn_id}-{mode}" cx="0.1" cy="0.5" r="0.65">
      <stop offset="0%" stop-color="{accent}" stop-opacity="{t["glow_soft"]}"/>
      <stop offset="100%" stop-color="{t["bg"]}" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect x="0.75" y="0.75" width="238.5" height="46.5" rx="13" fill="{t["bg2"]}"/>
  <rect x="0.75" y="0.75" width="238.5" height="46.5" rx="13" fill="url(#dk-{btn_id}-{mode})"/>
  <rect x="9" y="9" width="30" height="30" rx="8" fill="{accent}" fill-opacity="0.16" stroke="{accent}" stroke-opacity="0.35" stroke-width="0.9"/>
  {icon_glyph(icon_kind, 24, 24, accent, 0.98)}
  <text x="48" y="23" font-family="{SANS}" font-size="13" font-weight="700" fill="{t["fg"]}">{esc(label)}</text>
  <text x="48" y="36" font-family="{MONO}" font-size="9.5" fill="{t["dim"]}">{esc(sub)}</text>
  {arrow_up_right(216, 18, t["dim"])}
  <rect x="0.75" y="0.75" width="238.5" height="46.5" rx="13" fill="none" stroke="{t["border"]}" stroke-width="1"/>
</svg>
"""


def render_analytics(data: dict[str, Any], mode: str) -> str:
    t = THEMES[mode]
    repos = data["repositories"]["nodes"]
    cal = data["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"]
    weekly_totals = [sum(int(d["contributionCount"]) for d in w["contributionDays"]) for w in weeks]
    first_nz = next((i for i, v in enumerate(weekly_totals) if v > 0), max(0, len(weekly_totals) - 26))
    active_weeks = weekly_totals[max(0, first_nz - 1) :]
    if len(active_weeks) < 8:
        active_weeks = weekly_totals[-26:]
    max_w = max(active_weeks, default=1) or 1
    peak_idx = active_weeks.index(max_w)

    # Panel 1: Commit Velocity Sparkline
    cx0, cx1, cy_top, cy_bot = 24.0, 424.0, 74.0, 198.0
    step_x = (cx1 - cx0) / max(1, len(active_weeks) - 1)
    pts = [
        (cx0 + i * step_x, cy_bot - (val / max_w) * (cy_bot - cy_top))
        for i, val in enumerate(active_weeks)
    ]
    line_d = _smooth_path(pts)
    area_d = f"{line_d} L {pts[-1][0]:.1f} {cy_bot:.1f} L {pts[0][0]:.1f} {cy_bot:.1f} Z"
    peak_x, peak_y = pts[peak_idx]
    last_x, last_y = pts[-1]
    grid_lines = "".join(
        f'<line x1="24" y1="{y:.1f}" x2="424" y2="{y:.1f}" stroke="{t["border_soft"]}" stroke-dasharray="3 4" stroke-width="1"/>'
        for y in (cy_top, (cy_top + cy_bot) / 2, cy_bot)
    )
    first_day = weeks[max(0, first_nz - 1)]["contributionDays"][0]["date"][:7]
    last_day = weeks[-1]["contributionDays"][-1]["date"][:7]

    # Panel 2: Language DNA Donut
    shares = _compute_language_shares(repos)
    sum_pct = sum(s[1] for s in shares) or 1.0
    angle = 0.0
    arc_svgs: list[str] = []
    legend_svgs: list[str] = []
    donut_cx, donut_cy, donut_r = 532.0, 140.0, 49.0
    for idx, (lang, pct, col) in enumerate(shares):
        sweep = max(4.0, (pct / sum_pct) * 360.0)
        gap = 3.5
        a0 = angle + gap / 2
        a1 = angle + sweep - gap / 2
        if a1 > a0:
            arc_svgs.append(
                f'<path d="{_donut_arc(donut_cx, donut_cy, donut_r, a0, a1)}" '
                f'fill="none" stroke="{col}" stroke-width="15" stroke-linecap="butt"/>'
            )
        angle += sweep
        ly = 82 + idx * 29
        legend_svgs.append(
            f'<rect x="606" y="{ly - 8}" width="10" height="10" rx="3" fill="{col}"/>'
            f'<text x="624" y="{ly + 1}" font-family="{SANS}" font-size="12" font-weight="600" fill="{t["fg2"]}">{esc(lang)}</text>'
            f'<text x="748" y="{ly + 1}" text-anchor="end" font-family="{MONO}" font-size="11.2" fill="{t["muted"]}">{pct:.1f}%</text>'
        )

    # Panel 3: Craft Specs (tiny binary footprint bars)
    specs = [
        ("Paperbat", "7.23 MB", 0.72, "#e5484d"),
        ("Rustbat", "3.58 MB", 0.36, "#f97316"),
        ("BloodUp", "2.19 MB", 0.22, "#a855f7"),
    ]
    spec_svgs: list[str] = []
    for idx, (name, size, frac, col) in enumerate(specs):
        sy = 84 + idx * 38
        bw = max(18.0, 168.0 * frac)
        spec_svgs.append(
            f'<text x="810" y="{sy}" font-family="{SANS}" font-size="11.8" font-weight="600" fill="{t["fg2"]}">{esc(name)}</text>'
            f'<text x="978" y="{sy}" text-anchor="end" font-family="{MONO}" font-size="10.8" fill="{col}">{esc(size)}</text>'
            f'<rect x="810" y="{sy + 8}" width="168" height="6" rx="3" fill="{t["bar_bg"]}"/>'
            f'<rect x="810" y="{sy + 8}" width="{bw:.1f}" height="6" rx="3" fill="{col}"/>'
        )

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 242" width="1000" height="242" role="img" aria-label="TargetZero1 Analytics Bento">
  <defs>
    <linearGradient id="spark-fill-{mode}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#10b981" stop-opacity="0.34"/>
      <stop offset="100%" stop-color="#10b981" stop-opacity="0.01"/>
    </linearGradient>
    <radialGradient id="p1g-{mode}" cx="0.15" cy="0.1" r="0.6">
      <stop offset="0%" stop-color="#10b981" stop-opacity="{t["glow_soft"]}"/>
      <stop offset="100%" stop-color="{t["bg"]}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="p2g-{mode}" cx="0.2" cy="0.1" r="0.65">
      <stop offset="0%" stop-color="#6366f1" stop-opacity="{t["glow_soft"]}"/>
      <stop offset="100%" stop-color="{t["bg"]}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="p3g-{mode}" cx="0.8" cy="0.12" r="0.68">
      <stop offset="0%" stop-color="#e5484d" stop-opacity="{t["glow_soft"]}"/>
      <stop offset="100%" stop-color="{t["bg"]}" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <style>
    @keyframes dotp-{mode} {{
      0%, 100% {{ r: 4.5; opacity: 1; }}
      50% {{ r: 7; opacity: 0.4; }}
    }}
    .apulse-{mode} {{ animation: dotp-{mode} 2s ease-in-out infinite; }}
  </style>

  <!-- Panel 1: Commit Velocity -->
  <rect x="0.75" y="0.75" width="448.5" height="240.5" rx="18" fill="{t["bg"]}"/>
  <rect x="0.75" y="0.75" width="448.5" height="240.5" rx="18" fill="url(#p1g-{mode})"/>
  <text x="24" y="34" font-family="{SANS}" font-size="14" font-weight="700" fill="{t["fg"]}">Commit Velocity</text>
  <text x="24" y="51" font-family="{MONO}" font-size="9.6" fill="{t["dim"]}">weekly contributions across active stretch</text>
  <rect x="330" y="21" width="96" height="22" rx="11" fill="#10b981" fill-opacity="0.14" stroke="#10b981" stroke-opacity="0.32" stroke-width="0.9"/>
  <text x="378" y="35.5" text-anchor="middle" font-family="{MONO}" font-size="9.6" font-weight="600" fill="#10b981">peak {max_w}/wk</text>
  {grid_lines}
  <path d="{area_d}" fill="url(#spark-fill-{mode})"/>
  <path d="{line_d}" fill="none" stroke="#10b981" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
  <circle cx="{peak_x:.1f}" cy="{peak_y:.1f}" r="4.2" fill="{t["bg"]}" stroke="#10b981" stroke-width="2.2"/>
  <circle class="apulse-{mode}" cx="{last_x:.1f}" cy="{last_y:.1f}" r="5" fill="#10b981" fill-opacity="0.45"/>
  <circle cx="{last_x:.1f}" cy="{last_y:.1f}" r="3.4" fill="#10b981"/>
  <text x="24" y="222" font-family="{MONO}" font-size="9.5" fill="{t["dim"]}">{esc(first_day)}</text>
  <text x="424" y="222" text-anchor="end" font-family="{MONO}" font-size="9.5" fill="{t["dim"]}">{esc(last_day)}</text>
  <rect x="0.75" y="0.75" width="448.5" height="240.5" rx="18" fill="none" stroke="{t["border"]}" stroke-width="1.1"/>

  <!-- Panel 2: Language DNA -->
  <rect x="466.75" y="0.75" width="304.5" height="240.5" rx="18" fill="{t["bg"]}"/>
  <rect x="466.75" y="0.75" width="304.5" height="240.5" rx="18" fill="url(#p2g-{mode})"/>
  <text x="488" y="34" font-family="{SANS}" font-size="14" font-weight="700" fill="{t["fg"]}">Language DNA</text>
  <text x="488" y="51" font-family="{MONO}" font-size="9.6" fill="{t["dim"]}">by code bytes across public repos</text>
  <circle cx="{donut_cx:.1f}" cy="{donut_cy:.1f}" r="{donut_r:.1f}" fill="none" stroke="{t["bar_bg"]}" stroke-width="15"/>
  {"".join(arc_svgs)}
  <text x="{donut_cx:.1f}" y="{donut_cy + 3:.1f}" text-anchor="middle" font-family="{SANS}" font-size="18" font-weight="800" fill="{t["fg"]}">{len(shares)}</text>
  <text x="{donut_cx:.1f}" y="{donut_cy + 18:.1f}" text-anchor="middle" font-family="{MONO}" font-size="8.6" fill="{t["dim"]}">LANGS</text>
  {"".join(legend_svgs)}
  <rect x="466.75" y="0.75" width="304.5" height="240.5" rx="18" fill="none" stroke="{t["border"]}" stroke-width="1.1"/>

  <!-- Panel 3: Craft Specs -->
  <rect x="788.75" y="0.75" width="210.5" height="240.5" rx="18" fill="{t["bg"]}"/>
  <rect x="788.75" y="0.75" width="210.5" height="240.5" rx="18" fill="url(#p3g-{mode})"/>
  <text x="810" y="34" font-family="{SANS}" font-size="14" font-weight="700" fill="{t["fg"]}">Craft Specs</text>
  <text x="810" y="51" font-family="{MONO}" font-size="9.6" fill="{t["dim"]}">release binary footprint</text>
  {"".join(spec_svgs)}
  <rect x="810" y="196" width="168" height="26" rx="8" fill="{t["inner"]}" stroke="{t["border"]}" stroke-width="0.9"/>
  <text x="894" y="212.5" text-anchor="middle" font-family="{MONO}" font-size="9.2" font-weight="600" fill="{t["fg2"]}">0 Electron &#183; Local-First</text>
  <rect x="788.75" y="0.75" width="210.5" height="240.5" rx="18" fill="none" stroke="{t["border"]}" stroke-width="1.1"/>
</svg>
"""
