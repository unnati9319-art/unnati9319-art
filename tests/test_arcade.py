#!/usr/bin/env python3
"""Automated verification tests for the box-free Watercolor GitHub Profile."""

from __future__ import annotations

import copy
import json
import re
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import handle_arcade_issue as handler  # noqa: E402
import sync_readme as syncer  # noqa: E402


class WatercolorProfileTests(unittest.TestCase):
    def test_all_svgs_valid_xml_and_box_free(self) -> None:
        svgs = list((ROOT / "assets").glob("*.svg"))
        self.assertGreaterEqual(len(svgs), 8)
        for svg in svgs:
            content = svg.read_text(encoding="utf-8")
            self.assertNotIn("<script", content.lower(), f"Unsafe script tag in {svg.name}")
            root = ET.fromstring(content)
            self.assertTrue(root.tag.endswith("svg"), f"Invalid root tag in {svg.name}")
            if svg.name.startswith("featured-sayable"):
                continue
            for elem in root.iter():
                if elem.tag.endswith("rect"):
                    height = float(elem.attrib.get("height", "0"))
                    self.assertLessEqual(
                        height,
                        2.0,
                        f"Box rect (height={height}) found in {svg.name}",
                    )

    def test_readme_box_free_and_assets_exist(self) -> None:
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertNotIn("<table", readme.lower(), "Boxed HTML table should not appear in README")
        refs = re.findall(r'(?:src|srcset)="(\./assets/[^"]+)"', readme)
        self.assertGreaterEqual(len(refs), 6)
        for ref in refs:
            target = (ROOT / ref.lstrip("./")).resolve()
            self.assertTrue(target.exists(), f"Missing referenced SVG: {ref}")

    def test_spark_wave_increments_safely(self) -> None:
        base = json.loads((ROOT / "data" / "arcade_state.json").read_text(encoding="utf-8"))
        state = copy.deepcopy(base)
        updated, reply = handler.process_issue_event(
            state,
            title="⚡ Spark from a Visitor!",
            body="### Optional quick hello (shows on the spark log)\n\nLove the watercolor aesthetic!",
            author="creative-dev_99",
            labels=["spark-wave"],
            today_iso="2026-12-27",
        )
        self.assertEqual(updated["sparks"], base["sparks"] + 1)
        self.assertEqual(updated["last_spark_by"], "creative-dev_99")
        self.assertIn("Spark received", reply)

    def test_build_vote_matches_allowlist(self) -> None:
        base = json.loads((ROOT / "data" / "arcade_state.json").read_text(encoding="utf-8"))
        state = copy.deepcopy(base)
        prev = state["votes"]["tab-chaos-tamer"]["count"]
        updated, reply = handler.process_issue_event(
            state,
            title="🗳️ Vote: Tab Chaos Tamer",
            body="### Which everyday tool should ship next?\n\ntab-chaos-tamer",
            author="voter1",
            labels=["build-vote"],
        )
        self.assertEqual(updated["votes"]["tab-chaos-tamer"]["count"], prev + 1)
        self.assertIn("Tab Chaos Tamer", reply)

    def test_idea_pitch_sanitizes_injection(self) -> None:
        base = json.loads((ROOT / "data" / "arcade_state.json").read_text(encoding="utf-8"))
        state = copy.deepcopy(base)
        malicious = (
            "### What everyday problem or vibe-code idea should exist?\n\n"
            "<script>alert(1)</script> | [evil](https://evil.example) *Laundry timer*"
            "\n\n### Vibe Category\n\nAI-TOOL"
        )
        updated, _ = handler.process_issue_event(
            state,
            title="💡 Idea: <img src=x onerror=alert(1)>",
            body=malicious,
            author="bad<user>!",
            labels=["idea-spark"],
            today_iso="2026-12-27",
        )
        newest = updated["ideas"][0]
        self.assertEqual(newest["tag"], "AI-TOOL")
        self.assertEqual(newest["author"], "baduser")
        self.assertNotIn("<", newest["idea"])
        self.assertNotIn(">", newest["idea"])
        self.assertNotIn("|", newest["idea"])
        self.assertNotIn("https://", newest["idea"])
        self.assertIn("Laundry timer", newest["idea"])

    def test_sync_readme_box_free_stream(self) -> None:
        base = json.loads((ROOT / "data" / "arcade_state.json").read_text(encoding="utf-8"))
        md = syncer.build_idea_wall_markdown(base)
        self.assertNotIn("| :--- |", md)
        self.assertIn("Sayable", md)
        self.assertIn("Flushit", md)


if __name__ == "__main__":
    unittest.main(verbosity=2)
