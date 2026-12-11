"""End-to-end tests for standard input and output-file handling."""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]


class CliTests(unittest.TestCase):
    """Exercise the installed module as a real command-line program."""

    def _run_cli(
        self, source: str, output: Path
    ) -> subprocess.CompletedProcess:
        """Run the translator with test input on standard input."""
        environment = os.environ.copy()
        source_path = str(PROJECT_ROOT / "src")
        existing_path = environment.get("PYTHONPATH", "")
        environment["PYTHONPATH"] = os.pathsep.join(
            part for part in [source_path, existing_path] if part
        )
        return subprocess.run(
            [sys.executable, "-m", "cfg25", "--output", str(output)],
            input=source,
            text=True,
            capture_output=True,
            cwd=PROJECT_ROOT,
            env=environment,
            check=False,
        )

    def test_reads_stdin_and_writes_file(self) -> None:
        """Read standard input and write the target file."""
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "result.toml"
            process = self._run_cli(
                "global port = 8.0e3;", output
            )
            self.assertEqual(process.returncode, 0, process.stderr)
            self.assertEqual(process.stdout, "")
            self.assertIn("TOML сохранён", process.stderr)
            self.assertIn("port = 8.0E+3", output.read_text("utf-8"))

    def test_reports_syntax_error(self) -> None:
        """Return an error code for invalid source syntax."""
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "result.toml"
            process = self._run_cli("global port = 8000;", output)
            self.assertEqual(process.returncode, 2)
            self.assertIn("Ошибка", process.stderr)
            self.assertFalse(output.exists())

    def test_does_not_replace_old_output_on_error(self) -> None:
        """Keep the old output if translation fails."""
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "result.toml"
            output.write_text("old = true\n", encoding="utf-8")
            process = self._run_cli("global a = .[missing].;", output)
            self.assertEqual(process.returncode, 2)
            self.assertEqual(output.read_text("utf-8"), "old = true\n")

    def test_requires_output_option(self) -> None:
        """Require the output path command-line option."""
        environment = os.environ.copy()
        environment["PYTHONPATH"] = str(PROJECT_ROOT / "src")
        process = subprocess.run(
            [sys.executable, "-m", "cfg25"],
            input="",
            text=True,
            capture_output=True,
            cwd=PROJECT_ROOT,
            env=environment,
            check=False,
        )
        self.assertEqual(process.returncode, 2)


if __name__ == "__main__":
    unittest.main()
