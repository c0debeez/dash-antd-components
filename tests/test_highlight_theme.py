import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_highlight_default_contrast_fonts_and_explicit_presets():
    result = subprocess.run(
        ["node", str(ROOT / "tests/js/highlight-theme.cjs")],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr
