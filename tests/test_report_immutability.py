import os
import subprocess
from pathlib import Path

import pytest
from django.conf import settings

ROOT = Path(settings.BASE_DIR)
CHECKER = ROOT / "scripts/check-evaluation-report-immutability.sh"


def git(repo: Path, *args: str) -> str:
    result = subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True, text=True)
    return result.stdout.strip()


def commit(repo: Path, message: str) -> str:
    git(repo, "add", "--all")
    git(repo, "commit", "-m", message)
    return git(repo, "rev-parse", "HEAD")


def check_immutability(repo: Path, base: str, head: str) -> subprocess.CompletedProcess[str]:
    env = os.environ | {"REPORT_DIFF_BASE": base, "REPORT_DIFF_HEAD": head}
    return subprocess.run(["bash", str(CHECKER)], cwd=repo, env=env, capture_output=True, text=True)


@pytest.fixture
def report_repo(tmp_path: Path) -> tuple[Path, str]:
    repo = tmp_path / "repo"
    repo.mkdir()
    git(repo, "init", "--quiet")
    git(repo, "config", "user.name", "Test Fixture")
    git(repo, "config", "user.email", "fixture@example.test")
    report = repo / "docs/features/F01/reports/evaluation.md"
    report.parent.mkdir(parents=True)
    report.write_text("synthetic fixture for checker test\n")
    return repo, commit(repo, "add existing report fixture")


def test_immutability_checker_allows_unrelated_changes_and_new_reports(report_repo):
    repo, base = report_repo
    (repo / "README.md").write_text("documentation update\n")
    new_report = repo / "docs/features/F02/reports/evaluation.md"
    new_report.parent.mkdir(parents=True)
    new_report.write_text("new report fixture\n")
    head = commit(repo, "unrelated change and new report")

    result = check_immutability(repo, base, head)

    assert result.returncode == 0, result.stderr
    assert "immutable" in result.stdout


@pytest.mark.parametrize("operation", ["modify", "delete", "edit-after-add"])
def test_immutability_checker_rejects_report_rewrites(report_repo, operation):
    repo, base = report_repo
    report = repo / "docs/features/F01/reports/evaluation.md"
    if operation == "modify":
        report.write_text("modified fixture\n")
        head = commit(repo, "modify existing report")
    elif operation == "delete":
        report.unlink()
        head = commit(repo, "delete existing report")
    else:
        report.unlink()
        commit(repo, "remove report fixture")
        report.parent.mkdir(parents=True, exist_ok=True)
        report.write_text("recreated fixture\n")
        head = commit(repo, "recreate report fixture")

    result = check_immutability(repo, base, head)

    assert result.returncode == 1
    assert "immutable" in result.stderr.lower()
