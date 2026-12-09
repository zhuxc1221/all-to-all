import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

INSTALL = Path(__file__).resolve().parents[1] / "scripts" / "install_skill.py"


class PortableInstallation(unittest.TestCase):
    def test_standalone_installations(self):
        for host, personal, project in (("claude", ".claude", ".claude"),
                                        ("copilot", ".copilot", ".github"),
                                        ("codex", ".agents", ".agents")):
            for scope in ("personal", "project"):
                with self.subTest(host=host, scope=scope), tempfile.TemporaryDirectory() as tmp:
                    home, workspace = Path(tmp, "home"), Path(tmp, "sample project")
                    home.mkdir()
                    workspace.mkdir()
                    env = dict(os.environ, HOME=str(home), USERPROFILE=str(home))
                    args = [sys.executable, str(INSTALL), host]
                    if scope == "project":
                        args += ["--project", str(workspace)]
                    dest = (workspace / project if scope == "project" else home / personal) / "skills" / "all-to-all"
                    subprocess.run(args, env=env, check=True, capture_output=True)
                    self.assertTrue((dest / "references/routes.md").is_file())
                    self.assertEqual((dest / "LICENSE").read_bytes(), (INSTALL.parents[1] / "LICENSE").read_bytes())
                    self.assertEqual((dest / "agents/openai.yaml").is_file(), host == "codex")
                    self.assertFalse((dest / ".git").exists())
                    (workspace / "input.csv").write_text("id\n00123\n", encoding="utf-8")
                    subprocess.run([sys.executable, str(dest / "scripts/table_convert.py"), "input.csv", "out.json"],
                                   cwd=workspace, check=True, capture_output=True)
                    self.assertEqual(json.loads((workspace / "out.json").read_text(encoding="utf-8")), [{"id": "00123"}])
                    (dest / "SKILL.md").write_text("keep my edits", encoding="utf-8")
                    self.assertNotEqual(subprocess.run(args, env=env, capture_output=True).returncode, 0)
                    self.assertEqual((dest / "SKILL.md").read_text(encoding="utf-8"), "keep my edits")
