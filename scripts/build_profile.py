#!/usr/bin/env python3
"""Generate modern Linear/Apple-style Bento dark/light SVG assets for TargetZero1."""

from __future__ import annotations

import argparse
import base64
import io
import json
import os
import subprocess
import urllib.request
from pathlib import Path

from PIL import Image
from svg_cards import (
    render_activity,
    render_blood_card,
    render_flagship_paperbat,
    render_game_card,
    render_stack,
    render_systems_card,
)
from svg_hero import render_analytics, render_dock_button, render_hero
from svg_theme import THEMES, fmt_compact, validate_svg

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

SYSTEMS_CARDS = [
    (
        "rustbat",
        "MITM / AI",
        "#f97316",
        "pulse",
        "Zero-UAC HTTP/2, gRPC, WS, and AI traffic studio (3.58 MB & 14-tool MCP).",
    ),
    (
        "rust-z",
        "HARDWARE",
        "#dea584",
        "cpu",
        "Zero-driver Windows hardware studio with 3D PBR inspector and stress lab.",
    ),
    (
        "fery",
        "SFTP / S3",
        "#a855f7",
        "cloud",
        "Pure-Rust, zero-adware SFTP, S3, and R2 file transfer engine & studio.",
    ),
]

BLOOD_CARDS = [
    (
        "bloodup",
        "TOOLCHAIN",
        "#e5484d",
        "drop",
        "Cross-platform Blood compiler manager, doctor, proof-mtime restorer, and node24 GitHub Action.",
    ),
    (
        "pyblood",
        "ABI3 WHEELS",
        "#3b82f6",
        "code",
        "Pure-Python PEP 517/660 backend compiling Blood functions and std.hot classes into abi3 wheels.",
    ),
]

GAME_CARDS = [
    (
        "Fusion-Merge-Simulator",
        "ROBLOX",
        "#38bdf8",
        "Roblox simulator in Lua with merge loops, upgrades, and custom economies.",
    ),
    (
        "Bread-Factory-Tycoon",
        "LUAU",
        "#0ea5e9",
        "Roblox tycoon in Luau with production lines and modular Rojo structure.",
    ),
    (
        "Fishing_Chef",
        "GAME+WEB",
        "#14b8a6",
        "Roblox fishing and cooking game paired with a web tracking companion.",
    ),
]

OBSOLETE_ASSETS = [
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
    total = 0
    for rel in json.loads(raw):
        for asset in rel.get("assets", []):
            total += int(asset.get("download_count", 0))
    return total


def fetch_avatar_b64(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    data = urllib.request.urlopen(req, timeout=20).read()
    img = Image.open(io.BytesIO(data)).convert("RGBA")
    img = img.resize((168, 168), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return base64.b64encode(buf.getvalue()).decode("ascii")


def write_svg(filename: str, content: str) -> None:
    validate_svg(content, filename)
    (ASSETS / filename).write_text(content, encoding="utf-8")


def render_previews(out_dir: Path) -> None:
    import resvg_py

    def svg_img(name: str, target_w: int) -> Image.Image:
        raw = (ASSETS / name).read_bytes()
        png = resvg_py.svg_to_bytes(raw.decode("utf-8"), width=target_w)
        return Image.open(io.BytesIO(png)).convert("RGBA")

    for mode in ("dark", "light"):
        page_bg = THEMES[mode]["page"]
        width = 1000
        pad = 24
        gap = 14
        rows: list[Image.Image] = []

        def row_strip(items: list[tuple[str, int]], item_gap: int = 12) -> Image.Image:
            imgs = [svg_img(n, w) for n, w in items]
            h = max(im.height for im in imgs)
            strip = Image.new("RGBA", (width, h), page_bg)
            cx = 0
            for im in imgs:
                strip.alpha_composite(im, (cx, 0))
                cx += im.width + item_gap
            return strip

        rows.append(svg_img(f"hero-{mode}.svg", width))
        rows.append(
            row_strip(
                [
                    (f"dock-repos-{mode}.svg", 241),
                    (f"dock-paperbat-{mode}.svg", 241),
                    (f"dock-linkedin-{mode}.svg", 241),
                    (f"dock-discord-{mode}.svg", 241),
                ],
                12,
            )
        )
        rows.append(svg_img(f"analytics-{mode}.svg", width))
        rows.append(svg_img(f"flagship-paperbat-{mode}.svg", width))
        rows.append(
            row_strip(
                [
                    (f"card-rustbat-{mode}.svg", 325),
                    (f"card-rust-z-{mode}.svg", 326),
                    (f"card-fery-{mode}.svg", 325),
                ],
                12,
            )
        )
        rows.append(
            row_strip(
                [
                    (f"card-bloodup-{mode}.svg", 494),
                    (f"card-pyblood-{mode}.svg", 494),
                ],
                12,
            )
        )
        rows.append(
            row_strip(
                [
                    (f"card-fusion-merge-simulator-{mode}.svg", 325),
                    (f"card-bread-factory-tycoon-{mode}.svg", 326),
                    (f"card-fishing-chef-{mode}.svg", 325),
                ],
                12,
            )
        )
        rows.append(svg_img(f"stack-{mode}.svg", width))
        rows.append(svg_img(f"activity-{mode}.svg", width))

        total_h = pad * 2 + sum(r.height for r in rows) + gap * (len(rows) - 1)
        canvas = Image.new("RGBA", (width + pad * 2, total_h), page_bg)
        cy = pad
        for r in rows:
            canvas.alpha_composite(r, (pad, cy))
            cy += r.height + gap
        out_path = out_dir / f"preview-{mode}.png"
        canvas.convert("RGB").save(out_path)
        print(f"rendered {out_path} ({canvas.width}x{canvas.height})")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build TargetZero1 profile Bento SVGs")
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
    paperbat_stars = int(by_name["paperbat"]["stargazerCount"])
    repo_count = int(data["repositories"]["totalCount"])

    docks = [
        ("repos", "Explore Repos", f"{repo_count} public repos", "#e5484d", "repo"),
        ("paperbat", "Paperbat", f"{fmt_compact(paperbat_stars)} stars / {fmt_compact(paperbat_dl)} dl", "#f97316", "doc"),
        ("linkedin", "LinkedIn", "in/vijaybrara", "#0ea5e9", "link"),
        ("discord", "Discord", "TargetZero1", "#6366f1", "chat"),
    ]

    for mode in ("dark", "light"):
        write_svg(f"hero-{mode}.svg", render_hero(data, avatar_b64, paperbat_dl, mode))
        for key, label, sub, accent, icon in docks:
            write_svg(
                f"dock-{key}-{mode}.svg",
                render_dock_button(key, label, sub, accent, icon, mode),
            )
        write_svg(f"analytics-{mode}.svg", render_analytics(data, mode))
        write_svg(
            f"flagship-paperbat-{mode}.svg",
            render_flagship_paperbat(by_name["paperbat"], paperbat_dl, mode),
        )
        for rname, tag, accent, kind, desc in SYSTEMS_CARDS:
            slug = rname.lower().replace("_", "-")
            write_svg(
                f"card-{slug}-{mode}.svg",
                render_systems_card(by_name[rname], tag, accent, kind, desc, mode),
            )
        for rname, tag, accent, kind, desc in BLOOD_CARDS:
            slug = rname.lower().replace("_", "-")
            write_svg(
                f"card-{slug}-{mode}.svg",
                render_blood_card(by_name[rname], tag, accent, kind, desc, mode),
            )
        for rname, tag, accent, desc in GAME_CARDS:
            slug = rname.lower().replace("_", "-")
            write_svg(
                f"card-{slug}-{mode}.svg",
                render_game_card(by_name[rname], tag, accent, desc, mode),
            )
        write_svg(f"stack-{mode}.svg", render_stack(mode))
        write_svg(f"activity-{mode}.svg", render_activity(data, mode))

    print(f"generated SVGs in {ASSETS} (total files: {len(list(ASSETS.glob('*.svg')))})")
    if args.preview_dir:
        out_dir = Path(args.preview_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        render_previews(out_dir)


if __name__ == "__main__":
    main()
