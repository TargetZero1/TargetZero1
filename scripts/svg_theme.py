"""Theme tokens and shared frosted glass SVG helpers for TargetZero1."""

from __future__ import annotations

import html
import textwrap
import xml.etree.ElementTree as ET
from typing import Any

SANS = "'Inter', 'Segoe UI', system-ui, -apple-system, BlinkMacSystemFont, sans-serif"
MONO = "'JetBrains Mono', 'Cascadia Code', 'Consolas', 'SFMono-Regular', monospace"

THEMES: dict[str, dict[str, Any]] = {
    "dark": {
        "page": "#0d1117",
        "pane_a": "#14161f",
        "pane_b": "#0d0f15",
        "sheen_op": 0.075,
        "rim_op": 0.24,
        "border": "#2a2f3d",
        "divider": "#232836",
        "fg": "#f4f5f7",
        "fg2": "#d4d8e1",
        "muted": "#9aa3b2",
        "dim": "#6e7787",
        "icon_bg": "#1e2230",
        "icon_border": "#31374a",
        "btn_bg": "#1c202c",
        "btn_border": "#343b4f",
        "sheet_bg": "#191c28",
        "sheet_fg": "#f8fafc",
        "sheet_line": "#cbd5e1",
        "bar_bg": "#212633",
        "glow_a": 0.16,
        "glow_b": 0.12,
        "heat": ["#181c26", "#0e4429", "#006d32", "#26a641", "#39d353"],
        "heat_stroke": "#222733",
    },
    "light": {
        "page": "#ffffff",
        "pane_a": "#ffffff",
        "pane_b": "#f4f6fa",
        "sheen_op": 0.72,
        "rim_op": 0.95,
        "border": "#dfe4ed",
        "divider": "#e6eaf2",
        "fg": "#0f172a",
        "fg2": "#334155",
        "muted": "#5a6577",
        "dim": "#7c8798",
        "icon_bg": "#f1f4f9",
        "icon_border": "#dbe1ec",
        "btn_bg": "#ffffff",
        "btn_border": "#d5dce8",
        "sheet_bg": "#eef2f8",
        "sheet_fg": "#ffffff",
        "sheet_line": "#cbd5e1",
        "bar_bg": "#e4e8f1",
        "glow_a": 0.11,
        "glow_b": 0.08,
        "heat": ["#ebedf2", "#9be9a8", "#40c463", "#30a14e", "#216e39"],
        "heat_stroke": "#d8dee6",
    },
}

LANG_COLORS: dict[str, str] = {
    "Rust": "#e09f74",
    "Lua": "#38bdf8",
    "Luau": "#0ea5e9",
    "JavaScript": "#eab308",
    "TypeScript": "#3178c6",
    "PHP": "#818cf8",
    "Python": "#3b82f6",
    "Blade": "#f43f5e",
    "HTML": "#f97316",
    "CSS": "#8b5cf6",
    "Shell": "#22c55e",
    "PowerShell": "#60a5fa",
    "PLpgSQL": "#336790",
    "Kotlin": "#a855f7",
    "Java": "#d97706",
    "C": "#94a3b8",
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
    month = int(iso[5:7])
    return f"{months[month - 1] if 1 <= month <= 12 else 'Jan'} {iso[:4]}"


def wrap_lines(text: str, width: int, max_lines: int = 2) -> list[str]:
    wrapped = textwrap.wrap(text, width=width, break_long_words=False)
    if len(wrapped) <= max_lines:
        return wrapped
    clipped = wrapped[:max_lines]
    clipped[-1] = f"{clipped[-1].rstrip('.,; ')}..."
    return clipped


def validate_svg(svg_text: str, name: str) -> None:
    try:
        ET.fromstring(svg_text.encode("utf-8"))
    except ET.ParseError as exc:
        raise ValueError(f"invalid SVG XML in {name}: {exc}") from exc


def glass_defs(uid: str, t: dict[str, Any], glow1: str, glow2: str, w: int, h: int, rx: int) -> str:
    """Shared defs for a frosted glass pane with ambient glow behind diagonal sheen."""
    return (
        f'<clipPath id="clip-{uid}"><rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="{rx}"/></clipPath>'
        f'<linearGradient id="base-{uid}" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="{t["pane_a"]}"/><stop offset="100%" stop-color="{t["pane_b"]}"/></linearGradient>'
        f'<linearGradient id="sheen-{uid}" x1="0" y1="0" x2="0.85" y2="0.9">'
        f'<stop offset="0%" stop-color="#ffffff" stop-opacity="{t["sheen_op"]}"/>'
        f'<stop offset="48%" stop-color="#ffffff" stop-opacity="0"/>'
        f'<stop offset="100%" stop-color="#ffffff" stop-opacity="0"/></linearGradient>'
        f'<linearGradient id="rim-{uid}" x1="0" y1="0" x2="1" y2="0">'
        '<stop offset="0%" stop-color="#ffffff" stop-opacity="0"/>'
        f'<stop offset="50%" stop-color="#ffffff" stop-opacity="{t["rim_op"]}"/>'
        '<stop offset="100%" stop-color="#ffffff" stop-opacity="0"/></linearGradient>'
        f'<radialGradient id="g1-{uid}" cx="0.1" cy="0.08" r="0.58">'
        f'<stop offset="0%" stop-color="{glow1}" stop-opacity="{t["glow_a"]}"/>'
        f'<stop offset="100%" stop-color="{glow1}" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="g2-{uid}" cx="0.92" cy="0.92" r="0.54">'
        f'<stop offset="0%" stop-color="{glow2}" stop-opacity="{t["glow_b"]}"/>'
        f'<stop offset="100%" stop-color="{glow2}" stop-opacity="0"/></radialGradient>'
    )


def glass_shell_open(uid: str, w: int, h: int) -> str:
    return (
        f'<g clip-path="url(#clip-{uid})">'
        f'<rect width="{w}" height="{h}" fill="url(#base-{uid})"/>'
        f'<rect width="{w}" height="{h}" fill="url(#g1-{uid})"/>'
        f'<rect width="{w}" height="{h}" fill="url(#g2-{uid})"/>'
        f'<rect width="{w}" height="{h}" fill="url(#sheen-{uid})"/>'
        f'<rect x="0" y="0.75" width="{w}" height="1.2" fill="url(#rim-{uid})"/>'
    )


def glass_shell_close(t: dict[str, Any], w: int, h: int, rx: int) -> str:
    return (
        f'</g><rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="{rx}" '
        f'fill="none" stroke="{t["border"]}" stroke-width="1"/>'
    )


def star_svg(x: float, y: float, color: str, size: float = 0.72) -> str:
    return (
        f'<path transform="translate({x:.1f},{y:.1f}) scale({size})" fill="{color}" '
        'd="M8 .25a.75.75 0 0 1 .673.418l1.882 3.815 4.21.612a.75.75 0 0 1 .416 1.279'
        "l-3.046 2.97.719 4.192a.75.75 0 0 1-1.088.791L8 12.347l-3.766 1.98a.75.75 0 "
        '0 1-1.088-.79l.72-4.194L.818 6.374a.75.75 0 0 1 .416-1.28l4.21-.611L7.327.668A'
        '.75.75 0 0 1 8 .25Z"/>'
    )


def fork_svg(x: float, y: float, color: str, size: float = 0.72) -> str:
    return (
        f'<path transform="translate({x:.1f},{y:.1f}) scale({size})" fill="{color}" '
        'd="M5 5.372v.878c0 .414.336.75.75.75h4.5a.75.75 0 0 0 .75-.75v-.878a2.25 2.25 '
        "0 1 1 1.5 0v.878a2.25 2.25 0 0 1-2.25 2.25h-1.5v2.128a2.251 2.251 0 1 1-1.5 0"
        "V8.5h-1.5A2.25 2.25 0 0 1 3.5 6.25v-.878a2.25 2.25 0 1 1 1.5 0ZM5 3.25a.75.75 "
        "0 1 0-1.5 0 .75.75 0 0 0 1.5 0Zm6.75.75a.75.75 0 1 0 0-1.5.75.75 0 0 0 0 1.5Z"
        'm-3 8.75a.75.75 0 1 0-1.5 0 .75.75 0 0 0 1.5 0Z"/>'
    )


def icon_glyph(kind: str, cx: float, cy: float, color: str, scale: float = 1.0) -> str:
    tx = cx - 8 * scale
    ty = cy - 8 * scale
    t = f'transform="translate({tx:.1f},{ty:.1f}) scale({scale})"'
    if kind == "doc":
        return (
            f'<g {t} fill="none" stroke="{color}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M4 2h5.5L13 5.5V14H4z"/><path d="M9.5 2v3.5H13M6.2 8.5h4.6M6.2 11h3.2"/></g>'
        )
    if kind == "pulse":
        return (
            f'<g {t} fill="none" stroke="{color}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">'
            '<polyline points="1.5 8.5 4.2 8.5 6.2 3.2 9.4 12.8 11.4 8.5 14.5 8.5"/></g>'
        )
    if kind == "cpu":
        return (
            f'<g {t} fill="none" stroke="{color}" stroke-width="1.45" stroke-linecap="round">'
            '<rect x="4" y="4" width="8" height="8" rx="1.6"/>'
            f'<rect x="6.5" y="6.5" width="3" height="3" rx="0.5" fill="{color}" stroke="none"/>'
            '<path d="M6 1.8v2.2M10 1.8v2.2M6 12v2.2M10 12v2.2M1.8 6h2.2M1.8 10h2.2M12 6h2.2M12 10h2.2"/></g>'
        )
    if kind == "cloud":
        return (
            f'<g {t} fill="none" stroke="{color}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M4.2 12.2h7.6a2.7 2.7 0 0 0 .4-5.37 4.2 4.2 0 0 0-8.1-.8 2.9 2.9 0 0 0 .1 6.17z"/>'
            '<path d="M8 7.5v3.2M6.6 9.3L8 10.7l1.4-1.4"/></g>'
        )
    if kind == "drop":
        return (
            f'<g {t} fill="none" stroke="{color}" stroke-width="1.5" stroke-linejoin="round">'
            '<path d="M8 2.2C5.2 6.1 3.8 8.2 3.8 10.1a4.2 4.2 0 1 0 8.4 0c0-1.9-1.4-4-4.2-7.9z"/>'
            '<path d="M6.4 10.7a1.8 1.8 0 0 0 1.8 1.6" stroke-linecap="round"/></g>'
        )
    if kind == "code":
        return (
            f'<g {t} fill="none" stroke="{color}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">'
            '<polyline points="5.5 4.2 1.8 8 5.5 11.8"/>'
            '<polyline points="10.5 4.2 14.2 8 10.5 11.8"/>'
            '<line x1="9.2" y1="3" x2="6.8" y2="13"/></g>'
        )
    if kind == "pad":
        return (
            f'<g {t} fill="none" stroke="{color}" stroke-width="1.45" stroke-linecap="round" stroke-linejoin="round">'
            '<rect x="1.8" y="4.8" width="12.4" height="7" rx="3.2"/>'
            '<path d="M4.8 8.3h2.4M6 7.1v2.4"/>'
            f'<circle cx="10.6" cy="7.7" r="0.65" fill="{color}" stroke="none"/>'
            f'<circle cx="12" cy="9" r="0.65" fill="{color}" stroke="none"/></g>'
        )
    if kind == "repo":
        return (
            f'<g {t} fill="none" stroke="{color}" stroke-width="1.5" stroke-linejoin="round">'
            '<path d="M3 2.5h8.5a1.5 1.5 0 0 1 1.5 1.5v9.5H4.5A1.5 1.5 0 0 1 3 12z"/><path d="M3 11.2h10"/></g>'
        )
    if kind == "download":
        return (
            f'<g {t} fill="none" stroke="{color}" stroke-width="1.55" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M8 2.5v7.8M5 7.4L8 10.5l3-3.1M2.8 13.2h10.4"/></g>'
        )
    if kind == "link":
        return (
            f'<g {t} fill="none" stroke="{color}" stroke-width="1.55" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M6.8 9.2l2.4-2.4"/>'
            '<path d="M9.8 4.4l.8-.8a2.5 2.5 0 0 1 3.5 3.5l-1.9 1.9a2.5 2.5 0 0 1-3.5 0"/>'
            '<path d="M6.2 11.6l-.8.8a2.5 2.5 0 0 1-3.5-3.5l1.9-1.9a2.5 2.5 0 0 1 3.5 0"/></g>'
        )
    if kind == "chat":
        return (
            f'<g {t} fill="none" stroke="{color}" stroke-width="1.5" stroke-linejoin="round">'
            '<path d="M2.5 3.8A1.8 1.8 0 0 1 4.3 2h7.4a1.8 1.8 0 0 1 1.8 1.8v6.1a1.8 1.8 0 0 1-1.8 1.8H7l-3.2 2.4v-2.4H4.3a1.8 1.8 0 0 1-1.8-1.8z"/></g>'
        )
    return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{4.2 * scale:.1f}" fill="none" stroke="{color}" stroke-width="1.5"/>'


def arrow_up_right(x: float, y: float, color: str) -> str:
    return (
        f'<g transform="translate({x:.1f},{y:.1f})" fill="none" stroke="{color}" '
        'stroke-width="1.45" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M2 10L10 2M4.5 2H10v5.5"/></g>'
    )
