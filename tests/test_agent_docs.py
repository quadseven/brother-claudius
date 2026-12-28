"""The repository outline in issue 41 must survive a shared header sync."""

import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class AgentDocsTests(unittest.TestCase):
    def test_local_outline(self) -> None:
        text = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        _, marker, local = text.partition("<!-- repo-specific below -->")
        self.assertTrue(marker)
        self.assertNotRegex(local, r"(?m)^#\s")
        # Issue 41 allows optional sections after these six. The provisioner
        # inserts its own managed block immediately below the sync marker.
        local = local.split("<!-- END fleet-rules -->", 1)[-1]
        headings = re.findall(r"^## (.+)$", local, re.MULTILINE)
        self.assertEqual(headings[:6], ["Layout", "Commands", "Checks", "Traps", "Deploy", "Ownership"])

    def test_docs_check_runs_on_every_pull_request_at_one_pin(self) -> None:
        caller = (ROOT / ".github" / "workflows" / "check.template-drift.yml").read_text(encoding="utf-8")
        # The event has no filter: the next line is another event, not an indented one.
        self.assertRegex(caller, r"(?m)^  pull_request:\n  \S")
        # The reusable reads its script and templates at `script-ref`, so a
        # second commit there would check against another template than the pin says.
        uses = re.findall(r"_reusable\.template-drift\.yml@(\S+)", caller)
        refs = re.findall(r"(?m)^      script-ref: (\S+)$", caller)
        self.assertEqual(len(uses), 1)
        self.assertRegex(uses[0], r"^[0-9a-f]{40}$")
        self.assertEqual(refs, uses)
