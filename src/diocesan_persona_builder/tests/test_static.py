"""Static checks that catch bugs only a failing code path would reveal at runtime."""

import subprocess
import sys
from pathlib import Path

import diocesan_persona_builder
from diocesan_persona_builder import cli

PACKAGE_DIR = Path(diocesan_persona_builder.__file__).parent


def test_no_undefined_names():
    """cli.py once called logger.error(...) in 11 error handlers with no logger
    defined, so any error path crashed with NameError. flake8 F821 finds that
    class of bug without needing to trigger the error."""
    result = subprocess.run(
        [sys.executable, "-m", "flake8", "--select=F821", str(PACKAGE_DIR)],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, f"undefined names:\n{result.stdout}{result.stderr}"


def test_count_failed_counts_only_failed_statuses():
    """generate exits non-zero on failures; skipped conversion (no OpenAI key) is by design."""
    breakdown = {"completed": 3, "conversion_failed": 2, "fetch_failed": 1,
                 "render_failed": 1, "conversion_skipped": 4}
    assert cli.count_failed(breakdown) == 4
    assert cli.count_failed({"completed": 5, "conversion_skipped": 2}) == 0
    assert cli.count_failed({}) == 0


def test_cli_defines_module_logger():
    import logging

    assert isinstance(cli.logger, logging.Logger)
