import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_dnd_callbacks_skip_unsubscribed_render_barriers():
    result = subprocess.run(  # noqa: S603 - repository-owned test script.
        ["node", "--test", str(ROOT / "tests/js/dnd-callbacks.cjs")],  # noqa: S607
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr
