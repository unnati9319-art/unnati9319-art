#!/usr/bin/env python3
"""Synchronize dynamic marker sections inside README.md from `data/arcade_state.json`."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT_DIR / "data" / "arcade_state.json"
README_PATH = ROOT_DIR / "README.md"

IDEA_START = "<!-- START_IDEA_WALL -->"
IDEA_END = "<!-- END_IDEA_WALL -->"
STATS_START = "<!-- START_ARCADE_STATS -->"
STATS_END = "<!-- END_ARCADE_STATS -->"


def clean_md_cell(text: str, max_len: int = 120) -> str:
    """Ensure table cells cannot break Markdown layout or inject markup."""
    cleaned = re.sub(r"[\r\n\t]+", " ", str(text))
    cleaned = re.sub(r"[<>|`*_~\\\[\]]", "", cleaned)
    cleaned = re.sub(r"\s{2,}", " ", cleaned).strip()
    return cleaned[:max_len]


def replace_block(content: str, start_marker: str, end_marker: str, body: str) -> str:
    """Replace content between start_marker and end_marker inclusively."""
    pattern = re.compile(
        re.escape(start_marker) + r".*?" + re.escape(end_marker),
        flags=re.DOTALL,
    )
    replacement = f"{start_marker}\n{body.strip()}\n{end_marker}"
    if pattern.search(content):
        return pattern.sub(replacement, content, count=1)
    return content


def build_idea_wall_markdown(state: dict[str, Any]) -> str:
    """Build the Markdown table for the Live Idea Wall."""
    ideas = list(state.get("ideas", []))[:8]
    rows = [
        "| Tag | Everyday Idea / Problem | Suggested By | Date |",
        "| :--- | :--- | :--- | :---: |",
    ]
    for item in ideas:
        tag = clean_md_cell(item.get("tag", "IDEA"), 18) or "IDEA"
        idea = clean_md_cell(item.get("idea", ""), 120)
        author = clean_md_cell(item.get("author", "guest"), 28)
        date = clean_md_cell(item.get("date", ""), 16)
        if idea:
            rows.append(f"| `{tag}` | {idea} | `@{author}` | {date} |")
    if len(rows) == 2:
        rows.append("| `OPEN` | Be the first visitor to pitch a daily-life build idea! | `you` | today |")
    return "\n".join(rows)


def build_stats_line(state: dict[str, Any]) -> str:
    """Build the compact status line below the interactive arcade deck."""
    sparks = int(state.get("sparks", 7))
    last_by = clean_md_cell(state.get("last_spark_by", "unnati9319-art"), 28)
    total_votes = sum(int(v.get("count", 0)) for v in state.get("votes", {}).values())
    ideas_count = len(state.get("ideas", []))
    return (
        f"<sub>"
        f"⚡ <strong>{sparks}</strong> Sparks (latest from <code>@{last_by}</code>) · "
        f"💡 <strong>{ideas_count}</strong> Ideas on the Wall · "
        f"🗳️ <strong>{total_votes}</strong> Co-op Quest Votes · "
        f"<em>Click any card above to trigger a live GitHub Action!</em>"
        f"</sub>"
    )


def sync_readme(state: dict[str, Any] | None = None) -> None:
    """Update dynamic blocks in `README.md` if it exists."""
    if not README_PATH.exists():
        return
    if state is None:
        state = json.loads(DATA_PATH.read_text(encoding="utf-8"))

    readme = README_PATH.read_text(encoding="utf-8")
    readme = replace_block(readme, IDEA_START, IDEA_END, build_idea_wall_markdown(state))
    readme = replace_block(readme, STATS_START, STATS_END, build_stats_line(state))
    README_PATH.write_text(readme, encoding="utf-8")


if __name__ == "__main__":
    sync_readme()
