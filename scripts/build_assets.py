# -*- coding: utf-8 -*-
"""Generate the self-hosted SVG assets used by the GitHub profile README.

Everything here is offline-capable except the optional API calls:
  * REST  -> public repo / follower / language stats  (no token needed)
  * GraphQL -> contribution calendar                  (needs a token)

Run:
    python scripts/build_assets.py            # refresh dynamic assets
    python scripts/build_assets.py --static   # only the static hero/typing svgs
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

USER = os.environ.get("PROFILE_USER", "meditator1117-cloud")
TOKEN = (
    os.environ.get("GITHUB_TOKEN")
    or os.environ.get("GH_TOKEN")
    or ""
).strip()
API = "https://api.github.com"

# ---------------------------------------------------------------- palette ---
PALETTE = {
    "bg0": "#05070f",
    "bg1": "#0b1030",
    "panel": "#0d1226",
    "line": "#1e2748",
    "cyan": "#22d3ee",
    "violet": "#a78bfa",
    "pink": "#f472b6",
    "green": "#34d399",
    "amber": "#fbbf24",
    "text": "#e6edf7",
    "muted": "#8b96b0",
}

LANG_COLORS = {
    "Python": "#3572A5",
    "Jupyter Notebook": "#DA5B0B",
    "HTML": "#e34c26",
    "CSS": "#563d7c",
    "JavaScript": "#f1e05a",
    "TypeScript": "#3178c6",
    "Shell": "#89e051",
    "C": "#555555",
    "C++": "#f34b7d",
    "Verilog": "#b2b7f8",
    "SystemVerilog": "#DAE1C2",
    "Markdown": "#083fa1",
    "Dockerfile": "#384d54",
    "CMake": "#DA3434",
    "Makefile": "#427819",
    "Vim Script": "#199f4b",
    "Rust": "#dea584",
    "Go": "#00ADD8",
    "Java": "#b07219",
    "VHDL": "#adb2cb",
    "TeX": "#3D6117",
    "Lua": "#000080",
    "Objective-C": "#438eff",
    "Batchfile": "#C1F12E",
    "PowerShell": "#012456",
    "MATLAB": "#e16737",
    "Jinja": "#a52a22",
    "Vue": "#41b883",
    "Svelte": "#ff3e00",
    "SCSS": "#c6538c",
}

MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', Roboto, Helvetica, Arial, sans-serif"


def write(name: str, content: str) -> None:
    path = ASSETS / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    print(f"  wrote assets/{name}  ({len(content) / 1024:.1f} KB)")


# ============================================================== hero banner ===
HERO = """<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="300" viewBox="0 0 1200 300" role="img" aria-label="Floss profile banner">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#05070f"/>
      <stop offset=".45" stop-color="#0a0f2c"/>
      <stop offset="1" stop-color="#04070f"/>
    </linearGradient>
    <linearGradient id="name" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#67e8f9"/>
      <stop offset=".5" stop-color="#a78bfa"/>
      <stop offset="1" stop-color="#f472b6"/>
    </linearGradient>
    <linearGradient id="sheen" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#ffffff" stop-opacity="0"/>
      <stop offset=".5" stop-color="#ffffff" stop-opacity=".85"/>
      <stop offset="1" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
    <radialGradient id="b1"><stop offset="0" stop-color="#22d3ee" stop-opacity=".55"/><stop offset="1" stop-color="#22d3ee" stop-opacity="0"/></radialGradient>
    <radialGradient id="b2"><stop offset="0" stop-color="#a78bfa" stop-opacity=".50"/><stop offset="1" stop-color="#a78bfa" stop-opacity="0"/></radialGradient>
    <radialGradient id="b3"><stop offset="0" stop-color="#f472b6" stop-opacity=".38"/><stop offset="1" stop-color="#f472b6" stop-opacity="0"/></radialGradient>
    <radialGradient id="core"><stop offset="0" stop-color="#67e8f9" stop-opacity=".95"/><stop offset="1" stop-color="#67e8f9" stop-opacity="0"/></radialGradient>
    <filter id="soft" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="62"/></filter>
    <filter id="glow" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="7"/></filter>
    <pattern id="grid" width="42" height="42" patternUnits="userSpaceOnUse">
      <path d="M42 0H0v42" fill="none" stroke="#ffffff" stroke-opacity=".035" stroke-width="1"/>
    </pattern>
  </defs>

  <rect width="1200" height="300" fill="url(#bg)"/>
  <rect width="1200" height="300" fill="url(#grid)"/>

  <g filter="url(#soft)">
    <circle cx="150" cy="40" r="170" fill="url(#b1)">
      <animate attributeName="cx" values="150;330;150" dur="21s" repeatCount="indefinite"/>
      <animate attributeName="cy" values="40;130;40" dur="27s" repeatCount="indefinite"/>
    </circle>
    <circle cx="1010" cy="250" r="200" fill="url(#b2)">
      <animate attributeName="cx" values="1010;860;1010" dur="25s" repeatCount="indefinite"/>
      <animate attributeName="cy" values="250;160;250" dur="19s" repeatCount="indefinite"/>
    </circle>
    <circle cx="720" cy="20" r="130" fill="url(#b3)">
      <animate attributeName="cy" values="20;110;20" dur="23s" repeatCount="indefinite"/>
      <animate attributeName="cx" values="720;640;720" dur="29s" repeatCount="indefinite"/>
    </circle>
  </g>

  <!-- signal traces -->
  <g fill="none" stroke="#22d3ee" stroke-width="1.4" stroke-opacity=".38" stroke-linecap="round">
    <path d="M0 232h150l42-42h130l46 46h180" stroke-dasharray="14 10">
      <animate attributeName="stroke-dashoffset" values="0;96" dur="3.2s" repeatCount="indefinite"/>
    </path>
    <path d="M1200 96h-190l-40 40H820l-38-38H640" stroke="#a78bfa" stroke-opacity=".32" stroke-dasharray="10 14">
      <animate attributeName="stroke-dashoffset" values="0;-96" dur="4.1s" repeatCount="indefinite"/>
    </path>
  </g>
  <g fill="#22d3ee" fill-opacity=".55">
    <circle cx="192" cy="190" r="2.6"><animate attributeName="fill-opacity" values=".15;.9;.15" dur="3.2s" repeatCount="indefinite"/></circle>
    <circle cx="482" cy="236" r="2.2"><animate attributeName="fill-opacity" values=".15;.9;.15" dur="3.2s" begin="1.1s" repeatCount="indefinite"/></circle>
    <circle cx="970" cy="136" r="2.6"><animate attributeName="fill-opacity" values=".15;.9;.15" dur="4.1s" begin=".5s" repeatCount="indefinite"/></circle>
    <circle cx="782" cy="98" r="2.2"><animate attributeName="fill-opacity" values=".15;.9;.15" dur="4.1s" begin="1.8s" repeatCount="indefinite"/></circle>
  </g>

  <!-- chip die -->
  <g transform="translate(880,60)" opacity=".95">
    <rect x="0" y="0" width="180" height="180" rx="22" fill="#0b1226" fill-opacity=".72" stroke="#2b3766" stroke-width="1.4"/>
    <rect x="34" y="34" width="112" height="112" rx="14" fill="#101a38" stroke="#3d4a86" stroke-width="1.2"/>
    <rect x="58" y="58" width="64" height="64" rx="9" fill="url(#core)" opacity=".30"/>
    <rect x="58" y="58" width="64" height="64" rx="9" fill="none" stroke="#67e8f9" stroke-opacity=".55" stroke-width="1.1"/>
    <g stroke="#67e8f9" stroke-opacity=".5" stroke-width="2.2" stroke-linecap="round">
      <path d="M20 -0v-12M50 -0v-12M80 -0v-12M110 -0v-12M140 -0v-12M160 -0v-12"/>
      <path d="M20 180v12M50 180v12M80 180v12M110 180v12M140 180v12M160 180v12"/>
      <path d="M0 20h-12M0 50h-12M0 80h-12M0 110h-12M0 140h-12M0 160h-12"/>
      <path d="M180 20h12M180 50h12M180 80h12M180 110h12M180 140h12M180 160h12"/>
    </g>
    <g fill="#67e8f9" fill-opacity=".35">
      <circle cx="90" cy="90" r="26" filter="url(#glow)">
        <animate attributeName="r" values="18;34;18" dur="4.6s" repeatCount="indefinite"/>
        <animate attributeName="fill-opacity" values=".55;.12;.55" dur="4.6s" repeatCount="indefinite"/>
      </circle>
    </g>
  </g>

  <!-- identity -->
  <g font-family="__SANS__">
    <text x="72" y="82" fill="#7f8db0" font-size="15" letter-spacing="3.4" font-family="__MONO__">HELLO, WORLD</text>
    <text x="68" y="168" font-size="82" font-weight="800" fill="url(#name)" letter-spacing="-1.5">Floss</text>
    <rect x="72" y="188" width="150" height="3" rx="1.5" fill="url(#name)" opacity=".9"/>
    <rect x="72" y="188" width="150" height="3" rx="1.5" fill="url(#sheen)">
      <animate attributeName="x" values="72;222" dur="3.6s" repeatCount="indefinite"/>
    </rect>
    <text x="72" y="228" fill="#c7d2e8" font-size="21">Semiconductor <tspan fill="#22d3ee">×</tspan> AI Tooling Engineer</text>
    <text x="72" y="262" fill="#7f8db0" font-size="16" font-family="__MONO__">@meditator1117-cloud</text>
    <g font-family="__MONO__" font-size="13">
      <rect x="282" y="246" width="86" height="26" rx="13" fill="#22d3ee" fill-opacity=".10" stroke="#22d3ee" stroke-opacity=".45"/>
      <text x="325" y="263" fill="#67e8f9" text-anchor="middle">Python</text>
      <rect x="378" y="246" width="80" height="26" rx="13" fill="#a78bfa" fill-opacity=".10" stroke="#a78bfa" stroke-opacity=".45"/>
      <text x="418" y="263" fill="#c4b5fd" text-anchor="middle">LLM</text>
      <rect x="468" y="246" width="84" height="26" rx="13" fill="#34d399" fill-opacity=".10" stroke="#34d399" stroke-opacity=".45"/>
      <text x="510" y="263" fill="#6ee7b7" text-anchor="middle">RTL</text>
    </g>
  </g>
</svg>
"""


def build_hero() -> str:
    return HERO.replace("__SANS__", SANS).replace("__MONO__", MONO)


# ============================================================= typing lines ===
TYPING_LINES = [
    "> turning one sentence of a requirement into an engineering spec",
    "> Python + stdlib only  ·  verifiable, not vibes",
    "> shipping small tools and writing down what I learn",
]


def build_typing() -> str:
    """Typewriter banner built from SMIL clip animations.

    The panel is fully opaque so the text stays legible on both the light
    and the dark GitHub theme. `values` and `keyTimes` must have the same
    length or browsers silently drop the animation.
    """
    width = 660
    row_h = 26
    pad = 16
    n = len(TYPING_LINES)
    height = pad * 2 + row_h * n
    cycle = 4.6
    total = cycle * n
    grow = 0.30

    defs = []
    body = []
    for i, line in enumerate(TYPING_LINES):
        adv = 8.4                       # monospace advance at 14px
        text_w = 14 + len(line) * adv + 4
        s = round(i * cycle / total, 4)
        s2 = round(s + grow, 4)
        e = round((i + 1) * cycle / total - 0.01, 4)

        clip_id = f"clip{i}"
        defs.append(
            f'<clipPath id="{clip_id}">'
            f'<rect x="0" y="{pad + i * row_h - 16}" width="0" height="{row_h + 6}">'
            f'<animate attributeName="width" values="0;0;{text_w:.0f};{text_w:.0f};0" '
            f'keyTimes="0;{s};{s2};{e};1" dur="{total}s" repeatCount="indefinite" calcMode="linear"/>'
            f'</rect></clipPath>'
        )
        body.append(
            f'<g clip-path="url(#{clip_id})">'
            f'<text x="14" y="{pad + row_h * (i + 1) - 8}" fill="#c7d2e8" '
            f'font-family="{MONO}" font-size="14">{escape(line)}</text>'
            f'</g>'
        )
        caret_x = 14 + len(line) * adv
        body.append(
            f'<rect x="{caret_x:.0f}" y="{pad + row_h * (i + 1) - 19}" width="8" height="16" rx="1" fill="#22d3ee">'
            f'<animate attributeName="opacity" values="0;1;1;0;0" '
            f'keyTimes="0;{s};{s2};{e};1" dur="{total}s" repeatCount="indefinite"/>'
            f'</rect>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="typing intro">
  <defs>
    {"".join(defs)}
    <linearGradient id="tp" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#0d1226"/><stop offset="1" stop-color="#080c1c"/>
    </linearGradient>
  </defs>
  <rect width="{width}" height="{height}" rx="14" fill="url(#tp)" stroke="#1e2748"/>
  <rect x="0" y="0" width="3" height="{height}" rx="1.5" fill="#22d3ee" opacity=".8"/>
  {"".join(body)}
</svg>
"""

# ================================================================ api layer ===
def _get(url: str, accept: str = "application/vnd.github+json") -> dict:
    req = urllib.request.Request(url, headers={"Accept": accept, "User-Agent": "profile-builder"})
    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_user() -> dict:
    return _get(f"{API}/users/{USER}")


def fetch_repos() -> list:
    repos = []
    for page in range(1, 4):
        batch = _get(f"{API}/users/{USER}/repos?per_page=100&page={page}&sort=updated")
        if not batch:
            break
        repos.extend(batch)
        if len(batch) < 100:
            break
    return repos


def fetch_contributions() -> dict:
    """Contribution calendar via GraphQL. Requires a token."""
    if not TOKEN:
        raise RuntimeError("no token")
    query = """
    query($login:String!){
      user(login:$login){
        contributionsCollection{
          contributionCalendar{
            totalContributions
            weeks{ contributionDays{ date contributionCount color } }
          }
          restrictedContributionsCount
        }
      }
    }"""
    body = json.dumps({"query": query, "variables": {"login": USER}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=body,
        headers={
            "Content-Type": "application/json",
            "User-Agent": "profile-builder",
            "Authorization": f"Bearer {TOKEN}",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if data.get("errors"):
        raise RuntimeError(data["errors"][0].get("message", "graphql error"))
    return data["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def fetch_languages(repos: list) -> dict:
    """Aggregate bytes per language across public repos."""
    totals: dict = {}
    for repo in repos[:60]:
        if repo.get("fork") or repo.get("size", 0) == 0:
            continue
        try:
            langs = _get(f"{API}/repos/{USER}/{repo['name']}/languages")
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError):
            continue
        for name, size in langs.items():
            totals[name] = totals.get(name, 0) + size
    return totals


def fetch_events() -> list:
    """Recent public activity. REST only, no token required."""
    events = _get(f"{API}/users/{USER}/events/public?per_page=100")
    return events


def describe_event(ev: dict) -> tuple:
    """-> (kind, detail). No icon glyphs: they render inconsistently across
    OS fonts, and the coloured dot already carries the visual accent."""
    t = ev.get("type", "")
    repo = (ev.get("repo") or {}).get("name", "")
    short = repo.split("/")[-1] if repo else ""
    payload = ev.get("payload") or {}

    def with_repo(detail: str) -> str:
        if short and detail:
            return f"{short} · {detail}"
        return detail or short

    if t == "PushEvent":
        commits = payload.get("commits") or []
        n = len(commits)
        msg = ((commits[0].get("message", "") if commits else "").splitlines() or [""])[0]
        detail = f"{n} commit{'s' if n != 1 else ''}" + (f" · {msg}" if msg else "")
        return ("push", with_repo(detail))
    if t == "CreateEvent":
        ref = payload.get("ref_type", "repo")
        if payload.get("ref"):
            ref = f"{ref} {payload['ref']}"
        return ("created", with_repo(ref))
    if t == "IssuesEvent":
        issue = (payload.get("issue") or {}).get("title", "")
        return (f"issue {payload.get('action', '')}".strip(), with_repo(issue))
    if t == "PullRequestEvent":
        pr = (payload.get("pull_request") or {}).get("title", "")
        return (f"pr {payload.get('action', '')}".strip(), with_repo(pr))
    if t == "ReleaseEvent":
        rel = (payload.get("release") or {}).get("tag_name", "")
        return ("release", with_repo(rel))
    if t == "WatchEvent":
        return ("starred", short or repo)
    if t == "ForkEvent":
        return ("forked", short or repo)
    if t == "MemberEvent":
        return ("collaborator", short or repo)
    return (t.lower().replace("event", "") or "event", short or repo)


def _event_color(kind: str) -> str:
    if kind.startswith("issue") or kind.startswith("pr "):
        return "#f472b6"
    return {
        "push": "#22d3ee",
        "created": "#a78bfa",
        "release": "#fbbf24",
        "starred": "#fbbf24",
        "forked": "#34d399",
        "collaborator": "#34d399",
    }.get(kind, "#8b96b0")


def _ago(iso: str) -> str:
    try:
        dt = datetime.strptime(iso, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    except (ValueError, TypeError):
        return ""
    delta = datetime.now(timezone.utc) - dt
    days = delta.days
    if days <= 0:
        hours = max(1, delta.seconds // 3600)
        return f"{hours}h ago"
    if days < 30:
        return f"{days}d ago"
    if days < 365:
        return f"{days // 30}mo ago"
    return f"{days // 365}y ago"


# ============================================================ text measuring ===
def _em_width(ch: str) -> float:
    """Rough advance width in em, good enough for laying out SVG text."""
    if ch in "\u200b\ufe0f":
        return 0.0
    if ord(ch) < 128:
        if ch == " ":
            return 0.32
        if ch in "ilI.,:;'|!":
            return 0.30
        if ch in "mwMW@":
            return 0.88
        return 0.58
    if ch in "→←↑↓":
        return 0.9
    return 1.0


def _text_units(s: str) -> float:
    return sum(_em_width(c) for c in s)


def _fit(text: str, limit: float) -> str:
    """Truncate to at most `limit` em, appending an ellipsis."""
    if _text_units(text) <= limit:
        return text
    out, used = [], 0.0
    for ch in text:
        w = _em_width(ch)
        if used + w > limit - 0.7:      # leave room for "…"
            break
        out.append(ch)
        used += w
    return "".join(out).rstrip(" ,·/→-") + "…"


_BREAK_AFTER = set(" ，、。；：,;:!?）)】」』/·")
_BREAK_BEFORE = set("→（(【「『")


def _wrap(text: str, limit: float, max_lines: int = 2) -> list:
    """Greedy visual-width wrap for mixed CJK/Latin copy.

    Prefers breaking on spaces, CJK punctuation and arrow boundaries so
    Latin words such as `sitemap` are never split in half.
    """
    lines: list = []
    rest = text.strip()
    while rest and len(lines) < max_lines:
        if _text_units(rest) <= limit:
            lines.append(rest)
            rest = ""
            break
        used = 0.0
        cut = 0
        last_break = 0
        for i, ch in enumerate(rest):
            w = _em_width(ch)
            if used + w > limit and i > 0:
                break
            used += w
            cut = i + 1
            if ch in _BREAK_AFTER:
                last_break = i + 1
            elif ch in _BREAK_BEFORE and i > 0:
                last_break = i
        if last_break <= 0:
            last_break = cut
        lines.append(rest[:last_break].rstrip())
        rest = rest[last_break:].lstrip()
    if rest:
        lines[-1] = _fit(lines[-1] + " " + rest, limit)
    return lines


# ============================================================ stats artwork ===
def _card_shell(w: int, h: int, body: str, title: str, subtitle: str = "") -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)}">
  <defs>
    <linearGradient id="panel" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#0d1226"/><stop offset="1" stop-color="#080c1c"/>
    </linearGradient>
    <linearGradient id="accent" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#22d3ee"/><stop offset=".55" stop-color="#a78bfa"/><stop offset="1" stop-color="#f472b6"/>
    </linearGradient>
  </defs>
  <rect width="{w}" height="{h}" rx="16" fill="url(#panel)" stroke="#1e2748"/>
  <rect x="0" y="0" width="{w}" height="4" rx="2" fill="url(#accent)"/>
  <text x="22" y="34" fill="#e6edf7" font-size="16" font-weight="600" font-family="{SANS}">{escape(title)}</text>
  <text x="{w - 22}" y="34" fill="#6b7794" font-size="12" text-anchor="end" font-family="{MONO}">{escape(subtitle)}</text>
{body}
</svg>
"""


def build_stats(user: dict, repos: list, calendar: dict | None) -> str:
    stars = sum(r.get("stargazers_count", 0) for r in repos)
    total_contrib = calendar["totalContributions"] if calendar else None

    cells = [
        ("Public repos", len([r for r in repos if not r.get("fork")]), "#a78bfa"),
        ("Stars earned", stars, "#f472b6"),
        ("Followers", user.get("followers", 0), "#34d399"),
        ("Member since", (user.get("created_at") or "")[:4] or "--", "#fbbf24"),
    ]
    if calendar:
        cells = [
            ("Contributions (1y)", total_contrib, "#22d3ee"),
            ("Best streak", _longest_streak(calendar), "#22d3ee"),
        ] + cells

    # Fixed 520x210 canvas: 2x3 tiles with a token, 2x2 without. The card
    # never changes size, so the README layout is stable either way.
    w, h = 520, 210
    cols = 3 if len(cells) > 4 else 2
    pad, gap, tile_h = 22, 10, 66
    tile_w = (w - pad * 2 - gap * (cols - 1)) / cols
    tiles = []
    for i, (label, value, color) in enumerate(cells):
        col, row = i % cols, i // cols
        x = pad + col * (tile_w + gap)
        y = 52 + row * (tile_h + gap)
        text = "--" if value is None else (f"{value:,}" if isinstance(value, int) else str(value))
        tiles.append(
            f'  <rect x="{x:.1f}" y="{y}" width="{tile_w:.1f}" height="{tile_h}" rx="12" fill="#0a0f22" stroke="#1a2344"/>'
            f'\n  <rect x="{x + 12:.1f}" y="{y + 12}" width="3" height="42" rx="1.5" fill="{color}" opacity=".9"/>'
            f'\n  <text x="{x + 24:.1f}" y="{y + 23}" fill="#8b96b0" font-size="10.5" font-family="{SANS}">{escape(label)}</text>'
            f'\n  <text x="{x + 24:.1f}" y="{y + 51}" fill="#e6edf7" font-size="22" font-weight="700" font-family="{MONO}">{escape(text)}</text>'
        )
    body = "\n".join(tiles)
    subtitle = USER if calendar is None else "last 12 months"
    return _card_shell(w, h, body, "GitHub Stats", subtitle)


def _longest_streak(calendar: dict) -> int:
    best = cur = 0
    for week in calendar["weeks"]:
        for day in week["contributionDays"]:
            cur = cur + 1 if day["contributionCount"] > 0 else 0
            best = max(best, cur)
    return best


def build_langs(langs: dict) -> str:
    items = sorted(langs.items(), key=lambda kv: -kv[1])[:6]

    # donut on the left, legend column on the right
    w, h = 368, 210
    donut_cx, donut_cy, r, stroke = 96, 118, 58, 16
    legend_x = 200

    if not items:
        # Never invent a language: an honest empty ring until code is public.
        body = (
            f'  <g>\n'
            f'    <circle cx="{donut_cx}" cy="{donut_cy}" r="{r}" fill="none" stroke="#182140" stroke-width="{stroke}"/>\n'
            f'    <circle cx="{donut_cx}" cy="{donut_cy}" r="{r - stroke / 2 - 1}" fill="#0b1020"/>\n'
            f'    <text x="{donut_cx}" y="{donut_cy + 2}" fill="#6b7794" font-size="21" font-weight="700" text-anchor="middle" font-family="{MONO}">--</text>\n'
            f'    <text x="{donut_cx}" y="{donut_cy + 19}" fill="#6b7794" font-size="10" text-anchor="middle" font-family="{MONO}">BYTES</text>\n'
            f'  </g>\n'
            f'  <text x="{legend_x}" y="112" fill="#c7d2e8" font-size="13" font-family="{SANS}">No public code yet</text>\n'
            f'  <text x="{legend_x}" y="132" fill="#6b7794" font-size="11" font-family="{SANS}">fills in as you ship</text>'
        )
        return _card_shell(w, h, body, "Top Languages", "bytes")

    total = sum(v for _, v in items)
    circ = 2 * 3.14159265 * r
    offset = 0.0
    arcs = []
    for name, value in items:
        frac = value / total
        color = LANG_COLORS.get(name, "#8b96b0")
        arcs.append(
            f'    <circle cx="{donut_cx}" cy="{donut_cy}" r="{r}" fill="none" stroke="{color}" '
            f'stroke-width="{stroke}" stroke-dasharray="{circ * frac:.3f} {circ:.3f}" '
            f'stroke-dashoffset="{-circ * offset:.3f}" transform="rotate(-90 {donut_cx} {donut_cy})"/>'
        )
        offset += frac

    legend = []
    # Fit up to 6 rows between y=62 and y=180 around the donut's centre.
    n = len(items)
    step = 28 if n == 1 else min(28.0, 116.0 / (n - 1))
    y = 118 + 4.5 - (n - 1) * step / 2
    for name, value in items:
        pct = value / total * 100
        color = LANG_COLORS.get(name, "#8b96b0")
        name_em = _text_units(name)
        fs = 13 if name_em <= 7.0 else max(9.5, 7.0 * 13 / name_em)
        legend.append(
            f'  <circle cx="{legend_x}" cy="{y - 5}" r="5" fill="{color}"/>'
            f'\n  <text x="{legend_x + 14}" y="{y}" fill="#c7d2e8" font-size="{fs:.1f}" font-family="{SANS}">{escape(name)}</text>'
            f'\n  <text x="{legend_x + 150}" y="{y}" fill="#6b7794" font-size="12" text-anchor="end" font-family="{MONO}">{pct:.1f}%</text>'
        )
        y += step

    if total >= 1_000_000:
        amount = f"{total / 1_000_000:.1f}M"
    elif total >= 1024:
        amount = f"{total / 1024:.0f}K"
    else:
        amount = str(total)

    body = (
        f'  <g>\n' + "\n".join(arcs) + f'\n    <circle cx="{donut_cx}" cy="{donut_cy}" r="{r - stroke / 2 - 1}" fill="#0b1020"/>\n'
        f'    <text x="{donut_cx}" y="{donut_cy + 2}" fill="#e6edf7" font-size="21" font-weight="700" text-anchor="middle" font-family="{MONO}">{amount}</text>\n'
        f'    <text x="{donut_cx}" y="{donut_cy + 19}" fill="#6b7794" font-size="10" text-anchor="middle" font-family="{MONO}">BYTES</text>\n  </g>\n'
        + "\n".join(legend)
    )
    return _card_shell(w, h, body, "Top Languages", "bytes")


def build_activity(calendar: dict | None, events: list | None = None) -> str:
    """Contribution heatmap when a token is available, otherwise a live
    'recent activity' timeline built from the public event stream."""
    if calendar and calendar.get("totalContributions"):
        return _build_heatmap(calendar)
    return _build_timeline(events or [])


def _build_heatmap(calendar: dict) -> str:
    """Full-width 52-week contribution grid (design width 860)."""
    w, h = 860, 210
    weeks = calendar["weeks"][-52:]
    cell, gap, top, left = 11, 3, 64, 22
    stride = cell + gap
    counts = [d["contributionCount"] for wk in weeks for d in wk["contributionDays"]]
    peak = max(counts) if counts else 0
    # Own dark-theme palette: the GraphQL `color` field is tuned for GitHub's
    # light theme and washes out on this panel.
    levels = ["#111a36", "#0e4429", "#006d32", "#26a641", "#39d353"]

    def level(count: int) -> int:
        if count <= 0 or peak <= 0:
            return 0
        frac = count / peak
        if frac <= 0.25:
            return 1
        if frac <= 0.5:
            return 2
        if frac <= 0.75:
            return 3
        return 4

    grid = []
    months = []
    last_month = ""
    last_label_ci = -9
    for ci, week in enumerate(weeks):
        days = week["contributionDays"]
        if days:
            month = days[0]["date"][:7]
            if month != last_month and (ci - last_label_ci) >= 3:
                label = datetime.strptime(days[0]["date"], "%Y-%m-%d").strftime("%b")
                months.append(
                    f'  <text x="{left + ci * stride}" y="{top - 9}" fill="#6b7794" font-size="10" font-family="{MONO}">{label}</text>'
                )
                last_month = month
                last_label_ci = ci
        for di, day in enumerate(days):
            count = day["contributionCount"]
            x = left + ci * stride
            y = top + di * stride
            grid.append(
                f'  <rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2.5" fill="{levels[level(count)]}">'
                f'<title>{escape(day["date"])}: {count} contributions</title></rect>'
            )

    ly = top + 7 * stride + 25
    legend = [
        f'  <text x="{left}" y="{ly}" fill="#6b7794" font-size="10.5" font-family="{MONO}">Less</text>'
    ]
    for i, col in enumerate(levels):
        legend.append(
            f'  <rect x="{left + 34 + i * 15}" y="{ly - 10}" width="10" height="10" rx="2" fill="{col}"/>'
        )
    legend.append(
        f'  <text x="{left + 34 + 5 * 15 + 2}" y="{ly}" fill="#6b7794" font-size="10.5" font-family="{MONO}">More</text>'
    )
    legend.append(
        f'  <text x="{w - 22}" y="{ly}" fill="#e6edf7" font-size="12" font-weight="600" text-anchor="end" font-family="{MONO}">'
        f'{calendar["totalContributions"]:,} contributions · last 12 months</text>'
    )

    body = "\n".join(months + grid + legend)
    return _card_shell(w, h, body, "Activity", "last 12 months")


def _build_timeline(events: list) -> str:
    """Full-width public event log (design width 860)."""
    w = 860
    rows = []
    shown = 0
    for ev in events:
        if shown >= 6:
            break
        kind, detail = describe_event(ev)
        when = _ago(ev.get("created_at", ""))
        y = 66 + shown * 30
        color = _event_color(kind)
        rows.append(
            f'  <circle cx="32" cy="{y - 4}" r="4" fill="{color}"/>'
            f'\n  <text x="48" y="{y}" fill="{color}" font-size="12.5" font-weight="600" font-family="{MONO}">{escape(kind)}</text>'
            f'\n  <text x="176" y="{y}" fill="#c7d2e8" font-size="12.5" font-family="{SANS}">{escape(_fit(detail, 47))}</text>'
            f'\n  <text x="{w - 22}" y="{y}" fill="#5a6684" font-size="11" text-anchor="end" font-family="{MONO}">{escape(when)}</text>'
            f'\n  <line x1="22" y1="{y + 10}" x2="{w - 22}" y2="{y + 10}" stroke="#161d38" stroke-width="1"/>'
        )
        shown += 1

    if not rows:
        # First-run state. Deliberately reads as "starting", not "broken".
        rows = [
            f'  <circle cx="46" cy="84" r="5" fill="#22d3ee">'
            f'<animate attributeName="opacity" values="1;.3;1" dur="2.6s" repeatCount="indefinite"/></circle>',
            f'  <circle cx="46" cy="84" r="5" fill="none" stroke="#22d3ee" stroke-width="1.5" opacity=".5">'
            f'<animate attributeName="r" values="5;14" dur="2.6s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values=".5;0" dur="2.6s" repeatCount="indefinite"/></circle>',
            f'  <text x="72" y="80" fill="#c7d2e8" font-size="13.5" font-family="{SANS}">First public commits are landing soon.</text>',
            f'  <text x="72" y="102" fill="#6b7794" font-size="12" font-family="{SANS}">Building in the open — starting with Idea-Lens.</text>',
            f'  <line x1="22" y1="122" x2="{w - 22}" y2="122" stroke="#161d38" stroke-width="1"/>',
        ]
        return _card_shell(w, 138, "\n".join(rows), "Recent Activity", "warming up")

    h = 92 + (shown - 1) * 30
    body = "\n".join(rows)
    return _card_shell(w, h, body, "Recent Activity", "live")


def build_badge_row(user: dict, repos: list) -> str:
    """A slim strip of shields, drawn locally so nothing depends on shields.io."""
    stars = sum(r.get("stargazers_count", 0) for r in repos)
    items = [
        ("repos", len([r for r in repos if not r.get("fork")]), "#22d3ee"),
        ("stars", stars, "#f472b6"),
        ("followers", user.get("followers", 0), "#34d399"),
        ("since", (user.get("created_at") or "2015-01-01")[:4], "#a78bfa"),
    ]
    x = 4
    parts = []
    for label, value, color in items:
        label_w = 16 + len(label) * 8.4
        value_w = 26 + len(str(value)) * 10.5
        parts.append(
            f'  <rect x="{x}" y="8" width="{label_w}" height="32" rx="0" fill="#141b33" stroke="#1e2748"/>'
            f'\n  <rect x="{x + label_w}" y="8" width="{value_w}" height="32" rx="0" fill="#0a0f22" stroke="#1e2748"/>'
            f'\n  <text x="{x + label_w / 2}" y="28" fill="#8b96b0" font-size="12" text-anchor="middle" font-family="{MONO}">{escape(label)}</text>'
            f'\n  <text x="{x + label_w + value_w / 2}" y="28" fill="{color}" font-size="13" font-weight="700" text-anchor="middle" font-family="{MONO}">{escape(str(value))}</text>'
        )
        x += label_w + value_w + 6
    w = x + 4
    h = 48
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="profile badges">
  <defs>
    <linearGradient id="accent" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#22d3ee"/><stop offset=".55" stop-color="#a78bfa"/><stop offset="1" stop-color="#f472b6"/>
    </linearGradient>
  </defs>
  <rect width="{w}" height="{h}" rx="10" fill="#080c1c" stroke="#1e2748"/>
  <rect x="0" y="0" width="{w}" height="2" rx="1" fill="url(#accent)" opacity=".85"/>
{chr(10).join(parts)}
</svg>
"""


# ========================================================== project cards ===
PROJECTS = [
    {
        "slug": "idea-lens",
        "title": "Idea-Lens",
        "tagline": "把一句甲方需求，变成能给 AI 开工的工程书",
        "desc": "结构化澄清 → 模块拆解 → 分档 → 生成 → 四重门禁 → 真实运行验收，"
                "输出自包含的工程书与可下载的开工包。",
        "stack": ["Python", "Stdlib Only", "LLM", "HTML/CSS/JS"],
        "url": "https://github.com/meditator1117-cloud/Idea-Lens",
        "accent": "#22d3ee",
    },
    {
        "slug": "personal-site",
        "title": "Personal Site",
        "tagline": "个人品牌站 + 一稿多发的内容系统",
        "desc": "零依赖静态站：Markdown 写一次，站内成文、分发到多个社媒平台，"
                "带 RSS / sitemap / 标签 / 深浅主题。",
        "stack": ["Python", "Static Site", "Markdown", "GitHub Actions"],
        "url": "https://meditator1117-cloud.github.io/",
        "accent": "#a78bfa",
    },
]


def build_project_card(proj: dict) -> str:
    w, h = 460, 232
    accent = proj["accent"]
    chips = []
    x = 24
    for tech in proj["stack"][:4]:
        cw = 13 + len(tech) * 7.4
        chips.append(
            f'  <rect x="{x}" y="{h - 44}" width="{cw:.0f}" height="24" rx="12" fill="{accent}" fill-opacity=".10" stroke="{accent}" stroke-opacity=".45"/>'
            f'\n  <text x="{x + cw / 2:.0f}" y="{h - 27}" fill="{accent}" font-size="11" text-anchor="middle" font-family="{MONO}">{escape(tech)}</text>'
        )
        x += cw + 8

    # Wrap by visual width so CJK and Latin mix cleanly and words like
    # "sitemap" never get cut in half, unlike a fixed character slice.
    desc_lines = _wrap(proj["desc"], 32.5, max_lines=3)
    desc_svg = "\n".join(
        f'  <text x="24" y="{92 + i * 20}" fill="#8b96b0" font-size="12.5" font-family="{SANS}">{escape(line)}</text>'
        for i, line in enumerate(desc_lines)
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(proj['title'])}">
  <defs>
    <linearGradient id="pg-{proj['slug']}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#0d1226"/><stop offset="1" stop-color="#080c1c"/>
    </linearGradient>
  </defs>
  <rect width="{w}" height="{h}" rx="14" fill="url(#pg-{proj['slug']})" stroke="#1e2748"/>
  <rect x="0" y="0" width="{w}" height="3" rx="1.5" fill="{accent}"/>
  <text x="24" y="40" fill="#e6edf7" font-size="19" font-weight="700" font-family="{SANS}">{escape(proj['title'])}</text>
  <text x="24" y="64" fill="{accent}" font-size="13" font-family="{SANS}">{escape(proj['tagline'])}</text>
{desc_svg}
  {"".join(chips)}
  <text x="{w - 24}" y="36" fill="#5a6684" font-size="11" text-anchor="end" font-family="{MONO}">view →</text>
</svg>
"""

# ==================================================================== main ===
def main() -> int:
    global USER
    ap = argparse.ArgumentParser()
    ap.add_argument("--static", action="store_true", help="only write the static svg art")
    ap.add_argument("--user", default=USER)
    args = ap.parse_args()

    USER = args.user

    print(f"[profile-builder] user={USER} token={'yes' if TOKEN else 'no'}")
    print("[profile-builder] static assets")
    write("hero-floss.svg", build_hero())
    write("typing.svg", build_typing())

    if args.static:
        return 0

    print("[profile-builder] fetching live data")
    try:
        user = fetch_user()
        repos = fetch_repos()
    except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError) as exc:
        print(f"  ! api unavailable: {exc}")
        return 1

    try:
        events = fetch_events()
    except Exception as exc:
        print(f"  ! event stream skipped: {exc}")
        events = []

    calendar = None
    try:
        calendar = fetch_contributions()
        print(f"  contributions: {calendar['totalContributions']}")
    except Exception as exc:  # token missing / graphql down
        print(f"  ! contribution calendar skipped: {exc}")

    print("[profile-builder] dynamic assets")
    write("stats.svg", build_stats(user, repos, calendar))
    write("langs.svg", build_langs(fetch_languages(repos)))
    write("activity.svg", build_activity(calendar, events))
    write("badges.svg", build_badge_row(user, repos))
    for proj in PROJECTS:
        write(f"projects/{proj['slug']}.svg", build_project_card(proj))

    meta = {
        "user": USER,
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "repos": len(repos),
        "followers": user.get("followers", 0),
        "has_calendar": calendar is not None,
        "events": len(events),
    }
    (ASSETS / "meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(f"  wrote assets/meta.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
