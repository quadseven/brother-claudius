"""The repository outline in issue 41 must survive a shared header sync."""

import re
import unittest
from pathlib import Path


class AgentDocsTests(unittest.TestCase):
    def test_local_outline(self) -> None:
        text = (Path(__file__).resolve().parents[1] / "AGENTS.md").read_text(encoding="utf-8")
        _, marker, local = text.partition("<!-- repo-specific below -->")
        self.assertTrue(marker)
        self.assertNotRegex(local, r"(?m)^#\s")
        # Issue 41 allows optional sections after these six. The provisioner
        # inserts its own managed block immediately below the sync marker.
        local = local.split("<!-- END fleet-rules -->", 1)[-1]
        headings = re.findall(r"^## (.+)$", local, re.MULTILINE)
        self.assertEqual(headings[:6], ["Layout", "Commands", "Checks", "Traps", "Deploy", "Ownership"])
