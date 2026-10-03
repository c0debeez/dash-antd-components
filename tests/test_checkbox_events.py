import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_checkbox_preserves_form_handlers_and_serializes_dash_updates():
    subprocess.run(
        ["node", str(ROOT / "tests/js/checkbox-events.cjs")],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
