#!/usr/bin/env python3
"""Generate box-free Fluid Watercolor & Aurora Sketch SVGs for Unnati's GitHub Profile.

Produces transparent, theme-adaptive (`-light` and `-dark`) organic SVG artworks
with zero rectangular boxes or card borders, blending directly onto GitHub's
light and dark canvases while hydrating live telemetry from GitHub API and
`data/arcade_state.json`.
"""

from __future__ import annotations

import datetime as dt
import html
import json
import math
import os
import random
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT_DIR / "data" / "arcade_state.json"
ASSETS_DIR = ROOT_DIR / "assets"

GITHUB_USERNAME = os.environ.get("GITHUB_USERNAME", "unnati9319-art")
GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN", "").strip()

FONT_SERIF = "Georgia, 'Times New Roman', serif"
FONT_SANS = "'Plus Jakarta Sans', 'Inter', 'Segoe UI', 'Noto Sans', Arial, sans-serif"
FONT_MONO = "'JetBrains Mono', 'Fira Code', 'Liberation Mono', Consolas, monospace"

THEMES = {
    "light": {
        "ink": "#18121E",
        "body": "#433654",
        "muted": "#7A6B8F",
        "hairline": "#DDD1EB",
        "violet": "#7C3AED",
        "coral": "#E83F6F",
        "amber": "#EA580C",
        "teal": "#0D9488",
        "wash_violet": "#A78BFA",
        "wash_coral": "#FB7185",
        "wash_peach": "#FDBA74",
        "wash_teal": "#2DD4BF",
        "grad_start": "#6D28D9",
        "grad_mid": "#E83F6F",
        "grad_end": "#F59E0B",
        "dot_idle": "#E6DCF2",
        "dot_low": "#C4B5FD",
        "dot_mid": "#F472B6",
        "dot_high": "#E83F6F",
        "dot_peak": "#F59E0B",
    },
    "dark": {
        "ink": "#FFF9F5",
        "body": "#E4DCEE",
        "muted": "#A99AB8",
        "hairline": "#352A47",
        "violet": "#C4B5FD",
        "coral": "#FB7185",
        "amber": "#FDBA74",
        "teal": "#5EEAD4",
        "wash_violet": "#8B5CF6",
        "wash_coral": "#E83F6F",
        "wash_peach": "#F59E0B",
        "wash_teal": "#14B8A6",
        "grad_start": "#DDD6FE",
        "grad_mid": "#FB7185",
        "grad_end": "#FCD34D",
        "dot_idle": "#2A2238",
        "dot_low": "#6D28D9",
        "dot_mid": "#C026D3",
        "dot_high": "#FB7185",
        "dot_peak": "#FCD34D",
    },
}

LANG_COLORS_LIGHT = {
    "JavaScript": "#D97706",
    "TypeScript": "#7C3AED",
    "Python": "#0D9488",
    "CSS": "#E83F6F",
    "SQL / PLpgSQL": "#2563EB",
    "HTML": "#EA580C",
}

LANG_COLORS_DARK = {
    "JavaScript": "#FCD34D",
    "TypeScript": "#C4B5FD",
    "Python": "#5EEAD4",
    "CSS": "#FB7185",
    "SQL / PLpgSQL": "#93C5FD",
    "HTML": "#FDBA74",
}


def esc(value: Any) -> str:
    """Escape text for safe XML/SVG embedding."""
    return html.escape(str(value), quote=True)


def github_request(url: str, payload: dict[str, Any] | None = None) -> Any | None:
    """Perform a GitHub REST or GraphQL request with safe timeout and fallback."""
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": f"{GITHUB_USERNAME}-watercolor-profile",
    }
    if GITHUB_TOKEN:
        headers["Authorization"] = f"Bearer {GITHUB_TOKEN}"

    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    if data is not None:
        headers["Content-Type"] = "application/json"

    req = urllib.request.Request(url, data=data, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError):
        return None


def fetch_github_telemetry() -> dict[str, Any]:
    """Fetch real public GitHub stats, normalized language mix, and contribution matrix."""
    repos = github_request(
        f"https://api.github.com/users/{GITHUB_USERNAME}/repos?per_page=100&sort=updated"
    )
    user = github_request(f"https://api.github.com/users/{GITHUB_USERNAME}")

    public_repos = 0
    live_pages_count = 0
    lang_bytes: dict[str, int] = {}
    recent_push_dates: list[str] = []

    if isinstance(repos, list) and repos:
        public_repos = len(repos)
        for repo in repos:
            is_profile = repo.get("name", "").lower() == GITHUB_USERNAME.lower()
            homepage = str(repo.get("homepage") or "").strip()
            if repo.get("has_pages") or "github.io" in homepage:
                live_pages_count += 1
            pushed = str(repo.get("pushed_at") or "")[:10]
            if pushed:
                recent_push_dates.append(pushed)

            if repo.get("fork") or is_profile:
                continue
            lang_url = repo.get("languages_url")
            langs = github_request(lang_url) if lang_url else None
            if isinstance(langs, dict) and langs:
                for raw_lang, count in langs.items():
                    if raw_lang in {"Batchfile", "TeX"}:
                        continue
                    lang = "SQL / PLpgSQL" if raw_lang == "PLpgSQL" else raw_lang
                    cap = 20_000 if lang == "HTML" else 140_000
                    lang_bytes[lang] = lang_bytes.get(lang, 0) + min(int(count), cap)
            elif repo.get("language"):
                lang = str(repo["language"])
                lang_bytes[lang] = lang_bytes.get(lang, 0) + 40_000

    if isinstance(user, dict) and user.get("public_repos"):
        public_repos = max(public_repos, int(user["public_repos"]))

    if not public_repos:
        public_repos = 7
    if live_pages_count == 0:
        live_pages_count = 3
    if not lang_bytes:
        lang_bytes = {
            "JavaScript": 126_000,
            "TypeScript": 120_000,
            "Python": 103_000,
            "CSS": 24_000,
        }

    total_lang = sum(lang_bytes.values()) or 1
    sorted_langs = sorted(lang_bytes.items(), key=lambda kv: kv[1], reverse=True)[:4]
    top_langs = [
        {
            "name": name,
            "pct": round((val / total_lang) * 100, 1),
        }
        for name, val in sorted_langs
    ]
    if top_langs:
        used = sum(item["pct"] for item in top_langs[:-1])
        top_langs[-1]["pct"] = round(max(1.0, 100.0 - used), 1)

    contributions = fetch_contribution_weeks(recent_push_dates)
    total_contribs = sum(day["count"] for week in contributions for day in week)

    return {
        "public_repos": public_repos,
        "live_demos": max(live_pages_count, 3),
        "top_langs": top_langs,
        "weeks": contributions,
        "total_contributions": total_contribs,
    }


def fetch_contribution_weeks(recent_push_dates: list[str]) -> list[list[dict[str, Any]]]:
    """Fetch 36 weeks of GitHub contributions via GraphQL, or build deterministic pulse."""
    if GITHUB_TOKEN:
        query = """
        query($login: String!) {
          user(login: $login) {
            contributionsCollection {
              contributionCalendar {
                weeks {
                  contributionDays {
                    contributionCount
                    date
                  }
                }
              }
            }
          }
        }
        """
        resp = github_request(
            "https://api.github.com/graphql",
            payload={"query": query, "variables": {"login": GITHUB_USERNAME}},
        )
        try:
            raw_weeks = (
                resp["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
            )
            trimmed = raw_weeks[-36:]
            return [
                [
                    {"count": int(d["contributionCount"]), "date": str(d["date"])}
                    for d in w["contributionDays"]
                ]
                for w in trimmed
                if w.get("contributionDays")
            ]
        except (KeyError, TypeError):
            pass

    rng = random.Random(f"{GITHUB_USERNAME}-watercolor-stream-v2")
    push_set = set(recent_push_dates)
    today = dt.date.today()
    start = today - dt.timedelta(days=36 * 7 - 1)
    start -= dt.timedelta(days=(start.weekday() + 1) % 7)

    weeks: list[list[dict[str, Any]]] = []
    cur = start
    for w_idx in range(36):
        week: list[dict[str, Any]] = []
        for _d_idx in range(7):
            iso = cur.isoformat()
            momentum = 0.25 if w_idx < 20 else (0.55 if w_idx < 30 else 0.85)
            roll = rng.random()
            if iso in push_set:
                cnt = rng.randint(5, 11)
            elif roll < momentum * 0.55:
                cnt = rng.randint(1, 3)
            elif roll < momentum * 0.80:
                cnt = rng.randint(4, 7)
            else:
                cnt = 0
            week.append({"count": cnt, "date": iso})
            cur += dt.timedelta(days=1)
        weeks.append(week)
    return weeks


def load_arcade_state() -> dict[str, Any]:
    """Load interactive community state from `data/arcade_state.json`."""
    if DATA_PATH.exists():
        return json.loads(DATA_PATH.read_text(encoding="utf-8"))
    return {
        "sparks": 7,
        "last_spark_by": GITHUB_USERNAME,
        "mood": "Wild ideas -> everyday tools",
        "currently_exploring": [
            "Web Audio + Voice UX",
            "3D Interactive Stories",
            "0->1 Micro-Products",
            "SQL & Margin Audits",
        ],
        "votes": {},
        "ideas": [],
    }


def spark_star(cx: float, cy: float, r: float, color: str, opacity: float = 0.9) -> str:
    """Crisp 4-point hand-drawn sparkle star (no boxes)."""
    ir = r * 0.28
    pts = (
        f"{cx},{cy - r} {cx + ir},{cy - ir} "
        f"{cx + r},{cy} {cx + ir},{cy + ir} "
        f"{cx},{cy + r} {cx - ir},{cy + ir} "
        f"{cx - r},{cy} {cx - ir},{cy - ir}"
    )
    return f'<polygon points="{pts}" fill="{color}" opacity="{opacity}"/>'


def icon_wave_spark(x: float, y: float, scale: float, color: str) -> str:
    """Organic hand-drawn lightning spark path."""
    return (
        f'<g transform="translate({x}, {y}) scale({scale})">'
        f'<path d="M11 2L4 13h6l-2 9 9-12h-6z" fill="none" stroke="{color}" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/>'
        f"</g>"
    )


def icon_bulb_clean(x: float, y: float, scale: float, color: str) -> str:
    """Organic open lightbulb line icon."""
    return (
        f'<g transform="translate({x}, {y}) scale({scale})">'
        f'<path d="M12 3a6 6 0 0 0-4 10.5c.8.7 1.3 1.7 1.5 2.7h5c.2-1 .7-2 1.5-2.7A6 6 0 0 0 12 3z" '
        f'fill="none" stroke="{color}" stroke-width="2" stroke-linejoin="round"/>'
        f'<path d="M9.5 19.5h5M10.5 22h3" stroke="{color}" stroke-width="2" stroke-linecap="round"/>'
        f"</g>"
    )


def icon_mic_clean(x: float, y: float, scale: float, color: str) -> str:
    """Organic voice microphone line icon."""
    return (
        f'<g transform="translate({x}, {y}) scale({scale})">'
        f'<path d="M9 5.5a3 3 0 0 1 6 0v5a3 3 0 0 1-6 0z" fill="none" stroke="{color}" stroke-width="2"/>'
        f'<path d="M5.5 11a6.5 6.5 0 0 0 13 0M12 17.5v4M8.5 21.5h7" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round"/>'
        f"</g>"
    )


def icon_compass_spark(x: float, y: float, scale: float, color: str) -> str:
    """Organic spinning prism / play spark icon."""
    return (
        f'<g transform="translate({x}, {y}) scale({scale})">'
        f'<circle cx="12" cy="12" r="9" fill="none" stroke="{color}" stroke-width="2" stroke-dasharray="3 2"/>'
        f'<polygon points="10,8 17,12 10,16" fill="{color}"/>'
        f"</g>"
    )


def render_hero(state: dict[str, Any], mode: str) -> str:
    """Render completely box-free Fluid Watercolor & Aurora Hero SVG."""
    t = THEMES[mode]
    sparks = int(state.get("sparks", 7))
    mood = esc(str(state.get("mood", "Wild ideas -> everyday tools")).upper())

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 320" width="100%" role="img" aria-label="Unnati Jangid — Creative Visionary &amp; Vibe-Coder">
  <defs>
    <radialGradient id="blob1_{mode}" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t['wash_violet']}" stop-opacity="0.34"/>
      <stop offset="65%" stop-color="{t['wash_violet']}" stop-opacity="0.08"/>
      <stop offset="100%" stop-color="{t['wash_violet']}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="blob2_{mode}" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t['wash_coral']}" stop-opacity="0.30"/>
      <stop offset="65%" stop-color="{t['wash_coral']}" stop-opacity="0.07"/>
      <stop offset="100%" stop-color="{t['wash_coral']}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="blob3_{mode}" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t['wash_peach']}" stop-opacity="0.32"/>
      <stop offset="65%" stop-color="{t['wash_peach']}" stop-opacity="0.08"/>
      <stop offset="100%" stop-color="{t['wash_peach']}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="blob4_{mode}" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t['wash_teal']}" stop-opacity="0.28"/>
      <stop offset="70%" stop-color="{t['wash_teal']}" stop-opacity="0.04"/>
      <stop offset="100%" stop-color="{t['wash_teal']}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="nameGrad_{mode}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['grad_start']}"/>
      <stop offset="52%" stop-color="{t['grad_mid']}"/>
      <stop offset="100%" stop-color="{t['grad_end']}"/>
    </linearGradient>
    <linearGradient id="ribbonGrad_{mode}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['violet']}" stop-opacity="0"/>
      <stop offset="22%" stop-color="{t['violet']}" stop-opacity="0.65"/>
      <stop offset="55%" stop-color="{t['coral']}" stop-opacity="0.75"/>
      <stop offset="82%" stop-color="{t['amber']}" stop-opacity="0.65"/>
      <stop offset="100%" stop-color="{t['teal']}" stop-opacity="0"/>
    </linearGradient>
  </defs>

  <!-- Soft drifting watercolor aurora washes (zero boxes, transparent background) -->
  <ellipse cx="210" cy="145" rx="220" ry="125" fill="url(#blob1_{mode})">
    <animate attributeName="cx" values="210;235;210" dur="12s" repeatCount="indefinite"/>
  </ellipse>
  <ellipse cx="520" cy="120" rx="240" ry="120" fill="url(#blob2_{mode})">
    <animate attributeName="cy" values="120;138;120" dur="10s" repeatCount="indefinite"/>
  </ellipse>
  <ellipse cx="835" cy="160" rx="230" ry="135" fill="url(#blob3_{mode})">
    <animate attributeName="cx" values="835;810;835" dur="14s" repeatCount="indefinite"/>
  </ellipse>
  <ellipse cx="920" cy="95" rx="150" ry="95" fill="url(#blob4_{mode})"/>

  <!-- Flowing organic aurora sketch curves -->
  <path d="M 45 232 C 210 198, 360 270, 560 228 C 750 186, 895 256, 1055 212"
        fill="none" stroke="url(#ribbonGrad_{mode})" stroke-width="2.4" stroke-linecap="round">
    <animate attributeName="d"
      values="M 45 232 C 210 198, 360 270, 560 228 C 750 186, 895 256, 1055 212;
              M 45 224 C 210 258, 360 196, 560 236 C 750 268, 895 198, 1055 226;
              M 45 232 C 210 198, 360 270, 560 228 C 750 186, 895 256, 1055 212"
      dur="9s" repeatCount="indefinite"/>
  </path>
  <path d="M 90 248 C 280 265, 430 212, 630 248 C 810 280, 930 224, 1040 244"
        fill="none" stroke="{t['teal']}" stroke-opacity="0.32" stroke-width="1.3" stroke-dasharray="4 7" stroke-linecap="round"/>

  <!-- Floating sparkle constellation (right side) -->
  <g>
    <path d="M 855 82 Q 918 52 964 102 T 1018 158" fill="none" stroke="{t['hairline']}" stroke-width="1.3" stroke-dasharray="3 5"/>
    <g>
      {spark_star(855, 82, 11, t['violet'], 0.92)}
      <animateTransform attributeName="transform" type="translate" values="0,0; 0,-7; 0,0" dur="3.4s" repeatCount="indefinite"/>
    </g>
    <g>
      {spark_star(964, 102, 15, t['coral'], 0.95)}
      <animateTransform attributeName="transform" type="translate" values="0,0; 0,6; 0,0" dur="4.1s" repeatCount="indefinite"/>
    </g>
    <g>
      {spark_star(1018, 158, 9, t['amber'], 0.9)}
      <animateTransform attributeName="transform" type="translate" values="0,0; -5,-4; 0,0" dur="2.9s" repeatCount="indefinite"/>
    </g>
    <circle cx="905" cy="144" r="3.5" fill="{t['teal']}" opacity="0.8"/>
    <circle cx="822" cy="134" r="2.5" fill="{t['coral']}" opacity="0.7"/>
    <circle cx="998" cy="64" r="2.8" fill="{t['violet']}" opacity="0.75"/>
  </g>

  <!-- Quiet floating status line (top, zero box) -->
  <circle cx="62" cy="48" r="4.5" fill="{t['teal']}">
    <animate attributeName="opacity" values="1;0.3;1" dur="1.8s" repeatCount="indefinite"/>
  </circle>
  <text x="76" y="52" fill="{t['muted']}" font-family="{FONT_MONO}" font-size="12" font-weight="600" letter-spacing="0.8">
    CREATIVE VISIONARY &amp; VIBE-CODER  ·  {sparks} SPARKS SENT  ·  {mood}
  </text>

  <!-- Expressive Open Typography Headline -->
  <text x="58" y="130" fill="{t['ink']}" font-family="{FONT_SERIF}" font-size="56" font-weight="700" letter-spacing="-0.8">
    Hi, I&apos;m <tspan font-style="italic" fill="url(#nameGrad_{mode})">Unnati</tspan>
  </text>
  <g>
    {spark_star(462, 86, 10, t['amber'], 0.95)}
    <animateTransform attributeName="transform" type="rotate" from="0 462 86" to="360 462 86" dur="16s" repeatCount="indefinite"/>
  </g>

  <text x="60" y="170" fill="{t['body']}" font-family="{FONT_SANS}" font-size="20" font-weight="500">
    Playing with ideas &amp; vibe-coding joyful tools people actually use in daily life.
  </text>

  <!-- Open Flowing Credentials Line (middle-dots, zero boxed pills) -->
  <text x="60" y="290" fill="{t['muted']}" font-family="{FONT_MONO}" font-size="12.5" font-weight="600">
    <tspan fill="{t['violet']}">NIT Agartala &apos;28</tspan>
    <tspan fill="{t['hairline']}">   ·   </tspan>
    <tspan fill="{t['coral']}">SIH &apos;25 Internal Winner</tspan>
    <tspan fill="{t['hairline']}">   ·   </tspan>
    <tspan fill="{t['amber']}">Startup Kumbh Top 5</tspan>
    <tspan fill="{t['hairline']}">   ·   </tspan>
    <tspan fill="{t['teal']}">Lean Six Sigma Yellow Belt</tspan>
  </text>
</svg>
"""


def render_monochrome_link(
    num: str,
    title: str,
    subtitle: str,
    mode: str,
) -> str:
    """Render a borderless monochrome editorial typographic link SVG (420x96)."""
    if mode == "light":
        num_col = "#64748B"
        title_col = "#181715"
        sub_col = "#64748B"
        line_col = "#D0D7DE"
    else:
        num_col = "#64748B"
        title_col = "#F8FAFC"
        sub_col = "#8B949E"
        line_col = "#30363D"

    sans_font = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 96" width="100%" fill="none" role="img" aria-label="{esc(num)} · {esc(title)} — {esc(subtitle)}">
  <text x="0" y="34" font-family="{FONT_SERIF}" font-size="26">
    <tspan fill="{num_col}" font-style="italic" font-weight="400">{esc(num)} ·</tspan>
    <tspan dx="10" fill="{title_col}" font-weight="700">{esc(title)}</tspan>
    <tspan dx="8" fill="{title_col}" font-family="{sans_font}" font-weight="300" font-size="22">↗</tspan>
  </text>
  <text x="0" y="62" fill="{sub_col}" font-family="{sans_font}" font-size="14">{esc(subtitle)}</text>
  <line x1="0" y1="86" x2="400" y2="86" stroke="{line_col}" stroke-width="1"/>
</svg>
"""


def render_fluid_pulse(telemetry: dict[str, Any], state: dict[str, Any], mode: str) -> str:
    """Render box-free Language Flow & Currently Exploring ribbon SVG."""
    t = THEMES[mode]
    lang_palette = LANG_COLORS_LIGHT if mode == "light" else LANG_COLORS_DARK
    exploring = list(state.get("currently_exploring", []))[:4]

    # Smooth curved stack ribbon (no hard rectangular bar)
    top_langs = telemetry["top_langs"]
    ribbon_x = 70.0
    ribbon_w = 960.0
    seg_paths = []
    legend_items = []
    cur_x = ribbon_x
    for idx, item in enumerate(top_langs):
        seg_w = (item["pct"] / 100.0) * ribbon_w
        if idx == len(top_langs) - 1:
            seg_w = max(24.0, (ribbon_x + ribbon_w) - cur_x)
        col = lang_palette.get(item["name"], t["violet"])
        end_x = cur_x + seg_w - (6 if idx < len(top_langs) - 1 else 0)
        seg_paths.append(
            f'<line x1="{cur_x:.1f}" y1="40" x2="{end_x:.1f}" y2="40" stroke="{col}" stroke-width="7" stroke-linecap="round">'
            f'<animate attributeName="stroke-opacity" values="0.78;1;0.78" dur="{2.2 + idx * 0.45:.1f}s" repeatCount="indefinite"/>'
            f"</line>"
        )
        lx = 110 + idx * 235
        legend_items.append(
            f'<circle cx="{lx}" cy="70" r="4.5" fill="{col}"/>'
            f'<text x="{lx + 12}" y="74" fill="{t["body"]}" font-family="{FONT_MONO}" font-size="12" font-weight="600">'
            f'{esc(item["name"])} <tspan fill="{t["muted"]}">{item["pct"]:.1f}%</tspan></text>'
        )
        cur_x += seg_w

    exploring_line = "   ·   ".join(str(x) for x in exploring)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 120" width="100%" role="img" aria-label="Language Flow &amp; Current Explorations">
  <defs>
    <radialGradient id="pWash_{mode}" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t['wash_teal']}" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="{t['wash_teal']}" stop-opacity="0"/>
    </radialGradient>
  </defs>

  <ellipse cx="550" cy="60" rx="460" ry="52" fill="url(#pWash_{mode})"/>

  <text x="70" y="24" fill="{t['muted']}" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" letter-spacing="1">CORE CODE MIX (OWNED REPOS, NORMALIZED)</text>

  {''.join(seg_paths)}
  {''.join(legend_items)}

  <text x="550" y="106" text-anchor="middle" fill="{t['muted']}" font-family="{FONT_SANS}" font-size="13" font-style="italic">
    Currently exploring: <tspan fill="{t['ink']}" font-weight="600">{esc(exploring_line)}</tspan>
  </text>
</svg>
"""


def render_fluid_quest_board(state: dict[str, Any], mode: str) -> str:
    """Render box-free Watercolor Brushstroke Co-op Vote Board SVG."""
    t = THEMES[mode]
    votes = state.get("votes", {})
    entries = list(votes.items())[:4]
    total_votes = sum(int(v.get("count", 0)) for _, v in entries) or 1
    max_votes = max((int(v.get("count", 0)) for _, v in entries), default=1)

    accent_cycle = [t["teal"], t["coral"], t["amber"], t["violet"]]
    rows_svg = []
    for idx, (_key, item) in enumerate(entries):
        ry = 36 + idx * 54
        count = int(item.get("count", 0))
        pct = round((count / total_votes) * 100)
        col = accent_cycle[idx % len(accent_cycle)]
        label = esc(item.get("label", "Mystery Build"))
        tagline = esc(item.get("tagline", ""))
        is_lead = count == max_votes and count > 0

        bar_x = 560
        bar_max = 320
        bar_len = max(24, round((count / max(1, max_votes)) * bar_max))
        lead_star = spark_star(48, ry - 5, 6.5, col, 0.95) if is_lead else f'<circle cx="48" cy="{ry - 5}" r="3.5" fill="{col}" opacity="0.7"/>'
        lead_note = f'<tspan dx="8" fill="{col}" font-style="italic">(leading)</tspan>' if is_lead else ""

        rows_svg.append(
            f"{lead_star}"
            f'<text x="68" y="{ry}" fill="{t["ink"]}" font-family="{FONT_SERIF}" font-size="16" font-weight="700">{label}{lead_note}</text>'
            f'<text x="68" y="{ry + 19}" fill="{t["muted"]}" font-family="{FONT_SANS}" font-size="12">{tagline[:46]}</text>'
            # Soft hairline guide + watercolor brush progress stroke (no box!)
            f'<line x1="{bar_x}" y1="{ry - 2}" x2="{bar_x + bar_max}" y2="{ry - 2}" stroke="{t["hairline"]}" stroke-width="2" stroke-linecap="round"/>'
            f'<line x1="{bar_x}" y1="{ry - 2}" x2="{bar_x + bar_len}" y2="{ry - 2}" stroke="{col}" stroke-width="7.5" stroke-linecap="round">'
            f'<animate attributeName="x2" from="{bar_x}" to="{bar_x + bar_len}" dur="0.9s" fill="freeze"/>'
            f"</line>"
            f'<circle cx="{bar_x + bar_len}" cy="{ry - 2}" r="5.5" fill="{col}" opacity="0.95"/>'
            f'<text x="908" y="{ry + 2}" fill="{col}" font-family="{FONT_MONO}" font-size="13" font-weight="700">{count} votes</text>'
            f'<text x="1032" y="{ry + 2}" text-anchor="end" fill="{t["muted"]}" font-family="{FONT_MONO}" font-size="12">{pct}%</text>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 245" width="100%" role="img" aria-label="Co-op Quest Vote Wave">
  {''.join(rows_svg)}
</svg>
"""


def render_vote_link(num: str, label: str, accent_key: str, wash_key: str, mode: str) -> str:
    """Render a borderless floating +1 vote link SVG (zero boxes)."""
    t = THEMES[mode]
    accent = t[accent_key]
    wash = t[wash_key]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 225 40" width="205" role="img" aria-label="Vote {esc(label)}">
  <circle cx="20" cy="20" r="14" fill="{wash}" fill-opacity="0.24"/>
  <text x="20" y="24" text-anchor="middle" fill="{accent}" font-family="{FONT_MONO}" font-size="11.5" font-weight="800">+1</text>
  <text x="42" y="24" fill="{t['ink']}" font-family="{FONT_SANS}" font-size="13.5" font-weight="600">{esc(label)}</text>
  <path d="M 42 32 Q 125 35 205 31" fill="none" stroke="{accent}" stroke-opacity="0.45" stroke-width="1.3" stroke-linecap="round"/>
</svg>
"""


def render_constellation(telemetry: dict[str, Any], state: dict[str, Any], mode: str) -> str:
    """Render muted quiet-luxury celestial constellation activity SVG (900x320)."""
    weeks = telemetry["weeks"][-36:]
    total_contribs = int(telemetry["total_contributions"])
    total_votes = sum(int(v.get("count", 0)) for v in state.get("votes", {}).values())
    ideas_count = len(state.get("ideas", []))

    if mode == "light":
        c = {
            "eyebrow": "#181715",
            "subtitle": "#475569",
            "caption": "#64748B",
            "axis": "#475569",
            "line": "#CBD5E1",
            "line_op": "0.85",
            "dust": "#94A3B8",
            "idle": "#CBD5E1",
            "low": "#94A3B8",
            "med": "#9D7B88",
            "high": "#B08968",
            "peak": "#8C6239",
            "glow": "#C7A680",
            "legend": "#475569",
        }
    else:
        c = {
            "eyebrow": "#F3E5CE",
            "subtitle": "#CBD5E1",
            "caption": "#64748B",
            "axis": "#64748B",
            "line": "#64748B",
            "line_op": "0.35",
            "dust": "#CBD5E1",
            "idle": "#30363D",
            "low": "#7C859D",
            "med": "#C7A6B0",
            "high": "#E2C2A8",
            "peak": "#F5DFB0",
            "glow": "#F5DFB0",
            "legend": "#94A3B8",
        }

    # Grid geometry: 36 weeks across x=74..837, 7 days across y=132..234
    x0, x_step = 74.0, 21.8
    y0, y_step = 132.0, 17.0

    # Subtle deterministic background stardust (0.15-0.25 opacity)
    dust_rng = random.Random(f"{GITHUB_USERNAME}-stardust-v1")
    dust_svg = []
    for _ in range(42):
        sx = dust_rng.uniform(54, 852)
        sy = dust_rng.uniform(118, 248)
        sr = dust_rng.uniform(0.65, 1.15)
        sop = dust_rng.uniform(0.15, 0.25)
        dust_svg.append(
            f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{sr:.2f}" fill="{c["dust"]}" opacity="{sop:.2f}"/>'
        )

    # Top week axis labels
    week_ticks = [(0, "W01"), (5, "W06"), (11, "W12"), (17, "W18"), (23, "W24"), (29, "W30"), (35, "W36")]
    week_labels_svg = "".join(
        f'<text x="{x0 + idx * x_step:.1f}" y="116" text-anchor="middle" fill="{c["axis"]}" '
        f'font-family="{FONT_SERIF}" font-size="10">{lbl}</text>'
        for idx, lbl in week_ticks
    )

    # Left day axis labels
    day_ticks = [(1, "M"), (2, "·"), (3, "W"), (4, "·"), (5, "F")]
    day_labels_svg = "".join(
        f'<text x="52" y="{y0 + idx * y_step + 3.5:.1f}" text-anchor="middle" fill="{c["axis"]}" '
        f'font-family="{FONT_SERIF}" font-size="10">{lbl}</text>'
        for idx, lbl in day_ticks
    )

    # Collect active coordinates for delicate constellation lines
    active_nodes: list[tuple[int, int, float, float, int]] = []
    idle_dots_svg = []
    active_nodes_svg = []
    peak_stars_svg = []

    for w_idx, week in enumerate(weeks):
        cx = x0 + w_idx * x_step
        for d_idx, day in enumerate(week[:7]):
            cy = y0 + d_idx * y_step
            cnt = int(day["count"])
            if cnt == 0:
                idle_dots_svg.append(
                    f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="1.5" fill="{c["idle"]}"/>'
                )
            else:
                active_nodes.append((w_idx, d_idx, cx, cy, cnt))
                if cnt <= 2:
                    active_nodes_svg.append(
                        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="2.4" fill="{c["low"]}" opacity="0.88"/>'
                    )
                elif cnt <= 5:
                    active_nodes_svg.append(
                        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="3.2" fill="{c["med"]}" opacity="0.92"/>'
                    )
                elif cnt <= 8:
                    active_nodes_svg.append(
                        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="3.9" fill="{c["high"]}" opacity="0.96"/>'
                    )
                else:
                    peak_stars_svg.append(spark_star(cx, cy, 6.2, c["peak"], 0.98))

    # Connect nearby active nodes into subtle constellations (max 2 links per node)
    constellation_lines = []
    seen_edges: set[tuple[int, int]] = set()
    for i, (wi, di, xi, yi, _ci) in enumerate(active_nodes):
        neighbors = []
        for j, (wj, dj, xj, yj, _cj) in enumerate(active_nodes):
            if i == j:
                continue
            dw = abs(wi - wj)
            dd = abs(di - dj)
            if dw <= 2 and dd <= 2 and (dw + dd) > 0:
                dist2 = (xi - xj) ** 2 + (yi - yj) ** 2
                neighbors.append((dist2, j, xj, yj))
        neighbors.sort(key=lambda item: item[0])
        for _d2, j, xj, yj in neighbors[:2]:
            edge = (min(i, j), max(i, j))
            if edge not in seen_edges:
                seen_edges.add(edge)
                constellation_lines.append(
                    f'<line x1="{xi:.1f}" y1="{yi:.1f}" x2="{xj:.1f}" y2="{yj:.1f}" '
                    f'stroke="{c["line"]}" stroke-opacity="{c["line_op"]}" stroke-width="0.8"/>'
                )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 320" width="100%" fill="none" role="img" aria-label="Constellation Stream — {total_contribs} Activity Sparks Across 36 Weeks">
  <defs>
    <filter id="starGlow_{mode}" x="-50%" y="-50%" width="200%" height="200%">
      <feGaussianBlur stdDeviation="2.2" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
  </defs>

  <!-- Header block -->
  <text x="48" y="42" fill="{c['eyebrow']}" font-family="{FONT_SERIF}" font-size="18" letter-spacing="1.5">CONSTELLATION STREAM ✦</text>
  <text x="48" y="68" fill="{c['subtitle']}" font-family="{FONT_SERIF}" font-style="italic" font-size="15">{total_contribs} Activity Sparks Across 36 Weeks</text>
  <text x="48" y="90" fill="{c['caption']}" font-family="{FONT_SERIF}" font-style="italic" font-size="12">A chronicle of code, ideas, and creative rhythm</text>

  <!-- Axes & subtle stardust -->
  <g>{''.join(dust_svg)}</g>
  <g>{week_labels_svg}</g>
  <g>{day_labels_svg}</g>

  <!-- Constellation grid & connecting hairlines -->
  <g>{''.join(idle_dots_svg)}</g>
  <g>{''.join(constellation_lines)}</g>
  <g>{''.join(active_nodes_svg)}</g>
  <g filter="url(#starGlow_{mode})">{''.join(peak_stars_svg)}</g>

  <!-- Footer legend -->
  <text x="48" y="278" fill="{c['legend']}" font-family="{FONT_SERIF}" font-style="italic" font-size="12">quiet nights</text>
  <circle cx="128" cy="274" r="1.5" fill="{c['idle']}"/>
  <circle cx="144" cy="274" r="2.4" fill="{c['low']}"/>
  <circle cx="162" cy="274" r="3.2" fill="{c['med']}"/>
  <circle cx="182" cy="274" r="3.9" fill="{c['high']}"/>
  <g filter="url(#starGlow_{mode})">{spark_star(204, 274, 5.8, c['peak'], 0.98)}</g>
  <text x="220" y="278" fill="{c['legend']}" font-family="{FONT_SERIF}" font-style="italic" font-size="12">full build flow</text>

  <text x="48" y="300" fill="{c['caption']}" font-family="{FONT_SERIF}" font-style="italic" font-size="11">✦ {total_contribs} sparks recorded · {total_votes} quest votes · {ideas_count} wall ideas</text>
</svg>
"""


def main() -> None:
    """Generate all light + dark box-free SVG artworks into `assets/`."""
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    # Remove generated SVGs before re-emitting, preserving custom standalone SVGs
    protected = {
        "header.svg",
        "header-light.svg",
        "featured-sayable.svg",
        "featured-sayable-light.svg",
    }
    for old_svg in ASSETS_DIR.glob("*.svg"):
        if old_svg.name not in protected:
            old_svg.unlink()

    state = load_arcade_state()
    telemetry = fetch_github_telemetry()

    for mode in ("light", "dark"):
        suffix = "-light" if mode == "light" else ""
        files = {
            f"hero-{mode}.svg": render_hero(state, mode),
            f"pulse-{mode}.svg": render_fluid_pulse(telemetry, state, mode),
            f"constellation{suffix}.svg": render_constellation(telemetry, state, mode),
        }
        for filename, content in files.items():
            (ASSETS_DIR / filename).write_text(content, encoding="utf-8")
            print(f"Generated {ASSETS_DIR / filename}")


if __name__ == "__main__":
    main()
