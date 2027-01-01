"""Calm frosted glass-pane Hero and slim Link Dock SVG renderers."""

from __future__ import annotations

from typing import Any

from svg_theme import (
    MONO,
    SANS,
    THEMES,
    arrow_up_right,
    esc,
    fmt_compact,
    glass_defs,
    glass_shell_close,
    glass_shell_open,
    icon_glyph,
)


def render_hero(
    data: dict[str, Any],
    avatar_b64: str,
    paperbat_downloads: int,
    mode: str,
) -> str:
    t = THEMES[mode]
    uid = f"hero-{mode}"
    repos = data["repositories"]["nodes"]
    total_stars = sum(int(r["stargazerCount"]) for r in repos)
    repo_count = int(data["repositories"]["totalCount"])
    followers = int(data["followers"]["totalCount"])
    cal = data["contributionsCollection"]["contributionCalendar"]
    total_contrib = int(cal["totalContributions"])
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    peak_day = max((int(d["contributionCount"]) for d in days), default=0)

    kpis = [
        ("TOTAL STARS", f"{total_stars:,}", f"across {repo_count} repos"),
        ("PAPERBAT DOWNLOADS", fmt_compact(paperbat_downloads), "GitHub releases"),
        ("YEARLY COMMITS", f"{total_contrib:,}", f"peak {peak_day} / day"),
        ("PUBLIC REPOS", f"{repo_count}", f"{followers} followers"),
    ]
    kpi_parts: list[str] = []
    col_w = 232.0
    for idx, (label, value, sub) in enumerate(kpis):
        x = 36.0 + idx * col_w
        if idx > 0:
            kpi_parts.append(
                f'<line x1="{x - 16:.1f}" y1="202" x2="{x - 16:.1f}" y2="246" stroke="{t["divider"]}" stroke-width="1"/>'
            )
        kpi_parts.append(
            f'<text x="{x:.1f}" y="211" font-family="{MONO}" font-size="9.5" font-weight="600" letter-spacing="0.7" fill="{t["dim"]}">{esc(label)}</text>'
            f'<text x="{x:.1f}" y="242" font-family="{SANS}" font-size="24" font-weight="700" letter-spacing="-0.6" fill="{t["fg"]}">{esc(value)}</text>'
            f'<text x="{x + max(len(value) * 14.0, 28.0) + 12:.1f}" y="240" font-family="{MONO}" font-size="10" fill="{t["muted"]}">{esc(sub)}</text>'
        )

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 274" width="1000" height="274" role="img" aria-label="Vijaypal Singh Brara profile hero">
  <defs>
    {glass_defs(uid, t, "#e5484d", "#6366f1", 1000, 274, 22)}
    <clipPath id="av-{mode}"><rect x="36" y="42" width="104" height="104" rx="26"/></clipPath>
    <linearGradient id="avring-{mode}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#e5484d" stop-opacity="0.75"/>
      <stop offset="100%" stop-color="#6366f1" stop-opacity="0.75"/>
    </linearGradient>
  </defs>
  <style>
    @keyframes hdot-{mode} {{ 0%,100% {{ opacity: 1; }} 50% {{ opacity: 0.45; }} }}
    .hdot-{mode} {{ animation: hdot-{mode} 2.6s ease-in-out infinite; }}
  </style>
  {glass_shell_open(uid, 1000, 274)}
  <rect x="32.5" y="38.5" width="111" height="111" rx="29" fill="none" stroke="url(#avring-{mode})" stroke-width="1.8"/>
  <rect x="36" y="42" width="104" height="104" rx="26" fill="{t["icon_bg"]}"/>
  <image href="data:image/png;base64,{avatar_b64}" x="36" y="42" width="104" height="104" clip-path="url(#av-{mode})" preserveAspectRatio="xMidYMid slice"/>
  <circle cx="131" cy="137" r="9.5" fill="{t["pane_a"]}"/>
  <circle class="hdot-{mode}" cx="131" cy="137" r="5.2" fill="#10b981"/>

  <text x="168" y="61" font-family="{MONO}" font-size="10.4" font-weight="600" letter-spacing="0.6" fill="{t["dim"]}">SOFTWARE &amp; GAME ENGINEER  &#183;  MALANG, INDONESIA</text>
  <text x="168" y="102" font-family="{SANS}" font-size="36" font-weight="800" letter-spacing="-0.9" fill="{t["fg"]}">Vijaypal Singh Brara</text>
  <text x="546" y="100" font-family="{MONO}" font-size="13.5" font-weight="600" fill="{t["dim"]}">@TargetZero1</text>
  <text x="168" y="135" font-family="{SANS}" font-size="15.2" fill="{t["muted"]}">Building small, local-first Rust desktop tools, Blood language tooling, and Roblox games.</text>

  <line x1="36" y1="178" x2="964" y2="178" stroke="{t["divider"]}" stroke-width="1"/>
  {"".join(kpi_parts)}
  {glass_shell_close(t, 1000, 274, 22)}
</svg>
"""


def render_dock_button(btn_id: str, label: str, accent: str, icon_kind: str, mode: str) -> str:
    t = THEMES[mode]
    uid = f"dk-{btn_id}-{mode}"
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 40" width="240" height="40" role="img" aria-label="{esc(label)}">
  <defs>{glass_defs(uid, t, accent, accent, 240, 40, 12)}</defs>
  {glass_shell_open(uid, 240, 40)}
  {icon_glyph(icon_kind, 22, 20, accent, 0.92)}
  <text x="40" y="24.5" font-family="{SANS}" font-size="12.8" font-weight="600" fill="{t["fg"]}">{esc(label)}</text>
  {arrow_up_right(216, 14, t["dim"])}
  {glass_shell_close(t, 240, 40, 12)}
</svg>
"""
