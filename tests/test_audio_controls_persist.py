"""Template wiring tests for Audio Controls localStorage persistence."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

TEMPLATE = (
    Path(__file__).resolve().parents[1]
    / "chordgenerator"
    / "templates"
    / "chordgenerator"
    / "chordgenerator.html"
)


def _template_text() -> str:
    return TEMPLATE.read_text(encoding="utf-8")


def _audio_controls_fieldset_html(html: str) -> str:
    marker = "<legend>Audio Controls</legend>"
    start = html.index(marker)
    # Outer Audio Controls fieldset closes just before Results table / chordtable-scroll.
    end_markers = (
        '<div class="chordtable-scroll">',
        "{{ scaletable|chordtabletag",
        "<h2 id=\"doc\">",
    )
    end = len(html)
    for marker_end in end_markers:
        idx = html.find(marker_end, start)
        if idx != -1:
            end = min(end, idx)
    return html[start:end]


def _fieldset_control_ids(fieldset_html: str) -> set[str]:
    return set(
        re.findall(
            r'<(?:input|select)\b[^>]*\bid=["\']([^"\']+)["\']',
            fieldset_html,
            flags=re.IGNORECASE,
        )
    )


def _registry_ids(html: str) -> list[str]:
    match = re.search(
        r"const AUDIO_CONTROL_IDS\s*=\s*\[(.*?)\];",
        html,
        flags=re.DOTALL,
    )
    assert match, "AUDIO_CONTROL_IDS registry not found in template"
    return re.findall(r'["\']([^"\']+)["\']', match.group(1))


class AudioControlsPersistWiringTests(unittest.TestCase):
    def test_audio_controls_do_not_reset_on_scale_submit_template_wiring(self):
        html = _template_text()
        self.assertIn("localStorage", html)
        self.assertIn("persistAudioControls", html)
        self.assertIn('getElementById("fontchoice")', html)
        self.assertRegex(
            html,
            r'fontchoice[\s\S]{0,400}addEventListener\(\s*"submit"',
        )
        self.assertIn("restoreAudioControls()", html)
        self.assertRegex(
            html,
            r'DOMContentLoaded[\s\S]{0,200}restoreAudioControls\(\)',
        )

    def test_audio_control_registry_matches_fieldset_ids(self):
        html = _template_text()
        fieldset_ids = _fieldset_control_ids(_audio_controls_fieldset_html(html))
        registry_ids = _registry_ids(html)
        self.assertEqual(set(registry_ids), fieldset_ids)
        self.assertEqual(
            len(registry_ids),
            len(set(registry_ids)),
            "AUDIO_CONTROL_IDS must not contain duplicates",
        )


if __name__ == "__main__":
    unittest.main()
