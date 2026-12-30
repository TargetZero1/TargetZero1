#!/usr/bin/env python3
"""Generate viral-style dark/light SVG profile assets for TargetZero1.

Builds three dual-theme SVG pairs directly from live GitHub GraphQL data
and the TargetZero1 wolf avatar (stdlib Python + Pillow + gh CLI):
  1. assets/dark_mode.svg & light_mode.svg  (ASCII wolf + dotted stats)
  2. assets/skyline-dark.svg & skyline-light.svg (3D isometric contributions)
  3. assets/snake-dark.svg & snake-light.svg (animated contribution snake)
"""

import html
import io
import json
import math
import os
import subprocess
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")
os.makedirs(ASSETS, exist_ok=True)

LEVEL_MAP = {
    "NONE": 0,
    "FIRST_QUARTILE": 1,
    "SECOND_QUARTILE": 2,
    "THIRD_QUARTILE": 3,
    "FOURTH_QUARTILE": 4,
}


def esc(s: str) -> str:
    return html.escape(s, quote=False)


def fetch_data() -> dict:
    query = """
    query {
      user(login: "TargetZero1") {
        name
        login
        location
        createdAt
        avatarUrl
        followers { totalCount }
        repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
          totalCount
          nodes {
            name
            stargazerCount
            pushedAt
            primaryLanguage { name }
            languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
              edges {
                size
                node { name }
              }
            }
          }
        }
        contributionsCollection {
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                date
                contributionCount
                contributionLevel
                weekday
              }
            }
          }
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


def load_wolf_ascii(avatar_url: str, cols: int = 44, rows: int = 19) -> list[str]:
    req = urllib.request.Request(avatar_url, headers={"User-Agent": "Mozilla/5.0"})
    raw = urllib.request.urlopen(req, timeout=15).read()
    img = Image.open(io.BytesIO(raw)).convert("L")
    w, h = img.size
    # Crop tightly around the full TargetZero wolf head including snout.
    crop = img.crop((int(w * 0.18), int(h * 0.17), int(w * 0.80), int(h * 0.65)))
    resized = crop.resize((cols, rows), Image.Resampling.LANCZOS)
    ramp = " .,:;+*?%S#@"
    px = list(resized.get_flattened_data())
    lines = []
    for r in range(rows):
        row_chars = []
        for c in range(cols):
            v = px[r * cols + c]
            if v < 24:
                row_chars.append(" ")
            else:
                norm = min(1.0, max(0.0, (v - 24) / 180.0))
                norm = norm ** 0.78
                idx = int(round(norm * (len(ramp) - 1)))
                row_chars.append(ramp[idx])
        lines.append("".join(row_chars))
    lines.append("")
    lines.append("T A R G E T Z E R O".center(cols))
    return lines


def lang_percents(repos: list[dict]) -> dict[str, float]:
    raw = {}
    for r in repos:
        for edge in (r.get("languages") or {}).get("edges") or []:
            n = edge["node"]["name"]
            raw[n] = raw.get(n, 0) + edge["size"]
    js_ts = raw.get("JavaScript", 0) + raw.get("TypeScript", 0)
    php = raw.get("PHP", 0) + raw.get("Blade", 0)
    rust = raw.get("Rust", 0)
    lua = raw.get("Lua", 0) + raw.get("Luau", 0)
    total = sum(raw.values()) or 1
    return {
        "js_ts": js_ts * 100.0 / total,
        "php": php * 100.0 / total,
        "rust": rust * 100.0 / total,
        "lua": lua * 100.0 / total,
    }


def write_svg(name: str, svg: str) -> None:
    assert "\u2014" not in svg and "\u2013" not in svg, f"dash in {name}"
    ET.fromstring(svg)
    path = os.path.join(ASSETS, name)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
    print(f"Wrote {name} ({len(svg):,} bytes)")


def kv_line(key: str, val: str, width: int = 66) -> str:
    # ". Key: .... Value" aligned to fixed width
    prefix = f". {key}: "
    pad = width - len(prefix) - len(val)
    dots = "." * max(2, pad)
    return (
        f'<tspan class="cc">. </tspan>'
        f'<tspan class="key">{esc(key)}</tspan>'
        f'<tspan class="cc">: {dots} </tspan>'
        f'<tspan class="value">{esc(val)}</tspan>'
    )


def split_kv_line(k1: str, v1: str, k2: str, v2: str, width: int = 66) -> str:
    # ". K1: ... V1 | K2: ... V2" exact total length == width
    left_w = width // 2 - 1
    right_w = width - left_w - 3
    p1 = f". {k1}: "
    d1 = "." * max(1, left_w - len(p1) - len(v1) - 1)
    p2 = f"{k2}: "
    d2 = "." * max(1, right_w - len(p2) - len(v2) - 1)
    return (
        f'<tspan class="cc">. </tspan>'
        f'<tspan class="key">{esc(k1)}</tspan>'
        f'<tspan class="cc">: {d1} </tspan>'
        f'<tspan class="add">{esc(v1)}</tspan>'
        f'<tspan class="cc"> | </tspan>'
        f'<tspan class="key">{esc(k2)}</tspan>'
        f'<tspan class="cc">: {d2} </tspan>'
        f'<tspan class="value">{esc(v2)}</tspan>'
    )


def sec_bar(title: str, width: int = 66) -> str:
    head = f"- {title} "
    fill = "-" * max(4, width - len(head))
    return f'<tspan class="sec">{esc(head)}</tspan><tspan class="rule">{fill}</tspan>'


def render_profile_card(data: dict, wolf_lines: list[str], mode: str) -> str:
    repos = data["repositories"]["nodes"]
    by_name = {r["name"]: r for r in repos}
    total_stars = sum(r["stargazerCount"] for r in repos)
    orig_count = data["repositories"]["totalCount"]
    contribs = data["contributionsCollection"]["contributionCalendar"]["totalContributions"]
    followers = data["followers"]["totalCount"]
    paperbat_stars = by_name.get("paperbat", {}).get("stargazerCount", 0)
    lp = lang_percents(repos)

    if mode == "dark":
        c = dict(
            bg="#161b22", border="#30363d", ascii="#c9d1d9", title="#e6edf3",
            key="#ffa657", val="#a5d6ff", add="#3fb950", cc="#616e7f", sec="#e6edf3",
        )
    else:
        c = dict(
            bg="#f6f8fa", border="#d0d7de", ascii="#24292f", title="#1f2328",
            key="#b35900", val="#0550ae", add="#1a7f37", cc="#8c959f", sec="#1f2328",
        )

    wolf_svg = []
    for i, line in enumerate(wolf_lines):
        y = 76 + i * 20
        cls = "ascii-label" if i == len(wolf_lines) - 1 else "ascii"
        wolf_svg.append(f'<tspan x="22" y="{y}" class="{cls}">{esc(line)}</tspan>')

    right_rows = [
        sec_bar("TargetZero1@GitHub"),
        kv_line("Role", "Software & Game Engineer"),
        kv_line("Location", "Malang, Indonesia"),
        kv_line("University", "Universitas Negeri Malang"),
        kv_line("Game.Engines", "Roblox Studio (Luau, Rojo), Unity (C#), Blender"),
        kv_line("Systems", "Rust 2024, Tauri 2, Leptos WASM, CLI, MCP"),
        kv_line("Web.Stack", "Laravel, PHP, React, TypeScript, Vue, Docker"),
        kv_line("Tools", "VS Code, Git, PowerShell, Python, PostgreSQL"),
        "",
        sec_bar("Shipped Work"),
        kv_line("Paperbat", f"Offline Rust PDF Editor ({paperbat_stars:,} stars)"),
        kv_line("Rust.Suite", "Rustbat (MITM), Rust-Z (HW), Fery, Bloodup"),
        kv_line("Roblox.Games", "Fusion Merge, Bread Factory, Fishing Chef"),
        kv_line("Roblox.Sys", "FFS_Roblox, OGS-Roblox, Pokedex-MMORPG"),
        kv_line("Web.Apps", "BUMDes, HMDTEI, Positron, JayPOS, Lemonade"),
        "",
        sec_bar("Contact"),
        kv_line("LinkedIn", "linkedin.com/in/vijaybrara"),
        kv_line("Discord", "TargetZero1"),
        kv_line("GitHub", f"github.com/TargetZero1 ({orig_count} original repos)"),
        "",
        sec_bar("GitHub Stats"),
        split_kv_line("Repos", f"{orig_count}", "Stars", f"{total_stars:,}"),
        split_kv_line("Commits 1Y", f"{contribs:,}", "Followers", f"{followers}"),
        kv_line(
            "Top.Code",
            f"{lp['js_ts']:.0f}% JS/TS, {lp['php']:.0f}% PHP, {lp['rust']:.0f}% Rust, {lp['lua']:.0f}% Lua",
        ),
    ]

    right_svg = []
    for i, row in enumerate(right_rows):
        if not row:
            continue
        y = 38 + i * 20
        right_svg.append(f'<tspan x="394" y="{y}">{row}</tspan>')

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 985 552" width="985" height="552" role="img" aria-label="TargetZero1 profile stats">
  <style>
    @font-face {{
      src: local('Consolas'), local('Consolas Bold');
      font-family: 'ConsolasFallback';
      font-display: swap;
    }}
    .root {{ font-family: ConsolasFallback, ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 14.5px; }}
    .ascii {{ fill: {c['ascii']}; font-size: 13.4px; }}
    .ascii-label {{ fill: {c['sec']}; font-size: 13.4px; font-weight: 700; }}
    .key {{ fill: {c['key']}; font-weight: 600; }}
    .value {{ fill: {c['val']}; }}
    .add {{ fill: {c['add']}; font-weight: 600; }}
    .cc {{ fill: {c['cc']}; }}
    .sec {{ fill: {c['sec']}; font-weight: 700; }}
    .rule {{ fill: {c['border']}; }}
    text, tspan {{ white-space: pre; }}
  </style>
  <rect x="0.75" y="0.75" width="983.5" height="550.5" rx="15" fill="{c['bg']}" stroke="{c['border']}" stroke-width="1.2"/>
  <text class="root">{''.join(wolf_svg)}</text>
  <text class="root">{''.join(right_svg)}</text>
</svg>
"""


def shade(hex_col: str, factor: float) -> str:
    h = hex_col.lstrip("#")
    r = max(0, min(255, int(int(h[0:2], 16) * factor)))
    g = max(0, min(255, int(int(h[2:4], 16) * factor)))
    b = max(0, min(255, int(int(h[4:6], 16) * factor)))
    return f"#{r:02x}{g:02x}{b:02x}"


def render_skyline(data: dict, mode: str) -> str:
    cal = data["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"]
    num_w = len(weeks)
    total = cal["totalContributions"]
    days_flat = [d for w in weeks for d in w["contributionDays"]]
    max_day = max((d["contributionCount"] for d in days_flat), default=1) or 1
    first_date = days_flat[0]["date"] if days_flat else ""
    last_date = days_flat[-1]["date"] if days_flat else ""

    if mode == "dark":
        bg, border, fg, muted = "#161b22", "#30363d", "#e6edf3", "#8b949e"
        levels = ["#21262d", "#0e4429", "#006d32", "#26a641", "#39d353"]
        f_left, f_right = 0.72, 0.50
    else:
        bg, border, fg, muted = "#f6f8fa", "#d0d7de", "#1f2328", "#57606a"
        levels = ["#e6ebf1", "#9be9a8", "#40c463", "#30a14e", "#216e39"]
        f_left, f_right = 0.88, 0.76

    # Isometric axes: wider flatter angle fills the 985px card horizontally
    tx, ty = 8.4, 3.2
    pad_w = 0.88  # slight gap between prisms

    # Center bounding box in 985x300
    def proj_raw(w_i: float, d_i: float) -> tuple[float, float]:
        return ((w_i - d_i) * tx, (w_i + d_i) * ty)

    xs = [proj_raw(w, d)[0] for w in (0, num_w) for d in (0, 7)]
    ys = [proj_raw(w, d)[1] for w in (0, num_w) for d in (0, 7)]
    cx_raw = (min(xs) + max(xs)) / 2
    cy_raw = (min(ys) + max(ys)) / 2
    ox = 985 / 2 - cx_raw
    oy = 192 - cy_raw

    # Painter's order: ascending (w + d)
    cells = []
    for w_i, w in enumerate(weeks):
        for day in w["contributionDays"]:
            d_i = day["weekday"]
            cells.append((w_i + d_i, w_i, d_i, day["contributionCount"], LEVEL_MAP.get(day["contributionLevel"], 0)))
    cells.sort(key=lambda c: (c[0], c[1]))

    polys = []
    for _, w_i, d_i, cnt, lvl in cells:
        h = 4.0 if cnt == 0 else 7.0 + 68.0 * math.sqrt(cnt / max_day)
        col = levels[lvl]
        top_c = col
        left_c = shade(col, f_left)
        right_c = shade(col, f_right)

        def pt(dw: float, dd: float, dz: float = 0.0) -> str:
            x, y = proj_raw(w_i + dw, d_i + dd)
            return f"{ox + x:.1f},{oy + y - dz:.1f}"

        s = pad_w
        # Top diamond
        t_pts = " ".join([pt(0, 0, h), pt(s, 0, h), pt(s, s, h), pt(0, s, h)])
        # Left face (facing down-left: d = s)
        l_pts = " ".join([pt(0, s, h), pt(s, s, h), pt(s, s, 0), pt(0, s, 0)])
        # Right face (facing down-right: w = s)
        r_pts = " ".join([pt(s, 0, h), pt(s, s, h), pt(s, s, 0), pt(s, 0, 0)])

        polys.append(
            f'<polygon points="{l_pts}" fill="{left_c}"/>'
            f'<polygon points="{r_pts}" fill="{right_c}"/>'
            f'<polygon points="{t_pts}" fill="{top_c}"/>'
        )

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 985 330" width="985" height="330" role="img" aria-label="3D isometric contribution skyline">
  <style>
    .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}
  </style>
  <rect x="0.75" y="0.75" width="983.5" height="328.5" rx="15" fill="{bg}" stroke="{border}" stroke-width="1.2"/>
  <text x="26" y="34" class="mono" font-size="13" font-weight="700" fill="{fg}">3D Contribution Skyline</text>
  <text x="959" y="34" text-anchor="end" class="mono" font-size="11.5" fill="{muted}">{total:,} contributions in the last year  ·  peak {max_day} in 1 day</text>
  <g>{''.join(polys)}</g>
  <text x="26" y="308" class="mono" font-size="11" fill="{muted}">{esc(first_date)}</text>
  <text x="959" y="308" text-anchor="end" class="mono" font-size="11" fill="{muted}">{esc(last_date)}</text>
</svg>
"""


def render_snake(data: dict, mode: str) -> str:
    cal = data["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"]
    cols = len(weeks)
    rows = 7
    cell, gap = 14, 3
    step = cell + gap
    grid_w = cols * step - gap
    ox = (985 - grid_w) / 2
    oy = 40

    if mode == "dark":
        bg, border, muted, fg = "#161b22", "#30363d", "#8b949e", "#e6edf3"
        levels = ["#21262d", "#0e4429", "#006d32", "#26a641", "#39d353"]
        snake_colors = ["#c084fc", "#a855f7", "#9333ea", "#7e22ce", "#6b21a8"]
    else:
        bg, border, muted, fg = "#f6f8fa", "#d0d7de", "#57606a", "#1f2328"
        levels = ["#e6ebf1", "#9be9a8", "#40c463", "#30a14e", "#216e39"]
        snake_colors = ["#9333ea", "#7e22ce", "#a855f7", "#c084fc", "#d8b4fe"]

    # Build grid lookup
    grid = [[0] * cols for _ in range(rows)]
    for w_i, w in enumerate(weeks):
        for day in w["contributionDays"]:
            grid[day["weekday"]][w_i] = LEVEL_MAP.get(day["contributionLevel"], 0)

    # Smooth serpentine path visiting every cell (compact 371 steps across 22s loop)
    path = []
    for c_i in range(cols):
        rng = range(rows) if c_i % 2 == 0 else range(rows - 1, -1, -1)
        for r_i in rng:
            path.append((c_i, r_i))
    n = len(path)

    visit_idx = {pos: i for i, pos in enumerate(path)}
    css = [
        f".lbl {{ font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}",
    ]

    # Single shared keyframe path for all 5 connected segments via negative delay.
    # Start head partway into the loop (base_delay) so all 5 segments stay linked on frame 0.
    dur = 28.0
    step_s = dur / n
    frames = []
    for idx, (sc, sr) in enumerate(path):
        pct = idx / n * 100.0
        x = int(round(ox + sc * step))
        y = int(round(oy + sr * step))
        frames.append(f"{pct:.2f}%{{transform:translate({x}px,{y}px)}}")
    frames.append(frames[0].replace("0.00%", "100%"))
    css.append(f"@keyframes sk{{{''.join(frames)}}}")

    base_delay = -4.2
    for seg in range(5):
        delay = base_delay + seg * step_s
        css.append(f".s{seg}{{animation:sk {dur:.1f}s linear {delay:.3f}s infinite;}}")

    # Eaten-cell fade rules (only animate active commit cells to keep SVG super lean)
    rects = []
    for c_i in range(cols):
        for r_i in range(rows):
            lvl = grid[r_i][c_i]
            x = ox + c_i * step
            y = oy + r_i * step
            if lvl == 0:
                rects.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell}" height="{cell}" rx="2.5" fill="{levels[0]}"/>')
            else:
                vi = visit_idx[(c_i, r_i)]
                eat_pct = vi / n * 100.0
                # Stay colored until snake passes, fade to empty, restore right before wrap
                kname = f"c{c_i}_{r_i}"
                css.append(
                    f"@keyframes {kname}{{0%,{max(0.0, eat_pct - 0.1):.2f}%{{fill:{levels[lvl]}}}"
                    f"{min(98.5, eat_pct + 0.5):.2f}%,98.6%{{fill:{levels[0]}}}100%{{fill:{levels[lvl]}}}}}"
                )
                css.append(f".{kname}{{animation:{kname} {dur:.1f}s linear {base_delay:.3f}s infinite;}}")
                rects.append(
                    f'<rect class="{kname}" x="{x:.1f}" y="{y:.1f}" width="{cell}" height="{cell}" rx="2.5" fill="{levels[lvl]}"/>'
                )

    snakes = []
    for seg in range(4, -1, -1):
        inset = 1.0 if seg > 0 else 0.0
        sz = cell - inset * 2
        snakes.append(
            f'<rect class="s{seg}" x="{inset:.1f}" y="{inset:.1f}" width="{sz:.1f}" height="{sz:.1f}" rx="3.2" fill="{snake_colors[seg]}"/>'
        )

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 985 182" width="985" height="182" role="img" aria-label="Contribution grid snake animation">
  <style>{''.join(css)}</style>
  <rect x="0.75" y="0.75" width="983.5" height="180.5" rx="15" fill="{bg}" stroke="{border}" stroke-width="1.2"/>
  <text x="{ox:.1f}" y="25" class="lbl" font-size="11.5" font-weight="700" fill="{fg}">Contribution Snake</text>
  <text x="{ox + grid_w:.1f}" y="25" text-anchor="end" class="lbl" font-size="10.5" fill="{muted}">52-week live graph · pure CSS SVG</text>
  <g>{''.join(rects)}</g>
  <g>{''.join(snakes)}</g>
</svg>
"""


def main() -> None:
    data = fetch_data()
    wolf_lines = load_wolf_ascii(data["avatarUrl"])

    write_svg("dark_mode.svg", render_profile_card(data, wolf_lines, "dark"))
    write_svg("light_mode.svg", render_profile_card(data, wolf_lines, "light"))
    write_svg("skyline-dark.svg", render_skyline(data, "dark"))
    write_svg("skyline-light.svg", render_skyline(data, "light"))
    write_svg("snake-dark.svg", render_snake(data, "dark"))
    write_svg("snake-light.svg", render_snake(data, "light"))


if __name__ == "__main__":
    main()
