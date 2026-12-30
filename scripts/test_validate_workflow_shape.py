import importlib.util
import pathlib
import tempfile
import unittest
from unittest.mock import patch


RUNNER_PATH = pathlib.Path(__file__).with_name("run-validate-checks.py")
spec = importlib.util.spec_from_file_location("run_validate_checks", RUNNER_PATH)
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)


class ValidateChecksTest(unittest.TestCase):
    def test_empty_workflow_reports_invalid_mapping_before_running_checks(self):
        with tempfile.TemporaryDirectory() as directory:
            workflow = pathlib.Path(directory) / "validate-skills.yml"
            workflow.write_text("")
            with (
                patch.object(runner, "WORKFLOW", workflow),
                patch.object(runner.subprocess, "run") as run,
            ):
                with self.assertRaisesRegex(SystemExit, r"::error::.*expected a YAML mapping"):
                    runner.main()

            run.assert_not_called()

    def test_sequence_workflow_reports_invalid_mapping(self):
        with tempfile.TemporaryDirectory() as directory:
            workflow = pathlib.Path(directory) / "validate-skills.yml"
            workflow.write_text("- jobs\n")
            with patch.object(runner, "WORKFLOW", workflow):
                with self.assertRaisesRegex(SystemExit, r"::error::.*expected a YAML mapping"):
                    runner.plan()
