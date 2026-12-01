#!/usr/bin/env python3
"""Standard-library integration tests for the universal distribution builder."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

SOURCE = Path(__file__).resolve().parents[1] / "universal-frontier-research"
BUILDER = SOURCE / "scripts" / "build_universal.py"
WORKSPACE = SOURCE / "scripts" / "init_workspace.py"
NAME = "universal-frontier-research"
ARCHIVE = "universal-frontier-research-dist.zip"


def run(*args: object, expected: int = 0) -> subprocess.CompletedProcess[str]:
    command = [sys.executable, str(BUILDER), *map(str, args)]
    result = subprocess.run(command, text=True, capture_output=True, check=False)
    if result.returncode != expected:
        raise AssertionError(
            f"Command returned {result.returncode}, expected {expected}: {command}\n"
            f"STDOUT:\n{result.stdout}\nSTDERR:\n{result.stderr}"
        )
    return result


class ReadOnlyBuildTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.temp = tempfile.TemporaryDirectory(prefix="ufr-readonly-")
        cls.root = Path(cls.temp.name)
        cls.output = cls.root / "all"
        run("--targets", "all", "--output", cls.output, "--archive")
        run("--verify", "--targets", "all", "--output", cls.output, "--archive")
        cls.platforms = json.loads((SOURCE / "assets" / "platforms.json").read_text())
        cls.scenarios = json.loads((SOURCE / "assets" / "scenarios.json").read_text())

    @classmethod
    def tearDownClass(cls) -> None:
        cls.temp.cleanup()

    def test_every_target_and_canonical_copy(self) -> None:
        targets = self.platforms["targets"]
        self.assertEqual(len(targets), 18)
        manifest = json.loads((self.output / "build-manifest.json").read_text())
        self.assertEqual(manifest["targets"], [target["id"] for target in targets])
        canonical = self.output / "canonical" / NAME
        for source_path in SOURCE.rglob("*"):
            if not source_path.is_file() or "__pycache__" in source_path.parts:
                continue
            if source_path.suffix in {".pyc", ".pyo"}:
                continue
            relative = source_path.relative_to(SOURCE)
            self.assertEqual(source_path.read_bytes(), (canonical / relative).read_bytes())

    def test_plugin_layouts_and_closed_manifest(self) -> None:
        plugin = self.output / "agent-plugin"
        manifest = json.loads((plugin / "plugin.json").read_text())
        self.assertEqual(
            manifest["$schema"],
            "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json",
        )
        self.assertEqual(manifest["name"], NAME)
        self.assertEqual(manifest["license"], "MIT")
        allowed = {
            "$schema", "name", "version", "description", "author", "homepage",
            "repository", "license", "keywords", "extensions",
        }
        self.assertLessEqual(set(manifest), allowed)
        self.assertTrue((plugin / "skills" / NAME / "SKILL.md").is_file())
        self.assertTrue((plugin / "LICENSE").is_file())
        openhands = self.output / "openhands"
        self.assertTrue((openhands / ".claude-plugin" / "plugin.json").is_file())
        self.assertTrue((openhands / "skills" / NAME / "SKILL.md").is_file())

    def test_prompt_fallbacks_are_self_contained(self) -> None:
        standalone = (self.output / "standalone" / "SYSTEM_PROMPT.md").read_text()
        aider = (self.output / "aider" / "CONVENTIONS.md").read_text()
        self.assertEqual(standalone, aider)
        for name in self.scenarios["scenarios"][6]["playbooks"]:
            self.assertIn(f"`{name}`", standalone)
        for name in (
            "question-discovery", "cross-domain", "ml-ai", "mathematics",
            "bio-med", "physics", "systems-engineering", "quranic-studies",
        ):
            self.assertIn(f"## Bundled playbook: `{name}`", standalone)
        self.assertNotIn("## Build portable distributions", standalone)
        self.assertIn("never claim file creation or execution", standalone)
        self.assertIn("/read CONVENTIONS.md", (self.output / "aider" / "INSTALL.md").read_text())

    def test_critical_inquiry_reaches_standalone_and_recovery_workflow(self) -> None:
        reference = (SOURCE / "references" / "critical-inquiry.md").read_text()
        self.assertEqual([int(angle) for angle in re.findall(r"(\d+)°", reference)], list(range(10, 361, 10)))
        standalone = (self.output / "standalone" / "SYSTEM_PROMPT.md").read_text()
        self.assertIn(reference.strip(), standalone)
        recovery = (self.output / "scenarios" / "scenarios" / "negative-result-recovery.md").read_text()
        self.assertIn("references/critical-inquiry.md", recovery)
        self.assertIn("first failed case", recovery)

    def test_focused_check_reaches_prompt_and_workspace(self) -> None:
        core = (self.output / "standalone" / "CORE_PROMPT.md").read_text()
        self.assertIn("Focused claim check", core)
        full = (self.output / "standalone" / "SYSTEM_PROMPT.md").read_text()
        self.assertIn("compare_workflows.py", full)
        math = (self.output / "scenarios" / "scenarios" / "mathematics-verification.md").read_text()
        self.assertIn("correctness, coverage and termination", math)
        with tempfile.TemporaryDirectory() as temp:
            subprocess.run([sys.executable, str(WORKSPACE), "Decoder claim", "--root", temp], check=True, capture_output=True)
            workspace = Path(temp) / "research_decoder-claim"
            self.assertIn("what transfers back", (workspace / "01_boundary_map.md").read_text())
            self.assertIn("negative control", (workspace / "04_verification_log.md").read_text())

    def test_scientific_prompts_reach_research_entry_points(self) -> None:
        relative = Path("references/scientific-research-agent-prompts.md")
        guide = (SOURCE / relative).read_bytes()
        self.assertIn(f"]({relative.as_posix()})", (SOURCE / "SKILL.md").read_text())
        copies = list(self.output.rglob(relative.as_posix()))
        self.assertEqual(len(copies), 15)
        for path in copies:
            self.assertEqual(path.read_bytes(), guide, path)
        section = "when-a-research-rule-keeps-failing"
        fragment = f"{relative.as_posix()}#{section}"
        self.assertIn(fragment, (self.output / "standalone/CORE_PROMPT.md").read_text())
        self.assertIn(b"#### When a research rule keeps failing", guide)
        for target in ("standalone/SYSTEM_PROMPT.md", "aider/CONVENTIONS.md"):
            self.assertIn(guide.rstrip(), (self.output / target).read_bytes(), target)
        recovery = self.output / "scenarios/scenarios/negative-result-recovery.md"
        self.assertIn(relative.as_posix(), recovery.read_text())

    def test_blocker_inquiry_reaches_master_prompt_recovery_and_workspace(self) -> None:
        prompt = (SOURCE / "references/scientific-research-agent-prompts.md").read_text()
        master = prompt.split("\n[SYSTEM PROMPT START]\n", 1)[1].split("\n[SYSTEM PROMPT END]\n", 1)[0]
        # The pasted master must include both playbooks, even without file tools.
        core = (self.output / "standalone/CORE_PROMPT.md").read_text()
        for heading in ("Make a blocker the active research question", "Choose a method for the local question"):
            self.assertIn(f"#### {heading}", master)
            self.assertIn("#" + heading.lower().replace(" ", "-"), core)
        recovery = (self.output / "scenarios/scenarios/negative-result-recovery.md").read_text()
        self.assertIn("parent test", recovery)
        with tempfile.TemporaryDirectory() as temp:
            subprocess.run([sys.executable, str(WORKSPACE), "Test", "--root", temp], check=True, capture_output=True)
            workspace = Path(temp) / "research_test"
            self.assertIn("Parent ID", (workspace / "01_boundary_map.md").read_text())
            log = (workspace / "04_verification_log.md").read_text()
            self.assertIn("tafsir locators", log)
            self.assertIn("result of rerunning the parent test", log)

    def test_all_scenarios_and_domain_modes(self) -> None:
        items = self.scenarios["scenarios"]
        self.assertEqual(len(items), 24)
        for item in items:
            path = self.output / "scenarios" / "scenarios" / f"{item['id']}.md"
            content = path.read_text()
            self.assertIn(item["task"], content)
            self.assertIn("{{TOPIC}}", content)
            self.assertIn("{{CONTEXT}}", content)
            self.assertIn("{{BUDGET}}", content)
            self.assertIn("DESIGNED`, `EXECUTED`, or `BLOCKED", content)
        for domain in ("ml-ai", "mathematics", "bio-med", "physics", "systems-engineering", "quranic-studies"):
            modes = {item["mode"] for item in items if domain in item["domains"]}
            self.assertEqual(modes, {"discovery", "hypothesis", "verification"})

    def test_manifest_and_archive(self) -> None:
        manifest = json.loads((self.output / "build-manifest.json").read_text())
        self.assertEqual(len(manifest["files"]), 325)
        for entry in manifest["files"]:
            payload = (self.output / entry["path"]).read_bytes()
            self.assertEqual(len(payload), entry["bytes"])
            self.assertEqual(hashlib.sha256(payload).hexdigest(), entry["sha256"])
        with zipfile.ZipFile(self.output / ARCHIVE) as archive:
            self.assertIsNone(archive.testzip())
            names = archive.namelist()
            self.assertEqual(names, sorted(names))
            self.assertEqual(len(names), 326)
            script_dirs = {Path(name).parent for name in names if name.endswith("/init_workspace.py")}
            checker_dirs = {Path(name).parent for name in names if name.endswith("/compare_workflows.py")}
            self.assertEqual(checker_dirs, script_dirs)
            self.assertEqual(len(checker_dirs), 15)
            self.assertTrue(all(info.date_time == (1980, 1, 1, 0, 0, 0) for info in archive.infolist()))
            self.assertFalse(any("__pycache__" in name or name.endswith(".pyc") for name in names))
            self.assertIn("build-manifest.json", names)

    def test_agents_router(self) -> None:
        router = (self.output / "agents-md" / "AGENTS.md").read_text()
        self.assertIn(f".agents/skills/{NAME}/SKILL.md", router)
        self.assertTrue((self.output / "agents-md" / ".agents" / "skills" / NAME / "SKILL.md").is_file())


class BehavioralTests(unittest.TestCase):
    def test_check_does_not_write_and_invalid_target_fails(self) -> None:
        with tempfile.TemporaryDirectory(prefix="ufr-check-") as temp:
            output = Path(temp) / "not-created"
            run("--check", "--output", output)
            self.assertFalse(output.exists())
        result = run("--targets", "claude,not-a-target", expected=2)
        self.assertIn("Unknown or empty target selection", result.stderr)

    def test_repeat_conflicts_force_unknown_and_tamper_detection(self) -> None:
        with tempfile.TemporaryDirectory(prefix="ufr-write-") as temp:
            output = Path(temp) / "dist"
            args = ("--targets", "claude,standalone,scenarios", "--output", output)
            run(*args)
            repeated = run(*args)
            self.assertIn("0 written", repeated.stdout)
            unknown = output / "claude" / "MY_NOTES.txt"
            unknown.write_text("preserve me", encoding="utf-8")
            changed = output / "claude" / "INSTALL.md"
            changed.write_text("local edit", encoding="utf-8")
            refused = run(*args, expected=2)
            self.assertIn("Refusing to overwrite", refused.stderr)
            self.assertEqual(changed.read_text(), "local edit")
            self.assertEqual(unknown.read_text(), "preserve me")
            forced = run(*args, "--force")
            self.assertIn("1 replaced", forced.stdout)
            self.assertEqual(unknown.read_text(), "preserve me")
            run("--verify", *args)
            tampered = output / "standalone" / "CORE_PROMPT.md"
            tampered.write_text("tampered", encoding="utf-8")
            detected = run("--verify", *args, expected=2)
            self.assertIn("content differs", detected.stderr)

    def test_subset_excludes_unrequested_targets(self) -> None:
        with tempfile.TemporaryDirectory(prefix="ufr-subset-") as temp:
            output = Path(temp) / "dist"
            run("--targets", "aider,scenarios", "--output", output)
            self.assertTrue((output / "aider" / "CONVENTIONS.md").is_file())
            self.assertTrue((output / "scenarios" / "scenarios" / "index.md").is_file())
            self.assertFalse((output / "claude").exists())
            manifest = json.loads((output / "build-manifest.json").read_text())
            self.assertEqual(manifest["targets"], ["aider", "scenarios"])

    def test_deterministic_independent_archives(self) -> None:
        with tempfile.TemporaryDirectory(prefix="ufr-determinism-") as temp:
            root = Path(temp)
            hashes = []
            for name in ("one", "two"):
                output = root / name
                run("--targets", "all", "--output", output, "--archive")
                hashes.append(hashlib.sha256((output / ARCHIVE).read_bytes()).hexdigest())
            self.assertEqual(hashes[0], hashes[1])

    def test_workspace_unicode_idempotency_and_non_overwrite(self) -> None:
        with tempfile.TemporaryDirectory(prefix="ufr-workspace-") as temp:
            root = Path(temp) / "مساحة"
            command = [sys.executable, str(WORKSPACE), "القرآن", "--root", str(root)]
            first = subprocess.run(command, text=True, capture_output=True, check=False)
            self.assertEqual(first.returncode, 0, first.stderr)
            workspaces = list(root.glob("research_topic-*"))
            self.assertEqual(len(workspaces), 1)
            workspace = workspaces[0]
            self.assertEqual(len(list(workspace.iterdir())), 5)
            state = workspace / "00_state.yaml"
            state.write_text("local research state\n", encoding="utf-8")
            second = subprocess.run(command, text=True, capture_output=True, check=False)
            self.assertEqual(second.returncode, 0, second.stderr)
            self.assertIn("Preserved without overwriting", second.stdout)
            self.assertEqual(state.read_text(), "local research state\n")

    def test_refuses_to_replace_canonical_source(self) -> None:
        result = run("--targets", "canonical", "--output", SOURCE, expected=2)
        self.assertIn("must not replace the canonical skill", result.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
