import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from click.testing import CliRunner

from release.cli import main


class ValidateTests(unittest.TestCase):
    def validate(self, steps):
        runner = CliRunner()
        with TemporaryDirectory() as directory:
            config = Path(directory) / "release.yaml"
            config.write_text(
                "version: {from_time: '%Y'}\nvariables: {}\nsteps:\n" + steps
            )
            return runner.invoke(main, ["-f", str(config), "validate"])

    @patch("shutil.which", side_effect=lambda name: name if name == "python" else None)
    def test_reports_each_tool_once_without_running_steps(self, which):
        with patch("subprocess.Popen") as popen:
            result = self.validate("""\
- title: Build
  run:
    command: 'MODE=test python -m build && "publish tool" dist/*'
- title: Check
  run: {command: 'python -V'}
- title: Manual
- title: Script
  run: {script: local.sh}
""")
        self.assertEqual(result.exit_code, 0, result.output)
        popen.assert_not_called()
        self.assertEqual(result.output.count("python: found"), 1)
        self.assertIn("publish tool: not found on PATH", result.output)
        self.assertEqual(which.call_count, 2)

    @patch("shutil.which", return_value=None)
    def test_pipeline_and_multiline_commands(self, which):
        result = self.validate("""\
- title: Check
  run:
    command: |
      build | verify
      publish --dry-run
""")
        self.assertEqual(result.exit_code, 0)
        self.assertEqual(
            [call.args[0] for call in which.call_args_list],
            ["build", "verify", "publish"],
        )

    def test_no_commands(self):
        result = self.validate("- title: Manual review")
        self.assertEqual(result.exit_code, 0)
        self.assertNotIn("Required commands", result.output)

    def test_invalid_config(self):
        result = self.validate("- title: Invalid\n  run: {}")
        self.assertEqual(result.exit_code, 1)
        self.assertNotIn("Required commands", result.output)

    def test_unresolved_command(self):
        result = self.validate("- title: Deploy\n  run: {command: '$TOOL push'}")
        self.assertEqual(result.exit_code, 0)
        self.assertIn("Deploy: unable to determine command", result.output)
