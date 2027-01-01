"""Project spotlight, Bento cards, tech stack, and active heatmap SVG renderers."""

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
    icon_glyph,
    star_svg,
    wrap_lines,
)


def _mini_ui_paperbat(t: dict[str, Any]) -> str:
    """Miniature pure-SVG Paperbat desktop studio mockup."""
    return (
        f'<rect x="576" y="26" width="394" height="184" rx="14" fill="{t["win_bg"]}" stroke="{t["border"]}" stroke-width="1.1"/>'
        f'<rect x="576" y="26" width="394" height="28" rx="14" fill="{t["win_bar"]}"/>'
        f'<rect x="576" y="42" width="394" height="12" fill="{t["win_bar"]}"/>'
        '<circle cx="593" cy="40" r="3.6" fill="#ef4444"/>'
        '<circle cx="605" cy="40" r="3.6" fill="#f59e0b"/>'
        '<circle cx="617" cy="40" r="3.6" fill="#22c55e"/>'
        f'<rect x="646" y="33" width="174" height="14" rx="7" fill="{t["inner"]}" stroke="{t["border"]}" stroke-width="0.8"/>'
        f'<text x="733" y="43" text-anchor="middle" font-family="{MONO}" font-size="7.8" fill="{t["muted"]}">paperbat  &#183;  contract.pdf</text>'
        f'<rect x="880" y="32" width="76" height="16" rx="8" fill="#e5484d" fill-opacity="0.18"/>'
        '<text x="918" y="42.8" text-anchor="middle" font-family="' + MONO + '" font-size="7.5" font-weight="600" fill="#e5484d">7.23 MB</text>'
        # Left thumbnail rail
        f'<rect x="588" y="64" width="52" height="134" rx="8" fill="{t["inner"]}" stroke="{t["border_soft"]}" stroke-width="0.8"/>'
        f'<rect x="596" y="72" width="36" height="36" rx="4" fill="{t["win_page"]}" stroke="#e5484d" stroke-width="1.3"/>'
        f'<rect x="601" y="80" width="26" height="2.5" rx="1" fill="#e5484d"/>'
        f'<rect x="601" y="86" width="20" height="2" rx="1" fill="{t["win_line"]}"/>'
        f'<rect x="601" y="92" width="23" height="2" rx="1" fill="{t["win_line"]}"/>'
        f'<rect x="596" y="114" width="36" height="36" rx="4" fill="{t["win_page"]}" fill-opacity="0.72"/>'
        f'<rect x="601" y="122" width="24" height="2" rx="1" fill="{t["win_line"]}"/>'
        f'<rect x="601" y="128" width="18" height="2" rx="1" fill="{t["win_line"]}"/>'
        f'<rect x="596" y="156" width="36" height="34" rx="4" fill="{t["win_page"]}" fill-opacity="0.5"/>'
        # Center PDF canvas
        f'<rect x="652" y="64" width="206" height="134" rx="8" fill="{t["inner"]}" stroke="{t["border_soft"]}" stroke-width="0.8"/>'
        f'<rect x="678" y="73" width="154" height="116" rx="5" fill="{t["win_page"]}"/>'
        '<rect x="692" y="85" width="76" height="5" rx="2" fill="#e5484d" fill-opacity="0.88"/>'
        f'<rect x="692" y="96" width="126" height="3" rx="1.5" fill="{t["win_line"]}"/>'
        f'<rect x="692" y="104" width="112" height="3" rx="1.5" fill="{t["win_line"]}"/>'
        f'<rect x="692" y="112" width="120" height="3" rx="1.5" fill="{t["win_line"]}"/>'
        '<rect x="692" y="124" width="126" height="24" rx="4" fill="#e5484d" fill-opacity="0.12" stroke="#e5484d" stroke-opacity="0.55" stroke-width="1"/>'
        '<path d="M704 140 C714 128, 722 146, 734 134 C742 126, 750 142, 762 135 C772 130, 780 139, 792 134" fill="none" stroke="#e5484d" stroke-width="1.8" stroke-linecap="round"/>'
        f'<rect x="692" y="158" width="90" height="3" rx="1.5" fill="{t["win_line"]}"/>'
        f'<rect x="692" y="166" width="108" height="3" rx="1.5" fill="{t["win_line"]}"/>'
        # Right inspector panel
        f'<rect x="869" y="64" width="89" height="134" rx="8" fill="{t["inner"]}" stroke="{t["border_soft"]}" stroke-width="0.8"/>'
        f'<text x="879" y="80" font-family="{MONO}" font-size="7.2" font-weight="700" fill="{t["dim"]}">TOOLS</text>'
        f'<rect x="879" y="88" width="69" height="16" rx="4" fill="#e5484d" fill-opacity="0.18"/>'
        f'<text x="913" y="99" text-anchor="middle" font-family="{MONO}" font-size="7.2" fill="#e5484d">OCR Offline</text>'
        f'<rect x="879" y="110" width="69" height="16" rx="4" fill="{t["glass"]}"/>'
        f'<text x="913" y="121" text-anchor="middle" font-family="{MONO}" font-size="7.2" fill="{t["muted"]}">46 CLI cmds</text>'
        f'<rect x="879" y="132" width="69" height="16" rx="4" fill="{t["glass"]}"/>'
        f'<text x="913" y="143" text-anchor="middle" font-family="{MONO}" font-size="7.2" fill="{t["muted"]}">44 MCP tools</text>'
        f'<rect x="879" y="154" width="69" height="16" rx="4" fill="{t["glass"]}"/>'
        f'<text x="913" y="165" text-anchor="middle" font-family="{MONO}" font-size="7.2" fill="{t["muted"]}">Sign &amp; Redact</text>'
        f'<circle cx="887" cy="183" r="3" fill="#10b981"/>'
        f'<text x="895" y="186" font-family="{MONO}" font-size="7" fill="#10b981">100% Local</text>'
    )


def render_flagship_paperbat(repo: dict[str, Any], downloads: int, mode: str) -> str:
    t = THEMES[mode]
    stars = int(repo["stargazerCount"])
    forks = int(repo["forkCount"])
    dl_txt = fmt_compact(downloads)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 236" width="1000" height="236" role="img" aria-label="Paperbat Flagship Project">
  <defs>
    <clipPath id="fp-clip-{mode}">
      <rect x="0.75" y="0.75" width="998.5" height="234.5" rx="20"/>
    </clipPath>
    <radialGradient id="fp-g1-{mode}" cx="0.06" cy="0.18" r="0.52">
      <stop offset="0%" stop-color="#e5484d" stop-opacity="{t["glow_op"]}"/>
      <stop offset="100%" stop-color="{t["bg"]}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="fp-g2-{mode}" cx="0.88" cy="0.86" r="0.48">
      <stop offset="0%" stop-color="#8b5cf6" stop-opacity="{t["glow_soft"]}"/>
      <stop offset="100%" stop-color="{t["bg"]}" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <g clip-path="url(#fp-clip-{mode})">
    <rect width="1000" height="236" fill="{t["bg"]}"/>
    <rect width="1000" height="236" fill="url(#fp-g1-{mode})"/>
    <rect width="1000" height="236" fill="url(#fp-g2-{mode})"/>
    <rect x="0" y="0" width="1000" height="2.8" fill="#e5484d"/>

    <rect x="30" y="28" width="186" height="24" rx="12" fill="#e5484d" fill-opacity="0.15" stroke="#e5484d" stroke-opacity="0.38" stroke-width="0.9"/>
    {star_svg(42, 34, "#e5484d", 0.68)}
    <text x="56" y="43.5" font-family="{MONO}" font-size="9.2" font-weight="700" letter-spacing="0.6" fill="#e5484d">FLAGSHIP &#183; #1 STARRED</text>

    <rect x="30" y="66" width="42" height="42" rx="12" fill="#e5484d" fill-opacity="0.15" stroke="#e5484d" stroke-opacity="0.35" stroke-width="1"/>
    {icon_glyph("doc", 51, 87, "#e5484d", 1.28)}
    <text x="84" y="88" font-family="{SANS}" font-size="29" font-weight="800" letter-spacing="-0.8" fill="{t["fg"]}">paperbat</text>
    <text x="84" y="106" font-family="{MONO}" font-size="10.4" fill="{t["dim"]}">Rust &#183; Tauri 2 &#183; Leptos WASM &#183; Offline OCR</text>

    <text x="30" y="136" font-family="{SANS}" font-size="14" fill="{t["muted"]}">Free, offline PDF editor built in pure Rust. Edit, sign, redact, OCR, and</text>
    <text x="30" y="156" font-family="{SANS}" font-size="14" fill="{t["muted"]}">automate PDFs with a 7.23 MB app, 46-command CLI, and 44-tool MCP.</text>

    <!-- Metric pills -->
    <rect x="30" y="178" width="84" height="30" rx="9" fill="{t["inner"]}" stroke="{t["border"]}" stroke-width="0.9"/>
    {star_svg(42, 187, "#eab308", 0.72)}
    <text x="57" y="197" font-family="{MONO}" font-size="11" font-weight="700" fill="{t["fg"]}">{stars:,}</text>

    <rect x="122" y="178" width="68" height="30" rx="9" fill="{t["inner"]}" stroke="{t["border"]}" stroke-width="0.9"/>
    {fork_svg(133, 187, t["muted"], 0.72)}
    <text x="148" y="197" font-family="{MONO}" font-size="11" font-weight="600" fill="{t["fg2"]}">{forks}</text>

    <rect x="198" y="178" width="96" height="30" rx="9" fill="{t["inner"]}" stroke="{t["border"]}" stroke-width="0.9"/>
    {icon_glyph("download", 214, 193, "#10b981", 0.76)}
    <text x="226" y="197" font-family="{MONO}" font-size="11" font-weight="700" fill="#10b981">{esc(dl_txt)}</text>

    <rect x="302" y="178" width="84" height="30" rx="9" fill="{t["inner"]}" stroke="{t["border"]}" stroke-width="0.9"/>
    <circle cx="319" cy="193" r="4.2" fill="{LANG_COLORS['Rust']}"/>
    <text x="331" y="197" font-family="{MONO}" font-size="11" font-weight="600" fill="{t["fg2"]}">Rust</text>

    <rect x="394" y="178" width="144" height="30" rx="9" fill="#e5484d"/>
    <text x="456" y="197" text-anchor="middle" font-family="{SANS}" font-size="11.5" font-weight="700" fill="#ffffff">Explore repo</text>
    {arrow_up_right(513, 187, "#ffffff")}

    {_mini_ui_paperbat(t)}
  </g>
  <rect x="0.75" y="0.75" width="998.5" height="234.5" rx="20" fill="none" stroke="{t["border"]}" stroke-width="1.2"/>
</svg>
"""


def _mini_preview_systems(kind: str, accent: str, t: dict[str, Any]) -> str:
    if kind == "pulse":
        rows = [
            ("200", "#10b981", "POST /v1/messages", 86, "14ms"),
            ("SSE", "#f97316", "GET  /stream/chat", 132, "live"),
            ("gRPC", "#38bdf8", "grpc.Health/Check", 52, "3ms"),
        ]
        out = []
        for i, (code, col, path, bw, ms) in enumerate(rows):
            ry = 132 + i * 19
            out.append(
                f'<rect x="28" y="{ry - 9}" width="32" height="14" rx="4" fill="{col}" fill-opacity="0.18"/>'
                f'<text x="44" y="{ry + 1}" text-anchor="middle" font-family="{MONO}" font-size="7.4" font-weight="700" fill="{col}">{code}</text>'
                f'<text x="68" y="{ry + 1}" font-family="{MONO}" font-size="8.0" fill="{t["fg2"]}">{path}</text>'
                f'<rect x="196" y="{ry - 4}" width="{bw * 0.45:.0f}" height="5" rx="2.5" fill="{col}" fill-opacity="0.8"/>'
                f'<text x="294" y="{ry + 1}" text-anchor="end" font-family="{MONO}" font-size="7.6" fill="{t["dim"]}">{ms}</text>'
            )
        return (
            f'<rect x="18" y="116" width="286" height="68" rx="10" fill="{t["inner"]}" stroke="{t["border_soft"]}" stroke-width="0.9"/>'
            + "".join(out)
        )
    if kind == "cpu":
        metrics = [("CPU", 0.42, "#dea584", "42°C"), ("GPU", 0.58, "#f59e0b", "58°C"), ("RAM", 0.64, "#38bdf8", "64%")]
        out = []
        for i, (lbl, frac, col, val) in enumerate(metrics):
            ry = 132 + i * 19
            out.append(
                f'<text x="30" y="{ry + 1}" font-family="{MONO}" font-size="8.0" font-weight="700" fill="{t["dim"]}">{lbl}</text>'
                f'<rect x="64" y="{ry - 5}" width="186" height="7" rx="3.5" fill="{t["bar_bg"]}"/>'
                f'<rect x="64" y="{ry - 5}" width="{186 * frac:.1f}" height="7" rx="3.5" fill="{col}"/>'
                f'<text x="292" y="{ry + 1}" text-anchor="end" font-family="{MONO}" font-size="8.0" fill="{col}">{val}</text>'
            )
        return (
            f'<rect x="18" y="116" width="286" height="68" rx="10" fill="{t["inner"]}" stroke="{t["border_soft"]}" stroke-width="0.9"/>'
            + "".join(out)
        )
    return (
        f'<rect x="18" y="116" width="286" height="68" rx="10" fill="{t["inner"]}" stroke="{t["border_soft"]}" stroke-width="0.9"/>'
        f'<rect x="28" y="126" width="114" height="48" rx="6" fill="{t["glass"]}" stroke="{t["border_soft"]}" stroke-width="0.8"/>'
        f'<text x="38" y="140" font-family="{MONO}" font-size="7.5" font-weight="700" fill="{t["dim"]}">LOCAL</text>'
        f'<rect x="38" y="147" width="84" height="5" rx="2.5" fill="{accent}"/>'
        f'<rect x="38" y="157" width="60" height="5" rx="2.5" fill="{t["bar_bg"]}"/>'
        f'<path d="M150 144h22M166 139l6 5-6 5" fill="none" stroke="{accent}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<path d="M172 158h-22M156 153l-6 5 6 5" fill="none" stroke="#10b981" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<rect x="180" y="126" width="114" height="48" rx="6" fill="{t["glass"]}" stroke="{t["border_soft"]}" stroke-width="0.8"/>'
        f'<text x="190" y="140" font-family="{MONO}" font-size="7.5" font-weight="700" fill="{t["dim"]}">SFTP / R2</text>'
        f'<rect x="190" y="147" width="84" height="5" rx="2.5" fill="#10b981"/>'
        f'<rect x="190" y="157" width="72" height="5" rx="2.5" fill="{accent}" fill-opacity="0.7"/>'
    )


def render_systems_card(
    repo: dict[str, Any],
    tag: str,
    accent: str,
    kind: str,
    desc: str,
    mode: str,
) -> str:
    t = THEMES[mode]
    name = repo["name"]
    stars = int(repo["stargazerCount"])
    forks = int(repo["forkCount"])
    lang = (repo.get("primaryLanguage") or {}).get("name") or "Rust"
    lang_col = LANG_COLORS.get(lang, accent)
    updated = fmt_month_year(repo.get("pushedAt"))
    lines = wrap_lines(desc, width=45, max_lines=2)
    desc_svg = "".join(
        f'<text x="18" y="{80 + i * 17}" font-family="{SANS}" font-size="11.9" fill="{t["muted"]}">{esc(ln)}</text>'
        for i, ln in enumerate(lines)
    )
    meta_parts = [
        f'<circle cx="23" cy="206" r="4" fill="{lang_col}"/>',
        f'<text x="32" y="210" font-family="{MONO}" font-size="10.2" fill="{t["muted"]}">{esc(lang)}</text>',
    ]
    mx = 32 + len(lang) * 6.4 + 14
    if stars > 0:
        meta_parts.append(star_svg(mx, 200.5, t["muted"], 0.68))
        meta_parts.append(f'<text x="{mx + 14:.1f}" y="210" font-family="{MONO}" font-size="10.2" fill="{t["muted"]}">{stars}</text>')
        mx += 14 + len(str(stars)) * 6.5 + 12
    if forks > 0:
        meta_parts.append(fork_svg(mx, 200.5, t["muted"], 0.68))
        meta_parts.append(f'<text x="{mx + 14:.1f}" y="210" font-family="{MONO}" font-size="10.2" fill="{t["muted"]}">{forks}</text>')

    tag_w = max(56, len(tag) * 6.1 + 18)
    tag_x = 304 - tag_w
    slug = name.lower().replace("_", "-")
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 322 228" width="322" height="228" role="img" aria-label="{esc(name)}">
  <defs>
    <clipPath id="sc-{slug}-{mode}"><rect x="0.75" y="0.75" width="320.5" height="226.5" rx="16"/></clipPath>
    <radialGradient id="sg-{slug}-{mode}" cx="0.1" cy="0.1" r="0.65">
      <stop offset="0%" stop-color="{accent}" stop-opacity="{t["glow_op"]}"/>
      <stop offset="100%" stop-color="{t["bg"]}" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <g clip-path="url(#sc-{slug}-{mode})">
    <rect width="322" height="228" fill="{t["bg"]}"/>
    <rect width="322" height="228" fill="url(#sg-{slug}-{mode})"/>
    <rect x="0" y="0" width="322" height="2.4" fill="{accent}"/>
    <rect x="18" y="20" width="32" height="32" rx="9" fill="{accent}" fill-opacity="0.16" stroke="{accent}" stroke-opacity="0.35" stroke-width="0.9"/>
    {icon_glyph(kind, 34, 36, accent, 1.02)}
    <text x="59" y="42" font-family="{SANS}" font-size="17" font-weight="800" letter-spacing="-0.3" fill="{t["fg"]}">{esc(name)}</text>
    <rect x="{tag_x:.1f}" y="25" width="{tag_w:.1f}" height="21" rx="6" fill="{t["pill_bg"]}" stroke="{t["pill_border"]}" stroke-width="0.9"/>
    <text x="{tag_x + tag_w / 2:.1f}" y="38.5" text-anchor="middle" font-family="{MONO}" font-size="8.4" font-weight="700" letter-spacing="0.4" fill="{accent}">{esc(tag)}</text>
    {desc_svg}
    {_mini_preview_systems(kind, accent, t)}
    {"".join(meta_parts)}
    <text x="304" y="210" text-anchor="end" font-family="{MONO}" font-size="9.6" fill="{t["dim"]}">{esc(updated)}</text>
  </g>
  <rect x="0.75" y="0.75" width="320.5" height="226.5" rx="16" fill="none" stroke="{t["border"]}" stroke-width="1.1"/>
</svg>
"""


def render_blood_card(
    repo: dict[str, Any],
    tag: str,
    accent: str,
    kind: str,
    desc: str,
    mode: str,
) -> str:
    t = THEMES[mode]
    name = repo["name"]
    stars = int(repo["stargazerCount"])
    lang = (repo.get("primaryLanguage") or {}).get("name") or "Rust"
    lang_col = LANG_COLORS.get(lang, accent)
    updated = fmt_month_year(repo.get("pushedAt"))
    lines = wrap_lines(desc, width=62, max_lines=2)
    desc_svg = "".join(
        f'<text x="22" y="{78 + i * 17}" font-family="{SANS}" font-size="12.4" fill="{t["muted"]}">{esc(ln)}</text>'
        for i, ln in enumerate(lines)
    )
    if kind == "drop":
        preview = (
            f'<rect x="22" y="114" width="448" height="36" rx="9" fill="{t["inner"]}" stroke="{t["border_soft"]}" stroke-width="0.9"/>'
            f'<text x="36" y="136" font-family="{MONO}" font-size="9.8" fill="#10b981">$</text>'
            f'<text x="48" y="136" font-family="{MONO}" font-size="9.8" fill="{t["fg2"]}">bloodup doctor</text>'
            f'<rect x="172" y="124" width="60" height="16" rx="4" fill="#10b981" fill-opacity="0.16"/>'
            f'<text x="202" y="135" text-anchor="middle" font-family="{MONO}" font-size="7.8" font-weight="600" fill="#10b981">AVX2 ok</text>'
            f'<rect x="240" y="124" width="64" height="16" rx="4" fill="#10b981" fill-opacity="0.16"/>'
            f'<text x="272" y="135" text-anchor="middle" font-family="{MONO}" font-size="7.8" font-weight="600" fill="#10b981">v1/pkgs</text>'
            f'<rect x="312" y="124" width="70" height="16" rx="4" fill="{accent}" fill-opacity="0.16"/>'
            f'<text x="347" y="135" text-anchor="middle" font-family="{MONO}" font-size="7.8" font-weight="600" fill="{accent}">Action @v1</text>'
            f'<text x="456" y="135.5" text-anchor="end" font-family="{MONO}" font-size="8.6" fill="{t["dim"]}">2.19 MB</text>'
        )
    else:
        preview = (
            f'<rect x="22" y="114" width="448" height="36" rx="9" fill="{t["inner"]}" stroke="{t["border_soft"]}" stroke-width="0.9"/>'
            f'<text x="36" y="135.5" font-family="{MONO}" font-size="8.8" fill="{t["dim"]}">scale</text>'
            f'<rect x="74" y="128" width="96" height="6" rx="3" fill="{accent}"/>'
            f'<text x="176" y="135.5" font-family="{MONO}" font-size="8.8" font-weight="700" fill="{accent}">511x</text>'
            f'<text x="218" y="135.5" font-family="{MONO}" font-size="8.8" fill="{t["dim"]}">dot</text>'
            f'<rect x="246" y="128" width="54" height="6" rx="3" fill="#38bdf8"/>'
            f'<text x="306" y="135.5" font-family="{MONO}" font-size="8.8" font-weight="700" fill="#38bdf8">76.8x</text>'
            f'<rect x="360" y="124" width="98" height="16" rx="4" fill="#10b981" fill-opacity="0.16"/>'
            f'<text x="409" y="135" text-anchor="middle" font-family="{MONO}" font-size="7.8" font-weight="600" fill="#10b981">v1.0.0 &#183; abi3</text>'
        )
    tag_w = max(72, len(tag) * 6.2 + 20)
    tag_x = 470 - tag_w
    slug = name.lower().replace("_", "-")
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 492 188" width="492" height="188" role="img" aria-label="{esc(name)}">
  <defs>
    <clipPath id="bc-{slug}-{mode}"><rect x="0.75" y="0.75" width="490.5" height="186.5" rx="16"/></clipPath>
    <radialGradient id="bg-{slug}-{mode}" cx="0.08" cy="0.15" r="0.58">
      <stop offset="0%" stop-color="{accent}" stop-opacity="{t["glow_op"]}"/>
      <stop offset="100%" stop-color="{t["bg"]}" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <g clip-path="url(#bc-{slug}-{mode})">
    <rect width="492" height="188" fill="{t["bg"]}"/>
    <rect width="492" height="188" fill="url(#bg-{slug}-{mode})"/>
    <rect x="0" y="0" width="492" height="2.4" fill="{accent}"/>
    <rect x="22" y="19" width="32" height="32" rx="9" fill="{accent}" fill-opacity="0.16" stroke="{accent}" stroke-opacity="0.35" stroke-width="0.9"/>
    {icon_glyph(kind, 38, 35, accent, 1.02)}
    <text x="64" y="41" font-family="{SANS}" font-size="18" font-weight="800" letter-spacing="-0.3" fill="{t["fg"]}">{esc(name)}</text>
    <rect x="{tag_x:.1f}" y="24" width="{tag_w:.1f}" height="21" rx="6" fill="{t["pill_bg"]}" stroke="{t["pill_border"]}" stroke-width="0.9"/>
    <text x="{tag_x + tag_w / 2:.1f}" y="37.5" text-anchor="middle" font-family="{MONO}" font-size="8.4" font-weight="700" letter-spacing="0.4" fill="{accent}">{esc(tag)}</text>
    {desc_svg}
    {preview}
    <circle cx="27" cy="168" r="4" fill="{lang_col}"/>
    <text x="36" y="172" font-family="{MONO}" font-size="10.2" fill="{t["muted"]}">{esc(lang)}</text>
    {star_svg(96, 162.5, t["muted"], 0.68) if stars > 0 else ""}
    {f'<text x="110" y="172" font-family="{MONO}" font-size="10.2" fill="{t["muted"]}">{stars}</text>' if stars > 0 else ""}
    <text x="470" y="172" text-anchor="end" font-family="{MONO}" font-size="9.6" fill="{t["dim"]}">Updated {esc(updated)}</text>
  </g>
  <rect x="0.75" y="0.75" width="490.5" height="186.5" rx="16" fill="none" stroke="{t["border"]}" stroke-width="1.1"/>
</svg>
"""


def render_game_card(
    repo: dict[str, Any],
    tag: str,
    accent: str,
    desc: str,
    mode: str,
) -> str:
    t = THEMES[mode]
    name = repo["name"]
    stars = int(repo["stargazerCount"])
    lang = (repo.get("primaryLanguage") or {}).get("name") or "Luau"
    lang_col = LANG_COLORS.get(lang, accent)
    updated = fmt_month_year(repo.get("pushedAt"))
    display_name = name.replace("-", " ").replace("_", " ")
    lines = wrap_lines(desc, width=45, max_lines=2)
    desc_svg = "".join(
        f'<text x="18" y="{79 + i * 16.5}" font-family="{SANS}" font-size="11.7" fill="{t["muted"]}">{esc(ln)}</text>'
        for i, ln in enumerate(lines)
    )
    tag_w = max(54, len(tag) * 5.8 + 16)
    tag_x = 304 - tag_w
    slug = name.lower().replace("_", "-")
    title_size = 13.0 if len(display_name) > 16 else 14.5
    stars_block = (
        f'    {star_svg(82, 132.5, t["muted"], 0.66)}\n'
        f'    <text x="95" y="141.5" font-family="{MONO}" font-size="10.0" fill="{t["muted"]}">{stars}</text>\n'
        if stars > 0
        else ""
    )
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 322 158" width="322" height="158" role="img" aria-label="{esc(display_name)}">
  <defs>
    <clipPath id="gc-{slug}-{mode}"><rect x="0.75" y="0.75" width="320.5" height="156.5" rx="16"/></clipPath>
    <radialGradient id="gg-{slug}-{mode}" cx="0.1" cy="0.12" r="0.65">
      <stop offset="0%" stop-color="{accent}" stop-opacity="{t["glow_op"]}"/>
      <stop offset="100%" stop-color="{t["bg"]}" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <g clip-path="url(#gc-{slug}-{mode})">
    <rect width="322" height="158" fill="{t["bg"]}"/>
    <rect width="322" height="158" fill="url(#gg-{slug}-{mode})"/>
    <rect x="0" y="0" width="322" height="2.4" fill="{accent}"/>
    <rect x="18" y="19" width="30" height="30" rx="8" fill="{accent}" fill-opacity="0.16" stroke="{accent}" stroke-opacity="0.35" stroke-width="0.9"/>
    {icon_glyph("pad", 33, 34, accent, 0.96)}
    <text x="55" y="38.5" font-family="{SANS}" font-size="{title_size}" font-weight="700" letter-spacing="-0.2" fill="{t["fg"]}">{esc(display_name)}</text>
    <rect x="{tag_x:.1f}" y="23" width="{tag_w:.1f}" height="20" rx="5" fill="{t["pill_bg"]}" stroke="{t["pill_border"]}" stroke-width="0.9"/>
    <text x="{tag_x + tag_w / 2:.1f}" y="36" text-anchor="middle" font-family="{MONO}" font-size="8.0" font-weight="700" fill="{accent}">{esc(tag)}</text>
    {desc_svg}
    <rect x="18" y="116" width="286" height="4" rx="2" fill="{t["bar_bg"]}"/>
    <rect x="18" y="116" width="214" height="4" rx="2" fill="{accent}"/>
    <circle cx="23" cy="138" r="3.8" fill="{lang_col}"/>
    <text x="32" y="141.5" font-family="{MONO}" font-size="10.0" fill="{t["muted"]}">{esc(lang)}</text>
{stars_block}    <text x="304" y="141.5" text-anchor="end" font-family="{MONO}" font-size="9.5" fill="{t["dim"]}">{esc(updated)}</text>
  </g>
  <rect x="0.75" y="0.75" width="320.5" height="156.5" rx="16" fill="none" stroke="{t["border"]}" stroke-width="1.1"/>
</svg>
"""


def render_stack(mode: str) -> str:
    t = THEMES[mode]
    cols = [
        ("SYSTEMS & NATIVE", "#e5484d", ["Rust 2024", "Tauri 2", "Leptos", "C11 abi3", "MCP"]),
        ("GAME DEV & 3D", "#38bdf8", ["Luau", "Roblox", "Rojo", "Unity C#", "Blender"]),
        ("FULL-STACK WEB", "#eab308", ["TypeScript", "React", "Vue", "Laravel", "PostgreSQL"]),
        ("TOOLING & INFRA", "#a855f7", ["Python", "Git", "Docker", "PowerShell", "Blood"]),
    ]
    panels: list[str] = []
    for i, (title, accent, items) in enumerate(cols):
        px = 18 + i * 244
        panels.append(
            f'<rect x="{px}" y="18" width="232" height="92" rx="13" fill="{t["inner"]}" stroke="{t["border_soft"]}" stroke-width="0.9"/>'
            f'<circle cx="{px + 16}" cy="35" r="3.4" fill="{accent}"/>'
            f'<text x="{px + 25}" y="38.5" font-family="{MONO}" font-size="9.0" font-weight="700" letter-spacing="0.5" fill="{t["dim"]}">{esc(title)}</text>'
        )
        cx, cy = px + 12, 50
        for item in items:
            pw = max(46, len(item) * 6.0 + 18)
            if cx + pw > px + 222:
                cx = px + 12
                cy += 26
            panels.append(
                f'<rect x="{cx}" y="{cy}" width="{pw:.0f}" height="20" rx="6" fill="{t["bg2"]}" stroke="{t["border"]}" stroke-width="0.8"/>'
                f'<text x="{cx + pw / 2:.1f}" y="{cy + 13.5}" text-anchor="middle" font-family="{SANS}" font-size="9.8" font-weight="600" fill="{t["fg2"]}">{esc(item)}</text>'
            )
            cx += pw + 6
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 128" width="1000" height="128" role="img" aria-label="Tech Stack Bento">
  <rect x="0.75" y="0.75" width="998.5" height="126.5" rx="18" fill="{t["bg"]}"/>
  {"".join(panels)}
  <rect x="0.75" y="0.75" width="998.5" height="126.5" rx="18" fill="none" stroke="{t["border"]}" stroke-width="1.1"/>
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
    cal = data["contributionsCollection"]["contributionCalendar"]
    all_weeks = cal["weeks"]
    total = int(cal["totalContributions"])
    all_days = [d for w in all_weeks for d in w["contributionDays"]]
    active_days = sum(1 for d in all_days if int(d["contributionCount"]) > 0)
    peak = max((int(d["contributionCount"]) for d in all_days), default=0)

    # Trim to last 36 active weeks so there is no empty gray desert on the left.
    vis_weeks = all_weeks[-36:]
    n_cols = len(vis_weeks)
    grid_x = 24.0
    grid_y = 48.0
    cell = 11.2
    gap = 4.0
    total_w = n_cols * (cell + gap) - gap
    # Stretch slightly using horizontal cell step so 36 weeks spans width cleanly.
    step_x = (952.0 - cell) / max(1, n_cols - 1)
    cell_w = min(21.0, step_x - 4.0)
    cell_h = 11.0
    step_y = 14.0

    cells: list[str] = []
    for wi, week in enumerate(vis_weeks):
        x = grid_x + wi * step_x
        for day in week["contributionDays"]:
            wd = int(day["weekday"])
            y = grid_y + wd * step_y
            lv = level_map.get(day["contributionLevel"], 0)
            fill = t["heat"][lv]
            cells.append(
                f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell_w:.1f}" height="{cell_h:.1f}" '
                f'rx="3" fill="{fill}" stroke="{t["heat_stroke"]}" stroke-width="0.45"/>'
            )

    # Highlighted snake trail accent across the most active mid-right band.
    snake_nodes = [(14, 3), (15, 3), (16, 3), (16, 4), (17, 4), (18, 4)]
    snake_svg = []
    for idx, (wi, wd) in enumerate(snake_nodes):
        if wi < n_cols:
            sx = grid_x + wi * step_x
            sy = grid_y + wd * step_y
            col = t["snake_head"] if idx == len(snake_nodes) - 1 else t["snake_tail"]
            op = 0.45 + idx * 0.11
            snake_svg.append(
                f'<rect x="{sx:.1f}" y="{sy:.1f}" width="{cell_w:.1f}" height="{cell_h:.1f}" '
                f'rx="3" fill="{col}" fill-opacity="{op:.2f}"/>'
            )

    start_lbl = vis_weeks[0]["contributionDays"][0]["date"]
    end_lbl = vis_weeks[-1]["contributionDays"][-1]["date"]
    legend_x = 842.0
    legend = [
        f'<text x="{legend_x - 6:.1f}" y="160.5" text-anchor="end" font-family="{MONO}" font-size="9" fill="{t["dim"]}">Less</text>'
    ]
    for i, col in enumerate(t["heat"]):
        legend.append(
            f'<rect x="{legend_x + i * 15:.1f}" y="152" width="11" height="10" rx="2.5" '
            f'fill="{col}" stroke="{t["heat_stroke"]}" stroke-width="0.45"/>'
        )
    legend.append(
        f'<text x="{legend_x + 78:.1f}" y="160.5" font-family="{MONO}" font-size="9" fill="{t["dim"]}">More</text>'
    )
    _ = total_w

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 174" width="1000" height="174" role="img" aria-label="Contribution Activity Heatmap">
  <rect x="0.75" y="0.75" width="998.5" height="172.5" rx="18" fill="{t["bg"]}"/>
  <text x="24" y="31" font-family="{SANS}" font-size="14" font-weight="700" fill="{t["fg"]}">Contribution Activity</text>
  <text x="976" y="31" text-anchor="end" font-family="{MONO}" font-size="10.0" fill="{t["muted"]}">{total:,} total &#183; {active_days} active days &#183; peak {peak} / day</text>
  {"".join(cells)}
  {"".join(snake_svg)}
  <text x="24" y="160.5" font-family="{MONO}" font-size="9.0" fill="{t["dim"]}">{esc(start_lbl)}</text>
  <text x="500" y="160.5" text-anchor="middle" font-family="{MONO}" font-size="9.0" fill="{t["dim"]}">showing last 36 active weeks</text>
  <text x="780" y="160.5" text-anchor="end" font-family="{MONO}" font-size="9.0" fill="{t["dim"]}">{esc(end_lbl)}</text>
  {"".join(legend)}
  <rect x="0.75" y="0.75" width="998.5" height="172.5" rx="18" fill="none" stroke="{t["border"]}" stroke-width="1.1"/>
</svg>
"""
