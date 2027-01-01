"""Frosted glass-pane Paperbat spotlight, 2x3 Selected Work grid, and Pulse footer."""

from __future__ import annotations

from typing import Any

from svg_theme import (
    LANG_COLORS,
    MONO,
    SANS,
    THEMES,
    arrow_up_right,
    esc,
    fmt_compact,
    fmt_month_year,
    fork_svg,
    glass_defs,
    glass_shell_close,
    glass_shell_open,
    icon_glyph,
    star_svg,
    wrap_lines,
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
    palette = {
        "JS / TS": "#eab308",
        "Lua / Luau": "#38bdf8",
        "Rust": LANG_COLORS["Rust"],
        "PHP": LANG_COLORS["PHP"],
        "Python": LANG_COLORS["Python"],
        "Blade": LANG_COLORS["Blade"],
    }
    top = sorted(totals.items(), key=lambda kv: kv[1], reverse=True)[:5]
    return [(k, (v / grand) * 100.0, palette.get(k, "#94a3b8")) for k, v in top]


def render_flagship_paperbat(repo: dict[str, Any], downloads: int, mode: str) -> str:
    t = THEMES[mode]
    uid = f"fp-{mode}"
    stars = int(repo["stargazerCount"])
    forks = int(repo["forkCount"])
    dl_txt = fmt_compact(downloads)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 214" width="1000" height="214" role="img" aria-label="Paperbat flagship project">
  <defs>{glass_defs(uid, t, "#e5484d", "#8b5cf6", 1000, 214, 22)}</defs>
  {glass_shell_open(uid, 1000, 214)}

  <text x="36" y="42" font-family="{MONO}" font-size="9.8" font-weight="700" letter-spacing="0.8" fill="#e5484d">FLAGSHIP  &#183;  RUST DESKTOP APP</text>
  <rect x="36" y="58" width="38" height="38" rx="11" fill="#e5484d" fill-opacity="0.14" stroke="#e5484d" stroke-opacity="0.32" stroke-width="1"/>
  {icon_glyph("doc", 55, 77, "#e5484d", 1.18)}
  <text x="88" y="87" font-family="{SANS}" font-size="30" font-weight="800" letter-spacing="-0.8" fill="{t["fg"]}">paperbat</text>

  <text x="36" y="122" font-family="{SANS}" font-size="14.5" fill="{t["muted"]}">Free, offline PDF editor in pure Rust. Edit, sign, redact, and OCR</text>
  <text x="36" y="143" font-family="{SANS}" font-size="14.5" fill="{t["muted"]}">with a 7.23 MB Tauri + Leptos app, 46 CLI commands, and 44 MCP tools.</text>

  {star_svg(36, 171, "#eab308", 0.78)}
  <text x="53" y="182" font-family="{MONO}" font-size="12" font-weight="700" fill="{t["fg"]}">{stars:,}</text>
  {fork_svg(109, 171, t["muted"], 0.78)}
  <text x="125" y="182" font-family="{MONO}" font-size="12" font-weight="600" fill="{t["muted"]}">{forks}</text>
  {icon_glyph("download", 174, 177, "#10b981", 0.8)}
  <text x="187" y="182" font-family="{MONO}" font-size="12" font-weight="700" fill="#10b981">{esc(dl_txt)}</text>
  <circle cx="246" cy="177.5" r="4.2" fill="{LANG_COLORS['Rust']}"/>
  <text x="256" y="182" font-family="{MONO}" font-size="12" fill="{t["muted"]}">Rust</text>

  <rect x="406" y="162" width="136" height="32" rx="10" fill="{t["btn_bg"]}" stroke="{t["btn_border"]}" stroke-width="1"/>
  <text x="466" y="182" text-anchor="middle" font-family="{SANS}" font-size="12" font-weight="600" fill="{t["fg"]}">Explore repo</text>
  {arrow_up_right(518, 172, t["muted"])}

  <!-- Minimalist floating glass sheet illustration -->
  <rect x="614" y="34" width="322" height="148" rx="18" fill="{t["sheet_bg"]}" fill-opacity="0.72" stroke="{t["border"]}" stroke-width="1"/>
  <rect x="646" y="50" width="236" height="114" rx="10" fill="{t["sheet_fg"]}" stroke="{t["border"]}" stroke-width="0.9"/>
  <rect x="668" y="69" width="84" height="6" rx="3" fill="#e5484d" fill-opacity="0.82"/>
  <rect x="668" y="84" width="186" height="4" rx="2" fill="{t["sheet_line"]}" fill-opacity="0.75"/>
  <rect x="668" y="95" width="154" height="4" rx="2" fill="{t["sheet_line"]}" fill-opacity="0.6"/>
  <path d="M674 134 C692 114, 708 144, 730 124 C746 110, 760 138, 784 126 C800 118, 814 132, 836 123" fill="none" stroke="#e5484d" stroke-width="2.4" stroke-linecap="round"/>
  <rect x="708" y="149" width="248" height="30" rx="15" fill="{t["pane_a"]}" stroke="{t["border"]}" stroke-width="1"/>
  <circle cx="728" cy="164" r="3.5" fill="#10b981"/>
  <text x="740" y="167.8" font-family="{MONO}" font-size="10.2" font-weight="600" fill="{t["fg2"]}">7.23 MB  &#183;  Offline OCR  &#183;  MCP</text>
  {glass_shell_close(t, 1000, 214, 22)}
</svg>
"""


def render_project_card(
    repo: dict[str, Any],
    subtitle: str,
    accent: str,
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
    lang_col = LANG_COLORS.get(lang, accent)
    updated = fmt_month_year(repo.get("pushedAt"))
    lines = wrap_lines(desc, width=54, max_lines=2)
    desc_svg = "".join(
        f'<text x="26" y="{82 + i * 19}" font-family="{SANS}" font-size="12.8" fill="{t["muted"]}">{esc(ln)}</text>'
        for i, ln in enumerate(lines)
    )
    meta = [
        f'<circle cx="31" cy="127" r="4" fill="{lang_col}"/>',
        f'<text x="41" y="131" font-family="{MONO}" font-size="10.6" fill="{t["muted"]}">{esc(lang)}</text>',
    ]
    mx = 41 + len(lang) * 6.8 + 16
    if stars > 0:
        meta.append(star_svg(mx, 121.5, t["muted"], 0.7))
        meta.append(f'<text x="{mx + 14.5:.1f}" y="131" font-family="{MONO}" font-size="10.6" fill="{t["muted"]}">{stars}</text>')
        mx += 14.5 + len(str(stars)) * 6.8 + 14
    if forks > 0:
        meta.append(fork_svg(mx, 121.5, t["muted"], 0.7))
        meta.append(f'<text x="{mx + 14.5:.1f}" y="131" font-family="{MONO}" font-size="10.6" fill="{t["muted"]}">{forks}</text>')

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 492 152" width="492" height="152" role="img" aria-label="{esc(display)}">
  <defs>{glass_defs(uid, t, accent, accent, 492, 152, 18)}</defs>
  {glass_shell_open(uid, 492, 152)}
  <rect x="26" y="22" width="32" height="32" rx="9" fill="{accent}" fill-opacity="0.14" stroke="{accent}" stroke-opacity="0.32" stroke-width="0.9"/>
  {icon_glyph(icon_kind, 42, 38, accent, 1.0)}
  <text x="70" y="37" font-family="{SANS}" font-size="16.5" font-weight="700" letter-spacing="-0.25" fill="{t["fg"]}">{esc(display)}</text>
  <text x="70" y="52" font-family="{MONO}" font-size="9.6" fill="{t["dim"]}">{esc(subtitle)}</text>
  {arrow_up_right(454, 28, t["dim"])}
  {desc_svg}
  {"".join(meta)}
  <text x="466" y="131" text-anchor="end" font-family="{MONO}" font-size="10.2" fill="{t["dim"]}">Updated {esc(updated)}</text>
  {glass_shell_close(t, 492, 152, 18)}
</svg>
"""


def render_pulse(data: dict[str, Any], mode: str) -> str:
    t = THEMES[mode]
    uid = f"pulse-{mode}"
    repos = data["repositories"]["nodes"]
    shares = _compute_language_shares(repos)
    sum_pct = sum(s[1] for s in shares) or 1.0

    # Sleek rounded segmented bar across x=142..964 (w=822)
    bar_x, bar_y, bar_w, bar_h = 36.0, 44.0, 928.0, 8.0
    segs: list[str] = []
    legend: list[str] = []
    cx = bar_x
    for idx, (lang, pct, col) in enumerate(shares):
        sw = bar_w * (pct / sum_pct)
        segs.append(f'<rect x="{cx:.1f}" y="{bar_y}" width="{sw:.1f}" height="{bar_h}" fill="{col}"/>')
        cx += sw
        lx = 36.0 + idx * 176.0
        legend.append(
            f'<circle cx="{lx + 4:.1f}" cy="66" r="4" fill="{col}"/>'
            f'<text x="{lx + 14:.1f}" y="70" font-family="{SANS}" font-size="12" font-weight="600" fill="{t["fg2"]}">{esc(lang)}</text>'
            f'<text x="{lx + 14 + len(lang) * 7.2 + 12:.1f}" y="70" font-family="{MONO}" font-size="11" fill="{t["dim"]}">{pct:.1f}%</text>'
        )

    # Compact 32-week active contribution heatmap (no neon snake)
    level_map = {
        "NONE": 0,
        "FIRST_QUARTILE": 1,
        "SECOND_QUARTILE": 2,
        "THIRD_QUARTILE": 3,
        "FOURTH_QUARTILE": 4,
    }
    cal = data["contributionsCollection"]["contributionCalendar"]
    all_weeks = cal["weeks"]
    total = int(cal["totalContributions"])
    all_days = [d for w in all_weeks for d in w["contributionDays"]]
    peak = max((int(d["contributionCount"]) for d in all_days), default=0)
    vis = all_weeks[-32:]
    n_cols = len(vis)
    gx, gy = 36.0, 122.0
    step_x = 928.0 / n_cols
    cw = min(22.0, step_x - 5.0)
    ch = 11.0
    cells: list[str] = []
    for wi, week in enumerate(vis):
        x = gx + wi * step_x
        for day in week["contributionDays"]:
            wd = int(day["weekday"])
            y = gy + wd * 14.0
            lv = level_map.get(day["contributionLevel"], 0)
            cells.append(
                f'<rect x="{x:.1f}" y="{y:.1f}" width="{cw:.1f}" height="{ch:.1f}" '
                f'rx="3" fill="{t["heat"][lv]}" stroke="{t["heat_stroke"]}" stroke-width="0.4"/>'
            )

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 242" width="1000" height="242" role="img" aria-label="Languages and recent activity">
  <defs>
    {glass_defs(uid, t, "#38bdf8", "#10b981", 1000, 242, 20)}
    <clipPath id="lbar-{mode}"><rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="4"/></clipPath>
  </defs>
  {glass_shell_open(uid, 1000, 242)}

  <text x="36" y="30" font-family="{SANS}" font-size="13.5" font-weight="700" fill="{t["fg"]}">Languages</text>
  <text x="964" y="30" text-anchor="end" font-family="{MONO}" font-size="10.2" fill="{t["dim"]}">by code bytes across public repos</text>
  <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="4" fill="{t["bar_bg"]}"/>
  <g clip-path="url(#lbar-{mode})">{"".join(segs)}</g>
  {"".join(legend)}

  <line x1="36" y1="88" x2="964" y2="88" stroke="{t["divider"]}" stroke-width="1"/>

  <text x="36" y="111" font-family="{SANS}" font-size="13.5" font-weight="700" fill="{t["fg"]}">Recent Activity</text>
  <text x="964" y="111" text-anchor="end" font-family="{MONO}" font-size="10.2" fill="{t["dim"]}">{total:,} contributions in last year  &#183;  peak {peak} / day</text>
  {"".join(cells)}
  {glass_shell_close(t, 1000, 242, 20)}
</svg>
"""
