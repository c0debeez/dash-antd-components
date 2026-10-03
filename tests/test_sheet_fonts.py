import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_sheet_resolves_scoped_font_variables_without_mutating_the_theme():
    result = subprocess.run(  # noqa: S603 - trusted Node executable and repository-owned test script.
        ["node", str(ROOT / "tests/js/sheet-fonts.cjs")],  # noqa: S607
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr
