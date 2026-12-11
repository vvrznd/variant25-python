"""Integration checks for the two required subject-area examples."""

import os
import subprocess
import sys
import tomllib
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class ExampleTests(unittest.TestCase):
    """Compile both examples and compare them with expected TOML files."""

    def _compile_example(self, name: str) -> str:
        """Run the CLI on one example and return its generated TOML."""
        source = ROOT / "examples" / f"{name}.cfg"
        output = ROOT / "examples" / f"{name}.actual.toml"
        environment = os.environ.copy()
        environment["PYTHONPATH"] = str(ROOT / "src")
        try:
            with source.open("r", encoding="utf-8") as input_file:
                process = subprocess.run(
                    [
                        sys.executable,
                        "-m",
                        "cfg25",
                        "--output",
                        str(output),
                    ],
                    stdin=input_file,
                    text=True,
                    capture_output=True,
                    cwd=ROOT,
                    env=environment,
                    check=False,
                )
            self.assertEqual(process.returncode, 0, process.stderr)
            result = output.read_text(encoding="utf-8")
            tomllib.loads(result)
            return result
        finally:
            output.unlink(missing_ok=True)

    def test_monitoring_example(self) -> None:
        """Check the monitoring service example and its TOML output."""
        actual = self._compile_example("monitoring")
        expected = (ROOT / "examples" / "monitoring.toml")
        self.assertEqual(actual, expected.read_text(encoding="utf-8"))

    def test_game_server_example(self) -> None:
        """Check the game server example and its TOML output."""
        actual = self._compile_example("game_server")
        expected = (ROOT / "examples" / "game_server.toml")
        self.assertEqual(actual, expected.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
