import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def install(project):
    return subprocess.run([sys.executable, str(ROOT / "install.py"), project], capture_output=True).returncode


class Install(unittest.TestCase):
    def test_keeps_settings_and_is_repeatable(self):
        with tempfile.TemporaryDirectory() as project:
            subprocess.run(["git", "init", "-q"], cwd=project, check=True)
            settings = Path(project, ".claude", "settings.local.json")
            settings.parent.mkdir()
            settings.write_text(json.dumps({"permissions": {"deny": ["x"]}}), encoding="utf-8")
            self.assertEqual(install(project), 0)
            self.assertEqual(install(project), 0)
            data = json.loads(settings.read_text(encoding="utf-8"))
            self.assertEqual(data["permissions"], {"deny": ["x"]})
            self.assertEqual(len(data["hooks"]["PreToolUse"]), 1)
            installed = data["hooks"]["PreToolUse"][0]["hooks"][0]
            guard = installed["args"][0].replace("${CLAUDE_PROJECT_DIR}", project)
            event = json.dumps({"tool_name": "Bash", "tool_input": {"command": "git push -f"}})
            self.assertEqual(subprocess.run([installed["command"], guard], input=event.encode(),
                                            capture_output=True).returncode, 2)
            scan = os.path.join(project, ".claude", "skills", "mm-sentinela", "scripts", "scan.py")
            subprocess.run(["git", "add", ".claude/skills", ".claude/hooks"], cwd=project, check=True)
            self.assertEqual(subprocess.run([sys.executable, scan], cwd=project, capture_output=True).returncode, 0)

    def test_sandbox_and_old_matcher(self):
        with tempfile.TemporaryDirectory() as project:
            self.assertEqual(install(project), 0)
            settings = Path(project, ".claude", "settings.local.json")
            data = json.loads(settings.read_text(encoding="utf-8"))
            data["hooks"]["PreToolUse"][0]["matcher"] = "Bash"
            settings.write_text(json.dumps(data), encoding="utf-8")
            result = subprocess.run([sys.executable, str(ROOT / "install.py"), project, "--sandbox"],
                                    capture_output=True)
            self.assertEqual(result.returncode, 0)
            data = json.loads(settings.read_text(encoding="utf-8"))
            self.assertIn("WebFetch", data["hooks"]["PreToolUse"][0]["matcher"])
            self.assertTrue(data["sandbox"]["enabled"])
            self.assertFalse(data["sandbox"]["allowUnsandboxedCommands"])
            self.assertTrue(Path(project, ".claude", "mm-sentinela.json").exists())

    def test_invalid_settings_changes_nothing(self):
        with tempfile.TemporaryDirectory() as project:
            settings = Path(project, ".claude", "settings.local.json")
            settings.parent.mkdir()
            settings.write_text("{quebrado", encoding="utf-8")
            self.assertEqual(install(project), 1)
            self.assertEqual(settings.read_text(encoding="utf-8"), "{quebrado")
            self.assertFalse(Path(project, ".claude", "skills").exists())


if __name__ == "__main__":
    unittest.main()
