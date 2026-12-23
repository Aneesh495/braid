import importlib.util
from pathlib import Path
import subprocess
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("runner", Path(__file__).resolve().parents[1] / "tools/run_tests.py")
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)


class RunnerSummary(unittest.TestCase):
    def test_missing_or_failed_summary_is_not_success(self):
        for output in ("", "Summary: 23 passed, 1 failed out of 24 test suites.\n",
                       "Summary: 1 passed, 0 failed out of 1 test suites.\n",
                       "Summary: 24 passed, 0 failed out of 24 test suites.\nSummary: 23 passed, 1 failed out of 24 test suites.\n"):
            with self.subTest(output=output), patch.object(runner.subprocess, "run", return_value=subprocess.CompletedProcess([], 0, output, "")):
                self.assertFalse(runner.run_gap_tests())

    def test_complete_summary(self):
        with patch.object(runner.subprocess, "run", return_value=subprocess.CompletedProcess([], 0, "Summary: 24 passed, 0 failed out of 24 test suites.\n", "")):
            self.assertTrue(runner.run_gap_tests())


if __name__ == "__main__":
    unittest.main()
