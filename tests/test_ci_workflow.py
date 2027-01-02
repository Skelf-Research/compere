"""
Regression tests for the CI workflow definition.
"""

from pathlib import Path

WORKFLOW = Path(__file__).resolve().parent.parent / ".github" / "workflows" / "ci.yml"


def _lint_job_lines() -> list[str]:
    """Return the lines belonging to the top-level ``lint`` job."""
    lines = WORKFLOW.read_text(encoding="utf-8").splitlines()
    start = lines.index("  lint:")
    # The next job key is indented exactly two spaces; step lines are indented further.
    end = next(i for i in range(start + 1, len(lines)) if lines[i].startswith("  ") and not lines[i].startswith("   "))
    return lines[start:end]


def test_lint_job_uses_locked_ruff():
    """The lint job must run ruff from the project environment (uv.lock), not a freshly downloaded uvx ruff."""
    lint_lines = _lint_job_lines()
    run_lines = [line.strip() for line in lint_lines if line.strip().startswith("run:")]

    ruff_runs = [line for line in run_lines if "ruff" in line]
    assert ruff_runs, "lint job should run ruff"
    for line in ruff_runs:
        assert "uvx" not in line, f"lint job must not use unpinned uvx ruff: {line}"
        assert "uv run ruff" in line, f"lint job must run ruff via 'uv run' so the locked version is used: {line}"
