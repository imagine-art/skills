import importlib.util
import os
import pathlib
import tempfile
import unittest
from unittest.mock import patch

SCRIPT = pathlib.Path(__file__).with_name("run-validate-checks.py")
spec = importlib.util.spec_from_file_location("validate_checks", SCRIPT)
checks = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checks)


class ValidationWorkingDirectoryTests(unittest.TestCase):
    def test_relative_paths_resolve_from_repository_root(self):
        with tempfile.TemporaryDirectory() as temp:
            root = pathlib.Path(temp) / "checkout"
            workflow = root / ".github/workflows/validate-skills.yml"
            workflow.parent.mkdir(parents=True)
            (root / "VERSION").write_text("1.2.3\n")
            workflow.write_text(
                "name: test\njobs:\n  test:\n    runs-on: ubuntu-latest\n"
                "    steps:\n      - run: test -f VERSION\n"
            )
            elsewhere = pathlib.Path(temp) / "elsewhere"
            elsewhere.mkdir()
            original = os.getcwd()
            try:
                os.chdir(elsewhere)
                with patch.object(checks, "WORKFLOW", workflow):
                    checks.main()
                self.assertEqual(pathlib.Path.cwd(), elsewhere)
            finally:
                os.chdir(original)


if __name__ == "__main__":
    unittest.main()
