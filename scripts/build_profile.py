#!/usr/bin/env python3
"""Generate clean, data-driven dark/light SVG profile cards for TargetZero1.

Usage:
    python scripts/build_profile.py

Requires `gh` CLI authenticated to GitHub (stdlib Python only, zero Actions).
"""

import html
import json
import os
import subprocess
import textwrap
import xml.etree.ElementTree as ET
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")
os.makedirs(ASSETS, exist_ok=True)

SHOWCASE = [
    (
        "paperbat",
        "RUST · DESKTOP / CLI / MCP",
        "Offline PDF editor in pure Rust. 7.23 MB Tauri + Leptos WASM app, 46-command CLI, 44-tool MCP server, and offline OCR.",
    ),
    (
        "rustbat",
        "RUST · NETWORK / MCP",
        "Local-first, zero-UAC MITM HTTP/2, gRPC, WebSocket, GraphQL, and AI traffic studio (3.58 MB, CLI & 14-tool MCP).",
    ),
    (
        "rust-z",
        "RUST · HARDWARE / MCP",
        "Zero-kernel-driver Windows hardware studio with 3D PBR inspector, sensors matrix, stress lab, CLI, and 14-tool MCP.",
    ),
    (
        "fery",
        "RUST · CLOUD TRANSFER",
        "Pure-Rust, zero-adware SFTP, S3, and Cloudflare R2 file transfer engine and native desktop studio.",
    ),
    (
        "Fusion-Merge-Simulator",
        "ROBLOX · LUA GAME",
        "Personal Roblox simulator game built in Lua with merge progression loops, upgrade economies, and custom systems.",
    ),
    (
        "Bread-Factory-Tycoon",
        "ROBLOX · LUAU TYCOON",
        "Roblox tycoon built in Luau featuring production lines, economy curves, and modular Rojo architecture.",
    ),
    (
        "Fishing_Chef",
        "ROBLOX · GAME + WEB",
        "Roblox fishing and cooking game ecosystem paired with web companion and community tracking tools.",
    ),
    (
        "BUMDes",
        "FULL-STACK · WEB",
        "Village enterprise web platform built with JavaScript, HTML/CSS, and PostgreSQL (PLpgSQL).",
    ),
]

THEMES = {
    "dark": {
        "bg": "#0d1117",
        "card": "#12171e",
        "tile": "#161b22",
        "border": "#262c36",
        "divider": "#21262d",
        "grid": "#1c222b",
        "fg": "#e6edf3",
        "fg_dim": "#9ca6b3",
        "muted": "#7d8590",
        "tag_bg": "#181f28",
        "tag_border": "#2f3742",
        "tag_fg": "#adb6c2",
        "bar_bg": "#1c222b",
    },
    "light": {
        "bg": "#ffffff",
        "card": "#fafbfc",
        "tile": "#f3f5f8",
        "border": "#d8dee4",
        "divider": "#e1e6eb",
        "grid": "#eaeef2",
        "fg": "#1f2328",
        "fg_dim": "#4b5563",
        "muted": "#656d76",
        "tag_bg": "#f0f3f6",
        "tag_border": "#d0d7de",
        "tag_fg": "#4b5563",
        "bar_bg": "#e6ebf1",
    },
}

LANG_COLORS = {
    "Rust": "#dea584",
    "Lua": "#38bdf8",
    "Luau": "#0ea5e9",
    "JavaScript": "#d9b72b",
    "TypeScript": "#3178c6",
    "Blade": "#f7523f",
    "PHP": "#777bb4",
    "CSS": "#6e56cf",
    "HTML": "#e34c26",
    "Kotlin": "#a97bff",
    "Java": "#b07219",
    "Python": "#3572a5",
}

SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"


def esc(s: str) -> str:
    return html.escape(s, quote=False)


def clean_no_dashes(s: str) -> str:
    return s.replace("\u2014", "-").replace("\u2013", "-")


def fetch_data() -> dict:
    query = """
    query {
      user(login: "TargetZero1") {
        name
        login
        location
        createdAt
        followers { totalCount }
        repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
          totalCount
          nodes {
            name
            stargazerCount
            pushedAt
            primaryLanguage { name color }
            languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
              edges {
                size
                node { name }
              }
            }
          }
        }
        contributionsCollection {
          contributionCalendar { totalContributions }
        }
      }
    }
    """
    out = subprocess.check_output(
        ["gh", "api", "graphql", "-f", f"query={query}"],
        text=True,
        encoding="utf-8",
    )
    return json.loads(out)["data"]["user"]


def format_month_year(iso: str) -> str:
    dt = datetime.fromisoformat(iso.replace("Z", "+00:00"))
    return dt.strftime("%b %Y")


def build_lang_buckets(repos: list[dict]) -> list[tuple[str, float, str]]:
    raw = {}
    for r in repos:
        for edge in (r.get("languages") or {}).get("edges") or []:
            name = edge["node"]["name"]
            raw[name] = raw.get(name, 0) + edge["size"]

    buckets = {
        "JavaScript / TypeScript": 0,
        "PHP / Blade": 0,
        "Rust": 0,
        "Lua / Luau (Roblox)": 0,
        "CSS / SQL / Kotlin / Other": 0,
    }
    colors = {
        "JavaScript / TypeScript": "#d9b72b",
        "PHP / Blade": "#777bb4",
        "Rust": "#dea584",
        "Lua / Luau (Roblox)": "#38bdf8",
        "CSS / SQL / Kotlin / Other": "#6e7681",
    }

    for name, size in raw.items():
        if name in ("JavaScript", "TypeScript"):
            buckets["JavaScript / TypeScript"] += size
        elif name in ("PHP", "Blade"):
            buckets["PHP / Blade"] += size
        elif name == "Rust":
            buckets["Rust"] += size
        elif name in ("Lua", "Luau"):
            buckets["Lua / Luau (Roblox)"] += size
        else:
            buckets["CSS / SQL / Kotlin / Other"] += size

    total = sum(buckets.values()) or 1
    ordered = sorted(buckets.items(), key=lambda kv: kv[1], reverse=True)
    return [(k, v * 100.0 / total, colors[k]) for k, v in ordered]


def write_svg(filename: str, content: str) -> None:
    content = clean_no_dashes(content)
    assert "\u2014" not in content and "\u2013" not in content
    ET.fromstring(content)
    path = os.path.join(ASSETS, filename)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)
    print(f"Wrote {filename} ({len(content)} bytes)")


def render_header(data: dict, theme_name: str, t: dict) -> str:
    repos = data["repositories"]["nodes"]
    total_stars = sum(r["stargazerCount"] for r in repos)
    orig_count = data["repositories"]["totalCount"]
    contribs = data["contributionsCollection"]["contributionCalendar"]["totalContributions"]
    since = data["createdAt"][:4]
    name = esc(data["name"] or data["login"])
    handle = esc(data["login"])
    loc = esc(data["location"] or "Indonesia")

    tiles = [
        (f"{total_stars:,}", "STARS"),
        (f"{contribs:,}", "1Y COMMITS"),
        (str(orig_count), "ORIGINAL REPOS"),
    ]
    tiles_svg = []
    for i, (num, label) in enumerate(tiles):
        tx = 602 + i * 114
        tiles_svg.append(
            f'<rect x="{tx}" y="38" width="104" height="72" rx="10" fill="{t["tile"]}" stroke="{t["border"]}" stroke-width="1"/>'
            f'<text x="{tx + 52}" y="72" text-anchor="middle" font-family="{MONO}" font-size="20" font-weight="700" fill="{t["fg"]}">{esc(num)}</text>'
            f'<text x="{tx + 52}" y="93" text-anchor="middle" font-family="{MONO}" font-size="8.8" font-weight="600" letter-spacing="0.6" fill="{t["muted"]}">{esc(label)}</text>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 148" width="960" height="148" role="img" aria-label="{name} profile header">
  <defs>
    <clipPath id="hdr-clip">
      <rect x="0.75" y="0.75" width="958.5" height="146.5" rx="12"/>
    </clipPath>
    <pattern id="hdr-grid" width="32" height="32" patternUnits="userSpaceOnUse">
      <path d="M 32 0 L 0 0 0 32" fill="none" stroke="{t['grid']}" stroke-width="1"/>
    </pattern>
  </defs>
  <g clip-path="url(#hdr-clip)">
    <rect width="960" height="148" fill="{t['card']}"/>
    <rect width="960" height="148" fill="url(#hdr-grid)" opacity="0.55"/>
    <rect width="960" height="148" fill="{t['card']}" opacity="0.42"/>
    <text x="28" y="54" font-family="{SANS}" font-size="26" font-weight="700" letter-spacing="-0.4" fill="{t['fg']}">{name}</text>
    <text x="28" y="79" font-family="{MONO}" font-size="12" fill="{t['muted']}">@{handle}  ·  {loc}  ·  Universitas Negeri Malang  ·  since {since}</text>
    <text x="28" y="109" font-family="{MONO}" font-size="11.5" fill="{t['fg_dim']}">Roblox (Luau)  /  Unity (C#)  /  Rust Desktop &amp; MCP  /  Laravel &amp; React</text>
    {''.join(tiles_svg)}
  </g>
  <rect x="0.75" y="0.75" width="958.5" height="146.5" rx="12" fill="none" stroke="{t['border']}" stroke-width="1"/>
</svg>
"""


def render_telemetry(buckets: list[tuple[str, float, str]], theme_name: str, t: dict) -> str:
    bar_x = 28
    bar_w = 408
    bar_y = 48
    bar_h = 8
    segs = []
    cx = float(bar_x)
    for _, pct, color in buckets:
        w = max(4.0, bar_w * (pct / 100.0))
        segs.append(
            f'<rect x="{cx:.1f}" y="{bar_y}" width="{w:.1f}" height="{bar_h}" fill="{color}"/>'
        )
        cx += w

    rows = []
    for i, (label, pct, color) in enumerate(buckets):
        ry = 80 + i * 24
        rows.append(
            f'<circle cx="33" cy="{ry - 4}" r="4" fill="{color}"/>'
            f'<text x="46" y="{ry}" font-family="{SANS}" font-size="12" fill="{t["fg_dim"]}">{esc(label)}</text>'
            f'<text x="436" y="{ry}" text-anchor="end" font-family="{MONO}" font-size="11.5" fill="{t["fg"]}">{pct:4.1f}%</text>'
        )

    focus = [
        ("Game Dev", "Roblox Studio (Luau, Rojo), Unity (C#), Blender 3D"),
        ("Systems", "Rust 2024, Tauri 2, Leptos WASM, Zero-Driver Tools"),
        ("CLI & MCP", "Single-binary CLIs, Sandboxed MCP, PowerShell, Python"),
        ("Web & Mobile", "Laravel, PHP, React, TS, Vue, Postgres, Docker, Kotlin"),
    ]
    focus_svg = []
    for i, (k, v) in enumerate(focus):
        fy = 66 + i * 32
        focus_svg.append(
            f'<text x="504" y="{fy}" font-family="{MONO}" font-size="10.8" font-weight="600" fill="{t["muted"]}">{esc(k)}</text>'
            f'<text x="598" y="{fy}" font-family="{SANS}" font-size="12" fill="{t["fg"]}">{esc(v)}</text>'
        )
        if i < len(focus) - 1:
            focus_svg.append(
                f'<line x1="504" y1="{fy + 13}" x2="932" y2="{fy + 13}" stroke="{t["divider"]}" stroke-width="1"/>'
            )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 202" width="960" height="202" role="img" aria-label="Codebase composition and engineering focus">
  <defs>
    <clipPath id="bar-clip">
      <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="4"/>
    </clipPath>
  </defs>
  <rect x="0.75" y="0.75" width="958.5" height="200.5" rx="12" fill="{t['card']}" stroke="{t['border']}" stroke-width="1"/>

  <text x="28" y="31" font-family="{MONO}" font-size="9.5" font-weight="700" letter-spacing="0.9" fill="{t['muted']}">CODEBASE COMPOSITION</text>
  <text x="436" y="31" text-anchor="end" font-family="{MONO}" font-size="9.5" fill="{t['muted']}">BYTES · OWN REPOS</text>
  <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="4" fill="{t['bar_bg']}"/>
  <g clip-path="url(#bar-clip)">{''.join(segs)}</g>
  {''.join(rows)}

  <line x1="472" y1="24" x2="472" y2="178" stroke="{t['divider']}" stroke-width="1"/>

  <text x="504" y="31" font-family="{MONO}" font-size="9.5" font-weight="700" letter-spacing="0.9" fill="{t['muted']}">FOCUS &amp; TOOLING</text>
  {''.join(focus_svg)}
</svg>
"""


def render_card(repo_data: dict, tag: str, desc: str, t: dict) -> str:
    name = esc(repo_data["name"])
    stars = repo_data["stargazerCount"]
    lang = (repo_data.get("primaryLanguage") or {}).get("name") or "Code"
    lang_color = LANG_COLORS.get(lang, (repo_data.get("primaryLanguage") or {}).get("color") or "#8b949e")
    updated = format_month_year(repo_data["pushedAt"])

    tag_w = max(84, int(len(tag) * 6.0) + 18)
    tag_x = 472 - 20 - tag_w

    wrapped = textwrap.wrap(desc, width=60)
    if len(wrapped) > 2:
        line2 = wrapped[1][:57].rstrip(" ,.;:") + "..."
        wrapped = [wrapped[0], line2]
    desc_lines = []
    for idx, line in enumerate(wrapped):
        desc_lines.append(
            f'<text x="20" y="{57 + idx * 18}" font-family="{SANS}" font-size="12" fill="{t["fg_dim"]}">{esc(line)}</text>'
        )

    star_svg = ""
    if stars > 0:
        star_x = 20 + 14 + len(lang) * 6.9 + 18
        star_svg = (
            f'<path transform="translate({star_x:.1f}, 103) scale(0.75)" '
            f'd="M8 .25a.75.75 0 0 1 .673.418l1.882 3.815 4.21.612a.75.75 0 0 1 .416 1.279l-3.046 2.97.719 4.192a.75.75 0 0 1-1.088.791L8 12.347l-3.766 1.98a.75.75 0 0 1-1.088-.79l.72-4.194L.818 6.374a.75.75 0 0 1 .416-1.28l4.21-.611L7.327.668A.75.75 0 0 1 8 .25Z" '
            f'fill="{t["muted"]}"/>'
            f'<text x="{star_x + 16:.1f}" y="113" font-family="{MONO}" font-size="11" fill="{t["muted"]}">{stars:,}</text>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 472 134" width="472" height="134" role="img" aria-label="{name}">
  <rect x="0.75" y="0.75" width="470.5" height="132.5" rx="12" fill="{t['card']}" stroke="{t['border']}" stroke-width="1"/>
  <text x="20" y="31" font-family="{SANS}" font-size="15" font-weight="700" letter-spacing="-0.2" fill="{t['fg']}">{name}</text>
  <rect x="{tag_x}" y="16" width="{tag_w}" height="20" rx="5" fill="{t['tag_bg']}" stroke="{t['tag_border']}" stroke-width="1"/>
  <text x="{tag_x + tag_w / 2:.1f}" y="29.5" text-anchor="middle" font-family="{MONO}" font-size="8.6" font-weight="600" letter-spacing="0.4" fill="{t['tag_fg']}">{esc(tag)}</text>
  {''.join(desc_lines)}
  <line x1="20" y1="93" x2="452" y2="93" stroke="{t['divider']}" stroke-width="1"/>
  <circle cx="25" cy="109" r="4.2" fill="{lang_color}"/>
  <text x="34" y="113" font-family="{MONO}" font-size="11" fill="{t['muted']}">{esc(lang)}</text>
  {star_svg}
  <text x="452" y="113" text-anchor="end" font-family="{MONO}" font-size="10.5" fill="{t['muted']}">Updated {esc(updated)}</text>
</svg>
"""


def main() -> None:
    data = fetch_data()
    repos = data["repositories"]["nodes"]
    by_name = {r["name"]: r for r in repos}
    buckets = build_lang_buckets(repos)

    for theme_name, theme in THEMES.items():
        write_svg(f"header-{theme_name}.svg", render_header(data, theme_name, theme))
        write_svg(f"telemetry-{theme_name}.svg", render_telemetry(buckets, theme_name, theme))
        for repo_name, tag, desc in SHOWCASE:
            repo_data = by_name[repo_name]
            slug = repo_name.lower().replace("_", "-")
            write_svg(f"card-{slug}-{theme_name}.svg", render_card(repo_data, tag, desc, theme))


if __name__ == "__main__":
    main()
