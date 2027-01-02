#!/usr/bin/env python3
"""Generate monochrome macOS/iOS frosted-glass profile SVGs for TargetZero1."""

from __future__ import annotations

import argparse
import base64
import io
import json
import re
import subprocess
import urllib.request
from pathlib import Path

from glass_svg import (
    MONO,
    SANS,
    THEMES,
    _glass_close,
    _glass_defs,
    _glass_open,
    render_dock_button,
    render_flagship_paperbat,
    render_hero,
    render_project_card,
    render_pulse,
    validate_svg,
)
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

SELECTED_WORK = [
    (
        "rustbat",
        "MITM & AI TRAFFIC STUDIO · 3.58 MB",
        "pulse",
        "Zero-UAC HTTP/2, gRPC, WebSocket, and LLM traffic studio with CLI and 14-tool MCP.",
    ),
    (
        "fery",
        "SFTP / S3 / R2 TRANSFER STUDIO",
        "cloud",
        "Pure-Rust, zero-adware SFTP, S3, and Cloudflare R2 transfer engine and desktop app.",
    ),
    (
        "rust-z",
        "HARDWARE STUDIO · 5.27 MB",
        "cpu",
        "Zero-driver Windows hardware inspector with 3D PBR view, sensors, and stress lab.",
    ),
    (
        "bloodup",
        "BLOOD TOOLCHAIN · 2.19 MB",
        "drop",
        "Cross-platform Blood compiler manager, doctor, proof-mtime restorer, and Action.",
    ),
    (
        "pyblood",
        "BLOOD TO PYTHON ABI3 · V1.0.0",
        "code",
        "PEP 517/660 backend compiling Blood functions and handle classes into abi3 wheels.",
    ),
    (
        "Fusion-Merge-Simulator",
        "ROBLOX · LUA GAME",
        "pad",
        "Personal Roblox simulator built in Lua with merge loops and upgrade economies.",
    ),
]


def fetch_github_data() -> dict:
    query = (
        'query { user(login: "TargetZero1") { '
        "name login avatarUrl followers { totalCount } "
        "repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) { "
        "totalCount nodes { name stargazerCount forkCount pushedAt "
        "primaryLanguage { name color } "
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
    img = Image.open(io.BytesIO(data)).convert("RGBA").resize((168, 168), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return base64.b64encode(buf.getvalue()).decode("ascii")


SKILL_IDS = (
    "rust,c,cpp,cs,lua,py,ts,js,php,java,kotlin,html,css,bash,"
    "robloxstudio,godot,unity,blender,laravel,react,vue,nextjs,tauri,tailwind,"
    "postgres,sqlite,docker,git"
)


def fetch_skill_icons_inner(mode: str) -> tuple[str, str]:
    """Fetch combined skillicons.dev SVG (28 icons, 2 rows of 14) and namespace IDs."""
    url = f"https://skillicons.dev/icons?i={SKILL_IDS}&perline=14&theme={mode}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    raw = urllib.request.urlopen(req, timeout=20).read().decode("utf-8")
    # Strip outer <svg ...> wrapper and capture viewBox.
    vb_match = re.search(r'viewBox="([^"]+)"', raw)
    view_box = vb_match.group(1) if vb_match else "0 0 4156 556"
    start = raw.find(">") + 1
    end = raw.rfind("</svg>")
    inner = "\n".join(line.rstrip() for line in raw[start:end].splitlines() if line.strip())
    # Namespace internal IDs so multiple icons / cards never collide.
    pfx = "skd_" if mode == "dark" else "skl_"
    ids = sorted(set(re.findall(r'\bid="([^"]+)"', inner)), key=len, reverse=True)
    for oid in ids:
        nid = f"{pfx}{oid}"
        inner = inner.replace(f'id="{oid}"', f'id="{nid}"')
        inner = inner.replace(f"url(#{oid})", f"url(#{nid})")
        inner = inner.replace(f'href="#{oid}"', f'href="#{nid}"')
    return view_box, inner


def render_skills_card(view_box: str, inner_svg: str, mode: str) -> str:
    t = THEMES[mode]
    uid = f"skills-{mode}"
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 1000 222" width="1000" height="222" role="img" aria-label="Languages and Tools">
  <defs>{_glass_defs(uid, t, 1000, 222, 22)}</defs>
  {_glass_open(uid, 1000, 222)}
  <text x="36" y="34" font-family="{SANS}" font-size="14" font-weight="700" fill="{t["fg"]}">Languages &amp; Tools</text>
  <text x="964" y="34" text-anchor="end" font-family="{MONO}" font-size="10" fill="{t["dim"]}">28 core icons  &#183;  systems, game dev &amp; full-stack</text>
  <svg x="36" y="48" width="928" height="128" viewBox="{view_box}" preserveAspectRatio="xMidYMid meet">
    {inner_svg}
  </svg>
  <line x1="36" y1="184" x2="964" y2="184" stroke="{t["divider"]}" stroke-width="1"/>
  <text x="500" y="204" text-anchor="middle" font-family="{MONO}" font-size="9.8" fill="{t["muted"]}">Also: Luau  &#183;  Roblox  &#183;  Rojo  &#183;  GDScript  &#183;  Blood  &#183;  Leptos  &#183;  Blade  &#183;  PowerShell  &#183;  MySQL  &#183;  Redis  &#183;  Cloudflare  &#183;  VS Code  &#183;  MCP</text>
  {_glass_close(t, 1000, 222, 22)}
</svg>
"""


def write_svg(name: str, text: str) -> None:
    validate_svg(text, name)
    (ASSETS / name).write_text(text, encoding="utf-8")


def render_previews(out_dir: Path) -> None:
    import resvg_py

    for mode in ("dark", "light"):
        bg = THEMES[mode]["page"]

        def load(name: str, w: int) -> Image.Image:
            png = resvg_py.svg_to_bytes((ASSETS / name).read_text("utf-8"), width=w)
            return Image.open(io.BytesIO(png)).convert("RGBA")

        def strip(items: list[tuple[str, int]], gap: int = 12) -> Image.Image:
            imgs = [load(n, w) for n, w in items]
            row = Image.new("RGBA", (1000, max(i.height for i in imgs)), bg)
            cx = 0
            for im in imgs:
                row.alpha_composite(im, (cx, 0))
                cx += im.width + gap
            return row

        rows = [
            load(f"hero-{mode}.svg", 1000),
            strip(
                [
                    (f"dock-repos-{mode}.svg", 241),
                    (f"dock-paperbat-{mode}.svg", 241),
                    (f"dock-linkedin-{mode}.svg", 241),
                    (f"dock-discord-{mode}.svg", 241),
                ]
            ),
            load(f"flagship-paperbat-{mode}.svg", 1000),
            strip([(f"card-rustbat-{mode}.svg", 494), (f"card-fery-{mode}.svg", 494)]),
            strip([(f"card-rust-z-{mode}.svg", 494), (f"card-bloodup-{mode}.svg", 494)]),
            strip(
                [
                    (f"card-pyblood-{mode}.svg", 494),
                    (f"card-fusion-merge-simulator-{mode}.svg", 494),
                ]
            ),
            load(f"skills-{mode}.svg", 1000),
            load(f"pulse-{mode}.svg", 1000),
        ]
        pad, gap = 24, 14
        total_h = pad * 2 + sum(r.height for r in rows) + gap * (len(rows) - 1)
        canvas = Image.new("RGBA", (1000 + pad * 2, total_h), bg)
        y = pad
        for r in rows:
            canvas.alpha_composite(r, (pad, y))
            y += r.height + gap
        out = out_dir / f"preview-macos-{mode}.png"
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
    by_name = {r["name"]: r for r in data["repositories"]["nodes"]}

    docks = [
        ("repos", "Repositories", "repo"),
        ("paperbat", "Paperbat", "doc"),
        ("linkedin", "LinkedIn", "link"),
        ("discord", "Discord", "chat"),
    ]
    for mode in ("dark", "light"):
        write_svg(f"hero-{mode}.svg", render_hero(data, avatar_b64, paperbat_dl, mode))
        for key, label, icon in docks:
            write_svg(f"dock-{key}-{mode}.svg", render_dock_button(key, label, icon, mode))
        write_svg(
            f"flagship-paperbat-{mode}.svg",
            render_flagship_paperbat(by_name["paperbat"], paperbat_dl, mode),
        )
        for rname, subtitle, icon, desc in SELECTED_WORK:
            slug = rname.lower().replace("_", "-")
            write_svg(
                f"card-{slug}-{mode}.svg",
                render_project_card(by_name[rname], subtitle, icon, desc, mode),
            )
        vb, inner = fetch_skill_icons_inner(mode)
        write_svg(f"skills-{mode}.svg", render_skills_card(vb, inner, mode))
        write_svg(f"pulse-{mode}.svg", render_pulse(data, mode))

    print(f"generated {len(list(ASSETS.glob('*.svg')))} SVGs in {ASSETS}")
    if args.preview_dir:
        out = Path(args.preview_dir)
        out.mkdir(parents=True, exist_ok=True)
        render_previews(out)


if __name__ == "__main__":
    main()
