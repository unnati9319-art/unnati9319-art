#!/usr/bin/env python3
"""Safely process interactive GitHub Issues into `data/arcade_state.json`, SVGs, and README.

Reads untrusted visitor inputs strictly via environment variables to avoid shell
injection, sanitizes strings for SVG/Markdown safety, updates arcade state,
regenerates SVGs, syncs README markers, and writes a friendly reply message to
`reply.txt` (or the path in `REPLY_PATH`).
"""

from __future__ import annotations

import datetime as dt
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR / "scripts"))

import generate_profile_svgs as svg_gen  # noqa: E402
import sync_readme as readme_sync  # noqa: E402

DATA_PATH = ROOT_DIR / "data" / "arcade_state.json"

ALLOWED_TAGS = {"DAILY-LIFE", "AI-TOOL", "DATA-MAGIC", "WILD-IDEA", "IDEA"}

VOTE_ALIASES = {
    "tab-chaos-tamer": ("tab-chaos-tamer", "tab chaos", "tab"),
    "voice-to-plan": ("voice-to-plan", "brain-dump", "brain dump", "voice"),
    "hostel-fridge-chef": ("hostel-fridge-chef", "leftover", "fridge", "chef"),
    "focus-boss-battle": ("focus-boss-battle", "pomodoro", "boss"),
}


def sanitize_text(raw: str, max_len: int = 110) -> str:
    """Strip HTML/Markdown control characters and normalize whitespace."""
    text = re.sub(r"[\x00-\x1f\x7f]+", " ", str(raw))
    text = re.sub(r"[<>`|\[\]*_~\\#]", "", text)
    text = re.sub(r"https?://\S+", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\s{2,}", " ", text).strip()
    return text[:max_len]


def sanitize_author(raw: str) -> str:
    """Sanitize a GitHub handle safely."""
    handle = re.sub(r"[^a-zA-Z0-9_-]", "", str(raw).strip())
    return (handle or "visitor")[:28]


def parse_issue_form_sections(body: str) -> dict[str, str]:
    """Parse GitHub Issue Form markdown headings (`### Label`) into key->value map."""
    sections: dict[str, str] = {}
    current_key = ""
    buf: list[str] = []
    for line in str(body or "").splitlines():
        if line.startswith("### "):
            if current_key:
                sections[current_key] = "\n".join(buf).strip()
            current_key = line[4:].strip().lower()
            buf = []
        else:
            buf.append(line)
    if current_key:
        sections[current_key] = "\n".join(buf).strip()
    return sections


def match_vote_choice(title: str, body: str) -> str | None:
    """Match a vote submission against the strict quest allowlist."""
    sections = parse_issue_form_sections(body)
    candidate_text = " ".join(
        [
            sections.get("which everyday tool should ship next?", ""),
            title,
            body,
        ]
    ).lower()

    for key, aliases in VOTE_ALIASES.items():
        if any(alias in candidate_text for alias in aliases):
            return key
    return None


def process_issue_event(
    state: dict[str, Any],
    *,
    title: str,
    body: str,
    author: str,
    labels: list[str],
    today_iso: str | None = None,
) -> tuple[dict[str, Any], str]:
    """Apply an interactive GitHub Issue event to arcade state and return (state, reply)."""
    clean_author = sanitize_author(author)
    label_set = {lbl.strip().lower() for lbl in labels}
    today = today_iso or dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")

    # 1. Spark / High-Five
    if "spark-wave" in label_set or title.strip().startswith("⚡"):
        state["sparks"] = int(state.get("sparks", 0)) + 1
        state["last_spark_by"] = clean_author
        sections = parse_issue_form_sections(body)
        note = sanitize_text(
            sections.get("optional quick hello (shows on the spark log)", ""), 90
        )
        note_bit = f' ("{note}")' if note and note != "_No response_" else ""
        reply = (
            f"⚡ **Spark received from @{clean_author}!**{note_bit}\n\n"
            f"Unnati's profile now glows with **{state['sparks']} sparks** — thank you for stopping by the Arcade!"
        )
        return state, reply

    # 2. Next-Build Quest Vote
    if "build-vote" in label_set or title.strip().startswith("🗳️"):
        choice = match_vote_choice(title, body)
        votes = state.setdefault("votes", {})
        if choice and choice in votes:
            votes[choice]["count"] = int(votes[choice].get("count", 0)) + 1
            label = votes[choice].get("label", choice)
            cnt = votes[choice]["count"]
            reply = (
                f"🗳️ **Vote locked in by @{clean_author}!**\n\n"
                f"**{label}** just leveled up to **{cnt} votes** on Unnati's Co-op Quest Board!"
            )
            return state, reply
        return state, (
            f"Thanks for checking out the Quest Board, @{clean_author}! "
            "Could not match one of the 4 quests — try clicking one of the 1-click vote pills on the profile!"
        )

    # 3. Everyday Idea Pitch
    if "idea-spark" in label_set or title.strip().startswith("💡"):
        sections = parse_issue_form_sections(body)
        raw_idea = sections.get("what everyday problem or vibe-code idea should exist?", "")
        if not raw_idea or raw_idea == "_No response_":
            raw_idea = re.sub(r"^💡\s*Idea:\s*", "", title, flags=re.IGNORECASE).strip()
        if not raw_idea:
            raw_idea = body

        clean_idea = sanitize_text(raw_idea, 115)
        raw_tag = sanitize_text(sections.get("vibe category", "DAILY-LIFE"), 18).upper()
        tag = raw_tag if raw_tag in ALLOWED_TAGS else "DAILY-LIFE"

        if len(clean_idea) < 4:
            return state, (
                f"Hey @{clean_author}! Your idea looked super short — drop at least a few words next time so we can feature it on the Idea Wall!"
            )

        ideas = list(state.get("ideas", []))
        ideas.insert(
            0,
            {
                "author": clean_author,
                "idea": clean_idea,
                "tag": tag,
                "date": today,
            },
        )
        state["ideas"] = ideas[:8]
        reply = (
            f"💡 **Added to Unnati's Live Idea Wall!**\n\n"
            f"> `[{tag}]` {clean_idea} — pitched by **@{clean_author}**\n\n"
            f"Refresh [github.com/{svg_gen.GITHUB_USERNAME}](https://github.com/{svg_gen.GITHUB_USERNAME}) in a few seconds to see it live!"
        )
        return state, reply

    return state, f"Thanks for visiting @{clean_author}!"


def main() -> None:
    """CLI entrypoint invoked by GitHub Actions."""
    state = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    title = os.environ.get("ISSUE_TITLE", "")
    body = os.environ.get("ISSUE_BODY", "")
    author = os.environ.get("ISSUE_AUTHOR", "visitor")
    labels_raw = os.environ.get("ISSUE_LABELS", "[]")
    try:
        labels = [str(x) for x in json.loads(labels_raw)]
    except json.JSONDecodeError:
        labels = []

    updated_state, reply = process_issue_event(
        state,
        title=title,
        body=body,
        author=author,
        labels=labels,
    )
    DATA_PATH.write_text(
        json.dumps(updated_state, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    readme_sync.sync_readme(updated_state)
    svg_gen.main()

    reply_path = Path(os.environ.get("REPLY_PATH", str(ROOT_DIR / "reply.txt")))
    reply_path.write_text(reply, encoding="utf-8")
    print(reply)


if __name__ == "__main__":
    main()
