#!/usr/bin/env python3
"""Generate calm frosted glass-pane dark/light SVG profile assets for TargetZero1."""

from __future__ import annotations

import argparse
import base64
import io
import json
import subprocess
import urllib.request
from pathlib import Path

from PIL import Image
from svg_cards import render_flagship_paperbat, render_project_card, render_pulse
from svg_hero import render_dock_button, render_hero
from svg_theme import THEMES, validate_svg

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

SELECTED_WORK = [
    (
        "rustbat",
        "MITM & AI TRAFFIC STUDIO · 3.58 MB",
        "#f97316",
        "pulse",
        "Zero-UAC HTTP/2, gRPC, WebSocket, and LLM traffic inspector with CLI and 14-tool redacted MCP.",
    ),
    (
        "fery",
        "SFTP / S3 / R2 TRANSFER STUDIO",
        "#a855f7",
        "cloud",
        "Pure-Rust, zero-adware SFTP, S3, and Cloudflare R2 file transfer engine and native desktop app.",
    ),
    (
        "rust-z",
        "HARDWARE STUDIO · 5.27 MB",
        "#dea584",
        "cpu",
        "Zero-kernel-driver Windows hardware inspector with 3D PBR view, sensors matrix, and stress lab.",
    ),
    (
        "bloodup",
        "BLOOD TOOLCHAIN · 2.19 MB",
        "#e5484d",
        "drop",
        "Cross-platform Blood compiler manager, doctor, proof-mtime restorer, and node24 GitHub Action.",
    ),
    (
        "pyblood",
        "BLOOD TO PYTHON ABI3 · V1.0.0",
        "#3b82f6",
        "code",
        "Pure-Python PEP 517/660 backend compiling Blood functions and handle classes into abi3 wheels.",
    ),
    (
        "Fusion-Merge-Simulator",
        "ROBLOX · LUA GAME",
        "#38bdf8",
        "pad",
        "Personal Roblox simulator game built in Lua with merge progression loops and upgrade economies.",
    ),
]

OBSOLETE_ASSETS = [
    "analytics-dark.svg",
    "analytics-light.svg",
    "stack-dark.svg",
    "stack-light.svg",
    "activity-dark.svg",
    "activity-light.svg",
    "card-bread-factory-tycoon-dark.svg",
    "card-bread-factory-tycoon-light.svg",
    "card-fishing-chef-dark.svg",
    "card-fishing-chef-light.svg",
    "dark_mode.svg",
    "light_mode.svg",
    "skyline-dark.svg",
    "skyline-light.svg",
    "snake-dark.svg",
    "snake-light.svg",
    "card-bumdes-dark.svg",
    "card-bumdes-light.svg",
    "card-paperbat-dark.svg",
    "card-paperbat-light.svg",
]


def fetch_github_data() -> dict:
    query = (
        'query { user(login: "TargetZero1") { '
        "name login location createdAt avatarUrl followers { totalCount } "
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


def write_svg(filename: str, content: str) -> None:
    validate_svg(content, filename)
    (ASSETS / filename).write_text(content, encoding="utf-8")


def render_previews(out_dir: Path) -> None:
    import resvg_py

    def svg_img(name: str, target_w: int) -> Image.Image:
        png = resvg_py.svg_to_bytes((ASSETS / name).read_text(encoding="utf-8"), width=target_w)
        return Image.open(io.BytesIO(png)).convert("RGBA")

    for mode in ("dark", "light"):
        bg = THEMES[mode]["page"]
        width, pad, gap = 1000, 28, 14

        def strip(items: list[tuple[str, int]], ig: int = 12) -> Image.Image:
            imgs = [svg_img(n, w) for n, w in items]
            row = Image.new("RGBA", (width, max(i.height for i in imgs)), bg)
            cx = 0
            for im in imgs:
                row.alpha_composite(im, (cx, 0))
                cx += im.width + ig
            return row

        rows = [
            svg_img(f"hero-{mode}.svg", width),
            strip(
                [
                    (f"dock-repos-{mode}.svg", 241),
                    (f"dock-paperbat-{mode}.svg", 241),
                    (f"dock-linkedin-{mode}.svg", 241),
                    (f"dock-discord-{mode}.svg", 241),
                ]
            ),
            svg_img(f"flagship-paperbat-{mode}.svg", width),
            strip([(f"card-rustbat-{mode}.svg", 494), (f"card-fery-{mode}.svg", 494)]),
            strip([(f"card-rust-z-{mode}.svg", 494), (f"card-bloodup-{mode}.svg", 494)]),
            strip(
                [
                    (f"card-pyblood-{mode}.svg", 494),
                    (f"card-fusion-merge-simulator-{mode}.svg", 494),
                ]
            ),
            svg_img(f"pulse-{mode}.svg", width),
        ]
        total_h = pad * 2 + sum(r.height for r in rows) + gap * (len(rows) - 1)
        canvas = Image.new("RGBA", (width + pad * 2, total_h), bg)
        cy = pad
        for r in rows:
            canvas.alpha_composite(r, (pad, cy))
            cy += r.height + gap
        out_path = out_dir / f"preview-glass-{mode}.png"
        canvas.convert("RGB").save(out_path)
        print(f"rendered {out_path} ({canvas.width}x{canvas.height})")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build TargetZero1 glass-pane profile SVGs")
    parser.add_argument("--preview-dir", default=None, help="Optional dir for PNG previews")
    args = parser.parse_args()

    ASSETS.mkdir(parents=True, exist_ok=True)
    for old in OBSOLETE_ASSETS:
        old_path = ASSETS / old
        if old_path.is_file():
            old_path.unlink()

    data = fetch_github_data()
    paperbat_dl = fetch_paperbat_downloads()
    avatar_b64 = fetch_avatar_b64(data["avatarUrl"])
    by_name = {r["name"]: r for r in data["repositories"]["nodes"]}

    docks = [
        ("repos", "Repositories", "#e5484d", "repo"),
        ("paperbat", "Paperbat", "#f97316", "doc"),
        ("linkedin", "LinkedIn", "#0ea5e9", "link"),
        ("discord", "Discord", "#6366f1", "chat"),
    ]
    for mode in ("dark", "light"):
        write_svg(f"hero-{mode}.svg", render_hero(data, avatar_b64, paperbat_dl, mode))
        for key, label, accent, icon in docks:
            write_svg(f"dock-{key}-{mode}.svg", render_dock_button(key, label, accent, icon, mode))
        write_svg(
            f"flagship-paperbat-{mode}.svg",
            render_flagship_paperbat(by_name["paperbat"], paperbat_dl, mode),
        )
        for rname, subtitle, accent, kind, desc in SELECTED_WORK:
            slug = rname.lower().replace("_", "-")
            write_svg(
                f"card-{slug}-{mode}.svg",
                render_project_card(by_name[rname], subtitle, accent, kind, desc, mode),
            )
        write_svg(f"pulse-{mode}.svg", render_pulse(data, mode))

    print(f"generated {len(list(ASSETS.glob('*.svg')))} SVGs in {ASSETS}")
    if args.preview_dir:
        out_dir = Path(args.preview_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        render_previews(out_dir)


if __name__ == "__main__":
    main()
