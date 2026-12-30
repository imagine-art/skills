import importlib.util
import io
import pathlib
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest.mock import call, patch


RUNNER_PATH = pathlib.Path(__file__).with_name("run-validate-checks.py")
spec = importlib.util.spec_from_file_location("run_validate_checks", RUNNER_PATH)
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)


class ValidateChecksTest(unittest.TestCase):
    def setUp(self):
        tmp = self.enterContext(tempfile.TemporaryDirectory())
        self.workflow = pathlib.Path(tmp) / "validate-skills.yml"
        self.enterContext(patch.object(runner, "WORKFLOW", self.workflow))

    def write_workflow(self, steps):
        self.workflow.write_text("jobs:\n  validate:\n    steps:\n" + steps)

    def test_malformed_yaml_stops_before_running_checks(self):
        self.workflow.write_text("jobs: [")
        with patch.object(runner.subprocess, "run") as run:
            with self.assertRaisesRegex(SystemExit, r"::error::.*malformed YAML"):
                runner.main()

        run.assert_not_called()

    def test_unsupported_action_stops_before_running_checks(self):
        self.write_workflow("      - run: echo ready\n      - uses: actions/cache@v4\n")

        with patch.object(runner.subprocess, "run") as run:
            with self.assertRaisesRegex(SystemExit, "actions/cache"):
                runner.main()

        run.assert_not_called()

    def test_unsupported_configuration_is_rejected(self):
        self.write_workflow("      - run: echo ready\n        working-directory: scripts\n")

        with patch.object(runner.subprocess, "run") as run:
            with self.assertRaisesRegex(SystemExit, "working-directory"):
                runner.main()

        run.assert_not_called()

    def test_python_version_mismatch_stops_before_running_checks(self):
        self.write_workflow(
            "      - run: echo ready\n"
            "      - uses: actions/setup-python@v5\n"
            "        with:\n"
            '          python-version: "0.0"\n'
        )

        with patch.object(runner.subprocess, "run") as run:
            with self.assertRaisesRegex(SystemExit, "python-version 0.0"):
                runner.main()

        run.assert_not_called()

    def test_valid_workflow_runs_commands_in_order(self):
        version = f"{sys.version_info.major}.{sys.version_info.minor}"
        self.write_workflow(
            "      - uses: actions/checkout@v4\n"
            "      - uses: actions/setup-python@v5\n"
            "        with:\n"
            f'          python-version: "{version}"\n'
            "      - name: First check\n"
            "        run: echo first\n"
            "      - run: echo second\n"
        )

        with patch.object(runner.subprocess, "run") as run, redirect_stdout(io.StringIO()):
            runner.main()

        shell = ["bash", "--noprofile", "--norc", "-eo", "pipefail", "-c"]
        self.assertEqual(
            run.call_args_list,
            [call([*shell, "echo first"], check=True), call([*shell, "echo second"], check=True)],
        )

    def test_failed_command_stops_subsequent_checks(self):
        self.write_workflow("      - run: exit 7\n      - run: echo skipped\n")
        error = subprocess.CalledProcessError(7, "exit 7")

        with patch.object(runner.subprocess, "run", side_effect=error) as run:
            with redirect_stdout(io.StringIO()), self.assertRaises(subprocess.CalledProcessError) as raised:
                runner.main()

        self.assertEqual(raised.exception.returncode, 7)
        run.assert_called_once()
